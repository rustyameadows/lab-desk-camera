# Building Span 5640

The structural parts print in PETG. Small metal fasteners carry the pivots, two flat steel plates ballast the base, and five flexible clips hold a straight USB-C cable. Dimensions are millimetres.

## Print set

| File | Pieces | Material and orientation |
| --- | ---: | --- |
| [Plate A](print/Plate-A-base-and-head.3mf) | 7 | PETG. Ballast pan, camera tub, vent lid, wrist yoke, three handwheels. The pan and tub open upwards. |
| [Plate B](print/Plate-B-deck-and-links.3mf) | 4 | PETG. Shoulder deck, two lower links, upper boom. Links lie flat with the cable seats facing up. |
| [Plate C](print/Plate-C-flexible-clips.3mf) | 5 | TPU 95A. The split clips stand on their end profiles so the jaws flex within the layer plane. |

[Costed order list and supplier links](COST.md)

The 3MFs contain geometry and placement. Select your own printer and filament profiles. Individual STLs allow separate colors on a single-extruder printer. The five clips share one STL and the three handwheels share another.

A practical starting point for a 0.4 mm nozzle is a 0.20 mm layer, four or five walls, five solid top and bottom layers, and 30–40% infill on rigid pieces. Add local perimeters around the pivot holes. Use solid TPU clips. Inspect the short bridges over the yoke holes, nut pockets, and the boom's underside recess in your slicer. Keep support material out of pilot holes and clip seats. The 208.2 mm lower links leave about 5.9 mm at each end when centered on a 220 mm bed, so check brim and skirt settings.

![Three actual slicer toolpath previews on 220 mm beds](images/Print-beds.jpg)

PrusaSlicer 2.9.6 sliced all three plates at 0.20 mm layers, four perimeters, five top and bottom layers, 35% rectilinear rigid infill, and solid TPU. The reference run used a 0.4 mm nozzle and 45 mm/s nominal perimeter and infill speed for PETG, 25 mm/s for TPU. It used a 2.5 mm outer brim on the small clip end profiles. Print the clips with that brim and trim it flush after cooling.

| Plate | Sliced material | Estimated time |
| --- | ---: | ---: |
| A | 193.41 g PETG | 18 h 36 min |
| B | 162.41 g PETG | 15 h 59 min |
| C | 1.16 g TPU | 16 min |
| **Total** | **356.98 g** | **34 h 51 min** |

The profiles used no generated supports. Time and adhesion depend on the printer. The included 3MF files carry the plate geometry, so apply these settings in the slicer before printing.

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
| 4 + 1 | 2.2 mm nominal plastics screws, 6–6.5 mm for the arms and 4.5 mm for the deck clip | Ø1.96 pilots. Use low pan heads up to 4.4 mm OD. |
| 1 | Straight USB-C data cable with a flexible jacket approximately 4 mm OD | Head to host. Size the cable and its supported data rate for the final board. |
| 1 | Custom head PCB with GCT USB4115-03-C vertical receptacle and selected OV5640 optics | Mechanical starter supplied |

Socket screws, steel, and washer stock are standard industrial items. Match the table dimensions when ordering, including washer thickness. The head and clip pilots are prototype sizes for PETG and need a fit trial with the selected screw series. [Socket screws](https://www.mcmaster.com/products/socket-head-screws/) · [Friction washers](https://www.mcmaster.com/products/friction-washers/) · [Steel stock](https://www.mcmaster.com/products/steel-sheets/)

## Assembly

![Exploded views of the ballast, pivot hardware and head](images/Assembly.jpg)

1. **Fit one clip first.** Print a TPU clip and one cable link. Its 3.1 mm opening expands around a nominal 4 mm jacket. Set the clip into the shallow pocket with the screw tab over the pilot. Press the jacket in from the exposed face. Verify that you can release it by hand and that the clip grips without denting the insulation.
2. **Ballast the base.** Deburr the steel edges. Stack the plates in the 104.4 × 79.2 mm pocket. Use thin compressible foam above the plates if they rattle. Fasten the shoulder deck to the pan. Place the four rubber feet about 17 mm in from the front and rear ends and 15 mm in from the sides.
3. **Build the shoulder and elbow.** The slotted lower link goes on the handwheel side and the cable link on the opposite side. At each pivot, stack the cap screw, steel washer, cable-side cheek, fiber washer, central tongue, fiber washer, handwheel-side cheek, steel washer, and handwheel with its captured hex nut. The shoulder tongue belongs to the deck. The boom forms the central tongue at the elbow.
4. **Build the head.** Fasten the yoke to the head lid from beneath. Mount the custom board with the optic facing the round aperture and USB-C pointing towards the lid. Two additional support pads beneath the port take the insertion load. Bring the lid straight down over the receptacle and fit its four screws. Allow access to the sensor flex and avoid trapping it beneath the board.
5. **Install the wrist.** Use the same M5 stack with the head yoke around the boom. Hold the head level, then adjust each handwheel while supporting the arm. The nominal 1 mm washer gaps are a sliding fit. Dress the cheek faces or shim for the measured print and washer thickness. Tighten until the lens holds position. Excess preload will accelerate creep in the printed cheeks.
6. **Lay in the cable.** Seat a straight plug vertically. Leave a broad arch over the wrist, then press the cable into the two boom clips. Carry it outside the elbow hardware and into the two lower clips. Take the final loop behind the shoulder and into the deck clip. Leave slack for the working range and respect the cable manufacturer's minimum bend radius. Cycle the arm through the intended poses while watching for tension at the plug.

## Board and optics datums

View the board from the USB-C side. Measure X from the rear short edge towards the nose, and Y from the long edge nearest J1. The Z reference is the PCB underside. KiCad uses an origin offset of (100, 100) mm for the board's upper-left bounding corner.

| Feature | Coordinates or envelope |
| --- | --- |
| Board | 85 × 32 × 1.6, corner radius 3 |
| Mount holes | X = 5.6 and 79.6, Y = 3.5 and 28.5. Four Ø2.4 NPTH. Reserve Ø5.7 around each for mounting hardware. |
| J1 center | (45.6, 10.0). GCT USB4115-03-C axis normal to the top face. The 9.25 mm receptacle height puts its mouth flush with the enclosure. |
| Port opening | 12.8 × 7.5 with rounded corners. Reference overmold 12 × 6.5. Verify the selected cable seats fully through both orientations. |
| Insertion support pads | (45.6, 4.2) and (45.6, 15.8). Keep Ø4.4 free of bottom-side components at each seat. |
| Optical center | (64.6, 16.0), facing out of the board underside. Ø18.4 case aperture. |
| Optical module allocation | 11.5 × 11.5 mm carrier footprint, 11.45 mm from PCB underside to barrel tip. Module procurement and tolerance measurements will set the final carrier geometry. |

The KiCad file places J1 with its library land pattern and includes the board outline and mechanical holes. The box marked BRIDGE and the optics marks on the drawing layer reserve space for electrical design. Measure the purchased lens module and validate its retention and optical center before committing to board fabrication. [Vertical connector drawing](https://www.mouser.com/datasheet/2/837/GCT_USB4115-3239792.pdf)

## Load and fit checks

The tipping calculation credits only the steel plates for restoring moment and uses the front feet centers as the tipping line. It treats moving printed parts as fully dense PETG at 1.27 g/cm³ and adds 25 g at the wrist for cable and unmodeled electronics. The two plates supply 0.462 N·m of restoring moment. Calculated forward overturning moments are 0.139 N·m at desk height, 0.296 N·m in the extended close-work pose, and 0.179 N·m in the high pose. Desktop friction, hand forces, cable pulls, and dynamic loads require physical testing.

The highest calculated gravity moments among those poses are about 0.37 N·m at the shoulder and 0.27 N·m at the elbow. Check the assembled arm with its cable and camera installed and leave it extended to assess creep. Validate desk stability, focus across a sheet, and board temperature during a sustained capture before treating the prototype as ready for daily use.
