from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from entropy_calc_heo.models import Anion, Composition, Species, Sublattice


def parse_site_spec(site_spec: str, default_oxidation_state: float, coordination: int = 6, name: str = "cation") -> Sublattice:
    species: list[Species] = []
    for raw_item in site_spec.split(","):
        item = raw_item.strip()
        if not item:
            continue
        parts = [part.strip() for part in item.split(":")]
        if len(parts) not in {2, 3}:
            raise ValueError(f"Invalid site entry '{item}'. Expected Element:fraction[:charge].")
        element = parts[0]
        fraction = float(parts[1])
        oxidation_state = float(parts[2].replace("+", "")) if len(parts) == 3 else float(default_oxidation_state)
        species.append(Species(element=element, oxidation_state=oxidation_state, fraction=fraction))
    if not species:
        raise ValueError("Site specification must include at least one species.")
    return Sublattice(name=name, multiplicity=1.0, species=species, coordination=coordination)


def composition_from_json_payload(payload: dict[str, Any]) -> Composition:
    sublattices: list[Sublattice] = []
    for sub_payload in payload["sublattices"]:
        ox_states = sub_payload["oxidation_states"]
        species = [
            Species(element=element, oxidation_state=float(ox_states[element]), fraction=float(fraction))
            for element, fraction in sub_payload["species"].items()
        ]
        sublattices.append(
            Sublattice(
                name=sub_payload["name"],
                multiplicity=float(sub_payload["multiplicity"]),
                species=species,
                coordination=int(sub_payload.get("coordination", 6)),
            )
        )

    anion_payload = payload.get("anion", {"species": "O", "charge": -2, "stoichiometry": 1})
    anion = Anion(
        species=anion_payload.get("species", "O"),
        charge=float(anion_payload.get("charge", -2)),
        stoichiometry=float(anion_payload.get("stoichiometry", 1)),
    )
    return Composition(sublattices=sublattices, anion=anion, formula_template=payload.get("formula_template"))


def composition_from_json_file(path: str | Path) -> Composition:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return composition_from_json_payload(payload)


def read_screen_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_screen_csv(path: str | Path, rows: list[dict[str, Any]]) -> None:
    fieldnames = [
        "name",
        "site_spec",
        "s_config_j_mol_k",
        "classification",
        "r_avg",
        "delta_percent",
        "delta_flag",
        "charge_balanced",
        "pass",
        "reason",
    ]
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
