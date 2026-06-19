# entropy-calc-heo

`entropy-calc-heo` is a Python CLI for rapid, first-pass screening of high-entropy oxide (HEO) compositions. It calculates ideal configurational entropy, estimates ionic-size mismatch from Shannon-type radii, and reports nominal charge-balance warnings before a candidate moves into sol-gel synthesis or other lab workflows.

Developed by [Mousom Roy](https://github.com/raymsm) (`raymsm`), PhD Researcher in Materials Science and Nanotech, working across high-entropy materials, defect-engineered materials, environmental remediation, automation, software, and mechatronic systems.

This is a research-support tool for materials scientists. It is intentionally lightweight, local, scriptable, and honest about the limits of ideal-mixing heuristics.

## Why This Exists

High-entropy oxide exploration often starts with a large design space: many possible cation sets, oxidation states, site occupancies, and crystal-chemistry constraints. `entropy-calc-heo` helps narrow that space by answering practical early questions:

- Does the engineered cation sublattice clear the conventional high-entropy threshold?
- Is the cation radius mismatch plausibly manageable?
- Does the nominal oxidation-state assignment balance against oxygen?
- Which candidates in a CSV screen deserve closer human inspection?

It does not replace synthesis, characterization, phase-diagram work, or thermodynamic modeling. It gives researchers a fast computational checkpoint.

## Install

```bash
pip install -e ".[dev]"
```

Run tests:

```bash
pytest
```

## Quick Example

Canonical rock-salt entropy-stabilized oxide composition:

```bash
entropy-calc-heo single --site "Mg:0.2,Co:0.2,Ni:0.2,Cu:0.2,Zn:0.2" --coordination 6 --oxidation-state 2
```

Expected result: five equimolar cations on one cation site give `R*ln(5) = 13.38 J/mol*K`, above the conventional `1.5R` high-entropy threshold. The command also reports average cation radius, delta, and nominal charge balance against `O2-`.

## Commands

Single cation sublattice:

```bash
entropy-calc-heo single --site "Mg:0.2,Fe:0.2:+3,Ni:0.6:+2" --coordination 6 --oxidation-state 2
```

Multi-sublattice oxide, such as perovskite or spinel:

```bash
entropy-calc-heo sublattice --file perovskite_candidate.json
```

Batch screening:

```bash
entropy-calc-heo screen --input candidates.csv --output ranked.csv --min-entropy-class high --max-delta 6.6
```

Input CSV columns are `name,site_spec`, with optional `coordination`. Rows that fail filters are kept in the output and marked `pass=False`, so a researcher can see why a candidate was excluded.

Ionic radius lookup and user-local overrides:

```bash
entropy-calc-heo radii lookup --element Ni --oxidation-state 2 --coordination 6
entropy-calc-heo radii add --element X --oxidation-state 3 --coordination 6 --radius 0.74
entropy-calc-heo radii list --element Fe
```

`radii add` writes to `~/.config/entropy-calc-heo/custom_radii.json`, which is checked before bundled package data.

## JSON Input Schema

```json
{
  "formula_template": "ABO3",
  "sublattices": [
    {
      "name": "A",
      "multiplicity": 1,
      "species": {"La": 0.2, "Sr": 0.2, "Ca": 0.2, "Ba": 0.2, "Nd": 0.2},
      "oxidation_states": {"La": 3, "Sr": 2, "Ca": 2, "Ba": 2, "Nd": 3},
      "coordination": 12
    },
    {
      "name": "B",
      "multiplicity": 1,
      "species": {"Fe": 0.2, "Co": 0.2, "Ni": 0.2, "Mn": 0.2, "Cr": 0.2},
      "oxidation_states": {"Fe": 3, "Co": 3, "Ni": 3, "Mn": 3, "Cr": 3},
      "coordination": 6
    }
  ],
  "anion": {"species": "O", "charge": -2, "stoichiometry": 3}
}
```

## Model

For each sublattice, the ideal mixing entropy is:

```text
S = -R * sum(x_i * ln(x_i))
```

The total configurational entropy is the site-multiplicity-weighted sum:

```text
S_config = R * sum_alpha n_alpha * (-sum_i x_alpha,i * ln(x_alpha,i))
```

Cation-site entropy classes:

| Cation-site entropy | Class |
| --- | --- |
| `< 1.0R` | Low-entropy |
| `1.0R` to `< 1.5R` | Medium-entropy |
| `>= 1.5R` | High-entropy |

The ionic-size mismatch parameter is:

```text
delta (%) = 100 * sqrt(sum(x_i * (1 - r_i / r_avg)^2))
```

## Limitations

This is an ideal-mixing model. It ignores enthalpic interactions, short-range order, vibrational entropy, kinetic constraints, and phase-diagram information.

The `delta < 6.6%` threshold is carried over from metallic high-entropy alloy literature. It is a heuristic, not a phase-diagram-validated rule for oxides.

Charge-balance checking is nominal. It does not quantitatively model oxygen vacancy compensation, oxygen non-stoichiometry, or mixed-valence speciation.

The bundled ionic radii file is a starter dataset, not a complete Shannon table. Use `entropy-calc-heo radii add` for project-specific or missing values.

## Developer

Mousom Roy (`raymsm`) works on high-entropy materials, defect-engineered materials, environmental remediation technologies, automation, and scientific software.

- GitHub: [github.com/raymsm](https://github.com/raymsm)
- Website: [raymsm.com](https://www.raymsm.com/)
- Email: [ceo@raymsm.com](mailto:ceo@raymsm.com)

## License

Apache License 2.0. See [LICENSE](LICENSE).
