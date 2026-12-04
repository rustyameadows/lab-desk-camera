# Lab Desk Camera

A Linux desktop companion for the project’s OV5640 USB camera. It recognizes the Lab board by its USB identity, including the first firmware’s “Span Desk Camera” product string. Plug the data cable into **OTG** to use it.

## Take a photo

1. Open **Lab Desk Camera**. A connected camera starts previewing automatically.
2. Use **Preview mode** to choose VGA at 15 fps, 720p at 5 fps, 1080p at 2 fps, or 2592 × 1944 at 1 fps. These are the camera’s advertised rates. Large JPEGs can take longer to transfer.
3. Click **Copy to clipboard** (**Ctrl+Enter**) to capture a fresh image. Paste it into another app with **Ctrl+V**. To capture a JPEG to disk, click **Save photo** (**Ctrl+S**). The default save folder is **Pictures/Lab Desk Camera**. **Change folder…** sets the destination, and **Open saved photo** opens the last file.
4. Both buttons use **Photo size**. **Full sensor · 5 MP** captures at 2592 × 1944 and then restores the selected preview mode. **Match preview** captures at the current size.

Brightness, contrast, rotation and mirroring apply to the preview, copied images, and saved photos. These adjustments run on the computer. With the controls at their defaults, the app saves the sensor’s original JPEG bytes. Preferences are stored in the user’s XDG configuration directory under `lab-desk-camera/settings.json`.

## If the camera will not open

After connecting or resetting the board, allow a few seconds for USB startup. If video negotiation fails, the app releases the device, waits six seconds and tries once more. A second failure leaves the error visible. Close any other app using the Lab camera, then choose **Retry**. If the board still times out, tap **RST** once with **BOOT released** and leave the cable in **OTG**. The app detects the restarted board automatically.

## Install on Ubuntu or Debian

The app uses GTK 4.10 or newer, Python 3.10 or newer, Pillow, PyGObject, and GStreamer with its V4L2 and appsink plugins. From the app directory, build and install the Debian package with

```sh
./package.sh .
sudo apt install ./lab-desk-camera_0.1.2_all.deb
```

Launch **Lab Desk Camera** from Applications or run `lab-desk-camera`. To run directly from the repository with those dependencies installed, use `/usr/bin/python3 app/lab_desk_camera.py` from the repository root. The [firmware project](../firmware/foriot-uvc/) includes the camera modes and flashing instructions.

With the system dependencies already installed, `./install-user.sh` installs the app and its Applications launcher for the current user.
