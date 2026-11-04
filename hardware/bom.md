# Bill of materials

Parts for one drone.

## Frame

| Part | Qty | Notes |
|---|---|---|
| Arm v4 (`stl/arm-v4.stl`) | 4 | printed in PETG, about 18 g for all four |
| Bottom plate (`laser/bottom-plate.dxf`) | 1 | 3 mm acrylic, laser-cut (or `stl/bottom-plate.stl`, printed) |
| Top plate (`laser/top-plate.dxf`) | 1 | 3 mm acrylic, laser-cut (or `stl/top-plate.stl`, printed) |
| M2 knurled standoffs | 4 | between the plates, 20 mm in the CAD |

## Fasteners

| Part | Qty | Where |
|---|---|---|
| M2 × 10 socket head screw (ISO 4762) | 16 | 8 for the arms (2 per arm), 8 for the standoffs (4 through each plate) |
| M2 × 20 countersunk screw | 4 | flight controller stack |
| M2 nut | 12 | 8 on the arm screws, 4 on the flight controller screws |
| Soft-mount grommets for the flight controller | 4 | usually included with the flight controller |
| Motor screws | 16 | supplied with the motors; they must not reach the windings |

Nylon nuts and countersunk screws are better where available, because they damp vibrations; hex socket screws work
the same way.

## Electronics

| Part | Qty | Notes |
|---|---|---|
| GEPRC TAKER G435A AIO | 1 | flight controller and 4-in-1 ESC on one 25.5 × 25.5 mm board: STM32G473 MCU, ICM42688P IMU, 2–4S input (8.4–17.4 V) |
| Happymodel ExpressLRS EP2 receiver | 1 | ceramic antenna on the board, CRSF protocol |
| Brushless motors | 4 | for a 4 × M2 mount on a Ø 9 mm circle, shaft through a Ø 5 mm hole, base inside a Ø 19.6 mm guard |
| Propellers | 2 CW + 2 CCW | to suit the motors; neighbouring motors are 106 mm apart |
| XT30 battery lead | 1 | supplied with the AIO |
| 470 µF electrolytic capacitor | 1 | across the battery pads, against voltage spikes; voltage rating above the highest pack voltage |
| LiPo battery with XT30 | 1 | 2–4S as allowed by the AIO; zip-tied or strapped to the top plate |
| Silicone wire for the receiver | 4 short pieces | 5V, GND, TX, RX |
| Zip ties | a few | motor wires along the arms, battery |

## Tools and safety

| Item | Why |
|---|---|
| Soldering iron (330 °C or more), flux, fine solder, tweezers | battery lead, capacitor, motor wires, receiver |
| Fume extraction | flux fumes |
| Multimeter | continuity check, no shorts between BAT and GND |
| Smoke stopper or fuse | first power-up |
| USB-C cable (a USB isolator is recommended for experimental hardware) | Betaflight Configurator |
| LiPo charger and a fire-safe LiPo bag | charging |
