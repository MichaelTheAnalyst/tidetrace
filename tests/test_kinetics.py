import pytest

from tidetrace.kinetics import (
    LinearLaw,
    OutOfRange,
    OxygenLimitLaw,
    ScanLaw,
    intercept,
    linear_scan,
    local_resistance,
)
from tidetrace.kinetics_study import laws_from_linear, linear_laws
from tidetrace.model import D, field, field_laws


def test_linear_scan_recovery():
    law = ScanLaw(*linear_scan(D["ea"], D["ra"], -0.75, -0.30))
    assert intercept(law, D["ea"]) == pytest.approx(D["ea"], abs=2e-4)
    assert local_resistance(law, D["ea"]) == pytest.approx(D["ra"], rel=0.02)
    with pytest.raises(OutOfRange):
        law.value(-0.90)


def test_scan_fem_matches_linear():
    linear = field()[0]
    scan = field_laws(D, laws_from_linear(D))[0]
    direct = field_laws(D, linear_laws())[0]
    assert scan["mean"] == pytest.approx(linear["mean"], rel=0.01)
    assert direct["mean"] == pytest.approx(linear["mean"], rel=1e-6)
    assert scan["balance"] < 1e-6


def test_oxygen_cap_reduces_or_equals_linear():
    linear = field()[0]["mean"]
    limited = field_laws(D, laws_from_linear(D, limited=True))[0]
    assert limited["mean"] <= linear + 1e-9
    assert limited["balance"] < 1e-6
    law = OxygenLimitLaw(LinearLaw(D["ec"], D["rc"]), 0.33)
    assert law.value(-0.70) == pytest.approx(-0.33)


def test_intercept_sign():
    law = LinearLaw(-0.55, 0.05)
    assert law.value(-0.55) == pytest.approx(0)
    assert law.value(-0.45) > 0
