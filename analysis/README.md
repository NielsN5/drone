# Analysis: FEA and topology optimisation

Open-source pipeline behind the arm design: a linear elastic FEA of every arm iteration and a support-free
topology optimisation. Method, results and limitations are explained in [docs/fea.md](../docs/fea.md).

```
analysis/
  fea_arm.py          FEA of one arm: STEP -> gmsh mesh -> scikit-fem (P2 tetrahedra) -> PARDISO, 3 load cases
  plot_fea.py         result images (deformed shape coloured by von Mises stress)
  summary.py          comparison table of all iterations from results/
  models/             the arms as STEP files (v1 original, v2, v3.1, v4)
  results/            res_<arm>.json: deflections, stresses, mesh statistics
  topology/
    topo_arm.py       topology optimisation on a height field (printable without supports)
    plot_topo.py      image of the optimised height fields
    results/          to_2850.npz, to_2450.npz: results for 2850 and 2450 mm³ target volume
  requirements.txt
```

## Set-up

Python 3.12; the packages are about 320 MB to download. Run everything from the `analysis/` folder. `pypardiso` uses
Intel MKL and runs on x86-64 only (Windows, Linux, Intel Macs).

```
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Check the results without the solver

The comparison table in [docs/fea.md](../docs/fea.md) comes straight from the committed result files. This needs only
NumPy:

```
python summary.py results PETG
```

The topology image needs NumPy and Matplotlib:

```
python topology/plot_topo.py ../docs/images/topology-optimisation.png topology/results/to_2850.npz topology/results/to_2450.npz
```

## Reproduce the results

Create the `fields/` folder first: `fea_arm.py` writes the field files there at the end of a run and does not create
the folder.

```
mkdir fields

# FEA of one arm: mesh size 0.6 mm, results and fields for the images
python fea_arm.py models/arm-v4.step v4 0.6 results/res_v4.json fields/fields_v4.npz
python fea_arm.py models/arm-v1-baseline.step v1-baseline 0.6 results/res_v1-baseline.json fields/fields_v1-baseline.npz

# comparison table (PETG) and result images
python summary.py results PETG
python plot_fea.py results fields ../docs/images/fea PETG "v1-baseline=v1 original design" "v4=v4 FDM arm"

# topology optimisation (70 iterations each) and its image
python topology/topo_arm.py 2850 topology/results/to_2850.npz
python topology/topo_arm.py 2450 topology/results/to_2450.npz
python topology/plot_topo.py ../docs/images/topology-optimisation.png topology/results/to_2850.npz topology/results/to_2450.npz
```

Field files are large and not committed (see `.gitignore`).

| Run | Mesh | Time on a laptop |
|---|---|---|
| FEA, v1 original design | 78 736 P2 tetrahedra | about 6 min |
| FEA, v4 | 167 930 P2 tetrahedra | about 15 min |
| Topology optimisation | voxels 0.5 × 0.5 × 0.4 mm | about 20 s per iteration, 25 min for 70 iterations |

## Conventions

- Units: mm, N, MPa. Arm axis along +y, clamp plate at y < −15, motor axis at y = 37.593 mm.
- `fea_arm.py` always solves with E = 2881 MPa and ν = 0.35. Deflections in other materials scale with
  2881 / E (PETG 2000 MPa, PLA 3000 MPa); `summary.py` and `plot_fea.py` apply this. Stiffness ratios and stresses
  under a given force do not depend on E.
- Stresses are reported as the 99.5th percentile of the von Mises stress in the span (−13 ≤ y ≤ 25 mm), so that
  single-element peaks at the rigid clamp do not dominate.
