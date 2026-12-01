"""Integration tests for the example CLI using committed synthetic data."""

from pathlib import Path

from click.testing import CliRunner

from example.scripts.example_script import example_cli

DATA = Path(__file__).resolve().parents[1] / "data" / "counts.csv"


def test_example_cli_integration() -> None:
    """Verify the full CLI command reads CSV data and formats device means."""
    result = CliRunner().invoke(example_cli, ["--input", str(DATA)])
    assert result.exit_code == 0
    assert "DEV-A\t175.00" in result.output
    assert "DEV-B\t210.00" in result.output
