# Building Span 5640 R4

For the quick positioning prototype, use the [PLA dummy and hardware-store list](pla-dummy/README.md). The following parts and estimates apply to the electronics-ready mechanism.

## Two print plates

| Plate | Contents | PETG | Time |
| --- | --- | ---: | ---: |
| [A](print/Plate-A-base-and-head.3mf) | Pan, head tub, lid, wrist fork and three handwheels | 186.45 g | 17 h 52 min |
| [B](print/Plate-B-deck-and-links.3mf) | Shoulder deck, two identical windowed cheeks and solid upper boom | 151.58 g | 14 h 52 min |
| **Total** | **11 printed pieces** | **338.03 g** | **32 h 43 min** |

![Print orientations from the sliced toolpaths](images/Print-beds.jpg)

Both plates fit a 220 × 220 mm bed. Open the 3MF as geometry in your printer's slicer, keeping the supplied orientations. The 208.2 mm lower links leave about 5.9 mm at each end when centered. The PrusaSlicer 2.9.6 reference run used a 0.4 mm nozzle, 0.20 mm layers, four perimeters, five solid top and bottom layers, 35% rectilinear infill, 45 mm/s nominal perimeter and infill speeds, and supports off. Check short bridges across the wrist and shoulder bores in your slicer.

## Hardware

| Qty | Specification | Location |
| ---: | --- | --- |
| 3 | M5 × 35 socket-head cap screw, M5 × 0.8 thread | Shoulder, elbow, wrist |
| 3 | M5 hex nut, 8 mm across flats, 4 mm thick | Captured inside the printed handwheels |
| 6 | M5 steel flat washer, about 12 mm OD and 1 mm thick | Outer bearing faces |
| 6 | Fiber friction washer, 20 mm OD, 5.3–5.5 mm ID, 1 mm thick | One either side of each central tongue. Punch from 1 mm vulcanized fiber sheet if needed. |
| 2 | Mild steel plate, 4 × 3 × ¼ inch, 101.6 × 76.2 × 6.35 mm | Base ballast, about 386 g each |
| 4 | Adhesive rubber feet, 12 mm diameter × 2 mm | Base underside |
| 4 | 3 mm nominal thread-forming screw for plastic, 10 mm under head | Deck to pan, Ø2.6 pilot. Select heads up to 6 mm OD for the counterbores. |
| 2 | 3 mm nominal thread-forming screw, 8 mm under head | Lid to yoke, installed from beneath the lid |
| 4 | 2.5 mm nominal thread-forming screw, 8 mm under head | Head lid to tub, Ø2.04 pilot, max head OD 4.8 mm |
| 4 | 2 mm nominal thread-forming screw, 5 mm under head | PCB to standoffs, Ø1.64 pilot |
| 1 | Straight USB-C data cable with a flexible jacket approximately 4 mm OD | Head to host. Select a data rate compatible with the final board. |
| 1 | Custom head PCB with GCT USB4115-03-C vertical receptacle and selected OV5640 optics | Mechanical starter supplied |

Socket screws, steel, and washer stock are standard industrial items. Match the table dimensions when ordering, including washer thickness. The head pilots are prototype sizes for PETG and need a fit trial with the selected screw series. [Socket screws](https://www.mcmaster.com/products/socket-head-screws/) · [Friction washers](https://www.mcmaster.com/products/friction-washers/) · [Steel stock](https://www.mcmaster.com/products/steel-sheets/)

## Assembly

![Base, pivot and electronics assembly views](images/Assembly.jpg)

1. For the full mechanism, stack the deburred steel plates in the pan. Use thin compressible foam if needed, screw down the shoulder deck, and attach four feet about 17 mm from each end and 15 mm from each side.
2. Put a windowed link on each side of the shoulder tongue. At the elbow, the solid boom sits between the same two links. The wrist fork straddles the other end of the boom.
3. At each pivot stack the cap screw, steel washer, outer cheek, fiber washer, middle tongue, fiber washer, outer cheek, steel washer and handwheel with its captive M5 nut. Support the arm while adjusting each joint. Check the physical washer thickness against the 1 mm gap.
4. Screw the wrist fork to the lid from below. Install the custom board with the autofocus unit behind the round opening and the receptacle facing the lid. Leave the flex free of the support pads. Lower the lid over the receptacle and fit the four case screws.
5. Seat a straight USB-C plug in the rear face and allow a loose loop over the wrist. Move the arm through the intended range to check cable slack.

[Head dimensions and PCB coordinates](HEAD.md) · [Costed order list](COST.md)

## Load and fit checks

The three sampled poses clear one another's moving parts. Exact solid intersections only found the expected overlap of the nominal M5 screw shaft with its nut in each joint. Eight distinct full-mechanism print meshes and six distinct dummy meshes passed closed-edge and consistent-winding checks.

For the full base, a conservative static estimate credits only the two steel plates for restoring moment. It assumes fully dense PETG at 1.27 g/cm³ for the structural prints and 25 g of extra load at the wrist. At the forward foot line, the restoring moment is 0.462 N·m. Calculated forward overturning moments are 0.126 N·m at desk height, 0.278 N·m in close work and 0.166 N·m in the high pose. The largest gravity moments among these poses are around 0.35 N·m at the shoulder and 0.25 N·m at the elbow. The lightweight PLA dummy has its own base and load behavior.

Test the joints for creep and physically check stability, optics retention, cable fit, focus and heat during capture before using the camera for sustained work.
