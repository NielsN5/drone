"""Comparison table of all arm iterations from the result files of fea_arm.py.
Usage: python summary.py [results_dir] [material]
Prints a Markdown table; the first arm (v1 original design) is the reference.
"""
import json
import os
import sys

import numpy as np

sys.stdout.reconfigure(encoding='utf-8')   # ×, ° and · on Windows consoles
res_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'results')
MAT = sys.argv[2] if len(sys.argv) > 2 else 'PETG'
E_MAT = {'PA-CF': 2881.0, 'PETG': 2000.0, 'PLA': 3000.0}[MAT]
RHO = {'PA-CF': 1.17e-3, 'PETG': 1.27e-3, 'PLA': 1.24e-3}[MAT]   # [g/mm³]
EFAC = 2881.0 / E_MAT                                            # fea_arm.py solves with E = 2881 MPa
ARMS = [('v1-baseline', 'v1 original design'), ('v2', 'v2 box arm'), ('v3.1', 'v3.1 Y-fork'), ('v4', 'v4 FDM arm')]

res = {k: json.load(open(os.path.join(res_dir, f'res_{k}.json'))) for k, _ in ARMS}
ref = res[ARMS[0][0]]

print(f'| Arm | Mass ({MAT}) | Vertical: deflection, stiffness | Lateral: deflection, stiffness '
      f'| Torsion: twist, stiffness | Peak stress (vert. / lat. / tors.) |')
print('|---|---|---|---|---|---|')
for key, label in ARMS:
    r = res[key]
    cells = [label, f'{r["volume_mm3"] * RHO:.2f} g']
    for lc in ('vertical', 'lateral', 'torsion'):
        d = abs(r[lc]['disp']) * EFAC
        k = abs(ref[lc]['disp']) / abs(r[lc]['disp'])
        val = f'{np.degrees(d):.2f}°' if lc == 'torsion' else f'{d:.2f} mm'
        cells.append(f'{val}, {k:.2f}×')
    s = [r[lc]['vm_span_p995'] / ref[lc]['vm_span_p995'] for lc in ('vertical', 'lateral', 'torsion')]
    cells.append(' / '.join(f'{v:.0%}' for v in s))
    print('| ' + ' | '.join(cells) + ' |')
print(f'\nLoads: 5 N vertical, 5 N lateral, 50 N·mm torsion at the motor seat. E({MAT}) = {E_MAT:.0f} MPa. '
      'Peak stress = 99.5th percentile of the von Mises stress in the span, relative to v1.')
