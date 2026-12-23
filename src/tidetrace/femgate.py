"""Apply the predeclared FEM validation gate. No fitting."""

import json
from pathlib import Path

import pandas as pd

SOURCE = Path("data/fem-candidates.json")
RULES = {
    1: "pair is carbon steel with stainless steel only",
    2: "electrolyte is aqueous NaCl",
    3: "measured galvanic current with units and timing",
    4: "reconstructable cell geometry",
    5: "independent kinetics cover the mixed potential",
    6: "conductivity or justified solution metadata",
    7: "charge closure if segment currents are used",
    8: "cell can be represented by the coplanar model",
}


def load(path=SOURCE):
    return json.loads(Path(path).read_text(encoding="utf8"))


def coverage(couple, minus, plus):
    """Scan window is relative to the published open-circuit potential."""
    rows = []
    for metal, ocp in (("CS", couple["ocp_cs_V"]), ("SS", couple["ocp_ss_V"])):
        low, high = ocp - minus, ocp + plus
        mixed = couple["mixed_V"]
        rows.append(
            {
                "cathode": couple["cathode"],
                "metal": metal,
                "ocp_V": ocp,
                "scan_low_V": low,
                "scan_high_V": high,
                "mixed_V": mixed,
                "gap_below_scan_V": max(0.0, low - mixed),
                "covered": low <= mixed <= high,
                "ig_uA_cm2": couple["ig_uA_cm2"],
            }
        )
    return rows


def screen(meta=None):
    meta = load() if meta is None else meta
    table = []
    diagnostics = []
    for item in meta["candidates"]:
        failed = list(item["failed_rules"])
        table.append(
            {
                "id": item["id"],
                "citation": item["citation"],
                "read": item["read"],
                "pair": item["pair"],
                "electrolyte": item["electrolyte"],
                "quantity": item["quantity"],
                "failed_rules": ",".join(str(n) for n in failed),
                "failed_text": "; ".join(RULES[n] for n in failed),
                "passes": not failed,
                "notes": item["notes"],
            }
        )
        if item["id"] == "chen-ren-2017":
            for couple in item["couples"]:
                diagnostics.extend(
                    coverage(couple, item["scan_minus_V"], item["scan_plus_V"])
                )
    frame = pd.DataFrame(table)
    cover = pd.DataFrame(diagnostics)
    passed = frame.query("passes")
    decision = {
        "quantitative_fem_validation": "pass" if len(passed) else "withheld",
        "candidates": len(frame),
        "passed": len(passed),
        "chen_ss_covered": bool(cover.query("metal=='SS'").covered.all())
        if len(cover)
        else False,
        "chen_cs_covered": bool(cover.query("metal=='CS'").covered.all())
        if len(cover)
        else False,
        "fitted_parameters": 0,
        "fem_error_reported": False,
    }
    directory = Path("outputs/external")
    directory.mkdir(parents=True, exist_ok=True)
    frame.to_csv(directory / "fem-gate.csv", index=False)
    cover.to_csv(directory / "chen-coverage.csv", index=False)
    (directory / "fem-gate.json").write_text(json.dumps(decision, indent=2))
    print(frame[["id", "passes", "failed_rules"]].to_string(index=False))
    print(cover.to_string(index=False))
    print(json.dumps(decision, indent=2))
    return decision
