# Camera head dimensions

The R4 electronics housing measures **94 × 48 × 18 mm**. R3 measured 94 × 50 × 23 mm. The new optical package removes 5 mm of shell thickness. The wrist pivot also sits 3 mm closer to the lid. With the head level, the complete one-piece dummy head and its fixed fork measure **102.5 × 48 × 46.5 mm**. The fork rises above the electronics at the rear and gives the boom room to articulate.

![Dimensioned plan and side projection](images/Head-dimensions.png)

## From USB-C mouth to lens face

With the camera aimed down, the USB-C mouth faces straight up through the back lid. The custom board sits between the receptacle and the autofocus unit. The connector and optical center are offset along the board.

| Layer, from back to lens | Nominal height | What sets the dimension |
| --- | ---: | --- |
| Vertical USB-C receptacle | 9.25 mm | The GCT USB4115-03-C mouth sits flush with the exterior lid face. |
| Custom PCB | 1.60 mm | The selected board thickness. |
| Optics mounting allowance | 0.80 mm | Design space for the module backing and attachment to the board underside. |
| OV5640 autofocus module | 5.50 mm | Candidate Leopard Imaging module envelope. |
| Lens tip to outside face | 0.85 mm | The printed face protects the front of the module. |
| **Complete housing** | **18.00 mm** | The lid and front wall have openings around the connector and lens. Their thicknesses already fall within this stack. |

The 3 mm lid and 15 mm tub meet at a seam. Around the lens opening, the front wall is 2.2 mm thick. The earlier design reserved 11.45 mm from the board underside to the lens tip. R4 allocates **6.30 mm** there, including the mounting allowance. The connector is now the tallest component and consumes just over half the housing depth. [GCT dimension drawing](https://www.mouser.com/datasheet/2/837/GCT_USB4115-3239792.pdf) · [Leopard Imaging module specification, pp. 4 and 11](https://leopardimaging.com/wp-content/uploads/pdf/LI-OV5640-MIPI-AF_SPEC.pdf)

A thinner head with the same straight-up plug could use a board cutout to let the optics sit partly within the PCB thickness. That would require a new optics mount, flex routing and tolerance study. Switching to a thinner PCB alone would save only the difference in laminate thickness.

## In plan

The **85 × 32 mm board is a custom mechanical starting point**. Its length reserves a bridge area, connector position, flat flex path and four mounts. The electrical layout will determine how much the outline can shrink. Within the shell's straight walls the nominal interior spans 89.6 × 43.6 mm. Compared with the PCB, that leaves 4.6 mm total in length and 11.6 mm total in width before allowing for the rounded corners and screw bosses. The case screws sit outside the board edges.

Viewed from the USB-C side, X runs from the rear board edge towards the nose. Y starts at the long edge nearest the receptacle. Coordinates below are relative to the PCB. The corresponding KiCad drawing origin is offset by (100, 100) mm.

| Feature | Nominal size or position |
| --- | --- |
| PCB | 85 × 32 × 1.6 mm, 3 mm corner radius |
| Four board mounts | Ø2.4 mm through-holes. X = 5.6 and 79.6 mm, Y = 3.5 and 28.5 mm. Pitch 74 × 25 mm. |
| USB-C axis | (45.6, 8.0) mm. Back-face opening 12.8 × 7.5 mm. |
| Two insertion supports | (38.6, 8.5) and (52.6, 8.5) mm. Keep Ø4.4 mm free underneath at each seat. |
| Optical axis | (64.6, 16.0) mm. Ø14 mm lens aperture, facing the desk. |
| Optics package | 8.5 × 8.5 mm body. 36.25 × 8.5 mm nominal plan envelope including flex. The tail extends towards the rear. |
| Board standoffs | 4.95 mm from inside floor to PCB underside. The FPC and its mating connector still need a physical fit check. |

The nearest USB shield through-hole pad edge is 1.05 mm from the projected flex envelope in plan. Both support pads land outside the connector’s through-hole pattern.

The KiCad starter contains the board outline, mounting holes, connector footprint and mechanical drawing marks. The optics in the STEP are envelope solids. The camera circuit, flex termination, retention method and manufacturing tolerances require validation with samples before ordering a populated PCB. [KiCad starter](electronics/Span-5640-head.kicad_pcb)
