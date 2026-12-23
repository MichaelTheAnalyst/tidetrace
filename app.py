import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from tidetrace.brief import brief, copper, maps, navy, paper, table, teal
from tidetrace.model import D, field
from tidetrace.synthetic import events, replay

st.set_page_config(page_title="TideTrace", layout="wide")
pages = ["Compare designs", "Physics", "Evidence", "Replay", "Engineering brief"]
INK = "#102433"
TIDE = "#0C3340"
BRINE = "#1A7A72"
ANODE = "#B85A32"
AMBER = "#B5812E"
CARD = "#FFFCF6"


def apply_style():
    st.markdown(
        f"""
        <style>
        .stApp {{
            background:
                radial-gradient(1200px 420px at 12% -10%, rgba(26,122,114,0.16), transparent 55%),
                radial-gradient(900px 380px at 100% 0%, rgba(184,90,50,0.10), transparent 50%),
                {paper};
            color: {INK};
        }}
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {TIDE} 0%, #0A2832 100%);
            border-right: 1px solid rgba(255,255,255,0.06);
        }}
        [data-testid="stSidebar"] * {{
            color: #E7F0EE !important;
        }}
        [data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] a {{
            color: #C5D8D4 !important;
        }}
        [data-testid="stHeader"] {{
            background: transparent;
        }}
        .tt-hero {{
            background: linear-gradient(135deg, {TIDE} 0%, #164E58 58%, #1A3A32 100%);
            color: #F4F0E6;
            border-radius: 18px;
            padding: 1.15rem 1.35rem 1.05rem;
            margin: 0 0 1.1rem 0;
            box-shadow: 0 16px 40px rgba(12, 51, 64, 0.18);
        }}
        .tt-kicker {{
            letter-spacing: 0.16em;
            text-transform: uppercase;
            font-size: 0.72rem;
            color: #9FCDC6;
            margin-bottom: 0.25rem;
        }}
        .tt-hero h1 {{
            font-family: Georgia, "Times New Roman", serif;
            font-size: 2.35rem;
            margin: 0;
            color: #F7F1E6;
        }}
        .tt-hero p {{
            margin: 0.35rem 0 0 0;
            color: #D5E4E1;
        }}
        .tt-chip {{
            display: inline-block;
            margin: 0.7rem 0.4rem 0 0;
            padding: 0.18rem 0.62rem;
            border-radius: 999px;
            font-size: 0.78rem;
            border: 1px solid rgba(255,255,255,0.16);
        }}
        .tt-chip.illustrative {{ background: rgba(184,90,50,0.22); color: #F3D2C4; }}
        .tt-chip.withheld {{ background: rgba(181,129,46,0.24); color: #F0D7A4; }}
        .tt-chip.verified {{ background: rgba(26,122,114,0.28); color: #CDE8E3; }}
        div[data-testid="stMetric"] {{
            background: {CARD};
            border: 1px solid #E2D6C4;
            border-top: 4px solid {ANODE};
            border-radius: 14px;
            padding: 0.7rem 0.85rem 0.45rem;
            box-shadow: 0 8px 22px rgba(16, 36, 51, 0.06);
        }}
        div[data-testid="stMetric"] label {{
            color: #5C6B73 !important;
        }}
        .stDataFrame, [data-testid="stTable"] {{
            background: {CARD};
            border-radius: 12px;
        }}
        h2, h3 {{
            font-family: Georgia, "Times New Roman", serif;
            color: {INK};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero():
    st.markdown(
        """
        <div class="tt-hero">
            <div class="tt-kicker">Aqueous NaCl · coplanar couple · laboratory teaching case</div>
            <h1>TideTrace</h1>
            <p>Carbon steel supplies current when more stainless steel is uncovered. The maps are illustrative. Physical validation remains withheld.</p>
            <span class="tt-chip illustrative">Copper marks the anode</span>
            <span class="tt-chip verified">Teal marks the cathode</span>
            <span class="tt-chip withheld">Amber marks withheld evidence</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


apply_style()
hero()


def reset():
    st.session_state.update(
        mask=4.0, conductivity=1.0, step=1, page=pages[0], mesh=False
    )


if "step" not in st.session_state:
    st.session_state.step = 1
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
        paper_bgcolor=paper,
        plot_bgcolor=CARD,
        font={"color": navy},
    )
    st.plotly_chart(fig)
    st.write(
        f"Shading marks the last {D['strip'] * 1000:g} mm. Uniform theory gives one average. The field resolves the shorter ionic path near the gap. Equivalent penetration over {D['days']:g} day(s) assumes positive net current dissolves iron. It excludes background loss and cannot predict pits."
    )
    if page == pages[1]:
        st.latex(r"\mathbf i=-\kappa\nabla\phi,\quad j_k=(-\phi-E_{corr,k})/R_{p,k}")
        case = cases[1]
        groups = [
            (
                "Geometry",
                BRINE,
                [
                    ("Tank length", f"{case['length'] * 1000:g} mm"),
                    ("Bath height", f"{case['height'] * 1000:g} mm"),
                    ("Width", f"{case['width'] * 1000:g} mm"),
                    ("Carbon steel", f"{case['anode'] * 1000:g} mm"),
                    ("Gap", f"{case['gap'] * 1000:g} mm"),
                    ("SS / CS area", f"{case['ratio']:g}"),
                    ("Strip average", f"{case['strip'] * 1000:g} mm"),
                ],
            ),
            (
                "Illustrative kinetics",
                ANODE,
                [
                    ("CS intercept", f"{case['ea']:.2f} V"),
                    ("SS intercept", f"{case['ec']:.2f} V"),
                    ("CS resistance", f"{case['ra']:.2f} Ω m²"),
                    ("SS resistance", f"{case['rc']:.2f} Ω m²"),
                    ("Reference", case["reference"]),
                ],
            ),
            (
                "Bath and conversion",
                AMBER,
                [
                    ("Conductivity", f"{case['k']:g} S/m"),
                    ("Horizon", f"{case['days']:g} day"),
                    ("Iron molar mass", f"{case['M']} kg/mol"),
                    ("Density", f"{case['rho']} kg/m³"),
                    ("Electrons", f"{case['n']}"),
                    ("Faraday", f"{case['F']} C/mol"),
                    ("Efficiency", f"{case['eta']}"),
                ],
            ),
        ]
        cards = []
        for title, accent, rows in groups:
            items = "".join(
                f"<div class='tt-row'><span>{label}</span><strong>{value}</strong></div>"
                for label, value in rows
            )
            cards.append(
                f"<section class='tt-card' style='border-top-color:{accent}'>"
                f"<h3>{title}</h3>{items}</section>"
            )
        st.markdown(
            f"""
            <style>
            .tt-balance {{
                background: {CARD};
                border: 1px solid #E2D6C4;
                border-left: 5px solid {BRINE};
                border-radius: 12px;
                padding: 0.8rem 1rem;
                margin: 0.4rem 0 0.9rem 0;
            }}
            .tt-grid {{
                display: grid;
                grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 0.85rem;
            }}
            .tt-card {{
                background: {CARD};
                border: 1px solid #E2D6C4;
                border-top: 4px solid {BRINE};
                border-radius: 14px;
                padding: 0.85rem 0.95rem 0.55rem;
                box-shadow: 0 8px 22px rgba(16, 36, 51, 0.06);
            }}
            .tt-card h3 {{
                margin: 0 0 0.55rem 0;
                font-size: 1.02rem;
            }}
            .tt-row {{
                display: flex;
                justify-content: space-between;
                gap: 0.8rem;
                padding: 0.28rem 0;
                border-bottom: 1px solid #EFE6D8;
                font-size: 0.92rem;
            }}
            .tt-row span {{ color: #5C6B73; }}
            .tt-row strong {{ color: {INK}; font-weight: 650; }}
            @media (max-width: 900px) {{
                .tt-grid {{ grid-template-columns: 1fr; }}
            }}
            </style>
            <div class="tt-balance">
                One metal potential fixed at zero. Positive current enters solution.
                Integrated currents {s['I_A'] * 1e6:.5f} and {s['Ic_A'] * 1e6:.5f} µA.
                Scaled imbalance {s['balance']:.2e} against 1e−6.
            </div>
            <div class="tt-grid">{''.join(cards)}</div>
            """,
            unsafe_allow_html=True,
        )
elif page == "Evidence":
    st.markdown(
        """
        <div style="background:#F6E7C8;border-left:5px solid #B5812E;border-radius:12px;padding:0.85rem 1rem;margin-bottom:0.8rem;color:#102433;">
        <strong>Physical validation withheld.</strong> The workbook reports signed Depth without a spatial definition or unit. Net galvanic-equivalent penetration is a different quantity.
        </div>
        """,
        unsafe_allow_html=True,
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
    waiting = "waiting for laboratory files"
    decision = json.loads(lab.read_text(encoding="utf8")) if lab.is_file() else {}
    measurement = decision.get("measurement", {})
    bath = decision.get("oxygen_bath", {})
    gates = pd.DataFrame(
        [
            {
                "Gate": "304L passive state",
                "Status": decision.get("passive_gate", waiting),
            },
            {
                "Gate": "Polarisation measurement record",
                "Status": "recorded" if measurement else waiting,
            },
            {
                "Gate": "Reference conversion",
                "Status": measurement.get("reference_conversion", waiting),
            },
            {
                "Gate": "IR correction",
                "Status": measurement.get("ir_correction", waiting),
            },
            {
                "Gate": "Oxygen limit",
                "Status": decision.get("oxygen_limit", waiting),
            },
            {
                "Gate": "Oxygen bath binding",
                "Status": bath.get("binding", waiting),
            },
            {
                "Gate": "Trace integration",
                "Status": decision.get("trace_integration", waiting),
            },
            {
                "Gate": "Isolated carbon-steel loss",
                "Status": (
                    f"{decision['isolated_cs_A_m2']:.4g} A/m²"
                    if isinstance(decision.get("isolated_cs_A_m2"), (int, float))
                    else "not recorded"
                    if decision
                    else waiting
                ),
            },
            {
                "Gate": "Ratio 4 hold",
                "Status": (
                    "held"
                    if decision.get("ratio4_held")
                    else "released"
                    if decision
                    else waiting
                ),
            },
        ]
    )
    st.write(
        "These gates belong on Evidence, beside the withheld validation. "
        "They are laboratory checks, not design metrics."
    )
    st.dataframe(gates, hide_index=True)
    if lab.is_file():
        oxygen = decision.get("oxygen_limit", "withheld: raw stainless scans required")
        limit = decision.get("i_L_A_m2")
        limit_text = (
            f" Measured i_L = {limit:.3f} A/m²."
            if isinstance(limit, (int, float))
            else ""
        )
        bath_text = ""
        if bath:
            bath_text = (
                f" Bath: {bath.get('temperature_C')} °C, "
                f"DO {bath.get('dissolved_oxygen')}, "
                f"aeration {bath.get('aeration')}, "
                f"stirred {bath.get('stirred')}."
            )
        st.write(
            "Laboratory ingest decision: "
            f"{decision['validation']}. Accepted rows: {decision['accepted']}. "
            f"Scored rows: {decision['scored']}. Oxygen limit: {oxygen}.{limit_text}"
            f"{bath_text}"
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
        passive = Path("outputs/lab/passive.csv")
        if passive.is_file():
            st.write("304L passive-state record")
            st.dataframe(pd.read_csv(passive), hide_index=True)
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
        st.session_state.step = st.session_state.get("step", 1) + 1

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
    chart.update_layout(
        xaxis_title="Day",
        yaxis_title="Equivalent µm",
        paper_bgcolor=paper,
        plot_bgcolor=CARD,
        font={"color": navy},
    )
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
