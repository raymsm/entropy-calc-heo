from entropy_calc_heo.charge_balance import check_charge_balance
from entropy_calc_heo.io_formats import parse_site_spec
from entropy_calc_heo.models import Anion


def test_mgo_style_charge_balance_is_balanced():
    sub = parse_site_spec("Mg:1.0", 2)
    result = check_charge_balance([sub], Anion("O", -2, 1))
    assert result.balanced
    assert result.warning is None


def test_charge_warning_mentions_compensation_mechanisms():
    sub = parse_site_spec("Mg:0.5,Fe:0.5:+3", 2)
    result = check_charge_balance([sub], Anion("O", -2, 1))
    assert not result.balanced
    assert "oxygen non-stoichiometry" in result.warning
    assert "mixed valence" in result.warning
