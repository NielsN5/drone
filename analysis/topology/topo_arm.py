"""Topology optimisation of the drone arm for FDM printing (lying flat, no supports).

The design variable is a height field h(x, y): every column is filled from z = 0 up to h.
So every piece of material rests on material below it -> printable without supports,
and h = 0 gives a window. Voxel mesh (Hex8), SIMP with continuation, OC update,
cone filter on h (minimum member width). Load cases as in fea_arm.py.
Usage: python topo_arm.py <target_volume_mm3> <out.npz> [iterations]
"""
import sys
import time

import numpy as np
import pypardiso
import scipy.sparse as sp
from scipy import ndimage

V_TARGET = float(sys.argv[1])
OUT = sys.argv[2]
N_IT = int(sys.argv[3]) if len(sys.argv) > 3 else 70

DX = DY = 0.5
DZ = 0.4
HMAX = 8.0                    # mm: stays below the top of the motor guard (12.2) -> prop clearance
NU = 0.36
EMIN = 1e-6
YM = 28.5 + np.sqrt(10.5**2 - 5.25**2)     # motor axis at y = 37.593
R_SEAT = 11.0                 # outer radius of the motor guard (1.2 mm wall instead of 0.7 for FDM)
R_RING_IN = 9.8
Y_ROOT = -16.0                # up to here: clamp plate as in the baseline (flat, 3.2 mm)
T_BASE = 3.2
RFIL = 1.5                    # filter radius (mm)

xs = np.arange(-11.0, 11.0 + 1e-9, DX)
ys = np.arange(-28.5, YM + R_SEAT + DY, DY)
nzl = int(round(HMAX / DZ))
nx, ny = len(xs) - 1, len(ys) - 1
xc = 0.5 * (xs[1:] + xs[:-1])
yc = 0.5 * (ys[1:] + ys[:-1])
X, Y = np.meshgrid(xc, yc, indexing='ij')          # column centres (nx, ny)
zb = np.arange(nzl) * DZ                            # bottom of every layer
zcen = zb + DZ / 2

r_seat = np.hypot(X, Y - YM)
ax_ = np.abs(X)


def root_planform(x, y):
    a = np.abs(x)
    m = (a <= 5.25) & (y >= -28.5)
    m &= ~((5.25 - a) + (y + 28.5) < 3.5)                     # 3.5 mm chamfers
    m &= np.hypot(a - 6.53, y + 18.34) > 2.0                   # standoff clearance
    m &= np.hypot(a - 3.0, y + 24.0) > 1.25                    # arm-to-plate holes
    return m


root = root_planform(X, Y) & (Y < Y_ROOT)
seat = r_seat <= R_SEAT
hole = (r_seat < 2.5)
for k in range(4):
    a = np.pi / 4 + k * np.pi / 2
    hole |= np.hypot(X - 4.5 * np.cos(a), Y - YM - 4.5 * np.sin(a)) < 1.25
ring = seat & (r_seat >= R_RING_IN) & ~((Y < YM) & (ax_ < 6.75))   # 13 mm cable opening
design = (Y >= Y_ROOT) & (Y < YM) & ~seat & (ax_ <= 10.0)
design &= np.hypot(ax_ - 6.53, Y + 18.34) > 2.3
hcap = np.full(X.shape, HMAX)
hcap[(ax_ < 3.0) & (Y > 18.0)] = T_BASE                        # keep the cable path in front of the motor opening flat

# fixed heights outside the design domain
hfix = np.zeros(X.shape)
hfix[root] = T_BASE
hfix[seat & ~hole] = T_BASE
hfix[ring] = HMAX
active_col = root | (seat & ~hole) | design
# keep only columns connected over a face (columns that touch along an edge only would act as a hinge)
lab, nlab = ndimage.label(active_col)
big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
active_col &= lab == big
for _ in range(3):
    nb = (np.roll(active_col, 1, 0).astype(int) + np.roll(active_col, -1, 0) + np.roll(active_col, 1, 1) + np.roll(active_col, -1, 1))
    active_col &= nb >= 2
root &= active_col; seat &= active_col; ring &= active_col; design &= active_col
hfix[~active_col] = 0
dcols = np.flatnonzero(design.ravel())

# ---- elements (in active columns only) ----
I, J, K = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nzl), indexing='ij')
emask = active_col[:, :, None] & np.ones(nzl, bool)[None, None, :]
# fixed columns only up to their height, design columns up to HMAX / hcap
top_allowed = np.where(design, hcap, hfix)
emask &= (zb[None, None, :] < top_allowed[:, :, None] - 1e-9)
ei, ej, ek = I[emask], J[emask], K[emask]
ne = len(ei)
col_of_e = ei * ny + ej
is_design_e = design.ravel()[col_of_e]


def nid(i, j, k):
    return (i * (ny + 1) + j) * (nzl + 1) + k


corners = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
en = np.stack([nid(ei + a, ej + b, ek + c) for a, b, c in corners], axis=1)
used, inv = np.unique(en, return_inverse=True)
en = inv.reshape(en.shape)
nn = len(used)
ui = used // ((ny + 1) * (nzl + 1))
uj = (used // (nzl + 1)) % (ny + 1)
uk = used % (nzl + 1)
P = np.stack([xs[ui], ys[uj], uk * DZ], axis=1)
edof = np.stack([3 * en + d for d in range(3)], axis=2).reshape(ne, 24)
print(f'elements {ne}, nodes {nn}, DOF {3*nn}', flush=True)


def hex_ke(dx, dy, dz, nu):
    lam = nu / ((1 + nu) * (1 - 2 * nu)); mu = 0.5 / (1 + nu)
    D = np.zeros((6, 6)); D[:3, :3] = lam; D[np.arange(3), np.arange(3)] += 2 * mu
    D[3, 3] = D[4, 4] = D[5, 5] = mu
    sgn = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]])
    g = 1 / np.sqrt(3); ke = np.zeros((24, 24))
    for a in (-g, g):
        for b in (-g, g):
            for c in (-g, g):
                xi = np.array([a, b, c])
                dN = np.zeros((8, 3))
                for n in range(8):
                    s = sgn[n]; f = (1 + s * xi)
                    dN[n] = [s[0] * f[1] * f[2], s[1] * f[0] * f[2], s[2] * f[0] * f[1]]
                dN /= 8
                dN = dN / np.array([dx / 2, dy / 2, dz / 2])
                B = np.zeros((6, 24))
                for n in range(8):
                    bx, by, bz = dN[n]
                    B[0, 3*n] = bx; B[1, 3*n+1] = by; B[2, 3*n+2] = bz
                    B[3, 3*n] = by; B[3, 3*n+1] = bx
                    B[4, 3*n+1] = bz; B[4, 3*n+2] = by
                    B[5, 3*n] = bz; B[5, 3*n+2] = bx
                ke += B.T @ D @ B * (dx * dy * dz / 8)
    return ke


KE = hex_ke(DX, DY, DZ, NU)
iK = np.repeat(edof, 24, axis=1).ravel()
jK = np.tile(edof, (1, 24)).ravel()
keep = iK <= jK                                     # upper triangle
iKu, jKu = iK[keep], jK[keep]
keu = KE.ravel()

# ---- boundary conditions / loads ----
ndof = 3 * nn
clamp_n = np.flatnonzero((P[:, 2] < 1e-6) & (P[:, 1] <= -15.0 + 1e-6))
fixed = np.concatenate([3 * clamp_n, 3 * clamp_n + 1, 3 * clamp_n + 2])
free = np.setdiff1d(np.arange(ndof), fixed)
rr = np.hypot(P[:, 0], P[:, 1] - YM)
ln = np.flatnonzero((np.abs(P[:, 2] - T_BASE) < 1e-6) & (rr <= 7.0) & (rr >= 2.5))
F = np.zeros((ndof, 3))
F[3 * ln + 2, 0] = 5.0 / len(ln)
F[3 * ln + 0, 1] = 5.0 / len(ln)
xl = P[ln, 0]; Ix = np.sum(xl ** 2)
F[3 * ln + 2, 2] = 50.0 * xl / Ix

# ---- filter on the column heights ----
dc_ij = np.stack(np.unravel_index(dcols, (nx, ny)), 1)
rcell = int(np.ceil(RFIL / DX))
rows, cols, vals = [], [], []
lut = -np.ones(nx * ny, int); lut[dcols] = np.arange(len(dcols))
for di in range(-rcell, rcell + 1):
    for dj in range(-rcell, rcell + 1):
        w = RFIL - np.hypot(di * DX, dj * DY)
        if w <= 0:
            continue
        ii = dc_ij[:, 0] + di; jj = dc_ij[:, 1] + dj
        ok = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny)
        tgt = np.full(len(dcols), -1); tgt[ok] = lut[ii[ok] * ny + jj[ok]]
        ok2 = tgt >= 0
        rows.append(np.flatnonzero(ok2)); cols.append(tgt[ok2]); vals.append(np.full(ok2.sum(), w))
Hf = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(len(dcols),) * 2)
Hf = sp.diags(1 / np.asarray(Hf.sum(1)).ravel()) @ Hf

A_col = DX * DY
V_fixed = (hfix * A_col)[~design].sum()
Vd = V_TARGET - V_fixed
hcap_d = hcap.ravel()[dcols]
print(f'V_fixed {V_fixed:.0f} mm3, design budget {Vd:.0f} mm3 on {len(dcols)} columns', flush=True)

hd = np.minimum(np.full(len(dcols), Vd / (len(dcols) * A_col)), hcap_d)
d_of_e = np.where(is_design_e, lut[col_of_e], -1)
zb_e = zb[ek]


def densities(hphys):
    hcol = hfix.ravel().copy()
    hcol[dcols] = hphys
    he = hcol[col_of_e]
    rho = np.clip((he - zb_e) / DZ, 0.0, 1.0)
    drho = ((he - zb_e) > 0) & ((he - zb_e) < DZ) & is_design_e
    return rho, drho / DZ


hist = []
t0 = time.time()
for it in range(N_IT):
    p = 1.0 if it < 15 else (2.0 if it < 30 else 3.0)
    hphys = Hf @ hd
    rho, drho = densities(hphys)
    Ee = EMIN + rho ** p * (1 - EMIN)
    vals = (Ee[:, None] * keu[None, :]).ravel()[keep]
    Kup = sp.coo_matrix((vals, (iKu, jKu)), shape=(ndof, ndof)).tocsr()
    Kff = Kup[free][:, free]
    solver = pypardiso.PyPardisoSolver(mtype=2)
    solver.factorize(Kff)
    U = np.zeros((ndof, 3))
    U[free] = solver.solve(Kff, F[free])
    solver.free_memory(everything=True)
    C = np.einsum('ij,ij->j', F, U)
    if it == 0:
        C0 = C.copy()
    w = 1.0 / C0                                     # every load case normalised by its start compliance
    J = float(np.sum(w * C))
    dJ_drho = np.zeros(ne)
    for lc in range(3):
        ue = U[edof, lc]
        se = np.einsum('ij,jk,ik->i', ue, KE, ue)
        dJ_drho -= w[lc] * p * rho ** (p - 1) * (1 - EMIN) * se
    g_e = dJ_drho * drho
    dJ_dhphys = np.bincount(d_of_e[is_design_e], weights=g_e[is_design_e], minlength=len(dcols))
    dJ_dh = Hf.T @ dJ_dhphys
    dV_dh = Hf.T @ np.full(len(dcols), A_col)
    dJ_dh = np.minimum(dJ_dh, -1e-12)
    move = 0.6
    l1, l2 = 1e-12, 1e12
    while (l2 - l1) / (l1 + l2) > 1e-4:
        lm = np.sqrt(l1 * l2)
        hn = hd * np.sqrt(-dJ_dh / (lm * dV_dh))
        hn = np.clip(hn, np.maximum(1e-3, hd - move), np.minimum(hcap_d, hd + move))
        if (Hf @ hn).sum() * A_col > Vd:
            l1 = lm
        else:
            l2 = lm
    change = np.abs(hn - hd).max()
    hd = hn
    hist.append((it, p, J, *(C / C0)))
    print(f'it {it:3d} p {p:.0f} J {J:.4f}  Cv {C[0]/C0[0]:.3f} Cl {C[1]/C0[1]:.3f} Ct {C[2]/C0[2]:.3f}  dh {change:.3f}  {time.time()-t0:.0f}s', flush=True)
    if it % 10 == 9 or it == N_IT - 1:
        hgrid = hfix.copy().ravel(); hgrid[dcols] = Hf @ hd
        np.savez_compressed(OUT, h=hgrid.reshape(nx, ny), x=xc, y=yc, design=design, root=root, seat=seat,
                            ring=ring, hole=hole, hist=np.array(hist), C0=C0, Cfinal=C, V=V_TARGET)
print('done', flush=True)
