"""Image of the topology optimisation: height field seen from above plus a 3D voxel view.
Usage: python plot_topo.py <out.png> <to_a.npz> [<to_b.npz> ...]
"""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

out, files = sys.argv[1], sys.argv[2:]
fig = plt.figure(figsize=(6.2 * len(files), 9.5), dpi=130)
for n, f in enumerate(files):
    d = np.load(f)
    h, x, y = d['h'], d['x'], d['y']
    hs = np.where(h < 0.4, np.nan, h)
    ax = fig.add_subplot(2, len(files), n + 1)
    im = ax.pcolormesh(x, y, hs.T, cmap='viridis', vmin=0, vmax=8, shading='nearest')
    ax.set_aspect('equal'); ax.set_xlim(-12, 12); ax.set_ylim(-29, 49)
    ax.set_xlabel('x [mm]'); ax.set_ylabel('y [mm] (arm axis)')
    ax.set_title(f'target volume {float(d["V"]):.0f} mm³\nmaterial height, seen from above', fontsize=11)
    fig.colorbar(im, ax=ax, shrink=0.7, label='material height [mm]')
    ax3 = fig.add_subplot(2, len(files), len(files) + n + 1, projection='3d')
    dz = 0.4
    nz = int(round(8 / dz))
    vox = (h[:, :, None] > (np.arange(nz) * dz + dz / 2)[None, None, :])
    sub = 2   # coarser voxels for the drawing
    v2 = vox[::sub, ::sub, :]
    xe = np.concatenate([x[::sub] - 0.25, [x[::sub][-1] + 0.25 + 0.5 * (sub - 1)]])
    ye = np.concatenate([y[::sub] - 0.25, [y[::sub][-1] + 0.25 + 0.5 * (sub - 1)]])
    ze = np.arange(nz + 1) * dz
    Xe, Ye, Ze = np.meshgrid(xe, ye, ze, indexing='ij')
    colors = plt.cm.viridis(np.clip(np.broadcast_to(ze[None, None, :-1], v2.shape) / 8, 0, 1))
    ax3.voxels(Xe, Ye, Ze, v2, facecolors=colors, edgecolor='none')
    ax3.set_box_aspect((24, 78, 8)); ax3.view_init(elev=28, azim=-60); ax3.set_axis_off()
fig.suptitle('Topology optimisation of the drone arm – printable without supports (material always grows up from the bed)', fontsize=12)
fig.tight_layout()
fig.savefig(out, facecolor='white')
print('saved', out)
