import io
import errno
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from PIL import Image

from camera import Camera, Look, MODES, Stream, camera_connection, save_photo


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.files = tempfile.TemporaryDirectory()
        self.addCleanup(self.files.cleanup)
        self.directory = Path(self.files.name)

    def test_selects_only_project_capture_nodes(self):
        def node(name, product, index):
            usb = self.directory / name
            video = usb / 'video4linux' / name
            video.mkdir(parents=True)
            (usb / 'product').write_text(product)
            (usb / 'idVendor').write_text('303a')
            (usb / 'idProduct').write_text('8000')
            (usb / 'devnum').write_text('23')
            (video / 'index').write_text(str(index))
            return video
        other = node('video0', 'Other camera', 0)
        metadata = node('video1', 'Lab Desk Camera', 1)
        lab = node('video2', 'Lab Desk Camera', 0)
        with patch.object(Path, 'glob', return_value=[other, metadata]):
            self.assertIsNone(camera_connection())
        with patch.object(Path, 'glob', return_value=[other, metadata, lab]):
            self.assertEqual(camera_connection(), (Path('/dev/video2'), 23))
            (self.directory / 'video2' / 'product').write_text('Span Desk Camera')
            self.assertEqual(camera_connection(), (Path('/dev/video2'), 23))

    def test_busy_camera_does_not_start_format_negotiation(self):
        node = self.directory / 'video2'
        node.touch()
        with (patch('camera.fcntl.ioctl', side_effect=OSError(errno.EBUSY, 'busy')),
              patch.object(Stream, '_open') as negotiate):
            with self.assertRaisesRegex(RuntimeError, 'already using'):
                Stream(node, 0)
            negotiate.assert_not_called()

    def test_failed_stream_pauses_until_retry_or_new_usb_connection(self):
        connection = [(Path('/dev/video2'), 23)]
        class StalledStream:
            def __init__(self, device, mode):
                opens.append(connection[0])
            def read(self):
                raise RuntimeError("USB timed out")
            def close(self):
                pass

        def wait_for_unavailable():
            while True:
                event, detail = cam.events.get(timeout=2)
                if event == 'status' and detail[0] == 'Unavailable':
                    self.assertIn("USB timed out", detail[1])
                    return

        opens = []
        with (patch('camera.Stream', StalledStream),
              patch('camera.camera_connection', side_effect=lambda: connection[0]),
              patch('camera.CONNECT_SETTLE', 0), patch('camera.RECOVERY_PAUSE', 0)):
            cam = Camera()
            try:
                wait_for_unavailable()
                time.sleep(.35)
                self.assertEqual(len(opens), 2)
                cam.commands.put(('retry', None))
                wait_for_unavailable()
                self.assertEqual(len(opens), 4)
                connection[0] = (Path('/dev/video2'), 24)
                wait_for_unavailable()
                self.assertEqual(opens[4:], [connection[0]] * 2)
            finally:
                cam.close()

    def test_full_sensor_shot_restores_preview_and_preserves_jpeg(self):
        opened = []
        frames = {}
        for index in (0, 3):
            out = io.BytesIO()
            Image.new('RGB', MODES[index][:2], 'salmon').save(out, 'JPEG')
            frames[index] = out.getvalue()

        class TestStream:
            def __init__(self, device, mode):
                self.mode = mode
                opened.append(mode)

            def read(self):
                time.sleep(.015)
                return frames[self.mode]

            def close(self):
                pass

        with (patch('camera.Stream', TestStream), patch('camera.CONNECT_SETTLE', 0),
              patch('camera.camera_connection', return_value=(Path('/dev/test'), 1))):
            cam = Camera()
            try:
                while cam.events.get(timeout=3) != ('status', ('Live', '')):
                    pass
                look = Look(rotation=90, mirror=True, brightness=80, contrast=110)
                cam.commands.put(('capture', (3, None, look)))
                while True:
                    kind, payload = cam.events.get(timeout=3)
                    if kind == 'clipboard':
                        with Image.open(io.BytesIO(payload)) as copied, Image.open(io.BytesIO(frames[3])) as photo:
                            self.assertEqual(copied.format, "PNG")
                            self.assertEqual(copied.size, (1944, 2592))
                            self.assertEqual(copied.tobytes(), look.apply(photo).tobytes())
                        self.assertEqual(list(self.directory.iterdir()), [])
                        break
                while cam.events.get(timeout=3) != ('status', ('Live', '')):
                    pass
                cam.commands.put(('capture', (3, self.directory, Look())))
                while True:
                    kind, payload = cam.events.get(timeout=3)
                    if kind == 'saved':
                        self.assertEqual(payload.read_bytes(), frames[3])
                        break
                while cam.events.get(timeout=3) != ('status', ('Live', '')):
                    pass
                self.assertEqual(opened, [0, 3, 0, 3, 0])
            finally:
                cam.close()
        rotated = save_photo(self.directory, frames[0], Look(rotation=90, mirror=True))
        with Image.open(rotated) as image:
            self.assertEqual(image.size, (480, 640))


if __name__ == '__main__':
    unittest.main()
