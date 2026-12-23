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
REQUIRED = ("metadata.json", "currents.csv", "polarisation.csv", "passive.csv")
OPTIONAL = ("controls.csv", "traces.csv")
PASSIVE_COLUMNS = {
    "specimen_id",
    "metal",
    "role",
    "ocp_V",
    "appearance",
    "pit_or_crevice",
    "gap_clear",
    "mask_edge_clear",
    "flag",
}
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
    passive = pd.read_csv(directory / "passive.csv")
    return meta, currents, scans, passive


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
        "temperature_C",
        "dissolved_oxygen",
        "pH",
        "aeration",
        "stirred",
        "reference_electrode",
        "reference_fill",
        "recorded_reference",
        "reference_offset_V",
        "scan_rate_V_s",
        "luggin_distance_m",
        "ir_method",
    ]
    blank = [key for key in needed if meta.get(key) in (None, "")]
    if blank:
        raise ValueError("Incomplete metadata: " + ", ".join(blank))
    if meta.get("cs_alloy") != "CS1018" or meta.get("ss_alloy") != "304L":
        raise ValueError("This protocol requires CS1018 and 304L")
    if float(meta.get("nacl_M", 0)) != 0.1:
        raise ValueError("This protocol requires 0.1 M NaCl")
    if not np.isfinite(float(meta["temperature_C"])):
        raise ValueError("temperature_C must be finite")
    if not np.isfinite(float(meta["pH"])):
        raise ValueError("pH must be finite")
    if float(meta["scan_rate_V_s"]) <= 0:
        raise ValueError("scan_rate_V_s must be positive")
    if float(meta["luggin_distance_m"]) < 0:
        raise ValueError("luggin_distance_m must be zero or positive")
    if not isinstance(meta["stirred"], bool):
        raise TypeError("stirred must be true or false")
    offset = float(meta["reference_offset_V"])
    if not np.isfinite(offset):
        raise ValueError("reference_offset_V must be finite")
    if meta["recorded_reference"] == "common laboratory" and offset != 0:
        raise ValueError("reference_offset_V must be 0 when potentials are already on the common laboratory scale")
    if meta["ir_method"] not in {"resistance", "instrument", "negligible"}:
        raise ValueError("ir_method must be resistance, instrument or negligible")
    if meta["ir_method"] == "resistance":
        missing_ir = [
            key
            for key in ("uncompensated_ohm", "scan_area_m2")
            if meta.get(key) in (None, "")
        ]
        if missing_ir:
            raise ValueError("Incomplete metadata: " + ", ".join(missing_ir))
        if float(meta["uncompensated_ohm"]) < 0 or float(meta["scan_area_m2"]) <= 0:
            raise ValueError("uncompensated_ohm and scan_area_m2 must be physical")


def _shift_column(frame, column, offset):
    if column in frame.columns:
        frame[column] = frame[column].astype(float) + offset
    return frame


def _convert_reference(meta, currents, scans, passive):
    recorded = str(meta["recorded_reference"])
    offset = float(meta["reference_offset_V"])
    if "reference" in scans.columns:
        labels = scans.reference.astype("string").fillna("").str.strip()
        if labels.eq("").any() or not labels.eq(recorded).all():
            raise ValueError("polarisation.csv reference must match recorded_reference")
    currents = _shift_column(currents.copy(), "mixed_V", offset)
    scans = scans.copy()
    for column in ("E_V", "E_min_V", "E_max_V"):
        scans = _shift_column(scans, column, offset)
    if "reference" in scans.columns:
        scans["reference"] = "common laboratory"
    passive = _shift_column(passive.copy(), "ocp_V", offset)
    converted = dict(meta)
    for key in ("ea", "ec"):
        if converted.get(key) not in (None, ""):
            converted[key] = float(converted[key]) + offset
    converted["reference_conversion"] = (
        "already on common laboratory scale"
        if offset == 0 and recorded == "common laboratory"
        else f"shifted by {offset:g} V from {recorded}"
    )
    return converted, currents, scans, passive


def _correct_ir(meta, scans):
    method = meta["ir_method"]
    corrected = scans.copy()
    if method != "resistance":
        return corrected, {
            "ir_method": method,
            "ir_correction": "instrument already compensated"
            if method == "instrument"
            else "laboratory declared negligible",
        }
    if not _raw_scans(corrected):
        raise ValueError("IR resistance correction needs raw E_V and j_A_m2 points")
    drop = (
        corrected.j_A_m2.astype(float)
        * float(meta["scan_area_m2"])
        * float(meta["uncompensated_ohm"])
    )
    corrected["E_V"] = corrected.E_V.astype(float) - drop
    group_cols = ["metal", "scan_id"] if "scan_id" in corrected.columns else ["metal"]
    for _, group in corrected.groupby(group_cols):
        order = group.sort_index()
        potential = order.E_V.to_numpy(float)
        if len(potential) >= 2:
            delta = np.diff(potential)
            if not (np.all(delta > 0) or np.all(delta < 0)):
                raise ValueError("IR correction folded the polarisation scan")
    return corrected, {
        "ir_method": method,
        "ir_correction": "E = E_meas - j A Ru",
        "uncompensated_ohm": float(meta["uncompensated_ohm"]),
        "scan_area_m2": float(meta["scan_area_m2"]),
    }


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


def _numeric_oxygen(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if np.isfinite(number) else None


def _bind_oxygen(meta, oxygen):
    dissolved = _numeric_oxygen(meta.get("dissolved_oxygen"))
    bath = {
        "temperature_C": float(meta["temperature_C"]),
        "dissolved_oxygen": dissolved
        if dissolved is not None
        else meta.get("dissolved_oxygen"),
        "dissolved_oxygen_unit": meta.get("dissolved_oxygen_unit"),
        "aeration": meta["aeration"],
        "stirred": bool(meta["stirred"]),
        "applies_to": "this recorded bath only",
    }
    if oxygen["limits"] is None:
        bath["binding"] = "withheld: no measured plateau"
        return oxygen, bath
    if dissolved is None:
        withheld = {
            **oxygen,
            "limits": None,
            "i_L_A_m2": None,
            "status": "withheld: dissolved oxygen is not a numeric laboratory value",
        }
        bath["binding"] = withheld["status"]
        return withheld, bath
    bath["binding"] = "measured i_L bound to this bath"
    return oxygen, bath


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
        mixed = group.mixed_V.to_numpy(float)[order] + float(
            meta.get("reference_offset_V", 0)
        )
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


def _token(value):
    if pd.isna(value):
        return ""
    return str(value).strip().lower()


def _passive_gate(passive, currents, scans):
    if not PASSIVE_COLUMNS.issubset(passive.columns):
        raise ValueError("passive.csv is missing required columns")
    if passive.empty:
        raise ValueError("passive.csv has no specimen rows")
    table = passive.copy()
    table["specimen_id"] = table.specimen_id.astype("string")
    table["metal"] = table.metal.map(_token).str.upper()
    table["role"] = table.role.map(_token)
    table["appearance"] = table.appearance.map(_token)
    table["pit_or_crevice"] = table.pit_or_crevice.map(_token)
    table["gap_clear"] = table.gap_clear.map(_token)
    table["mask_edge_clear"] = table.mask_edge_clear.map(_token)
    table["flag"] = table.flag.astype("string").fillna("").str.strip()
    withheld = []
    stainless = table.query("metal == 'SS'")
    if stainless.empty:
        raise ValueError("passive.csv needs stainless rows")
    if _raw_scans(scans) and not stainless.role.eq("uncoupled").any():
        withheld.append(
            {
                "specimen_id": None,
                "reason": "uncoupled stainless passive record missing",
            }
        )
    cs_ocp = table.query("metal == 'CS' and ocp_V.notna()")
    for row in stainless.itertuples(index=False):
        reasons = []
        if row.flag:
            reasons.append("passive flag")
        if not np.isfinite(row.ocp_V):
            reasons.append("stainless open-circuit potential missing")
        if row.appearance != "intact":
            reasons.append("stainless appearance is not intact")
        if row.pit_or_crevice != "no":
            reasons.append("pit or crevice recorded")
        if row.role == "coupled":
            if row.gap_clear != "yes":
                reasons.append("gap is not clear")
            if row.mask_edge_clear != "yes":
                reasons.append("mask edge is not clear")
        partner = cs_ocp.query("specimen_id == @row.specimen_id")
        if partner.empty and row.role == "uncoupled":
            partner = cs_ocp.query("role == 'uncoupled'")
        if partner.empty:
            reasons.append("carbon-steel open-circuit potential missing")
        elif np.isfinite(row.ocp_V) and float(row.ocp_V) <= float(partner.ocp_V.mean()):
            reasons.append("stainless open-circuit potential is not noble to carbon steel")
        if reasons:
            withheld.append(
                {
                    "specimen_id": row.specimen_id,
                    "reason": "; ".join(reasons),
                    "ocp_V": None if not np.isfinite(row.ocp_V) else float(row.ocp_V),
                    "appearance": row.appearance,
                }
            )
    coupled_ids = set(currents.specimen_id.astype("string"))
    recorded = set(stainless.query("role == 'coupled'").specimen_id)
    for specimen in sorted(coupled_ids - recorded):
        withheld.append(
            {
                "specimen_id": specimen,
                "reason": "coupled stainless passive record missing",
            }
        )
    failed_coupled = {
        item["specimen_id"]
        for item in withheld
        if item["specimen_id"] in coupled_ids
    }
    scan_failed = any(
        item["specimen_id"] not in coupled_ids for item in withheld
    )
    status = "passed" if not withheld else "withheld: stainless passivity not shown"
    return {
        "status": status,
        "withheld": withheld,
        "failed_coupled": failed_coupled,
        "scan_failed": scan_failed,
        "ss_rows": len(stainless),
    }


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
    meta, currents, scans, passive = load(directory)
    _require_meta(meta)
    meta, currents, scans, passive = _convert_reference(meta, currents, scans, passive)
    scans, ir_record = _correct_ir(meta, scans)
    passive_gate = _passive_gate(passive, currents, scans)
    currents, trace_summary, trace_withheld = _integrate_traces(directory, currents, meta)
    laws, derived, replicates, summaries = _laws(scans, meta)
    meta = {**meta, **derived}
    oxygen = _ss_limits(
        replicates, float(meta["ec"]) if meta.get("ec") not in (None, "") else -0.35
    )
    oxygen, oxygen_bath = _bind_oxygen(meta, oxygen)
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
        if passive_gate["scan_failed"]:
            withheld.append(
                {
                    "specimen_id": row.specimen_id,
                    "reason": "uncoupled stainless passivity not shown",
                }
            )
            continue
        if str(row.specimen_id) in passive_gate["failed_coupled"]:
            match = next(
                item
                for item in passive_gate["withheld"]
                if item["specimen_id"] == str(row.specimen_id)
                or item["specimen_id"] == row.specimen_id
            )
            withheld.append(
                {
                    "specimen_id": row.specimen_id,
                    "reason": match["reason"],
                }
            )
            continue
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
    passive.to_csv(directory_out / "passive.csv", index=False)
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
        "passive_gate": passive_gate["status"],
        "withheld_passive": passive_gate["withheld"],
        "ss_passive_rows": passive_gate["ss_rows"],
        "fitted_parameters": 0,
        "derived_kinetics": {key: float(value) for key, value in derived.items()},
        "isolated_cs_A_m2": isolated,
        "kinetics": "scan interpolation" if laws is not None else "metadata linear",
        "oxygen_limit": oxygen["status"],
        "i_L_A_m2": oxygen["i_L_A_m2"],
        "dissolved_oxygen": meta.get("dissolved_oxygen"),
        "oxygen_bath": oxygen_bath,
        "measurement": {
            "temperature_C": float(meta["temperature_C"]),
            "pH": float(meta["pH"]),
            "aeration": meta["aeration"],
            "stirred": bool(meta["stirred"]),
            "reference_electrode": meta["reference_electrode"],
            "reference_fill": meta["reference_fill"],
            "recorded_reference": meta["recorded_reference"],
            "reference_offset_V": float(meta["reference_offset_V"]),
            "reference_conversion": meta["reference_conversion"],
            "scan_rate_V_s": float(meta["scan_rate_V_s"]),
            "luggin_distance_m": float(meta["luggin_distance_m"]),
            **ir_record,
        },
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
        if result.empty or hold or withheld or passive_gate["withheld"]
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
