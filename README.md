# Span 5640

An adjustable, printable desk camera built around a custom OV5640 head. The lens faces down. A straight USB-C plug points **up from the opposite face**, bends back over the wrist, and follows the outside of the arm. Five replaceable snap clips hold the cable where you can reach it.

![Span 5640 in cobalt and ochre, viewed from the cable side](images/Cobalt.jpg)

[STEP assembly](cad/Span-5640.step) · [Orbitable GLB model](cad/Span-5640.glb) · [Parametric CAD source](cad/span.py) · [Print plates and STLs](print/) · [Custom head PCB](electronics/Span-5640-head.kicad_pcb) · [Hardware and assembly](BUILD.md) · [Costed order list](COST.md)

For a quick physical mock-up, use the [two PLA dummy plates and hardware list](pla-dummy/README.md).

## Building one

The sliced design uses **356 g of PETG and 1.2 g of TPU**, with about **35 hours** of machine time in the reference profile. The mechanical parts and cable use approximately **$25–48** of material. With the proposed custom electronics and a share of prototype board assembly, allow **$165–280 per unit**, before shipping, tax, engineering, or respins. [Costed order list](COST.md)

![Print plate layout from the actual sliced toolpaths](images/Print-beds.jpg)

## The mechanism

Two flat links form the lower fork. A single tapered boom sits between them. Three independently adjustable M5 friction joints set shoulder, elbow, and camera pitch. The side with the handwheels has an open window through one lower link. The opposite side carries the flexible cable, with a slack loop across each moving joint.

The base is 156 × 108 mm and holds two stock steel plates under a screw-fastened deck. The 94 × 50 mm camera housing opens from the back. The longest print is 208.2 mm. The three 3MF files arrange all 16 printed pieces on 220 × 220 mm beds.

## Views

| Persimmon | Lichen |
| --- | --- |
| ![Persimmon finish above an A5 drafting sheet](images/Persimmon.jpg) | ![Lichen finish from the handwheel side](images/Lichen.jpg) |

![Vertical USB-C, snap clip, lens and custom board details](images/Details.jpg)

![Three design revisions](images/Revisions.jpg)

## Working envelope

The table gives lens-to-desk height and the distance from the front edge of the base to the optical axis. Angles are absolute link elevations from horizontal. The wrist holds the head level in each pose.

| Pose | Lower / boom | Lens height | Reach past base |
| --- | --- | ---: | ---: |
| Close work | 76° / −12° | 145 mm | 233 mm |
| Desk | 103° / 20° | 243 mm | 142 mm |
| High | 88° / 39° | 298 mm | 160 mm |

![Low, desk and high positions](images/Poses.jpg)

At the desk pose, a lens with **68° horizontal field of view** on a 4:3 sensor would cover about 328 × 246 mm. That would frame an A4 or US Letter sheet in landscape with margin. The optical module's actual field of view, distortion, and focus travel determine coverage. Treat 68° as a lens selection target.

## Custom electronics

Open the mechanical starter in KiCad 10. The 85 × 32 × 1.6 mm board has a rounded outline, four mounting holes, and a placed GCT USB4115-03-C vertical 24-contact receptacle. The enclosure locates the port and optic independently. The board drawing marks the underside optic envelope and proposed bridge zone. [Connector data](https://gct.co/connector/usb4115)

The proposed signal path is an OV5640 MIPI CSI-2 optical module, a CX3 USB camera controller, and a USB-C device port. Infineon documents an OV5640/CX3 UVC example that can inform the custom circuit and firmware. Schematic design, rail sequencing, the final sensor or flex footprint, high-speed routing, Type-C orientation handling, firmware, and electrical bring-up are open engineering work. [Infineon OV5640 application note](https://www.infineon.com/assets/row/public/documents/30/42/infineon-an90369-how-to-interface-a-mipi-csi-2-image-sensor-with-ez-usb-cx3-applicationnotes-en.pdf)

## CAD verification

All ten unique print meshes passed closed-edge and winding checks. The rigid assemblies clear each other in the three poses above. The modeled 4 mm cable also clears the printed parts and pivot hardware in each sampled pose. The physical cable needs enough slack to move between them. Thread engagement and the cable entering its molded strain relief are intentional intersections. The ballasted model has a calculated static forward tipping margin of 3.33 in the desk pose and 1.56 in the more extended close-work pose. The assumptions and first-prototype checks are in [the build notes](BUILD.md).

This release is a digitally checked mechanical prototype. A physical build is still needed to establish clip fatigue, hinge holding force, connector fit, thermal performance, and image quality.

## Rebuilding the model

Use Python 3.12 and CadQuery 2.6.1. Run these commands from the repository root. The source writes a named STEP assembly in millimetres and individual STLs in print orientation. The scene directory contains mesh instances at their assembled positions.

```sh
python -m pip install cadquery==2.6.1
python cad/span.py --revision 3 --angles 103 20 0 --scene build/desk --production
```

To inspect another pose, change the three angles or open the STEP in a solid modeler. The first two angles set the lower and upper links. The third sets head pitch relative to the desk. The STEP preserves named components. The Python source owns the dimensions and assembly transforms.

The commercial camera that informed the overhead arrangement was the IPEVO V4K PRO 120. [Reference camera](https://us.ipevo.com/pages/v4k-pro-120-specs)
