from __future__ import annotations

from entropy_calc_heo.models import Anion, ChargeBalanceResult, Sublattice


def check_charge_balance(
    sublattices: list[Sublattice],
    anion: Anion,
    tolerance: float = 1e-6,
) -> ChargeBalanceResult:
    required = abs(anion.charge) * anion.stoichiometry
    actual = 0.0
    for sublattice in sublattices:
        site_charge = sum(species.fraction * species.oxidation_state for species in sublattice.species)
        actual += sublattice.multiplicity * site_charge

    balanced = abs(actual - required) <= tolerance
    warning = None
    if not balanced:
        warning = (
            "Nominal cation charge does not balance the anion sublattice. Real HEOs may compensate via "
            "oxygen non-stoichiometry or mixed valence, which this tool warns about but does not model."
        )
    return ChargeBalanceResult(required, actual, balanced, warning)
