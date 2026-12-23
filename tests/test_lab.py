import json

import numpy as np
import pandas as pd
import pytest

from tidetrace.lab import RETRY, analyse, missing
from tidetrace.model import D, field


def _write_passive(directory, specimen_ids, ss_ocp=-0.12, cs_ocp=-0.55, appearance="intact"):
    rows = [
        {
            "specimen_id": "SS-U1",
            "metal": "SS",
            "role": "uncoupled",
            "ocp_V": ss_ocp,
            "appearance": appearance,
            "pit_or_crevice": "no",
            "gap_clear": "na",
            "mask_edge_clear": "na",
            "flag": "",
        },
        {
            "specimen_id": "CS-U1",
            "metal": "CS",
            "role": "uncoupled",
            "ocp_V": cs_ocp,
            "appearance": "intact",
            "pit_or_crevice": "no",
            "gap_clear": "na",
            "mask_edge_clear": "na",
            "flag": "",
        },
    ]
    for specimen in specimen_ids:
        rows.extend(
            [
                {
                    "specimen_id": specimen,
                    "metal": "SS",
                    "role": "coupled",
                    "ocp_V": ss_ocp,
                    "appearance": appearance,
                    "pit_or_crevice": "no",
                    "gap_clear": "yes",
                    "mask_edge_clear": "yes",
                    "flag": "",
                },
                {
                    "specimen_id": specimen,
                    "metal": "CS",
                    "role": "coupled",
                    "ocp_V": cs_ocp,
                    "appearance": "corroded",
                    "pit_or_crevice": "no",
                    "gap_clear": "yes",
                    "mask_edge_clear": "yes",
                    "flag": "",
                },
            ]
        )
    pd.DataFrame(rows).to_csv(directory / "passive.csv", index=False)


FIXTURE_MEASUREMENT = {
    "temperature_C": 25.0,
    "dissolved_oxygen": 8.0,
    "dissolved_oxygen_unit": "mg/L fixture",
    "pH": 7.0,
    "aeration": "fixture",
    "stirred": False,
    "reference_electrode": "fixture",
    "reference_fill": "fixture",
    "recorded_reference": "common laboratory",
    "reference_offset_V": 0.0,
    "scan_rate_V_s": 0.001,
    "luggin_distance_m": 0.002,
    "ir_method": "negligible",
}


def _write_fixture(directory, include_ratio4=False, released=False, cover=True):
    directory.mkdir(parents=True, exist_ok=True)
    meta = {
        "origin": "laboratory",
        "cs_alloy": "CS1018",
        "ss_alloy": "304L",
        "nacl_M": 0.1,
        "conductivity_S_m": 1.0,
        "reference": "common laboratory",
        **FIXTURE_MEASUREMENT,
        "ratio4_released": released,
        "length": 0.055,
        "height": 0.01,
        "width": 0.01,
        "anode": 0.01,
        "gap": 0.002,
        "strip": 0.001,
        "days": 1,
        "ea": -0.55,
        "ec": -0.35,
        "ra": 0.05,
        "rc": 0.10,
        "M": 0.055845,
        "rho": 7870,
        "n": 2,
        "F": 96485.33212,
        "eta": 1,
        "fixture": True,
    }
    (directory / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    rows = []
    for i, ratio in enumerate([0.5, 1.0, 2.0] + ([4.0] if include_ratio4 else []), 1):
        stats = field(dict(D, ratio=ratio, reference="common laboratory"))[0]
        charge = stats["mean"] * 1e-4 * 86400
        rows.append(
            {
                "specimen_id": f"FIX-{i}",
                "role": "test" if ratio == 4 else "calibration",
                "ratio": ratio,
                "area_cs_m2": 1e-4,
                "duration_s": 86400,
                "charge_C": charge,
                "mixed_V": -0.45,
                "contact_ohm": 0.2,
                "flag": "",
            }
        )
    pd.DataFrame(rows).to_csv(directory / "currents.csv", index=False)
    _write_passive(directory, [row["specimen_id"] for row in rows])
    span = (-0.70, -0.30) if cover else (-0.40, -0.30)
    pd.DataFrame(
        [
            {
                "metal": "CS",
                "scan_id": "cs1",
                "E_min_V": span[0],
                "E_max_V": span[1],
                "reference": "common laboratory",
            },
            {
                "metal": "SS",
                "scan_id": "ss1",
                "E_min_V": span[0],
                "E_max_V": span[1],
                "reference": "common laboratory",
            },
        ]
    ).to_csv(directory / "polarisation.csv", index=False)


def test_missing_lab(tmp_path):
    assert missing(tmp_path) == [
        "metadata.json",
        "currents.csv",
        "polarisation.csv",
        "passive.csv",
    ]
    with pytest.raises(SystemExit, match="No synthetic substitute"):
        analyse(tmp_path)
    assert "data/lab/incoming" in RETRY


def test_fixture_hold_ratio4(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming, include_ratio4=True, released=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    assert decision["ratio4_held"] is True
    assert decision["passive_gate"] == "passed"
    assert decision["validation"] == "software fixture only"
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert set(scored.ratio) == {0.5, 1.0, 2.0}


def test_fixture_coverage_gate(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming, cover=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    assert decision["scored"] == 0
    assert decision["withheld_coverage"]
    assert decision["validation"] == "software fixture only"


def test_laboratory_reference():
    stats = field(dict(D, reference="common laboratory"))[0]
    assert stats["balance"] < 1e-6


def test_raw_scan_fixture(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    rows = []
    for metal, ecorr, resistance in (("CS", -0.55, 0.05), ("SS", -0.35, 0.10)):
        for potential in np.linspace(-0.70, -0.30, 21):
            rows.append(
                {
                    "metal": metal,
                    "scan_id": metal.lower(),
                    "E_V": potential,
                    "j_A_m2": (potential - ecorr) / resistance,
                    "reference": "common laboratory",
                }
            )
    pd.DataFrame(rows).to_csv(incoming / "polarisation.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    for key in ("ea", "ec", "ra", "rc"):
        meta[key] = None
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    pd.DataFrame(
        [
            {
                "specimen_id": "CTRL-1",
                "area_cs_m2": 1e-4,
                "duration_s": 86400,
                "charge_C": 2.0,
                "flag": "",
            }
        ]
    ).to_csv(incoming / "controls.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    assert decision["kinetics"] == "scan interpolation"
    assert decision["derived_kinetics"]["ea"] == pytest.approx(-0.55, abs=2e-3)
    assert decision["isolated_cs_A_m2"] == pytest.approx(2.0 / (1e-4 * 86400))
    assert decision["uncertainty"].startswith("withheld")
    assert decision["oxygen_limit"].startswith("withheld")
    assert decision["i_L_A_m2"] is None
    assert decision["passive_gate"] == "passed"
    assert decision["measurement"]["scan_rate_V_s"] == pytest.approx(0.001)
    assert decision["measurement"]["reference_conversion"] == (
        "already on common laboratory scale"
    )
    assert decision["measurement"]["ir_correction"] == "laboratory declared negligible"
    assert (tmp_path / "outputs/lab/comparison.png").is_file()
    assert (tmp_path / "outputs/lab/passive.csv").is_file()


def test_replicate_envelope(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    rows = []
    for metal, ecorr, resistances in (
        ("CS", -0.55, (0.05, 0.06)),
        ("SS", -0.35, (0.10, 0.12)),
    ):
        for index, resistance in enumerate(resistances, 1):
            for potential in np.linspace(-0.70, -0.30, 21):
                rows.append(
                    {
                        "metal": metal,
                        "scan_id": f"{metal.lower()}{index}",
                        "E_V": potential,
                        "j_A_m2": (potential - ecorr) / resistance,
                        "reference": "common laboratory",
                    }
                )
    pd.DataFrame(rows).to_csv(incoming / "polarisation.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    for key in ("ea", "ec", "ra", "rc"):
        meta[key] = None
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert decision["cs_replicates"] == 2
    assert decision["ss_replicates"] == 2
    assert decision["uncertainty"] == "scan-replicate envelope"
    assert (scored.scan_low_A_m2 < scored.scan_A_m2).all()
    assert (scored.scan_high_A_m2 > scored.scan_A_m2).all()
    assert decision["oxygen_limit"].startswith("withheld")
    assert scored.limited_A_m2.isna().all()
    assert (tmp_path / "outputs/lab/replicates.csv").is_file()


def test_trace_integration_and_gap(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    currents = pd.read_csv(incoming / "currents.csv")
    traces = []
    for row in currents.itertuples(index=False):
        current = row.charge_C / row.duration_s
        traces.extend(
            [
                {
                    "specimen_id": row.specimen_id,
                    "time_s": 0,
                    "current_A": current,
                    "mixed_V": row.mixed_V,
                    "flag": "",
                },
                {
                    "specimen_id": row.specimen_id,
                    "time_s": row.duration_s,
                    "current_A": current,
                    "mixed_V": row.mixed_V,
                    "flag": "",
                },
            ]
        )
    pd.DataFrame(traces).to_csv(incoming / "traces.csv", index=False)
    currents["charge_C"] = 0.0
    currents.to_csv(incoming / "currents.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    meta["max_gap_s"] = 90000
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert decision["trace_integration"] == "integrated from traces.csv"
    assert decision["trace_withheld"] == []
    assert (scored.observed_A_m2 > 0).all()

    meta["max_gap_s"] = 60
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    decision = analyse(incoming)
    assert any(item["reason"] == "gap exceeds max_gap_s" for item in decision["trace_withheld"])


def _write_scan_rows(incoming, ss_limits):
    rows = []
    for potential in np.linspace(-0.70, -0.30, 21):
        rows.append(
            {
                "metal": "CS",
                "scan_id": "cs1",
                "E_V": potential,
                "j_A_m2": (potential + 0.55) / 0.05,
                "reference": "common laboratory",
            }
        )
        rows.append(
            {
                "metal": "CS",
                "scan_id": "cs2",
                "E_V": potential,
                "j_A_m2": (potential + 0.55) / 0.06,
                "reference": "common laboratory",
            }
        )
    for index, limit in enumerate(ss_limits, 1):
        for potential in np.linspace(-0.70, -0.30, 21):
            raw = (potential + 0.35) / 0.10
            current = raw if limit is None else max(raw, -limit)
            rows.append(
                {
                    "metal": "SS",
                    "scan_id": f"ss{index}",
                    "E_V": potential,
                    "j_A_m2": current,
                    "reference": "common laboratory",
                }
            )
    pd.DataFrame(rows).to_csv(incoming / "polarisation.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    for key in ("ea", "ec", "ra", "rc"):
        meta[key] = None
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")


def test_measured_oxygen_cap(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    _write_scan_rows(incoming, (0.40, 0.44))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    replicates = pd.read_csv(tmp_path / "outputs/lab/replicates.csv")
    stainless = replicates.query("metal == 'SS'")
    assert decision["oxygen_limit"] == "measured cathodic plateau"
    assert decision["i_L_A_m2"] == pytest.approx(0.42, abs=0.03)
    assert decision["oxygen_bath"]["binding"] == "measured i_L bound to this bath"
    assert decision["oxygen_bath"]["temperature_C"] == pytest.approx(25.0)
    assert decision["oxygen_bath"]["dissolved_oxygen"] == pytest.approx(8.0)
    assert decision["oxygen_bath"]["applies_to"] == "this recorded bath only"
    assert stainless.oxygen_plateau.all()
    assert scored.limited_A_m2.notna().all()
    assert (scored.limited_A_m2 <= scored.scan_A_m2 + 1e-9).all()
    assert (scored.limited_low_A_m2 <= scored.limited_A_m2 + 1e-9).all()
    assert (scored.limited_high_A_m2 >= scored.limited_A_m2 - 1e-9).all()


def test_mixed_plateau_withholds_cap(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    _write_scan_rows(incoming, (0.40, None))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert decision["oxygen_limit"].startswith("withheld")
    assert decision["i_L_A_m2"] is None
    assert scored.limited_A_m2.isna().all()


def test_oxygen_limit_needs_numeric_dissolved_oxygen(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    _write_scan_rows(incoming, (0.40, 0.44))
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    meta["dissolved_oxygen"] = "not measured"
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert decision["oxygen_limit"] == (
        "withheld: dissolved oxygen is not a numeric laboratory value"
    )
    assert decision["i_L_A_m2"] is None
    assert scored.limited_A_m2.isna().all()


def test_passive_film_required(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    passive = pd.read_csv(incoming / "passive.csv")
    passive.loc[passive.specimen_id == "FIX-1", "appearance"] = "pit"
    passive.loc[passive.specimen_id == "FIX-1", "pit_or_crevice"] = "yes"
    passive.to_csv(incoming / "passive.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert decision["passive_gate"].startswith("withheld")
    assert "FIX-1" not in set(scored.specimen_id)
    assert any(item["specimen_id"] == "FIX-1" for item in decision["withheld_passive"])


def test_gap_crevice_withholds_specimen(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    passive = pd.read_csv(incoming / "passive.csv")
    passive.loc[
        (passive.specimen_id == "FIX-2") & (passive.metal == "SS"), "gap_clear"
    ] = "no"
    passive.to_csv(incoming / "passive.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    scored = pd.read_csv(tmp_path / "outputs/lab/comparison.csv")
    assert "FIX-2" not in set(scored.specimen_id)
    assert any("gap is not clear" in item["reason"] for item in decision["withheld_passive"])


def test_active_stainless_ocp_withholds_scan(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    passive = pd.read_csv(incoming / "passive.csv")
    passive.loc[passive.metal == "SS", "ocp_V"] = -0.56
    passive.to_csv(incoming / "passive.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    assert decision["scored"] == 0
    assert decision["passive_gate"].startswith("withheld")
    assert any(
        "not noble to carbon steel" in item["reason"]
        for item in decision["withheld_passive"]
    )


def test_missing_scan_rate(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    meta["scan_rate_V_s"] = None
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    with pytest.raises(ValueError, match="scan_rate_V_s"):
        analyse(incoming)


def test_reference_conversion(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    meta["recorded_reference"] = "Ag/AgCl fixture"
    meta["reference_offset_V"] = 0.20
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    scans = pd.read_csv(incoming / "polarisation.csv")
    scans["reference"] = "Ag/AgCl fixture"
    scans.to_csv(incoming / "polarisation.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    passive = pd.read_csv(tmp_path / "outputs/lab/passive.csv")
    assert decision["scored"] == 3
    assert decision["measurement"]["reference_conversion"] == (
        "shifted by 0.2 V from Ag/AgCl fixture"
    )
    assert decision["derived_kinetics"]["ea"] == pytest.approx(-0.35)
    assert passive.query("metal == 'SS'").ocp_V.iloc[0] == pytest.approx(0.08)


def test_mismatched_scan_reference(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    scans = pd.read_csv(incoming / "polarisation.csv")
    scans.loc[scans.metal == "SS", "reference"] = "SCE"
    scans.to_csv(incoming / "polarisation.csv", index=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    with pytest.raises(ValueError, match="recorded_reference"):
        analyse(incoming)


def test_missing_ir_method(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    meta["ir_method"] = None
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    with pytest.raises(ValueError, match="ir_method"):
        analyse(incoming)


def test_ir_resistance_correction(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    area = 1e-4
    resistance = 50.0
    rows = []
    for metal, ecorr, rp in (("CS", -0.55, 0.05), ("SS", -0.35, 0.10)):
        for potential in np.linspace(-0.70, -0.30, 21):
            current = (potential - ecorr) / rp
            rows.append(
                {
                    "metal": metal,
                    "scan_id": metal.lower(),
                    "E_V": potential + current * area * resistance,
                    "j_A_m2": current,
                    "reference": "common laboratory",
                }
            )
    pd.DataFrame(rows).to_csv(incoming / "polarisation.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    for key in ("ea", "ec", "ra", "rc"):
        meta[key] = None
    meta["ir_method"] = "resistance"
    meta["uncompensated_ohm"] = resistance
    meta["scan_area_m2"] = area
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = analyse(incoming)
    assert decision["measurement"]["ir_correction"] == "E = E_meas - j A Ru"
    assert decision["derived_kinetics"]["ea"] == pytest.approx(-0.55, abs=2e-3)
    assert decision["derived_kinetics"]["ec"] == pytest.approx(-0.35, abs=2e-3)


def test_ir_fold_rejected(tmp_path, monkeypatch):
    incoming = tmp_path / "incoming"
    _write_fixture(incoming)
    rows = []
    for metal in ("CS", "SS"):
        for potential, current in ((-0.70, 0.0), (-0.60, 2.0), (-0.50, 2.1)):
            rows.append(
                {
                    "metal": metal,
                    "scan_id": metal.lower(),
                    "E_V": potential,
                    "j_A_m2": current,
                    "reference": "common laboratory",
                }
            )
    pd.DataFrame(rows).to_csv(incoming / "polarisation.csv", index=False)
    meta = json.loads((incoming / "metadata.json").read_text(encoding="utf8"))
    for key in ("ea", "ec", "ra", "rc"):
        meta[key] = None
    meta["ir_method"] = "resistance"
    meta["uncompensated_ohm"] = 1000.0
    meta["scan_area_m2"] = 1e-4
    (incoming / "metadata.json").write_text(json.dumps(meta), encoding="utf8")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    with pytest.raises(ValueError, match="folded"):
        analyse(incoming)
