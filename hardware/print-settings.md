# Print settings

The v4 arm is designed for a normal FDM printer with PLA or PETG and a 0.4 mm nozzle. Every STL already lies in its
print orientation (underside on the bed): load it as it is and do not let the slicer re-orient it.

## Ready-made Bambu Studio projects (`bambu/`)

| File | Printer | Content | Time | Filament |
|---|---|---|---|---|
| `arm-v4-x4-petg-x1c.3mf` | Bambu Lab X1 Carbon, 0.4 mm | 4 arms, 12 mm apart, sliced | about 52 min | 17.0 g PETG |
| `arm-v4-x4-petg-h2d.3mf` | Bambu Lab H2D, 0.4 mm | 4 arms, 12 mm apart, sliced | about 53 min | 17.0 g PETG |

Open the project, assign the filament to your AMS slot (on the H2D: to the nozzle that holds the PETG), slice the
plate and print. Times and weights are the slicer's estimates.

## Settings for the arm (stored in the projects)

| Setting | Value | Why |
|---|---|---|
| Material | **PETG** (Bambu PETG HF: 245 °C, bed 70 °C) | tougher than PLA in a crash; PLA is stiffer but brittle |
| Build plate | textured PEI, no glue | PETG can tear pieces out of smooth PEI |
| Part cooling fan | at most 30 % | better bonding between layers; the arm has no overhangs |
| Layer height | 0.2 mm | |
| Walls | **6**, Arachne wall generator | the members are almost entirely walls, and the lines run along them: stiffest direction |
| Infill | **100 %**, rectilinear | the FEA assumes solid material |
| Top / bottom shells | 5 / 4 | |
| Speeds | outer wall 80, inner wall and infill 150, top surface 120 mm/s | slower than the default, so the layers fuse better |
| Elephant foot compensation | 0.15 mm | keeps the bottom of the holes from closing up |
| X-Y hole compensation | +0.05 mm | M2 screws pass more easily |
| Supports / brim | off / off | the arm is a height field: nothing hangs over air |
| Seam | back | |
| Chamber | X1C: door closed is fine. H2D: chamber heating off. | PETG needs no warm chamber |
| Filament drying | 65 °C for 6–8 h if the spool was open for a while | wet PETG strings and turns brittle |

If the M2 holes are still tight, ream them once with a 2.5 mm drill.

**PLA instead of PETG:** choose the Bambu PLA Basic profile (220 °C, bed 55 °C), set the fan to 100 %, and on the X1C
leave the door open or lift the lid so the nozzle does not clog. Everything else stays the same.

## Parts

| File | Qty | Process | Material | approx. g |
|---|---|---|---|---|
| `stl/arm-v4.stl` | 4 | FDM, flat, settings above | PETG | 4.5 each |
| `laser/bottom-plate.dxf` | 1 | laser cutting | acrylic (PMMA) 3 mm | 5.5 |
| `laser/top-plate.dxf` | 1 | laser cutting | acrylic (PMMA) 3 mm | 5.0 |
| `stl/bottom-plate.stl` | 1 | FDM, flat (alternative to laser) | PETG, 3 mm | 5.9 |
| `stl/top-plate.stl` | 1 | FDM, flat (alternative to laser) | PETG, 4 mm | 7.1 |

Gram values are computed from the CAD volumes (PETG 1.27 g/cm³, acrylic 1.19 g/cm³).

## Laser cutting the plates

The DXF files are top views at 1:1 scale, all on one layer; the `FRONT` text is stored as outlines. In the laser
software, choose "fit to design", set the outer contour and the holes to **cut (red)** and the `FRONT` text to
**engrave (black)**.

- Material: 3 mm acrylic. Measure scrap pieces with a caliper first.
- Remove the protective film before cutting.
- Thick acrylic may need two passes.

The top plate is 4 mm thick in the CAD, but the thickness does not matter for a 2D cut: 3 mm acrylic works for both
plates.
