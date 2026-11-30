# Drone

**A small quadcopter with arms redesigned for FDM printing: topology optimisation, FEA and CAD, then printed, built
and flown.**

[![CAD: Fusion 360](https://img.shields.io/badge/CAD-Fusion%20360-ff6b00?logo=autodesk&logoColor=white)](hardware/fusion)
[![FEA: gmsh + scikit-fem](https://img.shields.io/badge/FEA-gmsh%20%2B%20scikit--fem-4c72b0)](analysis/README.md)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Hardware: CC BY 4.0](https://img.shields.io/badge/hardware-CC%20BY%204.0-lightgrey)](LICENSE-hardware)

<p align="center">
  <img src="docs/images/build/drone-built.jpg" alt="The built drone with printed arms, props and battery" height="300">
  &nbsp;
  <img src="docs/images/drone-v4-iso.png" alt="The v4 frame in Fusion 360: two plates, four topology-optimised arms and standoffs" height="300">
</p>

<p align="center"><em>Left: the built drone with v4 arms printed in PETG. Right: the v4 frame in Fusion 360.</em></p>

**Problem.** The arm of the original frame ([credits](#credits)) is a flat 3.2 mm bar. It is easy to print but soft:
in the FEA it bends 4.45 mm under 5 N at the motor. The new arm had to be stiffer, fit every bought part unchanged and
print flat in PETG without supports.

**Approach.** Topology optimisation in which material can only grow up from the print bed, a clean CAD model of the
result, and FEA of the same three load cases for every version.

**Result (simulated, same material).** The v4 arm is stiffer in all three load cases, for 15 % more mass:

| FEA, PETG, 5 N / 50 N·mm at the motor seat | v1 original design | **v4 FDM arm** |
|---|---|---|
| Deflection up/down | 4.45 mm | **2.50 mm** (1.78× stiffer) |
| Deflection sideways | 0.46 mm | **0.28 mm** (1.65× stiffer) |
| Twist | 1.98° | **1.47°** (1.34× stiffer) |
| Stress in the span, vertical / lateral / torsion (99.5th percentile) | 100 % | **68 % / 65 % / 95 %** |
| Mass per arm | 3.95 g | 4.53 g (+15 %) |

These are FEA results, not measurements: the stiffness of a printed arm has not been tested yet. The stress figure
leaves out the local peaks at the rigid clamp, where v4 is no better than v1, and worse sideways. Method and limits:
[docs/fea.md](docs/fea.md).

<p align="center"><img src="docs/images/fea/fea-vertical.png" alt="FEA, 5 N vertical: v1 original design and v4, coloured by von Mises stress" width="860"></p>

## What I did

- **CAD:** rebuilt the original frame in Fusion 360 as the reference, then designed v2, v3.1 and v4.
- **Simulation:** topology optimisation and FEA of the arms: model, load cases, runs and evaluation.
- **Hardware:** printed the arms, laser-cut the plates, soldered the electronics, assembled the drone and set up
  Betaflight.
- **Test:** flew it.

The original frame (v1) and the electronics set-up are by Praneel Bhatnagar: see [Credits](#credits).

## From the original arm to v4

<p align="center"><img src="docs/images/arm-iterations.png" alt="The four arm iterations side by side" width="900"></p>

| Version | Idea | Outcome (FEA) |
|---|---|---|
| **v1** original design | flat 3.2 mm bar | soft: 4.45 mm deflection at 5 N in PETG |
| **v2** box arm | tapered thin-walled box | lighter and stiffer up and down, but weaker sideways (0.91×): rejected |
| **v3.1** Y-fork | two tines, closed cavity, 0.8 mm walls | balanced, but designed for PA-CF: rejected for PLA/PETG |
| **v4** FDM arm | topology optimisation on a height field, then CAD and an FEA height sweep | 1.78× / 1.65× / 1.34× stiffer, prints flat in PETG |

<a href="docs/images/topology-optimisation.png"><img src="docs/images/topology-optimisation.png" alt="Topology optimisation: material height seen from above" width="330" align="right"></a>

**How v4 was made.**
1. **Topology optimisation:** SIMP on a voxel model with three load cases. The design variable is the material height
   above the print bed, so the result needs no supports by construction. It consists of two members that cross in an
   X node, with two windows.
2. **CAD:** the result became a clean Fusion 360 model with FDM wall widths: members at least 2.6 mm wide, a 1.2 mm
   motor guard instead of 0.7 mm, fillets at the junctions, and 0.47 mm of clearance around the standoffs.
3. **FEA height sweep:** five height profiles were compared. The chosen one is 6 mm tall next to the clamp plate,
   where the bending moment is largest, 4.6 mm at the X node and 3.2 mm at the motor.

**What I learned:** v2 looked like a win until I added the lateral load case, and walls of 0.7 to 0.8 mm that are fine
in CAD are not practical with a 0.4 mm nozzle. The full story, including what was rejected and why:
[docs/design-decisions.md](docs/design-decisions.md).

<br clear="right">

## Built and tested

<table>
  <tr>
    <td width="62%" valign="top" align="center">
      <img src="docs/images/build/drone-bench.jpg" alt="The assembled frame on the bench, props off, connected over USB-C" width="100%">
    </td>
    <td width="38%" valign="top" align="center">
      <img src="docs/images/build/betaflight-attitude.gif" alt="Betaflight Configurator: the 3D model follows the drone as it is tilted by hand" width="100%">
    </td>
  </tr>
  <tr>
    <td valign="top"><em>Assembled on the bench: props off, flight controller connected over USB-C for the set-up.</em></td>
    <td valign="top"><em>Betaflight: the 3D model follows the frame as it is tilted by hand.</em></td>
  </tr>
</table>

The build uses v4 arms in PETG on laser-cut acrylic plates of the original design, without the lightening windows of the
v4 plates. The white tape only holds the motor cables.

**Flight test in the park:** the drone flew under control and landed, and the arms were undamaged.

https://github.com/user-attachments/assets/6dfedc7e-07e1-4577-b737-1140594eed0a

## Reproduce the analysis

Recompute the comparison table from the committed result files (needs only Python and NumPy, takes a second):

```
python analysis/summary.py analysis/results PETG
```

The full FEA (6 to 15 min per arm) and the topology optimisation (25 min) run on open-source packages. Set-up and
commands: [analysis/README.md](analysis/README.md).

## Build your own

1. **Print** the arms and **cut** the plates: [hardware/print-settings.md](hardware/print-settings.md). Bambu Studio
   projects for the X1 Carbon and the H2D print all four arms in about 52 min from 17 g of PETG (slicer estimate).
2. **Gather** the bought parts: [hardware/bom.md](hardware/bom.md).
3. **Assemble** the frame: [docs/assembly.md](docs/assembly.md).
4. **Solder** the battery lead, motors and receiver (with block diagram): [electronics/wiring.md](electronics/wiring.md).
5. **Set up** Betaflight with the props off: [docs/betaflight-setup.md](docs/betaflight-setup.md).

> **Safety:** props off for the whole set-up, first power-up through a smoke stopper or fuse, and charge LiPos only
> with a proper charger in a fire-safe bag.

<details>
<summary><b>Specifications</b></summary>

| | |
|---|---|
| Configuration | Quad X, motor-to-motor diagonal 167.8 mm (106 mm left–right, 130 mm front–back) |
| Envelope | 128 × 152 × 27 mm with 20 mm standoffs (from the CAD assembly) |
| Plates | 65 × 32 mm, laser-cut 3 mm acrylic (printable alternative included) |
| Arms | v4, PETG, 4.53 g each, at most 6 mm high along the span, 12.2 mm at the motor guard |
| Frame mass | about 29 g with acrylic plates, 31 g all-printed (computed from CAD, without screws and standoffs) |
| Stack mount | 25.5 × 25.5 mm, M2 |
| Motor mount | 4 × M2 on a Ø 9 mm circle, Ø 5 mm shaft clearance, guard ring Ø 19.6 mm inside, 9 mm high |
| Flight controller | GEPRC TAKER G435A AIO: STM32G473 flight controller and 4-in-1 ESC, ICM42688P IMU, 2–4S |
| Receiver | Happymodel ExpressLRS EP2, CRSF on UART2 |
| Firmware | Betaflight, DShot600, Quad X |
| Fasteners | M2 throughout: 16 × M2 × 10, 4 × M2 × 20 countersunk, 12 nuts |

</details>

<details>
<summary><b>Repository structure</b></summary>

```
hardware/
  stl/               v4 arm and printable plates (STL, in print orientation)
  laser/             bottom and top plate for laser cutting (DXF, 3 mm acrylic)
  step/              v4 assembly and arm (STEP, for any CAD program)
  fusion/            v4 assembly with full timeline (Fusion 360 .f3d)
  bambu/             sliced Bambu Studio projects: 4 arms for X1 Carbon and H2D
  iterations/        v1 original design, v2 box arm, v3.1 Y-fork: STL, DXF, STEP, f3d
  print-settings.md  print and laser settings
  bom.md             bill of materials
electronics/
  wiring.md          block diagram, pads, soldering, first power-up
docs/
  design-decisions.md  from the original arm to v4, and lessons learned
  fea.md             FEA method, results of all iterations, limitations
  assembly.md        build order
  betaflight-setup.md  board alignment, accelerometer, motors, receiver
  images/            renders, FEA and topology images, photos of the build
  videos/            Betaflight check and flight test (MP4)
analysis/
  fea_arm.py, plot_fea.py, summary.py   FEA pipeline and reports
  topology/          support-free topology optimisation
  models/, results/  STEP inputs and result files of every arm
```

</details>

## Credits

- **Original frame design (v1) and electronics set-up:** Praneel Bhatnagar. `hardware/iterations/v1-original/` is my
  Fusion 360 rebuild of that design, kept as the reference for every comparison.
- **Redesign (v2, v3.1, v4), topology optimisation, FEA and documentation:** [@NielsN5](https://github.com/NielsN5)

Bought parts and the tools used: [THIRD_PARTY.md](THIRD_PARTY.md).

## Licence

- Analysis code (`analysis/`): [MIT](LICENSE)
- Redesigned parts, documentation and images: [CC BY 4.0](LICENSE-hardware)
- Original v1 design and third-party components: [THIRD_PARTY.md](THIRD_PARTY.md)
