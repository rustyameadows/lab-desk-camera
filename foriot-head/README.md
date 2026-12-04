# FORIOT functional camera head · fit prototype 1

This housing mounts the dual-USB GOOUUU ESP32-S3-CAM V1.5 board on the Span R4 arm. The lens faces the desk. Both USB-C sockets face the stand and share one rear opening. The electronics shell measures **74.2 × 44.8 × 21.9 mm** with the cover fitted, excluding the wrist plate and fork. The plate adds 2.8 mm over the roof around the fasteners.

![Rear USB access and internal board and lens seats](Fit-head.jpg)

## Print

Open [the three-part plate](FORIOT-fit-plate.3mf) as geometry and slice with your PLA profile. The roof, cover exterior and fork foot already face the bed. The reference slice used a 220 × 220 mm bed, a 0.4 mm nozzle, 0.20 mm layers, three perimeters, four top and bottom layers, 20% infill and supports off. PrusaSlicer estimated **43 g and 5 h 4 min**. The pivot bore has a short bridge at its crown. Individual STLs are also included.

## Assemble and check fit

Use **four M3 × 12 mm countersunk machine screws** from the AvrestYPT kit (top row, sixth compartment from the left). All four enter through the broad wrist plate, pass through the housing roof and thread directly into the four round PLA posts on the lens cover. The drawing uses 90° flat heads. The shell uses rigid stops to locate the board.

1. Lay the housing open-side up. Lower the PCB into it with the pins toward the roof, the camera toward you and both USB sockets facing the rear opening. The board rests on four corner seats. Test that the cable seats fully in the OTG socket.
2. Place the loose 8.5 mm camera in the lens cover pocket. The barrel points through the flared opening and the ribbon exits its open side. A short strip of thin insulating tape across the camera's rigid back holds it to the cover while handling. Keep the ribbon, connector and glass clear.
3. Bring the cover onto the housing, guiding the ribbon gently. The four round posts enter alongside the board. The solid pads hold the PCB against its seats with 0.25 mm nominal play. Check that the cover closes freely and the ports line up.
4. Hold the two pieces together and lay the wrist plate on the roof, with the pivot over the USB end. Start all four M3 × 12 screws with the kit's Allen key. Turn them by hand, alternating corners, until the cover just closes. They form threads on first assembly. If a screw binds before the parts meet, back it out and check the pilot for a blocked first layer or stringing. The posts have 2.65 mm pilots, 3.3 mm lead-ins and about 6.1 mm of screw engagement. The first print establishes the fit of those pilots on your printer.
5. Swap the assembled head onto the existing R4 boom. Reuse the dummy's **M5 × 35 mm wrist bolt**, knob with nut, outer metal washers and inner printed spacers. The kit's M5 screws top out at 20 mm. Check a live frame for lens alignment and dark corners when the board is running camera firmware.

## Dimensions used

| Feature | Physical input | CAD allowance |
|---|---|---|
| Main PCB | 62.6 × 28.0 × 1.2 mm | End stops reference the rectangular body. The antenna has a separate clear area. |
| Total length through antenna tip | 68.0 mm | Antenna projects 5.4 mm beyond the PCB body. |
| Pins beyond PCB underside | 8.2 mm | 9.0 mm from PCB underside to roof interior, giving 0.8 mm nominal tip clearance. |
| Square camera | 8.5 × 8.5 mm | 8.9 mm internal seat, open toward the ribbon. |
| Camera height | 4.5 mm overall | With 2.5 mm barrel projection, the square body's axial thickness is 2.0 mm. |
| Round barrel | 7.0 mm diameter and 2.5 mm projection, interpreted from the caliper replies | 8.8 mm through-opening flares to about 10.8 mm at the exterior. Barrel rim sits 0.3 mm behind the outer surface. |

The lens pocket center is **50 mm from the USB-end PCB edge**, on the board centerline, based on the photos of the relaxed ribbon. The radio shield, header-row positions, USB shell positions and cable overmold are approximate. The [STEP assembly](Head-fit-assembly.step) includes simplified reference solids. The CAD checks cleared the shell, cover and fork against the R4 arm in its desk, close and high poses, and cleared a straight **11.8 × 9 mm** plug body in both port positions. All three printable meshes passed the closed-edge check. Physical screw fit, board retention, actual cable fit, lens alignment and field of view still need a first print.

## Adjust the CAD

Edit the dimensions at the top of [head.py](head.py) and run it with Python 3.12 and CadQuery 2.6.1 to regenerate the STEP and the three bed-oriented STLs. The script reuses the R4 fork and span geometry helpers. The standalone ZIP includes the helper module. After changing the geometry, reimport the regenerated STLs into the slicer.
