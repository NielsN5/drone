# Design iterations

Earlier versions of the frame, kept for comparison. **For a build, use the files in the folders above
(`stl/`, `laser/`, `step/`, `fusion/`, `bambu/`): they are v4.**

<p align="center"><img src="../../docs/images/arm-iterations.png" alt="The four arm iterations side by side" width="900"></p>

| Folder | Arm | Plates | Status |
|---|---|---|---|
| `v1-original/` | flat 10.5 × 3.2 mm bar, the original design | no lightening windows | reference for every comparison |
| `v2-box-arm/` | first lightweight attempt: box-shaped arm | first lightening windows | stiffer up and down, but **weaker sideways** (0.91×): rejected |
| `v3.1-y-fork/` | Y-fork with a closed internal cavity and 0.8 mm walls | windowed | balanced and light, but only printable in PA-CF (carbon-fibre nylon): rejected for PLA/PETG |
| `../` (v4) | topology-optimised FDM arm with an X node and two windows | windowed, as v3.1 | **current version** |

Every folder holds the same set of files:

| File | Content |
|---|---|
| `arm.stl` | the arm in its print orientation |
| `bottom-plate.dxf`, `top-plate.dxf` | plates for laser cutting |
| `assembly.step` | the whole frame (plates, 4 arms, standoffs) for any CAD program |
| `assembly.f3d` | the same in Fusion 360, with the full timeline |

All versions share the same interfaces: clamp plate with Ø 2.5 mm holes 6 mm apart, motor seat, motor position,
stack holes 25.5 × 25.5 mm (centred on the origin) and standoff holes. The motor guard ring is 9 mm high on every
version.

The reasons behind each step are in [docs/design-decisions.md](../../docs/design-decisions.md), and the FEA numbers in
[docs/fea.md](../../docs/fea.md).
