import pytest

from tidetrace.model import D, field, loss, microamps, uniform
from tidetrace.verify import slab


@pytest.mark.parametrize(
    "bad",
    [
        {"k": -1},
        {"ra": 0},
        {"reference": None},
        {"gap": -0.002},
        {"height": 0},
        {"ratio": 5},
    ],
)
def test_invalid(bad):
    with pytest.raises(ValueError):
        field(D | bad)


def test_limits():
    assert slab() < 1e-9
    assert abs(field(dict(D, ea=D["ec"]))[0]["I_A"]) < 1e-12
    assert abs(field(dict(D, k=10000))[0]["mean"] / uniform(D)["j"] - 1) < 0.001
    s = [field(D, n)[0]["I_A"] for n in (1, 2, 4)]
    assert abs(s[-1] / s[-2] - 1) < 0.02
    assert abs(field(D, mirror=True)[0]["I_A"] / s[1] - 1) < 0.001


def test_units():
    assert microamps(1) == 100
    assert loss(D, [0, 86400], [1, 1]) == pytest.approx(3.177, abs=0.002)
    assert loss(D, [0, 2, 6], [0, 2, 0]) == pytest.approx(loss(D, [0, 6], [1, 1]))
    with pytest.raises(ValueError):
        loss(D, [0, 1, 1], [1, 1, 1])
