# Lab Desk Camera

A printable desk camera with two matching, windowed lower links, a flat solid boom and three adjustable M5 joints. A straight USB-C plug exits the back of the camera head, pointing upward when the lens faces the desk. Both faces of the arms are clear so the cable can be draped by hand.

![The windowed lower fork and solid boom, seen from opposite sides](images/Overview.jpg)

[Print the PLA dummy](pla-dummy/README.md) · [STEP assembly](cad/Span-5640.step) · [Orbitable GLB](cad/Span-5640.glb) · [Parametric CAD](cad/span.py) · [Full-mechanism print files](print/) · [Assembly](BUILD.md) · [Order list](COST.md)

## Companion app

The [Lab Desk Camera desktop app](app/) provides a live preview, full-resolution JPEG capture, rotation, mirroring, and image adjustments on Linux. The [ESP32-S3 firmware](firmware/foriot-uvc/) exposes four USB video modes.

## Head and board

The shell measures **94 × 48 × 18 mm**, down from 94 × 50 × 23 mm. The custom **85 × 32 × 1.6 mm** circuit board carries the vertical USB-C receptacle on one face and provides room for an OV5640 autofocus module on the other. The wrist pivot sits 18 mm above the lid. [Dimensions, component stack and KiCad datums](HEAD.md) · [Custom PCB outline](electronics/Span-5640-head.kicad_pcb)

![USB-C back face, lens face and electronics shown in the revised model](images/Details.jpg)

The electrical design still needs a schematic, sensor flex termination, power rails, high-speed routing, firmware and bring-up. The proposed CX3 bridge has an OV5640 integration reference. [Infineon application note](https://www.infineon.com/assets/row/public/documents/30/42/infineon-an90369-how-to-interface-a-mipi-csi-2-image-sensor-with-ez-usb-cx3-applicationnotes-en.pdf)

## Print and assemble

For the purchased dual-USB ESP32-S3-CAM board, use the [FORIOT fit head and four-screw print plate](foriot-head/README.md). It mounts on the R4 wrist with the camera facing the desk and the USB ports facing the stand. The [prototype USB webcam firmware](firmware/foriot-uvc/) runs on this board.

[Watch the prototype come apart and reassemble (MP4)](images/Lab-Desk-Camera-Assembly.mp4) · [Assembled view](images/Lab-Desk-Camera-Assembled.jpg) · [Exploded view](images/Lab-Desk-Camera-Exploded.jpg)

**Square (1080 × 1080)** · [Assembly animation](images/Lab-Desk-Camera-Assembly-Square.mp4) · [Assembled view](images/Lab-Desk-Camera-Assembled-Square.jpg) · [Exploded view](images/Lab-Desk-Camera-Exploded-Square.jpg)

For a positioning dummy, print the one-piece base and one-piece head in PLA. The two plates use about 285 g. An existing R3 dummy can use the three-part replacement plate. [Dummy print plates and hardware](pla-dummy/README.md)

For an electronics build, the base measures 156 × 108 mm. Two 6.4 mm-thick lower links share the same STL. The lower and upper links measure 181 and 176 mm between pivots. Eleven pieces fit on two 220 × 220 mm print plates, with a longest part of 208.2 mm. [Print settings and hardware](BUILD.md)

| Persimmon | Lichen |
| --- | --- |
| ![Persimmon finish over a drafting sheet](images/Persimmon.jpg) | ![Lichen finish showing the handwheel side](images/Lichen.jpg) |

## Working envelope

These are three checked poses with the lens pointing down. Reach is measured from the forward edge of the base to the optical axis.

| Pose | Lower / upper angle above horizontal | Lens height | Reach |
| --- | --- | ---: | ---: |
| Close work | 76° / −12° | 153 mm | 233 mm |
| Desk | 103° / 20° | 251 mm | 142 mm |
| High | 88° / 39° | 306 mm | 160 mm |

![Three CAD poses](images/Poses.jpg)

The model passed rigid-part interference checks in these poses. A physical build still needs to establish hinge holding force, tipping behavior, plug fit, field of view and thermal performance. [Engineering checks](BUILD.md)

## Rebuild the CAD

Use Python 3.12 and CadQuery 2.6.1. Run from the repository root.

```sh
python -m pip install cadquery==2.6.1
python cad/span.py --revision 4 --angles 103 20 0 --scene build/desk --production
```

The three angles set the lower link, boom and head pitch relative to the desk. The command writes the STEP assembly and print meshes as well as a scene manifest for rendering. The source can also regenerate R1–R3 geometry. [Design revisions](images/Revisions.jpg) · [Original IPEVO camera reference](https://us.ipevo.com/pages/v4k-pro-120-specs)
