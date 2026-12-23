import base64
import hashlib
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from .model import D, field

navy = "#102433"
teal = "#1A7A72"
copper = "#B85A32"
paper = "#F3EEE4"


def maps(cases, solutions, mesh_on=False):
    fig = Figure(figsize=(11, 3.2), layout="constrained", facecolor=paper)
    axes = fig.subplots(1, len(cases), squeeze=False)[0]
    low = min(s[3].min() for s in solutions)
    high = max(s[3].max() for s in solutions)
    for ax, c, (_, profiles, m, p, current) in zip(axes, cases, solutions):
        x, y = m.p * 1000
        pc = ax.tripcolor(
            x, y, m.t.T, p, shading="gouraud", cmap="viridis", vmin=low, vmax=high
        )
        if mesh_on:
            ax.triplot(x, y, m.t.T, lw=0.25, color="white", alpha=0.45)
        centres = m.p[:, m.t].mean(axis=1) * 1000
        gx, gy = np.meshgrid(
            np.linspace(1, x.max() - 1, 18), np.linspace(0.9, y.max() - 0.9, 4)
        )
        sel = [
            np.argmin((centres[0] - u) ** 2 + (centres[1] - v) ** 2)
            for u, v in zip(gx.flat, gy.flat)
        ]
        arrows = current[:, sel]
        arrows = arrows / np.maximum(np.linalg.norm(arrows, axis=0), 1e-14)
        ax.quiver(
            *centres[:, sel],
            *arrows,
            angles="xy",
            scale_units="xy",
            scale=0.66,
            width=0.004,
            color="white",
            edgecolors=navy,
            linewidth=0.25,
            pivot="middle",
        )
        ax.plot([0, x.max()], [-0.5, -0.5], lw=5, color="#b7c2ca")
        for (pos, _, _), colour, name in zip(profiles, [copper, teal], ["CS", "SS"]):
            ends = pos[[0, -1]] * 1000
            ax.plot(ends, [-0.5, -0.5], lw=5, color=colour, solid_capstyle="butt")
            ax.text(
                ends.mean(),
                -1.5,
                name,
                ha="center",
                va="top",
                color=colour,
                weight="bold",
            )
        ax.set(
            xlim=(0, x.max()),
            ylim=(-4, y.max()),
            xlabel="Position (mm)",
            ylabel="Height (mm)",
            yticks=[0, y.max() / 2, y.max()],
            title=f"SS / CS   {c['ratio']:g}×",
        )
        ax.set_aspect("equal")
        ax.set_facecolor(paper)
        ax.spines[:].set_visible(False)
    fig.colorbar(pc, ax=axes.tolist(), label="Solution potential (V)", shrink=0.72)
    return fig


def table(cases, solutions):
    return pd.DataFrame(
        [
            {
                "SS / CS": c["ratio"],
                "Uniform A/m²": s["uniform"],
                "FEM A/m²": s["mean"],
                "Current µA": s["I_A"] * 1e6,
                "Strip A/m²": s["strip"],
                "Strip / mean": s["strip"] / s["mean"],
                "Equivalent µm": s["loss_um"],
            }
            for c, (s, *_) in zip(cases, solutions)
        ]
    )


def brief(cases, solutions):
    ident = (
        "B1-"
        + hashlib.sha256(json.dumps(cases, sort_keys=True).encode()).hexdigest()[:10]
    )
    frame = table(cases, solutions)
    assumptions = "Stationary linear polarisation, common short, fixed solution conductivity. Positive CS net current approximates extra dissolution."
    status = "Numerical model only. No experimental validation of loss."
    limits = "No film, transport, background corrosion or evolving surface. No safety or lifetime inference."
    next_step = "Measure short-circuit current and isolated controls with replicated masks and matched profilometry."
    image = io.BytesIO()
    maps(cases, solutions).savefig(image, format="png", dpi=140)
    blob = base64.b64encode(image.getvalue()).decode()
    html = f"""<!doctype html><meta charset="utf-8"><title>TideTrace {ident}</title>
    <style>body{{max-width:980px;margin:3em auto;font:17px/1.55 system-ui;color:{navy}}}th,td{{padding:.45em}}th{{background:{teal};color:white}}img{{width:100%}}</style>
    <h1>TideTrace · {ident}</h1><strong>Offline research prototype · {status}</strong>
    <p>{assumptions}</p>{frame.round(5).to_html(index=False, border=0)}
    <img alt="Solution potential and normalised ionic current directions" src="data:image/png;base64,{blob}">
    <p>Arrows indicate direction only. Grey marks insulation. Strip is the gap-facing end of CS.</p>
    <h2>Limits</h2>{limits}<h2>Next experiment</h2>{next_step}<h2>Model inputs in SI except days and dimensionless ratio, n and eta</h2>{pd.DataFrame(cases).T.to_html(header=False, border=0)}"""
    csv = (
        frame.join(pd.DataFrame(cases))
        .assign(
            case_id=ident,
            assumptions=assumptions,
            validation=status,
            limits=limits,
            next_experiment=next_step,
            figure="Potential map in matching HTML",
        )
        .to_csv(index=False)
    )
    return html, csv


def export():
    cases = [D, dict(D, ratio=4)]
    html, csv = brief(cases, [field(c) for c in cases])
    for ext, content in [("html", html), ("csv", csv)]:
        Path("outputs/brief." + ext).write_text(content, encoding="utf-8-sig")
    print("Wrote outputs/brief.html and brief.csv")
