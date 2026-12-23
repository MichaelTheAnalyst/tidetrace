"""Invented cumulative sensor values only."""

import numpy as np
import pandas as pd

from .model import D, field

events = [
    (1, 3.1, "µm"),
    (1, 3.1, "µm"),
    (0.5, 2, "µm"),
    (2, 4, "mg"),
    (2, None, "µm"),
    (3, 9.5, "µm"),
    (4, 15.3, "µm"),
]


def replay(items=events):
    base = field(dict(D, days=1))[0]["loss_um"]
    last = 0
    seen = set()
    reading = None
    gain = 1
    rows = []
    for t, z, u in items:
        fixed = t * base
        prior = gain * fixed
        row = {
            "specimen": "SYN-01",
            "model": "B1",
            "ratio": D["ratio"],
            "CS_m": D["anode"],
            "width_m": D["width"],
            "day": t,
            "raw": z,
            "unit": u,
            "fixed_um": fixed,
            "forecast_um": prior,
            "low_um": 0.8 * prior,
            "high_um": 1.2 * prior,
            "gain_before": gain,
        }
        if t in seen:
            status = "duplicate"
        elif t <= last or not np.isfinite(t):
            status = "stale"
        elif u != "µm":
            status = "incompatible unit"
        elif z is None or not np.isfinite(z) or z < 0:
            status = "missing or invalid"
        elif reading is not None and z < reading:
            status = "decreasing cumulative loss"
        else:
            status = "gap then accepted" if t - last > 1 else "accepted"
            gain = z / fixed
            last = t
            reading = z
            seen.add(t)
            row.update(
                observed_um=z,
                fixed_error=fixed - z,
                updated_error=prior - z,
                improved=abs(prior - z) < abs(fixed - z),
            )
        rows.append(
            dict(**row, quality=status, last_day=last, last_um=reading, gain_after=gain)
        )
    return pd.DataFrame(rows)
