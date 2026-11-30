# FEA: method, results and limitations

Every arm iteration was compared in the same finite-element model. The goal was not an absolute strength rating but a
fair comparison: same loads, same supports, same mesh rules, same material. All numbers on this page are simulated;
no printed arm has been measured yet. Scripts and result files: [analysis/](../analysis/README.md).

## What was simulated

| | |
|---|---|
| Model | one arm as a solid body, linear elastic, static |
| Support | the underside of the clamp plate (y ≤ −15 mm) fully fixed, as when it is screwed to the bottom plate |
| Load surface | top of the motor seat within R 7 mm of the motor axis, where the motor sits |
| Load cases | **5 N vertical** (about 0.5 kg: motor thrust or a hard landing), **5 N lateral** (sideways crash, yaw), **50 N·mm torsion** about the arm axis (motor torque, uneven landing) |
| Material | PETG, E = 2000 MPa, ν = 0.35, solid (as printed with 100 % infill). PLA: E = 3000 MPa |
| Mesh | gmsh, tetrahedra with quadratic (P2) shape functions, element size 0.6 mm, at least 0.3 mm near small fillets |
| Solver | scikit-fem for the assembly, Intel MKL PARDISO (direct, symmetric positive definite), one factorisation for all three load cases |
| Outputs | mean deflection of the load surface (twist angle for torsion), von Mises stress |

**Reading the numbers:**

- **Stiffness** is shown relative to the original design (v1). 1.78× stiffer means 1 − 1/1.78 = 44 % less
  deflection.
- **Peak stress** here means the 99.5th percentile of the von Mises stress in the span (from 2 mm outboard of the
  clamped area to just before the motor seat), not the maximum. Single elements at the perfectly rigid clamp would
  otherwise dominate. The maxima are listed under [Limitations](#limitations).

## Results of all iterations

| Arm | Mass (PETG) | Vertical: deflection, stiffness | Lateral: deflection, stiffness | Torsion: twist, stiffness | Peak stress (vert. / lat. / tors.) |
|---|---|---|---|---|---|
| v1 original design | 3.95 g | 4.45 mm, 1.00× | 0.46 mm, 1.00× | 1.98°, 1.00× | 100% / 100% / 100% |
| v2 box arm | 3.13 g | 2.91 mm, 1.53× | 0.51 mm, 0.91× | 1.49°, 1.33× | 88% / 127% / 94% |
| v3.1 Y-fork | 3.32 g | 3.17 mm, 1.40× | 0.33 mm, 1.38× | 1.64°, 1.21× | 94% / 98% / 103% |
| v4 FDM arm | 4.53 g | 2.50 mm, 1.78× | 0.28 mm, 1.65× | 1.47°, 1.34× | 68% / 65% / 95% |

Loads: 5 N vertical, 5 N lateral, 50 N·mm torsion at the motor seat. E(PETG) = 2000 MPa. Peak stress = 99.5th percentile of the von Mises stress in the span, relative to v1.

Generated with `python analysis/summary.py analysis/results PETG`.

The v2 and v3.1 rows are computed in the same model but were designed for PA-CF. Their masses here are in PETG for
comparison.

## Images

Deformed shape (exaggerated), coloured by von Mises stress, v1 original design on the left and v4 on the right. Both arms
share one colour scale per load case.

<p align="center"><img src="images/fea/fea-vertical.png" alt="FEA, 5 N vertical" width="860"></p>
<p align="center"><img src="images/fea/fea-lateral.png" alt="FEA, 5 N lateral" width="860"></p>
<p align="center"><img src="images/fea/fea-torsion.png" alt="FEA, 50 N·mm torsion" width="860"></p>

**What the images show:**

- **The baseline** is stressed along the whole flat bar, with the maximum next to the clamp plate.
- **v4** carries the load in its two members. The highest stress sits where the bending moment is largest, next to
  the clamp plate, which is why the arm is tallest there (6 mm). Towards the motor the moment falls, and so
  does the height (3.2 mm).
- **The motor seat and guard ring** hardly carry load in any case.
- **Red dots directly at the clamp plate** are an artefact of the perfectly rigid support. A real screwed joint
  gives a little.

## How much margin is there?

PETG reaches its tensile strength at roughly 40–50 MPa in solid, well-fused prints. At 5 N, the v4 arm reaches about
9 MPa (99.5th percentile) and the baseline about 13 MPa. Since the model is linear, the force at which v4 would reach
40 MPa is roughly four times higher. This leaves out the local peak at the rigid clamp, where the model already shows
about 40 MPa at 5 N for both arms.

Printed flat, the bending stress runs along the printed lines, not across the layer bonds, which are the weakest
direction of an FDM part. This is a rough estimate, not a strength certificate.

## Limitations

- **Static and linear.** A crash is a short impact with large deformation; it is not modelled. Fatigue from motor
  vibration over many flights is not modelled either.
- **Ideal material.** The model assumes solid, isotropic material. Poor layer bonding, voids or wet filament make a
  real part weaker; the printed lines make it slightly anisotropic.
- **Ideal supports.** The clamp plate is perfectly rigid. Screws, nuts and an acrylic plate give a little, which
  softens every arm by a similar amount.
- **Mesh.** All arms use the same mesh rules, so the comparison is consistent. Absolute stresses at sharp corners
  depend on the mesh, which is why the 99.5th percentile is reported. A mesh refinement study is not included.
- **Percentile, not maximum.** Local maxima improve less than the percentile, or not at all. From the result files,
  in MPa:

  | Maximum von Mises stress | v1 | v4 | v4 / v1 |
  |---|---|---|---|
  | span, vertical | 13.9 | 10.1 | 0.73 |
  | span, lateral | 5.1 | 4.7 | 0.93 |
  | span, torsion | 2.9 | 3.1 | 1.07 |
  | at the rigid clamp, vertical | 39.7 | 40.7 | 1.02 |
  | at the rigid clamp, lateral | 24.3 | 44.0 | 1.81 |
  | at the rigid clamp, torsion | 6.7 | 6.8 | 1.02 |

  The clamp values come from an edge against a perfectly rigid support and depend on the mesh. They still show where
  to look first on a printed arm: the corners where the members leave the clamp plate.

The **stiffness comparison** between the arms is the most reliable result, because every arm shares the same
assumptions and deflections depend little on local details. The stresses and the absolute numbers are estimates. A
printed test arm with a simple bend test by hand is the next check.
