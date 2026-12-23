import json

import numpy as np
import pytest

from tidetrace.external import SOURCE, band, circles, contrast, simulated


def test_digitisation():
    data = circles(json.loads(SOURCE.read_text(encoding="utf8")))
    assert len(data) == data.source.nunique() == 20
    assert data.iloc[0].magnitude_A_m2 == pytest.approx(0.189, abs=0.002)
    a, b = [contrast(g) for _, g in data.groupby("metal")]
    assert a["upper_A_m2"] < b["lower_A_m2"]
    assert a["contrast_low"] > 0 and b["contrast_low"] < 0 < b["contrast_high"]
    for _, g in data.groupby("metal"):
        assert g.x_cm.abs().is_monotonic_increasing


def test_clipped_linear_mean():
    x = np.array([0, 0.2, 0.65, 1])
    assert band(x, 2 * x + 3, 0.1, 0.7) == pytest.approx(3.8)


def test_orientation():
    results = list(simulated(2))
    assert len(results) == 30
    assert all(row["near_A_m2"] > row["far_A_m2"] for row in results)
