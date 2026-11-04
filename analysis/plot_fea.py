"""Result images of the arm FEA: deformed geometry, coloured by von Mises stress.
Usage: python plot_fea.py <results_dir> <fields_dir> <out_dir> [material] [key=label ...]
Needs res_<key>.json and fields_<key>.npz from fea_arm.py for every arm. The first arm is the reference (1.00x).
"""
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import cm, colors
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

res_dir, fld_dir, dst = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(dst, exist_ok=True)
MAT = sys.argv[4] if len(sys.argv) > 4 else 'PETG'
RHO = {'PA-CF': 1.17e-3, 'PETG': 1.27e-3, 'PLA': 1.24e-3}[MAT]   # [g/mm³]
EFAC = 2881.0 / {'PA-CF': 2881.0, 'PETG': 2000.0, 'PLA': 3000.0}[MAT]   # fea_arm.py solves with E = 2881 MPa
ARMS = [tuple(a.split('=', 1)) for a in sys.argv[5:]] or [('v1-baseline', 'v1 original design'), ('v4', 'v4 FDM arm')]
REF = ARMS[0][0]
LCS = [('vertical', '5 N vertical (thrust / landing)', 2),
       ('lateral', '5 N lateral (crash / yaw)', 0),
       ('torsion', '50 N·mm torsion about the arm axis', None)]

data = {}
for key, _ in ARMS:
    f = np.load(os.path.join(fld_dir, f'fields_{key}.npz'))
    data[key] = (f, json.load(open(os.path.join(res_dir, f'res_{key}.json'))))


def draw(ax, p, tris, u, vals, scale, norm, cmap):
    pd = p + scale * u
    verts = pd[:, tris].transpose(2, 1, 0)
    fv = vals[tris].mean(axis=0)
    # simple lighting: brightness from the face normal
    n = np.cross(verts[:, 1] - verts[:, 0], verts[:, 2] - verts[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    light = np.array([-0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
    shade = 0.55 + 0.45 * np.abs(n @ light)
    rgba = cmap(norm(fv))
    rgba[:, :3] *= shade[:, None]
    pc = Poly3DCollection(verts, facecolors=rgba, edgecolor='none', linewidth=0)
    ax.add_collection3d(pc)
    ax.set_xlim(-14, 14); ax.set_ylim(-30, 50); ax.set_zlim(-8, 16)
    ax.set_box_aspect((28, 80, 24), zoom=1.45)
    ax.view_init(elev=24, azim=-58)
    ax.set_axis_off()


for lc, title, comp in LCS:
    vmax = max(np.percentile(data[k][0][f'{lc}_vm'], 99.5) for k, _ in ARMS)
    umax = max(np.abs(data[k][0][f'{lc}_u']).max() for k, _ in ARMS)
    scale = 6.0 / umax
    norm = colors.Normalize(0, vmax)
    cmap = matplotlib.colormaps['turbo']
    fig = plt.figure(figsize=(6 * len(ARMS), 6.4), dpi=130)
    fig.subplots_adjust(left=0, right=0.9, top=0.86, bottom=0, wspace=-0.05)
    for i, (key, label) in enumerate(ARMS):
        f, r = data[key]
        ax = fig.add_subplot(1, len(ARMS), i + 1, projection='3d')
        draw(ax, f['p'], f['tris'], f[f'{lc}_u'], f[f'{lc}_vm'], scale, norm, cmap)
        o = data[REF][1][lc]['disp']; d = r[lc]['disp']
        if lc == 'torsion':
            txt = f'twist {np.degrees(d) * EFAC:.2f}°  ·  stiffness {o / d:.2f}×'
        else:
            txt = f'deflection {abs(d) * EFAC:.2f} mm  ·  stiffness {o / d:.2f}×'
        ax.set_title(f'{label} ({r["volume_mm3"] * RHO:.2f} g)\n{txt}', fontsize=12)
    cax = fig.add_axes([0.91, 0.12, 0.012, 0.62])
    cb = fig.colorbar(cm.ScalarMappable(norm=norm, cmap=cmap), cax=cax)
    cb.set_label('von Mises stress [MPa]\n(scale capped at the 99.5th percentile)')
    fig.suptitle(f'Drone arm FEA – {title}  ·  deformation ×{scale:.1f}  ·  clamped at the root plate  ·  ' + MAT,
                 fontsize=13)
    out = os.path.join(dst, f'fea-{lc}.png')
    fig.savefig(out, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', out)
