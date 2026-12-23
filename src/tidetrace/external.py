"""External literature screen. No calibration or quantitative validation."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.integrate import trapezoid

from .model import D, field
from .study import plt, ratios, save

SOURCE = Path("data/varela-1996.json")


def circles(meta):
    """Digitise only measured markers using the local height of the scanned axes."""
    x0, y0, top0 = meta["left_axis"]
    x1, y1, top1 = meta["right_axis"]
    rows = []
    for metal, points in meta["centres_xy"].items():
        for rank, (x, y) in enumerate(points, 1):
            zero = np.interp(x, [x0, x1], [y0, y1])
            top = np.interp(x, [x0, x1], [top0, top1])
            scale = 10 * meta["top_mA_cm2"] / (zero - top)
            rows.append(
                {
                    "source": f"{meta['doi']} Fig 3 {metal} circle {rank}",
                    "metal": metal,
                    "from_joint": rank,
                    "x_px": x,
                    "y_px": y,
                    "x_cm": (x - meta["joint_x"]) / meta["pixels_per_cm"],
                    "magnitude_A_m2": (zero - y) * scale,
                    "read_shift_A_m2": meta["reading_px"] * scale,
                }
            )
    return pd.DataFrame(rows)


def contrast(frame):
    j = frame.magnitude_A_m2.to_numpy()
    shift = frame.read_shift_A_m2.to_numpy()
    delta = j[:3].mean() - j[-3:].mean()
    margin = shift[:3].mean() + shift[-3:].mean()
    return {
        "mean_A_m2": j.mean(),
        "lower_A_m2": (j - shift).mean(),
        "upper_A_m2": (j + shift).mean(),
        "near_minus_far_A_m2": delta,
        "contrast_low": delta - margin,
        "contrast_high": delta + margin,
        "direction": "higher near joint"
        if delta > margin
        else "lower near joint"
        if delta < -margin
        else "unresolved",
    }


def band(x, j, start, end):
    points = np.r_[start, x[(x > start) & (x < end)], end]
    return trapezoid(np.interp(points, x, j), points) / (end - start)


def simulated(level):
    for k in (0.3, 1.0, 5.0):
        for ratio in ratios:
            stats, profiles, *_ = field(dict(D, k=k, ratio=ratio), level)
            for idx, (x, j, _) in enumerate(profiles):
                # CS ends at the gap, SS begins there. Convert to magnitudes.
                pos = (x - x[0]) / np.ptp(x)
                mag = np.abs(j)
                if idx == 0:
                    pos, mag = 1 - pos[::-1], mag[::-1]
                near = band(pos, mag, 0, 0.3)
                far = band(pos, mag, 0.7, 1)
                yield {
                    "side": ["CS", "SS"][idx],
                    "level": level,
                    "k_S_m": k,
                    "ratio": ratio,
                    "near_A_m2": near,
                    "far_A_m2": far,
                    "near_minus_far_A_m2": near - far,
                    "balance": stats["balance"],
                }


def screen():
    frame = circles(json.loads(SOURCE.read_text(encoding="utf8")))
    obs = pd.DataFrame(
        {name: contrast(group) for name, group in frame.groupby("metal")}
    ).T
    overlap = bool(obs.lower_A_m2.max() <= obs.upper_A_m2.min())
    sims = pd.DataFrame(list(simulated(2)) + list(simulated(4)))
    if not (sims.balance < 1e-6).all():
        raise ArithmeticError("Failed numerical balance")
    directory = Path("outputs/external")
    directory.mkdir(parents=True, exist_ok=True)
    frame.to_csv(directory / "circles.csv", index=False)
    obs.to_csv(directory / "observed.csv", index_label="metal")
    sims.to_csv(directory / "illustrative-fem.csv", index=False)
    decision = {
        "quantitative_validation": "withheld",
        "missing": [
            "section area weights",
            "matched conductivity",
            "verified kinetics over operating range",
            "comparable geometry",
        ],
        "equal_section_means_overlap": overlap,
        "profile_count": 1,
        "fitted_parameters": 0,
        "simulated_positive_contrasts": int((sims.near_minus_far_A_m2 > 0).sum()),
        "simulated_contrasts": len(sims),
        "observed_direction": obs.direction.to_dict(),
    }
    (directory / "decision.json").write_text(json.dumps(decision, indent=2))
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5), sharey=True)
    for ax, (name, g), colour in zip(
        axes, frame.groupby("metal"), ["#a34a22", "#007974"]
    ):
        ax.scatter(g.x_cm.abs(), g.magnitude_A_m2, color=colour)
        ax.set(
            xlabel="Distance from joint (cm)",
            title=f"{name} · {obs.loc[name, 'direction']}",
            ylim=(0, 0.52),
        )
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Current magnitude (A/m²)")
    fig.suptitle(
        "Measured circles · Varela et al. (1996), Fig. 3 · approximate readings"
    )
    save(fig, "external/profile")
    print(obs.to_string(), json.dumps(decision, indent=2), sep="\n")
    from .femgate import screen as fem_gate

    fem_gate()
