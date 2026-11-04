# Third-party material and credits

## Original design

The v1 frame (bottom plate, top plate and arm in `hardware/iterations/v1-original/`) is my Fusion 360 rebuild of the
original frame design by **Praneel Bhatnagar**. It is included as the reference that every later iteration and every
FEA result is compared against. The electronics, the wiring and the Betaflight calibration in
[electronics/wiring.md](electronics/wiring.md) and [docs/betaflight-setup.md](docs/betaflight-setup.md) follow
Praneel Bhatnagar's set-up guide, written up in my own words.

## Bought parts

The flight controller, receiver, motors, propellers and fasteners are bought parts. Their names and pad labels are
used only to describe the wiring; all trademarks belong to their owners:

- GEPRC TAKER G435A AIO (flight controller with 4-in-1 ESC)
- Happymodel ExpressLRS EP2 receiver

## Software and tools

| Tool | Used for | Licence |
|---|---|---|
| [Autodesk Fusion 360](https://www.autodesk.com/products/fusion-360) | CAD of every part | commercial |
| [Bambu Studio](https://github.com/bambulab/BambuStudio) | slicing, the `.3mf` print projects | AGPL-3.0 |
| [gmsh](https://gmsh.info) | tetrahedral meshing of the STEP files | GPL-2.0+ |
| [scikit-fem](https://github.com/kinnala/scikit-fem) | finite-element assembly | BSD-3-Clause |
| [pypardiso](https://github.com/haasad/PyPardiso) / Intel MKL | sparse direct solver | BSD-3-Clause / Intel Simplified Software Licence |
| [NumPy](https://numpy.org), [SciPy](https://scipy.org), [Matplotlib](https://matplotlib.org) | numerics and plots | BSD-3-Clause / PSF-based |
| [Betaflight](https://github.com/betaflight/betaflight) | flight controller firmware and configurator | GPL-3.0 |
| [ExpressLRS](https://github.com/ExpressLRS/ExpressLRS) | radio link firmware | GPL-3.0 |
