"""Linear elastic FEA of a drone arm (any of the iterations in models/).

Mesh: gmsh (OpenCASCADE STEP import), tetrahedra with a quadratic P2 basis in scikit-fem.
Boundary condition: underside of the clamp plate (z = 0, y <= -15) fully fixed.
Load surface: top of the motor seat (z = 3.2) within R 7 mm of the motor axis, force spread evenly.
Load cases: 5 N vertical (z), 5 N lateral (x), 50 N·mm torsion about the arm axis (y).
Units: mm, N, MPa.
Usage: python fea_arm.py <step> <name> <h_max_mm> <out.json> [fields.npz]
"""
import json
import sys
import time

import gmsh
import numpy as np
import pypardiso
import scipy.sparse as sp
from skfem import (Basis, ElementTetP2, ElementVector, FacetBasis, Functional,
                   LinearForm, MeshTet, asm)
from skfem.helpers import sym_grad, trace, eye
from skfem.models.elasticity import lame_parameters, linear_elasticity

E, NU = 2881.0, 0.35          # reference modulus; stiffness ratios do not depend on E (plot_fea.py rescales)
F, MT = 5.0, 50.0
Y_CLAMP, Z_TOP = -15.0, 3.2


def mesh_step(path, h):
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
    gmsh.model.occ.importShapes(path)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", h)
    gmsh.option.setNumber("Mesh.MeshSizeMin", max(h / 4, 0.3))   # do not over-resolve small edge fillets
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 16)
    for algo in (10, 1, 4):   # HXT, Delaunay, Frontal
        try:
            gmsh.option.setNumber("Mesh.Algorithm3D", algo)
            gmsh.model.mesh.generate(3)
            break
        except Exception:
            gmsh.model.mesh.clear()
            if algo == 10:
                gmsh.model.occ.healShapes()
                gmsh.model.occ.synchronize()
    else:
        raise RuntimeError('meshing failed')
    tags, coords, _ = gmsh.model.mesh.getNodes()
    p = coords.reshape(-1, 3).T
    idx = {t: i for i, t in enumerate(tags)}
    et, _, enodes = gmsh.model.mesh.getElements(3)
    tets = None
    for typ, nodes in zip(et, enodes):
        if typ == 4:
            tets = np.array([idx[n] for n in nodes]).reshape(-1, 4).T
    gmsh.finalize()
    used = np.unique(tets)
    remap = -np.ones(p.shape[1], dtype=int)
    remap[used] = np.arange(len(used))
    return MeshTet(p[:, used], remap[tets])


def main():
    step, name, h, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
    t0 = time.time()
    m = mesh_step(step, h)
    bb = [m.p[i].min() for i in range(3)] + [m.p[i].max() for i in range(3)]
    e = ElementVector(ElementTetP2())
    ib = Basis(m, e)
    lam, mu = lame_parameters(E, NU)
    K = asm(linear_elasticity(lam, mu), ib)

    tol = 1e-3
    clamp = m.facets_satisfying(lambda x: (np.abs(x[2]) < tol) & (x[1] <= Y_CLAMP + tol))
    # motor seat: Ø14 mm around the motor axis (inside the cooling slots, solid and identical on every arm)
    YM = 28.5 + np.sqrt(10.5**2 - 5.25**2)
    load = m.facets_satisfying(lambda x: (np.abs(x[2] - Z_TOP) < tol) & (x[0]**2 + (x[1] - YM)**2 <= 7.0**2))
    D = ib.get_dofs(clamp).all()
    fb = FacetBasis(m, e, facets=load)
    one = Functional(lambda w: 1.0 + 0.0 * w.x[0])
    A = asm(one, fb)
    xc = asm(Functional(lambda w: w.x[0]), fb) / A
    Ix = asm(Functional(lambda w: (w.x[0] - xc) ** 2), fb)

    @LinearForm
    def f_vert(v, w):
        return (F / A) * v[2]

    @LinearForm
    def f_lat(v, w):
        return (F / A) * v[0]

    @LinearForm
    def f_tors(v, w):
        return (MT / Ix) * (w.x[0] - xc) * v[2]

    t_asm = time.time()
    free = np.setdiff1d(np.arange(ib.N), D)
    Kff = K[free][:, free].tocsr()
    forms = (('vertical', f_vert), ('lateral', f_lat), ('torsion', f_tors))
    Fm = np.column_stack([asm(form, fb)[free] for _, form in forms])
    Kup = sp.triu(Kff, format='csr')          # symmetric positive definite -> upper triangle only
    pds = pypardiso.PyPardisoSolver(mtype=2)
    pds.factorize(Kup)
    Uf = pds.solve(Kup, Fm)                   # one factorisation, three load cases
    t_solve = time.time() - t_asm

    res = {'name': name, 'h_mm': h, 'nodes': int(m.p.shape[1]), 'tets': int(m.t.shape[1]), 'dofs': int(ib.N),
           'bbox_mm': [round(float(v), 3) for v in bb], 'clamp_facets': int(len(clamp)), 'load_facets': int(len(load)),
           'load_area_mm2': round(float(A), 2), 'volume_mm3': round(float(asm(Functional(lambda w: 1.0 + 0.0 * w.x[0]), Basis(m, ElementTetP2()))), 1)}

    def vm_field(u):
        uh = ib.interpolate(u)
        eps = sym_grad(uh)
        sig = 2 * mu * eps + lam * trace(eps) * eye(np.ones_like(eps[0, 0]), 3)
        s = sig
        vm = np.sqrt(0.5 * ((s[0, 0] - s[1, 1]) ** 2 + (s[1, 1] - s[2, 2]) ** 2 + (s[2, 2] - s[0, 0]) ** 2)
                     + 3 * (s[0, 1] ** 2 + s[1, 2] ** 2 + s[0, 2] ** 2))
        return vm, ib.global_coordinates().value

    fields = {}
    for k, (lc, form) in enumerate(forms):
        u = np.zeros(ib.N)
        u[free] = Uf[:, k]
        r = Kff @ u[free] - Fm[:, k]
        resid = [1.0, float(np.linalg.norm(r) / np.linalg.norm(Fm[:, k]))]
        uf = fb.interpolate(u)
        if lc == 'vertical':
            disp = asm(Functional(lambda w: w['u'][2]), fb, u=uf) / A
        elif lc == 'lateral':
            disp = asm(Functional(lambda w: w['u'][0]), fb, u=uf) / A
        else:
            disp = asm(Functional(lambda w: (w.x[0] - xc) * w['u'][2]), fb, u=uf) / Ix  # twist angle [rad]
        vm, X = vm_field(u)
        y = X[1]
        span = (y >= -13.0) & (y <= 25.0)
        root = (y >= -16.0) & (y < -13.0)
        def peaks(mask, n=4):
            idx = np.flatnonzero(mask.ravel())
            v = vm.ravel()[idx]
            top = idx[np.argsort(v)[::-1][:200]]
            out, seen = [], []
            for j in top:
                p = np.array([X[0].ravel()[j], X[1].ravel()[j], X[2].ravel()[j]])
                if all(np.linalg.norm(p - q) > 1.5 for q in seen):
                    seen.append(p); out.append([round(float(vm.ravel()[j]), 2)] + [round(float(c), 2) for c in p])
                if len(out) >= n: break
            return out
        res.setdefault('peaks', {})[lc] = {'span': peaks(span), 'root': peaks(root)}
        if len(sys.argv) > 5:   # keep the fields for the result images
            vm_el = vm.mean(axis=1)
            acc = np.zeros(m.p.shape[1]); cnt = np.zeros(m.p.shape[1])
            for i in range(4):
                np.add.at(acc, m.t[i], vm_el); np.add.at(cnt, m.t[i], 1)
            fields[lc + '_vm'] = acc / np.maximum(cnt, 1)
            fields[lc + '_u'] = u[ib.nodal_dofs]
        res[lc] = {'disp': float(disp), 'iters': len(resid), 'rel_res': float(resid[-1] / resid[0]),
                   'vm_span_max': float(vm[span].max()), 'vm_span_p995': float(np.percentile(vm[span], 99.5)),
                   'vm_root_max': float(vm[root].max()) if root.any() else None,
                   'vm_global_max': float(vm.max())}
    if len(sys.argv) > 5:
        np.savez_compressed(sys.argv[5], p=m.p, tris=m.facets[:, m.boundary_facets()], **fields)
    res['time_s'] = round(time.time() - t0, 1)
    res['solve_s'] = round(t_solve, 1)
    with open(out, 'w') as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res))


if __name__ == '__main__':
    main()
