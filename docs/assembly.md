# Assembly

Build order for the v4 frame. Parts and screws: [hardware/bom.md](../hardware/bom.md).

## 1. Make the parts

1. **Print** four arms: [hardware/print-settings.md](../hardware/print-settings.md). The Bambu Studio projects in
   `hardware/bambu/` print all four in about 52 minutes.
2. **Laser-cut** the bottom and top plate from 3 mm acrylic, or print `bottom-plate.stl` and `top-plate.stl`.
3. **Test the fits** on one arm before printing all four: an M2 screw must pass the Ø 2.5 mm holes, and the motor must
   sit in its seat. If the holes are tight, ream them with a 2.5 mm drill.

## 2. Motors on the arms

Put each motor into the guard ring of its arm, with its wires leaving through the 13 mm opening towards the frame.
Screw it on from below with the screws supplied with the motor (4 × M2 on the Ø 9 mm circle). The screws must not
reach the windings.

## 3. Frame

1. **Arms to the bottom plate:** two M2 × 10 screws and nuts per arm, through the clamp plate and the bottom plate.
   The screw heads face outwards (away from the inside of the drone). Each arm sits on top of the bottom plate,
   pointing diagonally outwards.
2. **Standoffs:** screw the four knurled standoffs onto the bottom plate with M2 × 10 screws from below. v4 arms leave
   0.47 mm of clearance around every standoff.
3. **Flight controller:** four M2 × 20 countersunk screws from below through the 25.5 × 25.5 mm stack holes, soft-mount
   grommets under the board, and M2 nuts on top of the grommets. Note the board orientation for the
   [Betaflight alignment](betaflight-setup.md#1-board-alignment-and-accelerometer).

## 4. Electronics

Solder the battery lead and capacitor, the motors and the receiver: [electronics/wiring.md](../electronics/wiring.md).
Then do the continuity check.

Route the motor wires along the arms and zip-tie them. On the v4 arm, the tie goes around the X node through the two
windows.

## 5. Close the frame

1. Put the top plate on the standoffs, with the battery wire slot towards the **back**, and fix it with four
   M2 × 10 screws.
2. Strap or zip-tie the LiPo on top of the top plate. Its lead runs through the slot to the XT30 connector.

## 6. Set up and fly

1. [Betaflight setup](betaflight-setup.md) with the props **off**.
2. Fit the props: CW on front-left and rear-right, CCW on front-right and rear-left, checked against the Motors tab.
3. First hover outdoors or in a netted area, at low height.
