from __future__ import annotations

import numpy as np

from entropy_calc_heo.ionic_radii_db import RadiiDatabase
from entropy_calc_heo.models import DistortionResult, Sublattice

DELTA_SINGLE_PHASE_THRESHOLD = 6.6


def distortion_parameter(
    sublattice: Sublattice,
    radii_db: RadiiDatabase | None = None,
    threshold: float = DELTA_SINGLE_PHASE_THRESHOLD,
) -> DistortionResult:
    db = radii_db or RadiiDatabase()
    fractions = np.array([species.fraction for species in sublattice.species], dtype=float)
    radii = np.array(
        [
            db.get_radius(species.element, species.oxidation_state, sublattice.coordination)
            for species in sublattice.species
        ],
        dtype=float,
    )
    r_avg = float(np.sum(fractions * radii))
    delta = float(100.0 * np.sqrt(np.sum(fractions * (1.0 - radii / r_avg) ** 2)))
    return DistortionResult(r_avg=r_avg, delta_percent=delta, stable_by_delta=delta < threshold)
