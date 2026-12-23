from time import perf_counter

import numpy as np
import pandas as pd
from skfem import Basis, ElementTriP1, MeshTri, asm, condense, solve
from skfem.models.poisson import laplace

from .model import D, field, uniform


def slab():
    mesh = MeshTri.init_tensor(np.linspace(0, 0.02, 11), np.linspace(0, 0.01, 6))
    b = Basis(mesh, ElementTriP1())
    x = mesh.p[0]
    ends = np.where((x == 0) | (x == 0.02))[0]
    u = solve(
        *condense(
            3 * asm(laplace, b), np.zeros(b.N), x=np.where(x == 0, 1.0, 0.0), D=ends
        )
    )
    flux = -3 * b.interpolate(u).grad
    return max(
        abs(u - (1 - x / 0.02)).max(), abs(flux[0] - 150).max(), abs(flux[1]).max()
    )


def verify():
    rows = []
    for n in (1, 2, 4):
        start = perf_counter()
        s = field(D, n)[0]
        rows.append(dict(level=n, seconds=perf_counter() - start, **s))
    df = pd.DataFrame(rows)
    df["relative_change"] = df.I_A.pct_change().abs()
    df.to_csv("outputs/verification.csv", index=False)
    results = {
        "fine_current_change": (df.relative_change.iloc[-1], 0.02),
        "max_balance": (df.balance.max(), 1e-6),
        "slab_max_error": (slab(), 1e-9),
        "equal_A": (abs(field(dict(D, ec=D["ea"]))[0]["I_A"]), 1e-12),
        "mirror_relative": (
            abs(field(D, mirror=True)[0]["I_A"] / rows[1]["I_A"] - 1),
            0.001,
        ),
        "conductive_relative": (
            abs(field(dict(D, k=10000))[0]["mean"] / uniform(D)["j"] - 1),
            0.001,
        ),
    }
    for t, E, j in [(1, -0.5, 0.1), (3, -0.45, 0.15)]:
        v = uniform(dict(D, ratio=t, ea=-0.6, ec=-0.4, ra=1, rc=1, width=0.1))
        results[f"hand_{t}"] = (
            max(abs(np.array(list(v.values())) - [E, E, j, -j / t, j * 0.001])),
            1e-13,
        )
    report = pd.DataFrame(
        [(key, x, t, x < t) for key, (x, t) in results.items()],
        columns=["check", "error", "limit", "passed"],
    )
    report.to_csv("outputs/checks.csv", index=False)
    print(report)
    if not report.passed.all():
        raise SystemExit("Verification failed")
