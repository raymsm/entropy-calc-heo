import pytest

from entropy_calc_heo.distortion import distortion_parameter
from entropy_calc_heo.io_formats import parse_site_spec
from entropy_calc_heo.models import Species, Sublattice


def test_identical_radii_have_zero_delta():
    sub = Sublattice(
        "cation",
        1,
        [Species("Mg", 2, 0.5), Species("Mg", 2, 0.5)],
        coordination=6,
    )
    assert distortion_parameter(sub).delta_percent == pytest.approx(0.0)


def test_delta_matches_hand_calculation():
    sub = parse_site_spec("Mg:0.5,Ni:0.5", 2, coordination=6)
    result = distortion_parameter(sub)
    # r_avg = 0.5*0.72 + 0.5*0.69 = 0.705;
    # delta = 100*sqrt(0.5*(1-0.72/0.705)^2 + 0.5*(1-0.69/0.705)^2)
    assert result.r_avg == pytest.approx(0.705)
    assert result.delta_percent == pytest.approx(2.127659574)
