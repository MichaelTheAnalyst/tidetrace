"""Laboratory couple-current ingest. Missing files are not replaced."""

import json
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.integrate import trapezoid

from .kinetics import (
    cap_laws,
    mean_law,
    oxygen_limit,
    replicate_laws,
    replicate_summary,
)
from .model import field, field_laws

INCOMING = Path("data/lab/incoming")
REQUIRED = ("metadata.json", "currents.csv", "polarisation.csv")
OPTIONAL = ("controls.csv", "traces.csv")
RETRY = (
    "Laboratory couple currents are missing. Copy data/lab/templates into "
    "data/lab/incoming, fill every required field from the laboratory record, "
    "then rerun python -m tidetrace study --lab. No synthetic substitute is used."
)
CALIBRATION = {0.5, 1.0, 2.0}
TEST = {4.0}


def missing(directory=INCOMING):
    return [name for name in REQUIRED if not (directory / name).is_file()]


def load(directory=INCOMING):
    absent = missing(directory)
    if absent:
        raise SystemExit(RETRY + " Missing: " + ", ".join(absent))
    meta = json.loads((directory / "metadata.json").read_text(encoding="utf8"))
    currents = pd.read_csv(directory / "currents.csv")
    scans = pd.read_csv(directory / "polarisation.csv")
    return meta, currents, scans


def _require_meta(meta):
    if meta.get("origin") != "laboratory":
        raise ValueError("origin must be laboratory")
    if meta.get("reference") != "common laboratory":
        raise ValueError("Convert both potentials to the common laboratory reference")
    needed = [
        "conductivity_S_m",
        "length",
        "height",
        "width",
        "anode",
        "gap",
        "strip",
        "days",
        "M",
        "rho",
        "n",
        "F",
        "eta",
    ]
    blank = [key for key in needed if meta.get(key) in (None, "")]
    if blank:
        raise ValueError("Incomplete metadata: " + ", ".join(blank))
    if meta.get("cs_alloy") != "CS1018" or meta.get("ss_alloy") != "304L":
        raise ValueError("This protocol requires CS1018 and 304L")
    if float(meta.get("nacl_M", 0)) != 0.1:
        raise ValueError("This protocol requires 0.1 M NaCl")


def _config(meta, ratio):
    return {
        "length": float(meta["length"]),
        "height": float(meta["height"]),
        "width": float(meta["width"]),
        "anode": float(meta["anode"]),
        "gap": float(meta["gap"]),
        "strip": float(meta["strip"]),
        "ratio": float(ratio),
        "k": float(meta["conductivity_S_m"]),
        "ra": float(meta["ra"]),
        "rc": float(meta["rc"]),
        "ea": float(meta["ea"]),
        "ec": float(meta["ec"]),
        "reference": "common laboratory",
        "days": float(meta["days"]),
        "M": float(meta["M"]),
        "rho": float(meta["rho"]),
        "n": int(meta["n"]),
        "F": float(meta["F"]),
        "eta": float(meta["eta"]),
    }


def _raw_scans(scans):
    return {"E_V", "j_A_m2"}.issubset(scans.columns) and scans.E_V.notna().all()


def _laws(scans, meta):
    if _raw_scans(scans):
        replicates = {metal: replicate_laws(scans, metal) for metal in ("CS", "SS")}
        laws = {metal: mean_law(replicates[metal]) for metal in ("CS", "SS")}
        summaries = {
            "CS": replicate_summary(
                replicates["CS"], float(meta["ea"]) if meta.get("ea") else -0.55
            ),
            "SS": replicate_summary(
                replicates["SS"], float(meta["ec"]) if meta.get("ec") else -0.35
            ),
        }
        derived = {
            "ea": float(summaries["CS"].ecorr_V.mean()),
            "ec": float(summaries["SS"].ecorr_V.mean()),
            "ra": float(summaries["CS"].rp_ohm_m2.mean()),
            "rc": float(summaries["SS"].rp_ohm_m2.mean()),
        }
        return laws, derived, replicates, summaries
    needed = ["ea", "ec", "ra", "rc"]
    blank = [key for key in needed if meta.get(key) in (None, "")]
    if blank:
        raise ValueError("Incomplete metadata: " + ", ".join(blank))
    return (
        None,
        {
            "ea": float(meta["ea"]),
            "ec": float(meta["ec"]),
            "ra": float(meta["ra"]),
            "rc": float(meta["rc"]),
        },
        None,
        None,
    )


def _ss_limits(replicates, guess):
    empty = {
        "rows": [],
        "limits": None,
        "i_L_A_m2": None,
        "status": "withheld: raw stainless scans required",
    }
    if replicates is None:
        return empty
    rows = []
    limits = {}
    for scan_id, law in replicates["SS"]:
        found = oxygen_limit(law, guess)
        rows.append({"scan_id": scan_id, **found})
        if found["accepted"]:
            limits[scan_id] = found["i_L_A_m2"]
    if len(limits) != len(replicates["SS"]):
        reasons = sorted({row["reason"] for row in rows if not row["accepted"]})
        return {
            "rows": rows,
            "limits": None,
            "i_L_A_m2": None,
            "status": "withheld: " + "; ".join(reasons),
        }
    mean_limit = float(np.mean(list(limits.values())))
    return {
        "rows": rows,
        "limits": limits,
        "i_L_A_m2": mean_limit,
        "status": "measured cathodic plateau",
    }


def _envelope(config, replicates, ss_limits=None):
    if replicates is None:
        return None, None
    if len(replicates["CS"]) < 2 or len(replicates["SS"]) < 2:
        return None, None
    means = []
    for _, cs_law in replicates["CS"]:
        for ss_id, ss_law in replicates["SS"]:
            cathode = (
                ss_law
                if ss_limits is None
                else cap_laws({"CS": cs_law, "SS": ss_law}, ss_limits[ss_id])["SS"]
            )
            means.append(field_laws(config, {"CS": cs_law, "SS": cathode})[0]["mean"])
    return float(min(means)), float(max(means))


def _integrate_traces(directory, currents, meta):
    path = directory / "traces.csv"
    if not path.is_file():
        return currents, None, []
    traces = pd.read_csv(path)
    needed = {"specimen_id", "time_s", "current_A", "mixed_V", "flag"}
    if not needed.issubset(traces.columns):
        raise ValueError("traces.csv is missing required columns")
    max_gap = float(meta.get("max_gap_s", 60))
    summaries = []
    withheld = []
    updated = currents.copy()
    for specimen, group in traces.groupby("specimen_id"):
        flags = group.flag.astype("string").fillna("").str.strip()
        times = group.time_s.to_numpy(float)
        if flags.ne("").any():
            withheld.append({"specimen_id": specimen, "reason": "trace flag"})
            continue
        if len(group) < 2:
            withheld.append({"specimen_id": specimen, "reason": "trace shorter than two points"})
            continue
        if group.time_s.duplicated().any():
            withheld.append({"specimen_id": specimen, "reason": "duplicate timestamp"})
            continue
        order = np.argsort(times)
        times = times[order]
        current = group.current_A.to_numpy(float)[order]
        mixed = group.mixed_V.to_numpy(float)[order]
        if np.any(np.diff(times) <= 0):
            withheld.append({"specimen_id": specimen, "reason": "time is not increasing"})
            continue
        gaps = np.diff(times)
        if np.any(gaps > max_gap):
            withheld.append(
                {
                    "specimen_id": specimen,
                    "reason": "gap exceeds max_gap_s",
                    "max_gap_s": float(gaps.max()),
                }
            )
            continue
        charge = float(trapezoid(current, times))
        duration = float(times[-1] - times[0])
        summaries.append(
            {
                "specimen_id": specimen,
                "points": len(times),
                "duration_s": duration,
                "charge_C": charge,
                "mean_I_A": charge / duration,
                "mixed_V": float(np.mean(mixed)),
                "max_gap_s": float(gaps.max()),
            }
        )
        match = updated.specimen_id == specimen
        if match.any():
            updated.loc[match, "charge_C"] = charge
            updated.loc[match, "duration_s"] = duration
            updated.loc[match, "mixed_V"] = float(np.mean(mixed))
    return updated, pd.DataFrame(summaries), withheld


def _coverage(scans, mixed):
    windows = {}
    if _raw_scans(scans):
        for metal, group in scans.groupby("metal"):
            windows[str(metal)] = (float(group.E_V.min()), float(group.E_V.max()))
    else:
        for metal, group in scans.groupby("metal"):
            windows[str(metal)] = (
                float(group.E_min_V.min()),
                float(group.E_max_V.max()),
            )
    if "CS" not in windows or "SS" not in windows:
        raise ValueError("Polarisation scans required for both CS and SS")
    covered = all(low <= mixed <= high for low, high in windows.values())
    return bool(covered), windows


def analyse(directory=INCOMING):
    meta, currents, scans = load(directory)
    _require_meta(meta)
    currents, trace_summary, trace_withheld = _integrate_traces(directory, currents, meta)
    laws, derived, replicates, summaries = _laws(scans, meta)
    meta = {**meta, **derived}
    oxygen = _ss_limits(
        replicates, float(meta["ec"]) if meta.get("ec") not in (None, "") else -0.35
    )
    limited_laws = (
        cap_laws(laws, oxygen["i_L_A_m2"])
        if laws is not None and oxygen["limits"] is not None
        else None
    )
    required_cols = {
        "specimen_id",
        "role",
        "ratio",
        "area_cs_m2",
        "duration_s",
        "charge_C",
        "mixed_V",
        "contact_ohm",
        "flag",
    }
    if not required_cols.issubset(currents.columns):
        raise ValueError("currents.csv is missing required columns")
    if currents.empty:
        raise ValueError("currents.csv has no specimen rows")
    if currents.specimen_id.duplicated().any():
        raise ValueError("Duplicate specimen_id")
    flags = currents.flag.astype("string").fillna("").str.strip()
    bad = currents[
        flags.ne("")
        | (currents.duration_s <= 0)
        | (currents.area_cs_m2 <= 0)
        | currents.charge_C.isna()
        | currents.mixed_V.isna()
    ]
    usable = currents.drop(bad.index).copy()
    usable["mean_j_A_m2"] = usable.charge_C / (usable.area_cs_m2 * usable.duration_s)
    hold = bool(
        (not bool(meta.get("ratio4_released"))) and usable.ratio.isin(TEST).any()
    )
    if hold:
        usable = usable[~usable.ratio.isin(TEST)].copy()
    rows = []
    withheld = []
    for row in usable.itertuples(index=False):
        covered, windows = _coverage(scans, float(row.mixed_V))
        if not covered:
            withheld.append(
                {
                    "specimen_id": row.specimen_id,
                    "reason": "polarisation scans do not cover the mixed potential",
                    "windows": windows,
                    "mixed_V": float(row.mixed_V),
                }
            )
            continue
        config = _config(meta, row.ratio)
        if laws is None:
            stats = field(config)[0]
            nonlinear = None
            limited = None
            envelope = (None, None)
            limited_envelope = (None, None)
        else:
            stats = field(config)[0]
            nonlinear = field_laws(config, laws)[0]["mean"]
            envelope = _envelope(config, replicates)
            if limited_laws is None:
                limited = None
                limited_envelope = (None, None)
            else:
                limited = field_laws(config, limited_laws)[0]["mean"]
                limited_envelope = _envelope(config, replicates, oxygen["limits"])
        pred = stats["mean"]
        rows.append(
            {
                "specimen_id": row.specimen_id,
                "role": row.role,
                "ratio": row.ratio,
                "observed_A_m2": row.mean_j_A_m2,
                "predicted_A_m2": pred,
                "scan_A_m2": nonlinear,
                "scan_low_A_m2": envelope[0],
                "scan_high_A_m2": envelope[1],
                "limited_A_m2": limited,
                "limited_low_A_m2": limited_envelope[0],
                "limited_high_A_m2": limited_envelope[1],
                "error_A_m2": pred - row.mean_j_A_m2,
                "absolute_A_m2": abs(pred - row.mean_j_A_m2),
                "split": "test"
                if float(row.ratio) in TEST
                else "calibration"
                if float(row.ratio) in CALIBRATION
                else "other",
            }
        )
    result = pd.DataFrame(rows)
    directory_out = Path("outputs/lab")
    directory_out.mkdir(parents=True, exist_ok=True)
    if summaries is not None:
        ss_table = summaries["SS"].copy()
        if oxygen["rows"]:
            limits = pd.DataFrame(oxygen["rows"]).rename(
                columns={
                    "accepted": "oxygen_plateau",
                    "reason": "oxygen_reason",
                    "i_L_A_m2": "i_L_A_m2",
                }
            )
            ss_table = ss_table.merge(
                limits[
                    [
                        "scan_id",
                        "oxygen_plateau",
                        "oxygen_reason",
                        "i_L_A_m2",
                        "cathodic_span_V",
                        "plateau_rel_range",
                    ]
                ],
                on="scan_id",
                how="left",
            )
        replicate_table = pd.concat(
            [
                summaries["CS"].assign(metal="CS"),
                ss_table.assign(metal="SS"),
            ],
            ignore_index=True,
        )
        replicate_table.to_csv(directory_out / "replicates.csv", index=False)
    usable.to_csv(directory_out / "accepted.csv", index=False)
    bad.to_csv(directory_out / "rejected.csv", index=False)
    if trace_summary is not None:
        trace_summary.to_csv(directory_out / "traces.csv", index=False)
    result.to_csv(directory_out / "comparison.csv", index=False)
    controls = directory / "controls.csv"
    isolated = None
    if controls.is_file():
        isolated_frame = pd.read_csv(controls)
        if isolated_frame.empty:
            raise ValueError("controls.csv has no rows")
        isolated_frame["isolated_j_A_m2"] = isolated_frame.charge_C / (
            isolated_frame.area_cs_m2 * isolated_frame.duration_s
        )
        isolated_frame.to_csv(directory_out / "isolated.csv", index=False)
        isolated = float(isolated_frame.isolated_j_A_m2.mean())
    if not result.empty:
        fig, ax = plt.subplots(figsize=(4.8, 4.2))
        ax.scatter(result.observed_A_m2, result.predicted_A_m2, color="#142e49")
        lo = min(result.observed_A_m2.min(), result.predicted_A_m2.min())
        hi = max(result.observed_A_m2.max(), result.predicted_A_m2.max())
        ax.plot([lo, hi], [lo, hi], color="grey", ls="--")
        ax.set(xlabel="Observed mean CS current (A/m²)", ylabel="Linear FEM (A/m²)")
        fig.tight_layout()
        fig.savefig(directory_out / "comparison.png", dpi=140)
        plt.close(fig)
    decision = {
        "origin": meta["origin"],
        "ratio4_released": bool(meta.get("ratio4_released")),
        "ratio4_held": hold,
        "accepted": len(usable),
        "rejected": len(bad),
        "scored": len(result),
        "withheld_coverage": withheld,
        "fitted_parameters": 0,
        "derived_kinetics": {key: float(value) for key, value in derived.items()},
        "isolated_cs_A_m2": isolated,
        "kinetics": "scan interpolation" if laws is not None else "metadata linear",
        "oxygen_limit": oxygen["status"],
        "i_L_A_m2": oxygen["i_L_A_m2"],
        "dissolved_oxygen": meta.get("dissolved_oxygen"),
        "cs_replicates": 0 if summaries is None else len(summaries["CS"]),
        "ss_replicates": 0 if summaries is None else len(summaries["SS"]),
        "uncertainty": "scan-replicate envelope"
        if summaries is not None
        and len(summaries["CS"]) >= 2
        and len(summaries["SS"]) >= 2
        else "withheld: need at least two scans per alloy",
        "trace_integration": "integrated from traces.csv"
        if trace_summary is not None
        else "summary charge from currents.csv",
        "trace_withheld": trace_withheld,
        "validation": "software fixture only"
        if meta.get("fixture")
        else "withheld"
        if result.empty or hold or withheld
        else "pilot comparison only",
    }
    if not result.empty:
        cal = result.query("split=='calibration'")
        test = result.query("split=='test'")
        decision["calibration_MAE_A_m2"] = (
            None if cal.empty else float(cal.absolute_A_m2.mean())
        )
        decision["test_MAE_A_m2"] = None if test.empty else float(test.absolute_A_m2.mean())
        if not cal.empty:
            order = cal.groupby("ratio").observed_A_m2.mean()
            decision["calibration_order_increasing"] = bool(
                order.is_monotonic_increasing
            )
    (directory_out / "decision.json").write_text(json.dumps(decision, indent=2))
    print(json.dumps(decision, indent=2))
    return decision


def study():
    return analyse()
