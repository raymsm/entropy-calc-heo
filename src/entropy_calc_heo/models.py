from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Species:
    element: str
    oxidation_state: float
    fraction: float


@dataclass(frozen=True)
class Sublattice:
    name: str
    multiplicity: float
    species: list[Species]
    coordination: int = 6


@dataclass(frozen=True)
class Anion:
    species: str = "O"
    charge: float = -2.0
    stoichiometry: float = 1.0


@dataclass(frozen=True)
class Composition:
    sublattices: list[Sublattice]
    anion: Anion
    formula_template: str | None = None


@dataclass(frozen=True)
class SublatticeEntropy:
    name: str
    entropy_j_mol_k: float
    entropy_r_units: float
    weighted_entropy_j_mol_k: float


@dataclass(frozen=True)
class EntropyResult:
    s_config: float
    classification: str
    breakdown: list[SublatticeEntropy]


@dataclass(frozen=True)
class DistortionResult:
    r_avg: float
    delta_percent: float
    stable_by_delta: bool


@dataclass(frozen=True)
class ChargeBalanceResult:
    required_total_cation_charge: float
    actual_total_cation_charge: float
    balanced: bool
    warning: str | None = None
