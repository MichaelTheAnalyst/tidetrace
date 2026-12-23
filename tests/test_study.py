import pandas as pd
import pytest
import requests

from tidetrace import study
from tidetrace.data import checked


def test_offline(monkeypatch, tmp_path):
    def deny(*args, **kwargs):
        pytest.fail("Offline path attempted network access")

    monkeypatch.setattr(requests.Session, "request", deny)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    study.offline()
    frame = pd.read_csv("outputs/scenarios.csv")
    assert len(frame) == 15
    for _, group in frame.groupby("k"):
        assert group["mean"].is_monotonic_increasing
        assert (group.strip > group["mean"]).all()
        assert (group.balance < 1e-6).all()
    matched = frame.query("k==1").set_index("ratio")
    assert matched.loc[4, "mean"] / matched.loc[1, "mean"] == pytest.approx(
        1.706, abs=0.001
    )


def test_bad_download():
    with pytest.raises(ValueError, match="Checksum"):
        checked(study.book, b"<html>")


def test_split(monkeypatch, tmp_path):
    path = study.raw.resolve()
    if not (path / study.book).is_file():
        pytest.skip("Optional Zenodo workbook missing")
    split = study.Path("experiments/split.json").read_bytes()
    monkeypatch.setattr(study, "raw", path)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "experiments").mkdir()
    (tmp_path / "experiments/split.json").write_bytes(split)
    study.measured()
    frame = pd.read_csv("outputs/endpoints.csv")
    assert frame.source.nunique() == len(frame) == 18
    assert frame.query("role=='calibration'").source.tolist() == ["Sheet1!H7:I7"]
    test = pd.read_csv("outputs/empirical-test.csv")
    assert test.source.tolist() == [f"Sheet1!H{i}:I{i}" for i in (8, 9, 10)]
    assert test.linear_absolute.mean() == pytest.approx(4.148954, abs=1e-6)
