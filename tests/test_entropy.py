import math

import pytest

from entropy_calc_heo.entropy import R, FractionSumError, composition_entropy, sublattice_entropy
from entropy_calc_heo.io_formats import parse_site_spec
from entropy_calc_heo.models import Species, Sublattice


def test_five_equimolar_reference_is_high_entropy():
    sub = parse_site_spec("Mg:0.2,Co:0.2,Ni:0.2,Cu:0.2,Zn:0.2", 2)
    result = composition_entropy([sub])
    assert result.s_config == pytest.approx(R * math.log(5))
    assert result.classification == "High-entropy"


def test_single_species_sublattice_entropy_is_zero():
    sub = Sublattice("O", 1, [Species("O", -2, 1.0)])
    assert sublattice_entropy(sub) == pytest.approx(0.0)


def test_fraction_sum_validation_names_actual_sum():
    sub = parse_site_spec("Mg:0.5,Ni:0.47", 2)
    with pytest.raises(FractionSumError, match="0.97"):
        sublattice_entropy(sub)


def test_spinel_b_site_multiplicity():
    a_site = Sublattice("A", 1, [Species("Mg", 2, 1.0)])
    b_site = parse_site_spec("Fe:0.25,Co:0.25,Ni:0.25,Cr:0.25", 3, name="B")
    b_site = Sublattice("B", 2, b_site.species)
    result = composition_entropy([a_site, b_site])
    assert result.s_config == pytest.approx(2 * R * math.log(4))
