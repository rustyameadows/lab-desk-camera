# Prototype cost and order list

**Budget around $25–48 for the mechanical build, including a data cable.** This is the value of the quantities used in one camera. Adding the proposed custom electronics and a share of a small prototype fabrication and assembly run brings the planning figure to roughly **$165–280 per complete unit**. The largest two electronic parts alone total $100.21 at the cited one-piece prices.

US dollars, researched December 2, 2026. Listed prices below come from supplier listings. Allowances are design estimates. Tax, freight, tools, electricity, engineering time, and prototype respins are additional.

## Mechanical build

| Buy or use | Quantity for one unit | Cost used | Basis |
| --- | ---: | ---: | --- |
| PETG, 1.75 mm | 355.82 g | $7.11 | Sliced mass at $19.99/kg. [Polymaker PETG](https://shop.polymaker.com/products/petg) |
| Flexible TPU 95A | 1.16 g | $0.05 | Sliced mass with clip brims, at a budget rate of $40/kg |
| M5 × 35 stainless socket cap screws | 3 | $0.87 | $0.29 each. [Bolt Depot 6413](https://boltdepot.com/Product-Details?product=6413) |
| M5 hex nuts, 8 mm across flats | 3 | $0.15 | $0.05 each. [Bolt Depot 4785](https://boltdepot.com/Product-Details?product=4785) |
| M5 steel outer washers | 6 | $0.60–1.80 | Allowance. Select roughly 12 mm OD × 1 mm thick. |
| 1 mm fiber friction washers | 6 | $1.50–6.00 | Allowance. Target 20 mm OD, 5.3–5.5 mm ID. [Friction washer sourcing](https://www.mcmaster.com/products/friction-washers/) |
| Thread-forming screws for plastic | 19 | $2.00–6.00 | Allowance. Four 3 × 10, two 3 × 8, four 2.5 × 8, four 2 × 5, four 2.2 × 6–6.5, one 2.2 × 4.5. [Hardware and pilot sizes](BUILD.md) |
| Mild steel flat bar, 3 inches wide × ¼ inch thick | Two 4-inch pieces | $4.12 | Eight inches of stock at $6.18/ft. Cut fees are separate. [Gunter Metals stock and cutting rates](https://guntermetals.com/products/3-steel-flat-bar-hot-rolled) |
| Adhesive rubber feet and thin foam | Four feet and a small offcut | $1–4 | Allowance. Feet are 12 mm diameter × 2 mm. |
| Straight USB-C data cable | 1 | $8–18 | Allowance. Size the data rate for the head. Around 4 mm jacket OD and a 12 × 6.5 mm plug body are the modeled fit. Measure the chosen cable before printing five clips. |
| **Material consumed** | **One build** | **$25.40–48.10** | Includes the cable. |

**Actual checkout can be higher.** If you buy both filament spools, substitute their full prices for the $7.16 of material consumed. Multicolor finishes can require additional spools. If a shop cuts both ballast plates, its minimums and labor can exceed the raw steel cost. For example, at Gunter's published rate, two separately billed one-foot lengths at $6.18 plus $15 and $5 cut fees come to **$32.36 before tax**. Supply a cut-to-fit maximum of 103 × 78 mm for this pocket. Measure or file a piece supplied with a loose saw-cut tolerance.

## Custom camera electronics

The following is a budget for the unbuilt custom circuit. The board file already contains the outline, mounting pattern, and J1. Confirm sensor pinout and flex routing, build the schematic, and check footprints before ordering an assembled board.

| Part or service | Qty | Budget | Basis |
| --- | ---: | ---: | --- |
| GCT USB4115-03-C vertical USB-C receptacle | 1 | $1.04 | Listed single-unit price. This land pattern is placed in the KiCad starter. [DigiKey](https://www.digikey.com/en/products/detail/gct/USB4115-03-C/13557449) |
| Infineon CYUSB3065-BZXI MIPI-to-USB bridge | 1 | $40.21 | Listed single-unit price. A proposed 10 × 10 mm bridge zone is reserved on the board. [DigiKey](https://www.digikey.com/en/products/detail/infineon-technologies/CYUSB3065-BZXI/4917723) |
| Leopard Imaging LI-OV5640-MIPI-AF optical module | 1 | $60.00 | Listed single-unit price for a candidate MIPI autofocus module. The manufacturer's 36.25 mm dimension includes its flex tail. Confirm connector, retention, focus distance, and field of view for the purchased revision. [DigiKey](https://www.digikey.com/en/products/detail/leopard-imaging-inc/LI-OV5640-MIPI-AF/21324183) · [Mechanical specification](https://leopardimaging.com/wp-content/uploads/pdf/LI-OV5640-MIPI-AF_SPEC.pdf) |
| Power rails, clock, flash, Type-C orientation switching, ESD parts, FPC connector and passives | One set | $12–30 | Allowance pending schematic and a selected Type-C implementation. |
| Bare PCB and assembly, allocated per populated unit | One share | $25–100 | Planning allowance for a small batch. Quote from completed fabrication files and the electrical BOM. Setup, feeder, and BGA inspection charges affect one-offs substantially. [JLCPCB fee structure](https://jlcpcb.com/help/article/pcb-assembly-price) |
| **Electronics subtotal** | **One unit** | **$138.25–231.25** | Includes estimated fabrication and assembly allocation. |

A single prototype order may carry the entire setup charge and minimum board order. The schematic, routed PCB, optics integration, and firmware still need engineering before the electronics can be quoted for manufacture.
