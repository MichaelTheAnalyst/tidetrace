import numpy as np
import pytest

from tidetrace.model import D, field, uniform


@pytest.mark.parametrize("ratio,E,j", [(1, -0.5, 0.1), (3, -0.45, 0.15)])
def test_hand(ratio, E, j):
    v = uniform(dict(D, ea=-0.6, ec=-0.4, ra=1, rc=1, width=0.1, ratio=ratio))
    assert np.allclose(
        list(v.values()), [E, E, j, -j / ratio, j * 0.001], atol=1e-13, rtol=0
    )


def test_field():
    s = field()[0]
    assert s["I_A"] > 0 > s["Ic_A"] and s["balance"] < 1e-6
