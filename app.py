import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from tidetrace.brief import brief, copper, maps, navy, table, teal
from tidetrace.model import D, field
from tidetrace.synthetic import events, replay

st.set_page_config(page_title="TideTrace", layout="wide")
st.title("TideTrace")
st.caption("Offline research prototype   /   Galvanic coupling in NaCl   /   Model B1")
pages = ["Compare designs", "Physics", "Evidence", "Replay", "Engineering brief"]


def reset():
    st.session_state.update(
        mask=4.0, conductivity=1.0, step=1, page=pages[0], mesh=False
    )


st.sidebar.button("Reset offline example", on_click=reset, type="primary")
page = st.sidebar.radio("Workspace", pages, key="page")
st.sidebar.divider()
ratio = st.sidebar.selectbox(
    "Exposed SS / CS area", [0.25, 0.5, 1.0, 2.0, 4.0], index=4, key="mask"
)
k = st.sidebar.selectbox(
    "Conductivity (S/m)", [0.3, 1.0, 5.0], index=1, key="conductivity"
)
st.sidebar.caption(
    "Controls apply to designs, physics and brief. Evidence and synthetic replay use fixed cases."
)
st.sidebar.markdown("[Source record ↗](https://zenodo.org/records/20270506)")


@st.cache_data
def calculate(config):
    return field(config)


cases = [dict(D, k=k, ratio=r) for r in [1.0, ratio]]
try:
    results = [calculate(c) for c in cases]
except (ArithmeticError, ValueError, RuntimeError) as exc:
    st.error(f"Solver stopped. Check geometry and inputs. {exc}")
    st.stop()
metrics = table(cases, results)
s = results[1][0]
st.header(page)
if page in pages[:2]:
    st.write(
        f"Equal areas on the left · {ratio:g}× exposed stainless steel on the right. Both use {k:g} S/m, the same tank, gap, carbon steel and illustrative kinetics."
    )
    if page == pages[0]:
        for col, key in zip(
            st.columns(3), ["Current µA", "Equivalent µm", "Strip A/m²"]
        ):
            a, b = metrics[key]
            col.metric(key, f"{b:.3f}", f"{b - a:+.3f} vs equal", delta_color="off")
    mesh = page == pages[1] and st.checkbox("Show triangular mesh", key="mesh")
    st.pyplot(maps(cases, results, mesh))
    st.caption(
        "Shared voltage scale · arrows show ionic current direction only · grey marks insulation · CS carbon steel · SS stainless steel"
    )
    st.dataframe(metrics.round(5), hide_index=True)
    fig = go.Figure()
    for colour, label, (stats, profiles, *_) in zip(
        [navy, copper], ["Equal", "Selected"], results
    ):
        x, j, _ = profiles[0]
        for y, name, dash in [
            (j, "FEM", "solid"),
            ([stats["uniform"]] * len(x), "uniform", "dash"),
        ]:
            fig.add_scatter(
                x=x * 1000,
                y=y,
                name=f"{label} · {name}",
                mode="lines",
                line={"color": colour, "dash": dash},
            )
    fig.add_vrect(
        x0=(D["anode"] - D["strip"]) * 1000,
        x1=D["anode"] * 1000,
        fillcolor=teal,
        opacity=0.1,
        line_width=0,
    )
    fig.update_layout(
        xaxis_title="Along CS towards gap (mm)",
        yaxis_title="Net current (A/m²)",
        height=330,
        margin={"t": 20},
    )
    st.plotly_chart(fig)
    st.write(
        f"Shading marks the last {D['strip'] * 1000:g} mm. Uniform theory gives one average. The field resolves the shorter ionic path near the gap. Equivalent penetration over {D['days']:g} day(s) assumes positive net current dissolves iron. It excludes background loss and cannot predict pits."
    )
    if page == pages[1]:
        st.latex(r"\mathbf i=-\kappa\nabla\phi,\quad j_k=(-\phi-E_{corr,k})/R_{p,k}")
        st.write(
            f"One metal potential fixed at zero. Positive current enters solution. Integrated currents {s['I_A'] * 1e6:.5f} and {s['Ic_A'] * 1e6:.5f} µA. Scaled imbalance {s['balance']:.2e} against 1e−6."
        )
        st.json(cases[1])
elif page == "Evidence":
    st.warning(
        "Physical validation withheld. The workbook reports signed Depth without a spatial definition or unit. Net galvanic-equivalent penetration is a different quantity."
    )
    st.markdown(
        "[Katona et al. (2026)](https://doi.org/10.1016/j.corsci.2026.113938) · [Ryan Katona, Zenodo v1, CC BY 4.0](https://doi.org/10.5281/zenodo.20270506)"
    )
    st.subheader("Numerical verification · equal areas")
    for file in ["verification", "checks"]:
        if Path(f"outputs/{file}.csv").exists():
            st.dataframe(pd.read_csv(f"outputs/{file}.csv"), hide_index=True)
        else:
            st.info("Run python -m tidetrace verify")
    st.caption(
        "I_A and Ic_A in A. Mean, strip and peak in A/m². Check the final relative change against 0.02."
    )
    st.subheader("Independent current profile · trend check only")
    st.markdown(
        "[Varela et al., Figure 3](https://doi.org/10.2495/BT960351) · "
        "SS400 / SUS304 · 3.5 wt% NaCl · 50 °C · 24 h. "
        "The circles are measurements. The authors’ numerical squares were excluded."
    )
    external = Path("outputs/external")
    if all(
        (external / file).is_file()
        for file in ["profile.png", "observed.csv", "illustrative-fem.csv"]
    ):
        st.image(str(external / "profile.png"))
        st.write(
            "Compare the three nearest and three furthest readings on each side. "
            "Only the carbon-steel contrast survives the ±20 pixel reading check. "
            "The sides cannot be balanced assuming equal active sections. "
            "Section areas and matched conductivity are missing, so there is no absolute error score."
        )
        st.dataframe(pd.read_csv(external / "observed.csv"), hide_index=True)
        with st.expander("Illustrative FEM bands · separate geometry"):
            st.write(
                "Near and far bands each cover 30% of the respective active length. "
                "Densities in A/m². Two mesh levels per scenario. These are not predictions for the published apparatus."
            )
            st.dataframe(
                pd.read_csv(external / "illustrative-fem.csv"), hide_index=True
            )
    else:
        st.info("Run python -m tidetrace study --external")
    gate = Path("outputs/external/fem-gate.json")
    if gate.is_file():
        decision = json.loads(gate.read_text(encoding="utf8"))
        st.subheader("Finite-element validation gate")
        st.write(
            "Public carbon-steel / stainless-steel NaCl candidates screened: "
            f"{decision['candidates']}. Passed: {decision['passed']}. "
            "Quantitative FEM validation remains withheld. "
            "Chen and Ren (2017) reported couple currents, but the stainless "
            "polarisation scans do not cover the mixed potential, and the cell "
            "geometry is incomplete."
        )
        cover = Path("outputs/external/chen-coverage.csv")
        if cover.is_file():
            st.dataframe(pd.read_csv(cover), hide_index=True)
    st.subheader("Illustrative kinetics comparison")
    kinetics = Path("outputs/kinetics.csv")
    if kinetics.is_file() and Path("outputs/kinetics.png").is_file():
        st.image("outputs/kinetics.png")
        st.write(
            "Scan interpolation recovers the linear baseline when the scan is the linear law. "
            "The oxygen cap is illustrative. It is not a CS1018/304L measurement."
        )
        st.dataframe(pd.read_csv(kinetics), hide_index=True)
    else:
        st.info("Run python -m tidetrace study --kinetics")
    st.subheader("Laboratory coupon study")
    lab = Path("outputs/lab/decision.json")
    if lab.is_file():
        decision = json.loads(lab.read_text(encoding="utf8"))
        oxygen = decision.get("oxygen_limit", "withheld: raw stainless scans required")
        limit = decision.get("i_L_A_m2")
        limit_text = (
            f" Measured i_L = {limit:.3f} A/m²."
            if isinstance(limit, (int, float))
            else ""
        )
        st.write(
            "Laboratory ingest decision: "
            f"{decision['validation']}. Accepted rows: {decision['accepted']}. "
            f"Scored rows: {decision['scored']}. Oxygen limit: {oxygen}.{limit_text}"
        )
        comparison = Path("outputs/lab/comparison.csv")
        if comparison.is_file():
            st.dataframe(pd.read_csv(comparison), hide_index=True)
        replicates = Path("outputs/lab/replicates.csv")
        if replicates.is_file():
            st.write(
                "Scan-replicate spread is an input envelope from repeated polarisation curves. "
                "It is not a confidence interval."
            )
            st.dataframe(pd.read_csv(replicates), hide_index=True)
    else:
        st.info(
            "No laboratory couple currents are loaded. Copy data/lab/templates into "
            "data/lab/incoming, fill them from the laboratory record, then run "
            "python -m tidetrace study --lab. Missing files are not replaced with synthetic readings."
        )
    st.subheader("Measured endpoints · empirical comparison only")
    if all(
        Path("outputs/" + n).exists()
        for n in [
            "endpoints.csv",
            "empirical.png",
            "empirical-test.csv",
            "empirical-scores.csv",
        ]
    ):
        st.write(
            "One reground pair, 7 / 12.1 mm, 0.1 M. Fit one slope to I7 and test I8–I10. Repeat uses the initial value unchanged. Signed errors are forecast minus measured in native Depth units."
        )
        st.image("outputs/empirical.png")
        for f in ["empirical-scores", "empirical-test", "endpoints"]:
            st.dataframe(pd.read_csv(f"outputs/{f}.csv"), hide_index=True)
    else:
        st.info(
            "Run python -m tidetrace fetch then python -m tidetrace study --measured"
        )
elif page == "Replay":
    st.write(
        "Synthetic sensor SYN-01 · equal areas · default conductivity · cumulative equivalent loss. Each accepted value sets the next rate to measured loss divided by elapsed time."
    )

    def advance():
        st.session_state.step += 1

    def restart():
        st.session_state.step = 1

    count = st.session_state.get("step", 1)
    a, b = st.columns(2)
    a.button("Next reading", on_click=advance, disabled=count == len(events))
    b.button("Restart replay", on_click=restart)
    st.progress(count / len(events), text=f"Event {count} of {len(events)}")
    log = replay(events[:count])
    row = log.iloc[-1]
    if row.quality != "accepted":
        st.warning(row.quality + " · no missing measurements inserted")
    valid = log.dropna(subset=["observed_um"])
    st.write(
        f"Last accepted {row.last_um:.2f} µm at day {row.last_day:g}. Rate multiplier {row.gain_before:.3f} → {row.gain_after:.3f}."
    )
    if len(valid) > 1:
        st.write(
            "Last accepted forecast improved over fixed."
            if valid.iloc[-1].improved
            else "Last accepted forecast did not improve over fixed."
        )
    chart = go.Figure()
    for key, colour in zip(
        ["fixed_um", "forecast_um", "observed_um"], [navy, copper, teal]
    ):
        chart.add_scatter(
            x=valid.day,
            y=valid[key],
            name=key,
            mode="lines+markers",
            line_color=colour,
            error_y={"type": "percent", "value": 20} if key == "forecast_um" else None,
        )
    chart.update_layout(xaxis_title="Day", yaxis_title="Equivalent µm")
    st.plotly_chart(chart)
    st.caption(
        "Bars are assumed ±20% rate scenarios. Observations have no assigned error bars. All forecasts precede updates. Invalid rows show hypothetical forecasts only."
    )
    st.dataframe(log, hide_index=True)
else:
    st.dataframe(metrics, hide_index=True)
    st.write(
        "Illustrative scenarios only. Check short-circuit currents with replicate laboratory coupons before interpreting loss."
    )
    if st.button("Generate brief", type="primary"):
        html, csv = brief(cases, results)
        st.download_button(
            "Download HTML", html, "TideTrace.html", "text/html", on_click="ignore"
        )
        st.download_button(
            "Download CSV", csv, "TideTrace.csv", "text/csv", on_click="ignore"
        )
