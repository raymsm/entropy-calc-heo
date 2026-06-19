from pathlib import Path

from click.testing import CliRunner

from entropy_calc_heo.cli import cli


def test_single_cli_smoke():
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "single",
            "--site",
            "Mg:0.2,Co:0.2,Ni:0.2,Cu:0.2,Zn:0.2",
            "--coordination",
            "6",
            "--oxidation-state",
            "2",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "13.38" in result.output
    assert "High-entropy" in result.output


def test_screen_cli_smoke(tmp_path: Path):
    runner = CliRunner()
    fixture = Path(__file__).parent / "fixtures" / "sample_screen.csv"
    output = tmp_path / "ranked.csv"
    result = runner.invoke(
        cli,
        ["screen", "--input", str(fixture), "--output", str(output), "--min-entropy-class", "high", "--max-delta", "6.6"],
    )
    assert result.exit_code == 0, result.output
    contents = output.read_text(encoding="utf-8")
    assert "canonical" in contents
    assert "True" in contents
    assert "False" in contents
