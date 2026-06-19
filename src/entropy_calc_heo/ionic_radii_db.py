from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from typing import Any


class RadiusLookupError(KeyError):
    """Raised when a requested ionic radius is not available."""


def _state_key(oxidation_state: float) -> str:
    if float(oxidation_state).is_integer():
        return str(int(oxidation_state))
    return str(oxidation_state)


def user_radii_path() -> Path:
    return Path.home() / ".config" / "entropy-calc-heo" / "custom_radii.json"


class RadiiDatabase:
    def __init__(self, custom_path: Path | None = None) -> None:
        self.custom_path = custom_path or user_radii_path()
        self._data = self._load_bundled()
        self._merge_custom()

    def get_radius(self, element: str, oxidation_state: float, coordination: int) -> float:
        state = _state_key(oxidation_state)
        coord = str(int(coordination))
        try:
            return float(self._data["radii"][element][state][coord])
        except KeyError as exc:
            raise RadiusLookupError(
                "No ionic radius for "
                f"{element}{state}+ at coordination {coord}. Add one with: "
                "entropy-calc-heo radii add --element "
                f"{element} --oxidation-state {state} --coordination {coord} --radius <angstrom>"
            ) from exc

    def list_element(self, element: str | None = None) -> dict[str, Any]:
        radii = self._data["radii"]
        if element is None:
            return radii
        return radii.get(element, {})

    def add_radius(self, element: str, oxidation_state: float, coordination: int, radius: float) -> Path:
        data = {"radii": {}}
        if self.custom_path.exists():
            data = json.loads(self.custom_path.read_text(encoding="utf-8"))
        data.setdefault("radii", {}).setdefault(element, {}).setdefault(_state_key(oxidation_state), {})[
            str(int(coordination))
        ] = float(radius)
        self.custom_path.parent.mkdir(parents=True, exist_ok=True)
        self.custom_path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return self.custom_path

    @staticmethod
    def _load_bundled() -> dict[str, Any]:
        data_path = files("entropy_calc_heo.data").joinpath("shannon_radii.json")
        return json.loads(data_path.read_text(encoding="utf-8"))

    def _merge_custom(self) -> None:
        if not self.custom_path.exists():
            return
        custom = json.loads(self.custom_path.read_text(encoding="utf-8"))
        for element, states in custom.get("radii", {}).items():
            self._data.setdefault("radii", {}).setdefault(element, {})
            for state, coords in states.items():
                self._data["radii"][element].setdefault(state, {}).update(coords)
