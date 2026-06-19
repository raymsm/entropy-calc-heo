from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import click
from rich.console import Console
from rich.table import Table

from entropy_calc_heo import __version__
from entropy_calc_heo.charge_balance import check_charge_balance
from entropy_calc_heo.distortion import DELTA_SINGLE_PHASE_THRESHOLD, distortion_parameter
from entropy_calc_heo.entropy import R, composition_entropy
from entropy_calc_heo.io_formats import (
    composition_from_json_file,
    parse_site_spec,
    read_screen_csv,
    write_screen_csv,
)
from entropy_calc_heo.ionic_radii_db import RadiiDatabase
from entropy_calc_heo.models import Anion, Sublattice

console = Console()


def _result_dict(sublattices: list[Sublattice], anion: Anion) -> dict[str, Any]:
    entropy = composition_entropy(sublattices)
    distortions = {sub.name: distortion_parameter(sub) for sub in sublattices}
    charge = check_charge_balance(sublattices, anion)
    return {
        "s_config_j_mol_k": entropy.s_config,
        "classification": entropy.classification,
        "breakdown": [item.__dict__ for item in entropy.breakdown],
        "distortion": {name: result.__dict__ for name, result in distortions.items()},
        "charge_balance": charge.__dict__,
        "notes": [
            f"High-entropy threshold is 1.5R = {1.5 * R:.2f} J/mol*K.",
            "Delta < 6.6% is a heuristic carried over from metallic HEA design rules, not a validated oxide phase rule.",
        ],
    }


def _print_single_table(result: dict[str, Any]) -> None:
    table = Table(title="HEO configurational entropy")
    table.add_column("Metric")
    table.add_column("Value")
    distortion = next(iter(result["distortion"].values()))
    charge = result["charge_balance"]
    table.add_row("S_config", f"{result['s_config_j_mol_k']:.4f} J/mol*K")
    table.add_row("S_config / R", f"{result['s_config_j_mol_k'] / R:.4f}")
    table.add_row("Classification", result["classification"])
    table.add_row("r_avg", f"{distortion['r_avg']:.4f} A")
    table.add_row("delta", f"{distortion['delta_percent']:.3f}%")
    table.add_row("delta phase flag", "favorable" if distortion["stable_by_delta"] else "unfavorable")
    table.add_row("charge balance", "balanced" if charge["balanced"] else "warning")
    console.print(table)
    console.print(
        f"Max entropy for N equimolar species on one site is R*ln(N); five equimolar species give {R * 1.6094379124341003:.2f} J/mol*K."
    )
    console.print(
        "Delta < 6.6% is a heuristic borrowed from metallic HEA literature and is not rigorously validated for oxides."
    )
    if charge["warning"]:
        console.print(f"[yellow]Warning:[/yellow] {charge['warning']}")


def _print_sublattice_table(result: dict[str, Any]) -> None:
    table = Table(title="Multi-sublattice HEO entropy")
    table.add_column("Sublattice")
    table.add_column("S_site (J/mol*K)")
    table.add_column("Weighted S")
    table.add_column("delta (%)")
    for item in result["breakdown"]:
        distortion = result["distortion"][item["name"]]
        table.add_row(
            item["name"],
            f"{item['entropy_j_mol_k']:.4f}",
            f"{item['weighted_entropy_j_mol_k']:.4f}",
            f"{distortion['delta_percent']:.3f}",
        )
    console.print(table)
    console.print(f"Total S_config: {result['s_config_j_mol_k']:.4f} J/mol*K ({result['classification']})")
    charge = result["charge_balance"]
    console.print(f"Charge balance: {'balanced' if charge['balanced'] else 'warning'}")
    if charge["warning"]:
        console.print(f"[yellow]Warning:[/yellow] {charge['warning']}")
    console.print("Delta < 6.6% is a heuristic borrowed from metallic HEA literature, not a validated oxide phase rule.")


@click.group()
@click.option("--json-output", "--json", "as_json", is_flag=True, help="Emit machine-readable JSON.")
@click.option("--verbose", is_flag=True, help="Show intermediate sums.")
@click.version_option(__version__)
@click.pass_context
def cli(ctx: click.Context, as_json: bool, verbose: bool) -> None:
    ctx.obj = {"as_json": as_json, "verbose": verbose}


@cli.command()
@click.option("--site", required=True, help="Comma-separated Element:fraction[:charge] entries.")
@click.option("--coordination", default=6, show_default=True, type=int)
@click.option("--oxidation-state", default=2.0, show_default=True, type=float)
@click.pass_context
def single(ctx: click.Context, site: str, coordination: int, oxidation_state: float) -> None:
    sublattice = parse_site_spec(site, oxidation_state, coordination)
    result = _result_dict([sublattice], Anion())
    if ctx.obj["as_json"]:
        click.echo(json.dumps(result, indent=2))
    else:
        _print_single_table(result)


@cli.command()
@click.option("--file", "file_path", required=True, type=click.Path(exists=True, dir_okay=False))
@click.pass_context
def sublattice(ctx: click.Context, file_path: str) -> None:
    composition = composition_from_json_file(file_path)
    result = _result_dict(composition.sublattices, composition.anion)
    if ctx.obj["as_json"]:
        click.echo(json.dumps(result, indent=2))
    else:
        _print_sublattice_table(result)


CLASS_ORDER = {"low": 0, "medium": 1, "high": 2}
CLASS_NORMALIZED = {"Low-entropy": "low", "Medium-entropy": "medium", "High-entropy": "high"}


@cli.command()
@click.option("--input", "input_path", required=True, type=click.Path(exists=True, dir_okay=False))
@click.option("--output", "output_path", required=True, type=click.Path(dir_okay=False))
@click.option("--min-entropy-class", default="high", type=click.Choice(["low", "medium", "high"]), show_default=True)
@click.option("--max-delta", default=DELTA_SINGLE_PHASE_THRESHOLD, type=float, show_default=True)
@click.option("--oxidation-state", default=2.0, type=float, show_default=True)
@click.pass_context
def screen(
    ctx: click.Context,
    input_path: str,
    output_path: str,
    min_entropy_class: str,
    max_delta: float,
    oxidation_state: float,
) -> None:
    output_rows: list[dict[str, Any]] = []
    for row in read_screen_csv(input_path):
        coordination = int(row.get("coordination") or 6)
        sub = parse_site_spec(row["site_spec"], oxidation_state, coordination)
        entropy = composition_entropy([sub])
        distortion = distortion_parameter(sub)
        charge = check_charge_balance([sub], Anion())
        class_pass = CLASS_ORDER[CLASS_NORMALIZED[entropy.classification]] >= CLASS_ORDER[min_entropy_class]
        delta_pass = distortion.delta_percent <= max_delta
        reasons = []
        if not class_pass:
            reasons.append(f"classification below {min_entropy_class}")
        if not delta_pass:
            reasons.append(f"delta above {max_delta}")
        output_rows.append(
            {
                "name": row.get("name", ""),
                "site_spec": row["site_spec"],
                "s_config_j_mol_k": f"{entropy.s_config:.6f}",
                "classification": entropy.classification,
                "r_avg": f"{distortion.r_avg:.6f}",
                "delta_percent": f"{distortion.delta_percent:.6f}",
                "delta_flag": "favorable" if distortion.stable_by_delta else "unfavorable",
                "charge_balanced": charge.balanced,
                "pass": class_pass and delta_pass,
                "reason": "; ".join(reasons) if reasons else "passes filters",
            }
        )

    output_rows.sort(key=lambda item: (not item["pass"], -float(item["s_config_j_mol_k"])))
    if Path(output_path).suffix.lower() == ".json":
        Path(output_path).write_text(json.dumps(output_rows, indent=2), encoding="utf-8")
    else:
        write_screen_csv(output_path, output_rows)
    if ctx.obj["as_json"]:
        click.echo(json.dumps(output_rows, indent=2))
    else:
        console.print(f"Wrote {len(output_rows)} ranked candidates to {output_path}")


@cli.group()
def radii() -> None:
    """Inspect or extend ionic radii data."""


@radii.command()
@click.option("--element", required=True)
@click.option("--oxidation-state", required=True, type=float)
@click.option("--coordination", required=True, type=int)
def lookup(element: str, oxidation_state: float, coordination: int) -> None:
    radius = RadiiDatabase().get_radius(element, oxidation_state, coordination)
    click.echo(f"{element} oxidation_state={oxidation_state:g} coordination={coordination}: {radius:.4f} A")


@radii.command()
@click.option("--element")
def list(element: str | None) -> None:
    click.echo(json.dumps(RadiiDatabase().list_element(element), indent=2, sort_keys=True))


@radii.command()
@click.option("--element", required=True)
@click.option("--oxidation-state", required=True, type=float)
@click.option("--coordination", required=True, type=int)
@click.option("--radius", required=True, type=float)
def add(element: str, oxidation_state: float, coordination: int, radius: float) -> None:
    path = RadiiDatabase().add_radius(element, oxidation_state, coordination, radius)
    click.echo(f"Added radius override to {path}")
