# Lab Desk Camera firmware

USB webcam firmware for the dual-USB FORIOT / GOOUUU ESP32-S3-CAM V1.5 fitted with an OV5640. The host can select 640 × 480 at 15 fps, 1280 × 720 at 5 fps, 1920 × 1080 at 2 fps, or 2592 × 1944 at 1 fps. All four modes use sensor-generated MJPEG. The computer sees **Lab Desk Camera**. Firmware logs go to UART0 at 115200 baud.

## Use the board

1. Use the **TTL** USB-C socket to flash or read the serial log. If automatic download mode fails, hold BOOT, tap RST, then release BOOT.
2. For video, move the data cable to the adjacent **OTG** USB-C socket and let the board power up normally.
3. Select **Lab Desk Camera** in a camera app. On Linux, the capture node appears under `/dev/v4l/by-id/` with `video-index0`. A stream test can use `gst-launch-1.0 v4l2src device=/dev/videoN num-buffers=60 ! image/jpeg,width=640,height=480,framerate=15/1 ! jpegdec ! fakesink`, replacing the device path with the Lab camera's capture node.

## Capture a full-resolution photo

In a camera app that exposes video formats, select **Lab Desk Camera**, **MJPEG**, **2592 × 1944**, and **1 fps**. To save a JPEG directly from the camera on this Linux computer, run

```sh
gst-launch-1.0 -q v4l2src device=/dev/v4l/by-id/usb-Lab_Lab_Desk_Camera_LAB-FORIOT-01-video-index0 num-buffers=1 ! 'image/jpeg,width=2592,height=1944,framerate=1/1' ! filesink location=desk-photo.jpg
```

The OV5640 creates the JPEG from its full active sensor area. The ESP32-S3 buffers the compressed image in PSRAM and sends it on the OTG port. The 1 fps setting allows time for full-size JPEGs on the USB link. The full-array settings use the parallel-interface crop and timing values from the [Linux OV5640 driver](https://github.com/torvalds/linux/blob/master/drivers/media/i2c/ov5640.c).

## Build and flash

Use ESP-IDF v5.5.2 in an activated environment. From this directory run

```sh
idf.py build
idf.py -p /dev/ttyUSB0 flash monitor
```

On boot, look for the sensor PID, the size of the first JPEG and the USB-ready message. Use Ctrl+] to exit the IDF monitor. For the prebuilt merged image, use Espressif esptool 4.11 with the board connected through TTL

```sh
python -m esptool --chip esp32s3 --port /dev/ttyUSB0 write_flash 0x0 lab-desk-camera.bin
```

## Bench verification

This build uses Espressif USB Device UVC 1.2.0 and TinyUSB 0.18.0~1. On the physical V1.5 board, Linux saved and decoded JPEGs at all four negotiated sizes. Two full-resolution sessions produced nine decoded 2592 × 1944 photos, with working lower-resolution sessions in between. The initial 1.3.1 USB driver build enumerated on the same host but timed out during video negotiation.

## Hardware settings

The board uses 16 MB quad flash, 8 MB octal PSRAM and a 20 MHz camera clock. Camera frames and the USB transfer buffer live in PSRAM. Native USB uses GPIO19 (D−) and GPIO20 (D+). The firmware uses the UVC component's example USB IDs for this prototype.

| OV5640 signal | ESP32-S3 GPIO |
| --- | --- |
| SCCB data / clock | 4 / 5 |
| VSYNC / HREF / PCLK / XCLK | 6 / 7 / 13 / 15 |
| D0 through D7 | 11, 9, 8, 10, 12, 18, 17, 16 |

[Espressif USB UVC component](https://components.espressif.com/components/espressif/usb_device_uvc/versions/1.2.0) · [Espressif camera driver](https://components.espressif.com/components/espressif/esp32-camera/versions/2.1.3)
