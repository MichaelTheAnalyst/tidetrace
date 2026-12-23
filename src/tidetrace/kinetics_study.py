"""Illustrative linear versus scan/limited kinetics. Not alloy data."""

import pandas as pd

from .kinetics import LinearLaw, OxygenLimitLaw, ScanLaw, linear_scan
from .model import D, field, field_laws
from .study import colours, plt, ratios, save


def laws_from_linear(c, limited=False, limit=0.33):
    cs_E, cs_j = linear_scan(c["ea"], c["ra"], c["ea"] - 0.20, c["ec"] + 0.05)
    ss_E, ss_j = linear_scan(c["ec"], c["rc"], c["ea"] - 0.20, c["ec"] + 0.05)
    laws = {"CS": ScanLaw(cs_E, cs_j), "SS": ScanLaw(ss_E, ss_j)}
    if limited:
        laws["SS"] = OxygenLimitLaw(laws["SS"], limit)
    return laws


def compare():
    rows = []
    for ratio in ratios:
        c = dict(D, ratio=ratio)
        linear = field(c)[0]
        scan = field_laws(c, laws_from_linear(c))[0]
        limited = field_laws(c, laws_from_linear(c, limited=True))[0]
        rows.append(
            {
                "ratio": ratio,
                "linear_A_m2": linear["mean"],
                "scan_A_m2": scan["mean"],
                "limited_A_m2": limited["mean"],
                "scan_minus_linear_A_m2": scan["mean"] - linear["mean"],
                "limited_minus_linear_A_m2": limited["mean"] - linear["mean"],
                "scan_balance": scan["balance"],
                "limited_balance": limited["balance"],
                "origin": "illustrative kinetics, not a measurement",
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv("outputs/kinetics.csv", index=False)
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.plot(frame.ratio, frame.linear_A_m2, "o-", color=colours[2], label="Linear")
    ax.plot(frame.ratio, frame.scan_A_m2, "s--", color=colours[1], label="Scan interpolation")
    ax.plot(
        frame.ratio,
        frame.limited_A_m2,
        "d-.",
        color=colours[0],
        label="Illustrative O2 cap 0.33 A/m²",
    )
    ax.set(
        xlabel="SS area / CS area",
        ylabel="Mean CS current (A/m²)",
        title="Illustrative kinetics · not experimental validation",
    )
    ax.set_xscale("log", base=2)
    ax.set_xticks(ratios, [f"{r:g}" for r in ratios])
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "kinetics")
    print(frame.to_string(index=False))
    return frame


def linear_laws(c=D):
    return {"CS": LinearLaw(c["ea"], c["ra"]), "SS": LinearLaw(c["ec"], c["rc"])}
