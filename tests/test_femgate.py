import json

from tidetrace.femgate import SOURCE, coverage, load, screen


def test_chen_scan_window():
    meta = load()
    chen = next(item for item in meta["candidates"] if item["id"] == "chen-ren-2017")
    rows = []
    for couple in chen["couples"]:
        rows.extend(coverage(couple, chen["scan_minus_V"], chen["scan_plus_V"]))
    steel = [row for row in rows if row["metal"] == "CS"]
    stainless = [row for row in rows if row["metal"] == "SS"]
    assert all(row["covered"] for row in steel)
    assert not any(row["covered"] for row in stainless)
    assert min(row["gap_below_scan_V"] for row in stainless) > 0.27


def test_gate_withholds_validation(tmp_path, monkeypatch):
    meta = json.loads(SOURCE.read_text(encoding="utf8"))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    decision = screen(meta)
    assert decision["quantitative_fem_validation"] == "withheld"
    assert decision["passed"] == 0
    assert decision["fem_error_reported"] is False
    assert decision["fitted_parameters"] == 0
    assert (tmp_path / "outputs/external/fem-gate.csv").is_file()
