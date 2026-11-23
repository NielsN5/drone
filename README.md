

https://github.com/user-attachments/assets/6dfedc7e-07e1-4577-b737-1140594eed0a

# Drone

**Same parts, stiffer arms: a small quadcopter frame, redesigned with topology optimisation and FEA for FDM
printing.**

![CAD: Fusion 360](https://img.shields.io/badge/CAD-Fusion%20360-ff6b00?logo=autodesk&logoColor=white)
[![FEA: gmsh + scikit-fem](https://img.shields.io/badge/FEA-gmsh%20%2B%20scikit--fem-4c72b0)](analysis/README.md)
![Betaflight](https://img.shields.io/badge/firmware-Betaflight-f2c500)
![ExpressLRS](https://img.shields.io/badge/radio-ExpressLRS%20%28CRSF%29-6a1b9a)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Hardware: CC BY 4.0](https://img.shields.io/badge/hardware-CC%20BY%204.0-lightgrey)](LICENSE-hardware)

This is a small Quad X drone with a 168 mm motor-to-motor diagonal. Starting from an existing frame design
([credits](#credits)), I rebuilt the frame in Fusion 360. I then redesigned the arms over three iterations, ending with
an arm that prints on any FDM printer in PETG without supports.

- **1.78× stiffer** up and down, 1.65× sideways and 1.34× in torsion than the original arm, in the same material.
- **32–35 % lower peak stress** under the vertical and lateral loads (about the same in torsion).
- Every bought part fits unchanged.

<p align="center">
  <img src="docs/images/build/drone-built.jpg" alt="The built drone with printed arms, props and battery" height="300">
  &nbsp;
  <img src="docs/images/drone-v4-iso.png" alt="The v4 frame in Fusion 360: two plates, four topology-optimised arms and standoffs" height="300">
</p>

<p align="center"><em>Left: the built drone with props and battery. Right: the v4 frame in Fusion 360: laser-cut bottom and top
plate, four printed arms with an X node and two windows, M2 standoffs.</em></p>

## Contents

- [Highlights](#highlights)
- [From the original arm to v4](#from-the-original-arm-to-v4)
- [Results](#results)
- [Built and tested](#built-and-tested)
- [System overview](#system-overview)
- [Specifications](#specifications)
- [Build your own](#build-your-own)
- [Repository structure](#repository-structure)
- [Credits](#credits)
- [Licence](#licence)

## Highlights

- **Support-free topology optimisation:** the design variable is the material height above the print bed, so the
  optimised arm is printable without supports by construction.
- **Compared with FEA:** the open-source pipeline (gmsh, scikit-fem, PARDISO) compares three load cases (vertical,
  lateral, torsion) for every iteration and tuned the arm's height profile.
- **Drop-in replacement:** same clamp plate, screws, motor seat, motor position and standoffs as the original arm. The
  assembly has no interference, with 0.47 mm of clearance around the standoffs.
- **Designed for FDM:**
  - members at least 2.8 mm wide;
  - a 1.2 mm motor guard instead of 0.7 mm;
  - fillets at every junction;
  - flat on the bed, no supports.
- **Ready to print:** sliced Bambu Studio projects for the X1 Carbon and the H2D print all four arms in about 52 min
  from 17 g of PETG.
- **Fully documented:** CAD (STEP, Fusion 360), STL, DXF, wiring, Betaflight calibration and the full design history.

## From the original arm to v4

<p align="center"><img src="docs/images/arm-iterations.png" alt="The four arm iterations side by side" width="900"></p>

| Version | Idea | Outcome |
|---|---|---|
| **v1** original design | flat 3.2 mm bar | soft: 4.45 mm deflection at 5 N in PETG |
| **v2** box arm | tapered thin-walled box | lighter and stiffer up and down, but weaker sideways (0.91×) |
| **v3.1** Y-fork | two tines, closed cavity, 0.8 mm walls | balanced, but only printable in PA-CF |
| **v4** FDM arm | topology optimisation on a height field, then CAD and an FEA height sweep | 1.78× / 1.65× / 1.34× stiffer, prints flat in PETG |

<a href="docs/images/topology-optimisation.png"><img src="docs/images/topology-optimisation.png" alt="Topology optimisation: material height seen from above" width="330" align="right"></a>

**How v4 was made.**
1. **Topology optimisation:** a voxel model of the arm's design space keeps material only where it carries load. It
   uses SIMP and three load cases, and the constraint that material grows straight up from the bed. The result is two
   members that cross in an X node, with two windows.
2. **CAD:** the result became a clean Fusion 360 model with FDM wall widths.
3. **FEA height sweep:** five height profiles were compared. The winner is 6 mm tall next to the clamp plate, where
   the bending moment is largest, 4.6 mm at the X node and 3.2 mm at the motor.

The full story, including what was rejected and why: [docs/design-decisions.md](docs/design-decisions.md).

<br clear="right">

## Results

FEA in PETG, with the same loads on every arm at the motor seat: 5 N vertical (thrust or a hard landing), 5 N lateral
(crash) and 50 N·mm torsion. The arm is clamped at its root plate.

| | v1 original design | **v4 FDM arm** |
|---|---|---|
| Deflection up/down | 4.45 mm | **2.50 mm** (1.78× stiffer) |
| Deflection sideways | 0.46 mm | **0.28 mm** (1.65× stiffer) |
| Twist | 1.98° | **1.47°** (1.34× stiffer) |
| Peak stress (vertical / lateral) | 100 % | **68 % / 65 %** |
| Mass per arm | 3.95 g | 4.53 g |

<p align="center"><img src="docs/images/fea/fea-vertical.png" alt="FEA, 5 N vertical: v1 original design and v4, coloured by von Mises stress" width="860"></p>

Method, all four iterations, the lateral and torsion images and the limitations: [docs/fea.md](docs/fea.md).

## Built and tested

<table>
  <tr>
    <td width="45%" valign="top" align="center">
      <img src="docs/images/build/drone-bench.jpg" alt="The assembled frame on the bench, props off, connected over USB-C" width="100%">
    </td>
    <td width="27%" valign="top" align="center">
      <a href="docs/videos/betaflight-attitude.mp4"><img src="docs/images/build/betaflight-attitude.gif" alt="Betaflight Configurator: the 3D model follows the drone as it is tilted by hand" width="100%"></a>
    </td>
    <td width="27%" valign="top" align="center">
      <a href="docs/videos/flight-test.mp4"><img src="docs/images/build/flight-test-thumb.jpg" alt="Flight test in the park (video)" width="100%"></a>
    </td>
  </tr>
  <tr>
    <td valign="top"><em>Assembled on the bench: props off, flight controller connected over USB-C for the set-up.</em></td>
    <td valign="top"><em>Betaflight: the 3D model follows the frame as it is tilted by hand.</em></td>
    <td valign="top"><em>Flight test in the park (▶ video, 7 s).</em></td>
  </tr>
</table>

Set-up steps: [docs/betaflight-setup.md](docs/betaflight-setup.md).

## System overview

```mermaid
flowchart LR
  LIPO["LiPo 2–4S, XT30"] --> AIO
  CAP["470 µF capacitor"] --- AIO
  subgraph AIO["GEPRC TAKER G435A AIO"]
    FC["STM32G473 FC + ICM42688P IMU"] -- "DShot600" --> ESC["4-in-1 ESC"]
  end
  ESC -- "3 phases each" --> MOT["4 brushless motors"]
  RX["Happymodel ELRS EP2"] -- "CRSF on UART2" --> FC
  RADIO["Radio transmitter"] -. "ExpressLRS" .-> RX
  FC -- "USB-C" --> PC["Betaflight Configurator"]
```

Pads, soldering and first power-up: [electronics/wiring.md](electronics/wiring.md).
Calibration in Betaflight: [docs/betaflight-setup.md](docs/betaflight-setup.md).

## Specifications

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

## Build your own

1. **Print** the arms and **cut** the plates: [hardware/print-settings.md](hardware/print-settings.md).
2. **Gather** the bought parts: [hardware/bom.md](hardware/bom.md).
3. **Assemble** the frame: [docs/assembly.md](docs/assembly.md).
4. **Solder** the battery lead, motors and receiver: [electronics/wiring.md](electronics/wiring.md).
5. **Set up** Betaflight with the props off: [docs/betaflight-setup.md](docs/betaflight-setup.md).

> **Safety:** props off for the whole set-up, first power-up through a smoke stopper or fuse, and charge LiPos only
> with a proper charger in a fire-safe bag.

## Repository structure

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
  wiring.md          pads, connections, soldering, first power-up
docs/
  design-decisions.md  from the original arm to v4, and lessons learned
  fea.md             FEA method, results of all iterations, limitations
  assembly.md        build order
  betaflight-setup.md  board alignment, accelerometer, motors, receiver
  images/            renders, FEA and topology images, photos of the build
  videos/            Betaflight check and flight test
analysis/
  fea_arm.py, plot_fea.py, summary.py   FEA pipeline and reports
  topology/          support-free topology optimisation
  models/, results/  STEP inputs and result files of every arm
```

## Credits

- **Original frame design (v1) and electronics set-up:** Praneel Bhatnagar. `hardware/iterations/v1-original/` is my
  Fusion 360 rebuild of that design, kept as the reference for every comparison.
- **Redesign (v2, v3.1, v4), topology optimisation, FEA and documentation:** [@NielsN5](https://github.com/NielsN5)

Bought parts and the tools used: [THIRD_PARTY.md](THIRD_PARTY.md).

## Licence

- Analysis code (`analysis/`): [MIT](LICENSE)
- Redesigned parts, documentation and images: [CC BY 4.0](LICENSE-hardware)
- Original v1 design and third-party components: [THIRD_PARTY.md](THIRD_PARTY.md)
