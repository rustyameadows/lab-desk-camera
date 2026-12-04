"""USB capture and image processing for the Lab Desk Camera companion."""
from collections import deque
from dataclasses import dataclass
from datetime import datetime
import errno
import fcntl
from io import BytesIO
import logging
import os
from pathlib import Path
from queue import Empty, Queue
import struct
import tempfile
from threading import Event, Thread
from time import monotonic
from uuid import uuid4

import gi
gi.require_version("Gst", "1.0")
from gi.repository import GLib, Gst
from PIL import Image, ImageEnhance, ImageOps

MODES = ((640, 480, 15), (1280, 720, 5), (1920, 1080, 2), (2592, 1944, 1))
PRODUCTS = {"Lab Desk Camera", "Span Desk Camera"}
# Leave the video node alone while Linux finishes probing a newly enumerated board.
CONNECT_SETTLE = 3.5
RECOVERY_PAUSE = 6
Gst.init(None)


def camera_connection():
    """Match this project's USB identity and its capture node, including the first firmware."""
    for entry in sorted(Path("/sys/class/video4linux").glob("video*")):
        try:
            if (entry / "index").read_text().strip() != "0":
                continue
            usb = next((p for p in entry.resolve().parents if (p / "idVendor").is_file()), None)
            if (usb and (usb / "idVendor").read_text().strip() == "303a"
                    and (usb / "idProduct").read_text().strip() == "8000"
                    and (usb / "product").read_text().strip() in PRODUCTS):
                # Linux can reuse the same video node immediately after the board resets.
                return Path("/dev") / entry.name, int((usb / "devnum").read_text())
        except OSError:
            continue  # Hot-plug can remove an entry between reads.
    return None


@dataclass(frozen=True)
class Look:
    rotation: int = 0
    mirror: bool = False
    brightness: int = 100
    contrast: int = 100

    def apply(self, image):
        if self.rotation:
            clockwise = {90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180,
                         270: Image.Transpose.ROTATE_90}
            image = image.transpose(clockwise[self.rotation])
        if self.mirror:
            image = ImageOps.mirror(image)
        if self.brightness != 100:
            image = ImageEnhance.Brightness(image).enhance(self.brightness / 100)
        if self.contrast != 100:
            image = ImageEnhance.Contrast(image).enhance(self.contrast / 100)
        return image


def save_photo(folder, jpeg, look):
    folder.mkdir(parents=True, exist_ok=True)
    name = datetime.now().strftime("Lab-%Y%m%d-%H%M%S") + "-" + uuid4().hex[:8] + ".jpg"
    destination = folder / name
    with tempfile.NamedTemporaryFile(dir=folder, prefix=".lab-", suffix=".tmp", delete=False) as tmp:
        try:
            if look == Look():
                tmp.write(jpeg)
            else:
                with Image.open(BytesIO(jpeg)) as original:
                    look.apply(original).save(tmp, "JPEG", quality=95, subsampling=0)
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            os.replace(tmp.name, destination)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    return destination


class Stream:
    def __init__(self, device, mode):
        # uvcvideo checks queue ownership before servicing REQBUFS. On a fresh
        # handle, count=0 checks availability without allocating any buffers.
        # GStreamer's subsequent format probes can disturb an active ESP stream.
        with open(device, "rb+", buffering=0) as video:
            try:
                # VIDIOC_REQBUFS, V4L2_BUF_TYPE_VIDEO_CAPTURE, V4L2_MEMORY_MMAP
                fcntl.ioctl(video, 0xC0145608, struct.pack("=5I", 0, 1, 1, 0, 0))
            except OSError as error:
                if error.errno == errno.EBUSY:
                    raise RuntimeError("Another app is already using the Lab camera.") from error
                raise
            self._open(device, mode)

    def _open(self, device, mode):
        w, h, fps = MODES[mode]
        self.pipe = Gst.parse_launch(
            f"v4l2src name=camera ! image/jpeg,width={w},height={h},framerate={fps}/1 "
            "! appsink name=frames max-buffers=1 drop=true sync=false")
        self.pipe.get_by_name("camera").set_property("device", str(device))
        self.frames = self.pipe.get_by_name("frames")
        if self.pipe.set_state(Gst.State.PLAYING) == Gst.StateChangeReturn.FAILURE:
            message = self.pipe.get_bus().pop_filtered(Gst.MessageType.ERROR)
            self.close()
            raise RuntimeError(message.parse_error()[0].message if message else "Camera could not start.")

    def read(self):
        bus = self.pipe.get_bus()
        issue = bus.pop_filtered(Gst.MessageType.ERROR | Gst.MessageType.EOS)
        if issue:
            if issue.type == Gst.MessageType.ERROR:
                raise RuntimeError(issue.parse_error()[0].message)
            raise RuntimeError("Camera disconnected.")
        sample = self.frames.emit("try-pull-sample", 100 * Gst.MSECOND)
        if sample:
            buf = sample.get_buffer()
            return buf.extract_dup(0, buf.get_size())
        return None

    def close(self):
        self.pipe.set_state(Gst.State.NULL)


class Camera:
    """A single worker owns the V4L2 stream, including mode changes for a still."""
    def __init__(self, mode=0, look=Look()):
        self.commands = Queue()
        self.events = Queue()
        self.preview = deque(maxlen=1)
        self.finished = Event()
        self.mode, self.look = mode, look
        self.status = None
        self.thread = Thread(target=self._run, daemon=True, name="Lab camera")
        self.thread.start()

    def state(self, label, detail=""):
        status = (label, detail)
        if self.status != status:
            self.status = status
            self.events.put(("status", status))

    def close(self):
        self.finished.set()
        self.thread.join(timeout=3)

    def _run(self):
        stream = shot = None
        active = None
        connection = None
        failures = 0
        retry_at = 0
        try:
            while not self.finished.is_set():
                try:
                    while True:
                        action, value = self.commands.get_nowait()
                        if action == "preview":
                            self.mode = value
                        elif action == "retry" and failures:
                            failures = 0
                            retry_at = 0
                        elif action == "look":
                            self.look = value
                        elif action == "capture" and shot is None:
                            shot = value
                            self.state("Capturing", "Capturing a photo…")
                            retries = 1
                except Empty:
                    pass

                wanted = shot[0] if shot else self.mode
                try:
                    if stream and wanted != active:
                        stream.close()
                        stream = None
                    if stream is None:
                        detected = camera_connection()
                        if detected != connection:
                            connection = detected
                            failures = 0
                            retry_at = monotonic() + CONNECT_SETTLE
                            if connection:
                                self.state("Connecting", "Waiting for the Lab board to finish starting…")
                        if connection is None:
                            if shot:
                                self.events.put(("error", "The camera disconnected before capture finished."))
                                shot = None
                            self.state("Disconnected", "Connect the camera’s OTG port with a USB data cable.")
                            self.finished.wait(.25)
                            continue
                        if failures >= 2 or monotonic() < retry_at:
                            self.finished.wait(.25)
                            continue
                        if not shot and not failures:
                            self.state("Connecting", "Opening the camera…")
                        stream = Stream(connection[0], wanted)
                        active = wanted
                        last_frame = monotonic()
                    jpeg = stream.read()
                    if jpeg is None:
                        if monotonic() - last_frame > 7:
                            raise RuntimeError("The camera stopped delivering frames.")
                        continue
                    with Image.open(BytesIO(jpeg)) as original:
                        if original.size != MODES[wanted][:2]:
                            if monotonic() - last_frame > 7:
                                raise RuntimeError("The camera did not switch to the requested size.")
                            continue
                        last_frame = monotonic()
                        if shot:
                            try:
                                _, folder, look = shot
                                if folder is None:
                                    with BytesIO() as png:
                                        look.apply(original.convert("RGB")).save(png, "PNG", compress_level=1)
                                        self.events.put(("clipboard", png.getvalue()))
                                else:
                                    path = save_photo(folder, jpeg, look)
                                    self.events.put(("saved", path))
                            except OSError as error:
                                self.events.put(("error", f"Could not capture photo: {error}"))
                            shot = None
                            if active != self.mode:
                                continue
                        original.thumbnail((1200, 950), Image.Resampling.BILINEAR)
                        display = self.look.apply(original.convert("RGB"))
                        self.preview.append((display.size, display.tobytes(), active))
                    failures = 0
                    self.state("Live")
                except (OSError, RuntimeError, ValueError, GLib.Error) as error:
                    logging.warning("Lab camera %s at %dx%d: %s", connection, *MODES[wanted][:2], error)
                    if stream:
                        stream.close()
                    stream = active = None
                    if shot and retries:
                        retries -= 1
                        retry_at = monotonic() + .5
                        self.state("Capturing", "Reopening the camera…")
                        continue
                    if shot:
                        self.events.put(("error", f"Capture interrupted: {error}"))
                        shot = None
                    failures += 1
                    if failures == 1:
                        self.state("Recovering", f"{error}\nReconnecting once after a short pause.")
                        retry_at = monotonic() + RECOVERY_PAUSE
                    else:
                        self.state("Unavailable", f"{error}\nClose any other app using the Lab camera and click Retry. "
                                   "If it still stalls, tap RST once with BOOT released.")
        finally:
            if stream:
                stream.close()
