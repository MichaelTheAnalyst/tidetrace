import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .data import book, checked, load_workbook, raw, retry
from .model import D, field

ratios = [0.25, 0.5, 1.0, 2.0, 4.0]
colours = ["#a34a22", "#007974", "#142e49"]


def save(fig, name):
    fig.tight_layout()
    fig.savefig("outputs/" + name + ".png", dpi=140, bbox_inches="tight")
    plt.close(fig)


def scenario(c):
    s = field(c)[0]
    inputs = c.copy()
    inputs["strip_m"] = inputs.pop("strip")
    return dict(**inputs, **s, concentration=s["strip"] / s["mean"])


def offline():
    df = pd.DataFrame(
        [scenario(dict(D, k=k, ratio=r)) for k in (0.3, 1, 5) for r in ratios]
    )
    df.to_csv("outputs/scenarios.csv", index=False)
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.6))
    for (k, part), colour in zip(df.groupby("k"), colours):
        for ax, col in [(a, "mean"), (b, "concentration")]:
            ax.plot(part.ratio, part[col], "o-", label=f"{k:g} S/m", color=colour)
    a.plot(part.ratio, part.uniform, "k--", label="Uniform")
    b.axhline(1, color="k", ls="--")
    for ax, title in [(a, "Mean CS current (A/m²)"), (b, "Junction strip / mean")]:
        ax.set_xscale("log", base=2)
        ax.set(xlabel="SS area / CS area", title=title)
        ax.set_xticks(ratios, [f"{r:g}" for r in ratios])
        ax.spines[["right", "top"]].set_visible(False)
    a.legend()
    save(fig, "scenarios")
    rows = []
    for keys in [("ra", "rc"), ("k",), ("ratio",)]:
        for f in [0.5, 2]:
            rows.append(
                dict(
                    varied="+".join(keys),
                    factor=f,
                    **scenario(D | {key: D[key] * f for key in keys}),
                )
            )
    sensitivity = pd.DataFrame(rows)
    sensitivity.to_csv("outputs/sensitivity.csv", index=False)
    print(df[["ratio", "k", "uniform", "mean", "strip", "concentration"]])
    print(sensitivity[["varied", "factor", "mean"]])


def measured():
    path = raw / book
    if not path.is_file():
        raise SystemExit(retry)
    checked(book, path.read_bytes())
    sheet = load_workbook(path, data_only=True)["Sheet1"]
    split = json.loads(Path("experiments/split.json").read_text())
    rows = []
    for group in "BEHKN":
        material, a, b, salt = [sheet[group + str(i)].value for i in range(1, 5)]
        for t in sheet[group][6:]:
            d = t.offset(column=1)
            if t.value is None and d.value is None:
                continue
            role = next(
                key
                for key, refs in split.items()
                if d.coordinate in refs or d.column_letter in refs
            )
            rows.append(
                {
                    "condition": group,
                    "material": material,
                    "anode_mm": a,
                    "cathode_mm": b,
                    "NaCl_M": salt,
                    "day": t.value,
                    "depth": d.value,
                    "source": f"Sheet1!{t.coordinate}:{d.coordinate}",
                    "role": role,
                }
            )
    data = pd.DataFrame(rows)
    data.to_csv("outputs/endpoints.csv", index=False)
    first = data.query("role=='calibration'").iloc[0]
    slope = first.depth / first.day
    Path("outputs/empirical-fit.json").write_text(
        json.dumps({"source": first.source, "depth_per_day": slope})
    )
    test = data.query("role=='test'").copy()
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 3.8))
    metrics = []
    for col, pred, colour in [
        ("repeat", first.depth, colours[0]),
        ("linear", slope * test.day, colours[1]),
    ]:
        test[col] = pred
        err = test[col] - test.depth
        test[col + "_error"] = err
        test[col + "_absolute"] = err.abs()
        metrics.append({"method": col, "bias": err.mean(), "MAE": err.abs().mean()})
        a.scatter(test.depth, test[col], label=col, color=colour)
        b.scatter(test.day, err, color=colour)
    a.axline((0, 0), slope=1, color="grey", ls="--")
    a.set(
        xlabel="Observed Depth", ylabel="Predicted Depth", xlim=(-21, 0), ylim=(-21, 0)
    )
    a.legend()
    b.axhline(0, color="grey", ls="--")
    b.set(xlabel="Exposure (days)", ylabel="Prediction − observation")
    fig.suptitle("Empirical only  /  H:I  /  native Depth units")
    save(fig, "empirical")
    test.to_csv("outputs/empirical-test.csv", index=False)
    scores = pd.DataFrame(metrics)
    scores.to_csv("outputs/empirical-scores.csv", index=False)
    print(test.to_string(index=False), scores)
