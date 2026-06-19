from __future__ import annotations

import numpy as np

from entropy_calc_heo.models import EntropyResult, Sublattice, SublatticeEntropy

R = 8.314462618
FRACTION_TOLERANCE = 1e-6


class FractionSumError(ValueError):
    """Raised when species fractions do not sum to one."""


def validate_fractions(sublattice: Sublattice, tolerance: float = FRACTION_TOLERANCE) -> None:
    total = sum(species.fraction for species in sublattice.species)
    if abs(total - 1.0) > tolerance:
        raise FractionSumError(
            f"Fractions for sublattice '{sublattice.name}' must sum to 1.0; actual sum is {total:.6g}."
        )
    for species in sublattice.species:
        if species.fraction < 0:
            raise ValueError(f"Fraction for {species.element} cannot be negative.")


def sublattice_entropy(sublattice: Sublattice) -> float:
    validate_fractions(sublattice)
    fractions = np.array([species.fraction for species in sublattice.species], dtype=float)
    terms = np.where(fractions > 0.0, fractions * np.log(fractions), 0.0)
    return float(-R * np.sum(terms))


def classify_cation_entropy(entropy_j_mol_k: float) -> str:
    entropy_r = entropy_j_mol_k / R
    if entropy_r < 1.0:
        return "Low-entropy"
    if entropy_r < 1.5:
        return "Medium-entropy"
    return "High-entropy"


def composition_entropy(sublattices: list[Sublattice], classification_sublattice: str | None = None) -> EntropyResult:
    breakdown: list[SublatticeEntropy] = []
    total = 0.0
    classification_basis = 0.0

    for sublattice in sublattices:
        entropy = sublattice_entropy(sublattice)
        weighted = entropy * sublattice.multiplicity
        total += weighted
        if classification_sublattice is None or sublattice.name == classification_sublattice:
            classification_basis += weighted if classification_sublattice else entropy
        breakdown.append(
            SublatticeEntropy(
                name=sublattice.name,
                entropy_j_mol_k=entropy,
                entropy_r_units=entropy / R,
                weighted_entropy_j_mol_k=weighted,
            )
        )

    return EntropyResult(
        s_config=total,
        classification=classify_cation_entropy(classification_basis),
        breakdown=breakdown,
    )
