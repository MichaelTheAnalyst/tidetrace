import itertools
import json
from pathlib import Path

import numpy as np
from scipy.integrate import trapezoid
from scipy.optimize import brentq
from scipy.sparse import diags
from skfem import Basis, ElementTriP1, FacetBasis, MeshTri, asm, solve
from skfem.models.poisson import laplace, mass, unit_load

D = json.loads(Path("configs/default.json").read_text())


def check(c):
    if c.get("reference") not in {"common illustrative", "common laboratory"}:
        raise ValueError("Convert both potentials to the common reference first")
    for key in D.keys() - {"reference"}:
        if not np.isfinite(c[key]) or (key not in ("ea", "ec") and c[key] <= 0):
            raise ValueError(key)
    if (
        c["eta"] > 1
        or int(c["n"]) != c["n"]
        or c["ea"] > c["ec"]
        or c["strip"] > c["anode"]
        or c["anode"] * (1 + c["ratio"]) + c["gap"] > c["length"] + 1e-14
    ):
        raise ValueError("Check polarities, efficiency, valence and masks")


def uniform(c):
    check(c)
    a = c["anode"] * c["width"]
    r, s, e, f, t = [c[x] for x in ("ra", "rc", "ea", "ec", "ratio")]
    E = (e / r + t * f / s) / (1 / r + t / s)
    root = brentq(lambda v: (v - e) / r + t * (v - f) / s, e, f)
    j = (E - e) / r
    return {"E": E, "root": root, "j": j, "jc": (E - f) / s, "I": a * j}


def microamps(j):
    return j * 100


def loss(c, t, j):
    if np.any(np.diff(t) <= 0):
        raise ValueError("Require increasing seconds")
    return (
        1e6
        * c["eta"]
        * c["M"]
        * trapezoid(np.maximum(j, 0), t)
        / (c["n"] * c["F"] * c["rho"])
    )


def field(c=D, level=2, mirror=False):
    check(c)
    L, H, a, w, k = [c[x] for x in ("length", "height", "anode", "width", "k")]
    b = a + c["gap"]
    end = min(L, b + a * c["ratio"])
    left = a - c["strip"]
    cuts = sorted({0, left, a, b, end, L})

    def grid(u, v):
        return np.linspace(u, v, int(np.ceil((v - u) * 1000 - 1e-10)) * level + 1)

    x = np.unique(np.concatenate([grid(u, v) for u, v in itertools.pairwise(cuts)]))
    y = grid(0, H)
    X = lambda p: L - p if mirror else p
    mesh = MeshTri.init_tensor(np.sort(X(x)), y).with_boundaries(
        {
            "CS": lambda p: (p[1] == 0) & (X(p[0]) < a),
            "SS": lambda p: (p[1] == 0) & (X(p[0]) > b) & (X(p[0]) < end),
        }
    )
    el = ElementTriP1()
    space = Basis(mesh, el)
    A = k * asm(laplace, space)
    rhs = np.zeros(space.N)
    edges = []
    for name, e, r in [("CS", c["ea"], c["ra"]), ("SS", c["ec"], c["rc"])]:
        fb = FacetBasis(mesh, el, facets=name)
        A += asm(mass, fb) / r
        rhs -= e * asm(unit_load, fb) / r
        ids = np.unique(mesh.facets[:, mesh.boundaries[name]])
        edges.append((ids[np.argsort(X(mesh.p[0, ids]))], e, r))
    phi = solve(A, rhs)
    profiles = []
    for ids, e, r in edges:
        pos = X(mesh.p[0, ids])
        j = (-phi[ids] - e) / r
        profiles.append((pos, j, w * trapezoid(j, pos)))
    u, j, I = profiles[0]
    v, _, Ic = profiles[1]
    if not np.allclose(
        [np.ptp(u), np.ptp(v)], [a, a * c["ratio"]], atol=1e-13, rtol=1e-12
    ):
        raise ValueError("Unresolved mask")
    sel = u >= left - 1e-14
    strip = trapezoid(j[sel], u[sel]) / c["strip"]
    mean = I / (w * np.ptp(u))
    balance = abs(I + Ic) / max(abs(I), abs(Ic), 1e-8)
    if not balance < 1e-6:
        raise ArithmeticError(f"Current imbalance {balance:g}")
    stats = {
        "elements": mesh.nelements,
        "I_A": I,
        "Ic_A": Ic,
        "mean": mean,
        "strip": strip,
        "peak": j.max(),
        "balance": balance,
        "loss_um": loss(c, [0, c["days"] * 86400], [mean, mean]),
        "uniform": uniform(c)["j"],
        "CS_m": np.ptp(u),
        "SS_m": np.ptp(v),
    }
    return stats, profiles, mesh, phi, -k * space.interpolate(phi).grad.mean(axis=2)


def field_laws(c, laws, level=2, start=None):
    """Finite-element solve with tabulated or limited boundary laws."""
    check(c)
    L, H, a, w, k = [c[x] for x in ("length", "height", "anode", "width", "k")]
    b = a + c["gap"]
    end = min(L, b + a * c["ratio"])
    left = a - c["strip"]
    cuts = sorted({0, left, a, b, end, L})

    def grid(u, v):
        return np.linspace(u, v, int(np.ceil((v - u) * 1000 - 1e-10)) * level + 1)

    x = np.unique(np.concatenate([grid(u, v) for u, v in itertools.pairwise(cuts)]))
    y = grid(0, H)
    mesh = MeshTri.init_tensor(x, y).with_boundaries(
        {
            "CS": lambda p: (p[1] == 0) & (p[0] < a),
            "SS": lambda p: (p[1] == 0) & (p[0] > b) & (p[0] < end),
        }
    )
    el = ElementTriP1()
    space = Basis(mesh, el)
    stiffness = k * asm(laplace, space)
    bases = {name: FacetBasis(mesh, el, facets=name) for name in ("CS", "SS")}
    masses = {name: asm(mass, fb) for name, fb in bases.items()}
    ids = {
        name: np.unique(mesh.facets[:, mesh.boundaries[name]]) for name in ("CS", "SS")
    }
    phi = field(c, level)[3] if start is None else np.array(start, float)
    residual = np.inf
    for _ in range(25):
        current = np.zeros(space.N)
        slope = np.zeros(space.N)
        for name, law in laws.items():
            electrode = -phi[ids[name]]
            current[ids[name]] = law.value(electrode)
            slope[ids[name]] = law.slope(electrode)
        reaction = masses["CS"] @ current + masses["SS"] @ current
        residual_vec = stiffness @ phi - reaction
        residual = float(np.linalg.norm(residual_vec))
        if residual < 1e-10:
            break
        jacobian = stiffness + (masses["CS"] + masses["SS"]) @ diags(slope)
        phi = phi - solve(jacobian, residual_vec)
    else:
        raise ArithmeticError(f"Nonlinear residual {residual:g}")
    current = np.zeros(space.N)
    for name, law in laws.items():
        current[ids[name]] = law.value(-phi[ids[name]])
    profiles = []
    for name in ("CS", "SS"):
        order = ids[name][np.argsort(mesh.p[0, ids[name]])]
        pos = mesh.p[0, order]
        j = current[order]
        profiles.append((pos, j, w * trapezoid(j, pos)))
    u, j, I = profiles[0]
    v, _, Ic = profiles[1]
    sel = u >= left - 1e-14
    strip = trapezoid(j[sel], u[sel]) / c["strip"]
    mean = I / (w * np.ptp(u))
    balance = abs(I + Ic) / max(abs(I), abs(Ic), 1e-8)
    if not balance < 1e-6:
        raise ArithmeticError(f"Current imbalance {balance:g}")
    stats = {
        "elements": mesh.nelements,
        "I_A": I,
        "Ic_A": Ic,
        "mean": mean,
        "strip": strip,
        "peak": float(np.max(j)),
        "balance": balance,
        "residual": residual,
        "loss_um": loss(c, [0, c["days"] * 86400], [mean, mean]),
        "CS_m": np.ptp(u),
        "SS_m": np.ptp(v),
    }
    return stats, profiles, mesh, phi, -k * space.interpolate(phi).grad.mean(axis=2)
