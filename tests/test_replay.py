import pytest

from tidetrace import study
from tidetrace.synthetic import events, replay


def test_causal():
    a = replay()
    b = replay(events[:-1] + [(4, 20, "µm")])
    assert a.forecast_um.equals(b.forecast_um)
    assert a.iloc[1:5].quality.tolist() == [
        "duplicate",
        "stale",
        "incompatible unit",
        "missing or invalid",
    ]
    assert a.iloc[1:5].gain_after.nunique() == 1
    assert a.iloc[-2].improved and not a.iloc[-1].improved
    assert replay(events + events).iloc[-1].last_um == a.iloc[-1].last_um
    assert a.equals(replay())


def test_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(study, "raw", tmp_path)
    with pytest.raises(SystemExit, match="fetch"):
        study.measured()
