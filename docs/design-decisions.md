# Design decisions and lessons learned

How the frame went from the original flat arm to the FDM-optimised v4 arm, and what I learned on the way. FEA
numbers are for PETG, relative to the original design (v1); method and limits: [fea.md](fea.md).

<p align="center"><img src="images/arm-iterations.png" alt="The four arm iterations side by side" width="900"></p>

## The starting point: the original frame (v1)

The original design by Praneel Bhatnagar consists of:
- a 65 × 32 mm bottom plate (3 mm) and top plate (4 mm in CAD, cut from 3 mm acrylic);
- four printed arms and knurled M2 standoffs;
- an AIO flight controller on the 25.5 × 25.5 mm stack holes.

I rebuilt every part parametrically in Fusion 360, with the stack holes centred on the origin and a 9 mm motor guard
ring.

The original arm is a flat 10.5 mm wide, 3.2 mm thick bar with a round motor seat and a 0.7 mm guard wall. Two things
stood out:

- **Bending stiffness grows with the cube of the height.** A 3.2 mm bar is easy to print but soft: under 5 N at the
  motor it bends 4.45 mm in PETG.
- **The arm touches the standoffs.** The original design accepts a slight overlap and relies on the printed arm
  shrinking. I wanted a clearance by design instead.

## v2: box arm, rejected

A thin-walled box section that tapers from 4.9 mm high at the root to 3.5 mm at the motor. It was 21 % lighter and
1.53× stiffer up and down,
but **0.91× sideways**: weaker than the original in a lateral crash. A lighter arm that loses in one load case is not
an improvement, so I added the lateral and torsion load cases to every later comparison.

## v3.1: Y-fork with an internal cavity, rejected for FDM

Two tines spread from the clamp plate and merge into one 5.2 mm high beam before the motor, with a closed
internal cavity and 0.8 mm walls. It was balanced and
light (1.40× / 1.38× / 1.21× stiffer at 16 % less mass), but designed for PA-CF:

- 0.8 mm walls are just two lines of a 0.4 mm nozzle, and the closed cavity needs bridges inside the part.
- In PLA or PETG on a normal printer this is fragile and hard to print cleanly.

Once it was clear that only an FDM printer with PLA or PETG was available, v3.1 stayed in the repository as an
iteration, not as the recommendation.

## v4: topology optimisation for FDM

**Constraints.** All bought parts must fit unchanged: the clamp plate (3.2 mm, Ø 2.5 mm holes 6 mm apart), the motor
seat and guard, the motor position (so the props keep their clearance) and the standoffs. The arm must print flat
on a 0.4 mm nozzle **without supports** and stay well below the 12.2 mm top of the motor guard.

**1. Topology optimisation on a height field.** Instead of a free 3D density, the design variable is the material
height h(x, y) above the bed: every column is filled from the bed up to h. Every bit of material therefore rests on
material below it, so the result is printable without supports by construction, and h = 0 makes a window.

- Mesh: voxels of 0.5 × 0.5 × 0.4 mm, up to 8 mm high.
- Method: SIMP with continuation (p = 1 → 2 → 3), optimality-criteria update, and a 1.5 mm cone filter for a minimum
  member width.
- Objective: the three load cases, each normalised by its starting compliance.
- Result: two members that cross in an **X node**, with two windows.

<p align="center"><img src="images/topology-optimisation.png" alt="Topology optimisation result: height field from above and voxel view" width="760"></p>

**2. Interpretation in CAD.** The voxel result became a clean Fusion 360 model:

- smooth spline outlines and two windows;
- a separate height profile along the arm;
- FDM rules:
  - members at least 2.6 mm wide, about six lines of a 0.4 mm nozzle (measured on the STL);
  - the guard wall thickened from 0.7 to 1.2 mm;
  - R 1.5 mm fillets where the members meet the clamp plate and the motor seat;
  - R 0.4 mm on the top edges;
- a flat cable path in front of the motor opening;
- the standoff notch widened to R 2.3 mm, which leaves 0.47 mm of clearance (interference check in the assembly:
  none).

**3. Height profile tuned with FEA.** Five profiles were compared before the fillets were added (their models and
result files are not in this repository):

| Variant | Vertical | Lateral | Torsion | Volume |
|---|---|---|---|---|
| constant 5 mm, narrow waist | 1.49× | 1.24× | 1.23× | +8 % |
| constant 4.0 mm, wide waist | 0.98× | 1.55× | 1.00× | +5 % |
| constant 4.5 mm, wide waist | 1.29× | 1.63× | 1.20× | +9 % |
| tapered from 6 mm at the root, variant A | 1.53× | 1.64× | 1.12× | +11 % |
| **tapered 6.0 → 4.6 → 3.2 mm, variant B (chosen)** | **1.83×** | **1.71×** | **1.36×** | +15 % |

The winner is tallest right next to the clamp plate (6 mm), where the bending moment is largest. It is 4.6 mm at the
X node and drops to 3.2 mm at the motor seat, where the moment is small. The fillets of the final model cost a
little stiffness: **1.78× / 1.65× / 1.34×**.

**Trade-off.** v4 weighs 4.53 g instead of 3.95 g (+0.58 g per arm, +2.3 g per drone). About half of that is the
thicker guard wall that FDM needs. In return, the arm bends 44 % less under the same load in the FEA, and the
99.5th percentile of the stress in the span drops by 32 % (vertical) and 35 % (lateral). The local maxima do not all
drop: see [fea.md](fea.md#limitations).

## Lessons

- **Stiffness ratio is not deflection.** 1.78× stiffer means 1 − 1/1.78 = 44 % less deflection, not 78 %.
- **A wall the printer cannot print is worth nothing.** The 0.7 mm guard wall and the 0.8 mm cavity walls were fine in
  CAD but not on a 0.4 mm nozzle. Minimum wall widths became a design constraint, not a slicer setting.
- **Optimise for the process.** Constraining the topology optimisation to a height field made "no supports" a
  property of the method instead of a fix after the fact.
- **Check every load case.** v2 looked like a win until the lateral case was added.
- **Mesh size near small fillets.** The 0.4 mm top fillets first drove the mesh to 365 000 tetrahedra and the FEA
  out of memory. Limiting the smallest element to 0.3 mm kept the model accurate where it matters and solvable on a
  laptop.
- **Design clearance, don't rely on shrinkage.** The 0.47 mm standoff gap replaces the original's reliance on the
  printed arm shrinking.
