"""Unit tests for summarize_devices covering normal, edge, and invalid cases."""

from pathlib import Path

import pytest

from example.demo_module import summarize_devices


def write_counts(path: Path, counts: list[int]) -> Path:
    """Write a single-device CSV file with one row per day."""
    rows = ["device_id,date,daily_count"]
    for idx, val in enumerate(counts, start=1):
        rows.append(f"A,2025-01-{idx:02d},{val}")
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    return path


def test_mean_daily_count_per_device(tmp_path: Path) -> None:
    """Verify basic per-device mean calculation with small hand-checked input."""
    path = tmp_path / "counts.csv"
    path.write_text(
        "device_id,date,daily_count\n"
        "A,2025-01-01,1\n"
        "A,2025-01-02,2\n"
        "B,2025-01-01,10\n",
        encoding="utf-8",
    )
    assert summarize_devices(path) == {
        "A": pytest.approx(1.5),
        "B": pytest.approx(10.0),
    }


@pytest.mark.parametrize(
    "counts, expected",
    [
        ([1, 2], 1.5),
        ([10], 10.0),
        ([0, 0, 3], 1.0),
    ],
)
def test_mean_of_one_device(tmp_path: Path, counts: list[int], expected: float) -> None:
    """Verify that zero-count days are preserved in the daily mean."""
    path = write_counts(tmp_path / "c.csv", counts)
    assert summarize_devices(path)["A"] == pytest.approx(expected)


def test_same_date_counts_as_one_day(tmp_path: Path) -> None:
    """Verify multiple rows on the same device and date are summed first."""
    path = tmp_path / "counts.csv"
    path.write_text(
        "device_id,date,daily_count\n"
        "A,2025-01-01,4\n"
        "A,2025-01-01,6\n"
        "A,2025-01-02,10\n",
        encoding="utf-8",
    )
    assert summarize_devices(path) == {"A": pytest.approx(10.0)}


def test_missing_daily_count_column_raises(tmp_path: Path) -> None:
    """Verify a clear ValueError is raised when daily_count is missing."""
    bad = tmp_path / "bad.csv"
    bad.write_text("device_id,date,count\nA,2025-01-01,5\n", encoding="utf-8")
    with pytest.raises(ValueError, match="daily_count"):
        summarize_devices(bad)


def test_missing_device_column_raises(tmp_path: Path) -> None:
    """Verify a clear ValueError is raised when device column is missing."""
    bad = tmp_path / "bad_device.csv"
    bad.write_text("sensor,date,daily_count\nA,2025-01-01,5\n", encoding="utf-8")
    with pytest.raises(ValueError, match="device"):
        summarize_devices(bad)


def test_summarize_devices_without_date_column(tmp_path: Path) -> None:
    """Verify mean calculation works when the optional date column is absent."""
    path = tmp_path / "no_date.csv"
    path.write_text(
        "device,daily_count\n" "DEV-A,10\n" "DEV-A,20\n",
        encoding="utf-8",
    )
    assert summarize_devices(path) == {"DEV-A": pytest.approx(15.0)}


def test_example_cli_unit(tmp_path: Path) -> None:
    """Verify CLI output formatting directly in unit tests."""
    from click.testing import CliRunner

    from example.scripts.example_script import example_cli

    path = tmp_path / "cli.csv"
    path.write_text(
        "device_id,date,daily_count\n" "DEV-X,2025-01-01,12\n",
        encoding="utf-8",
    )
    result = CliRunner().invoke(example_cli, ["--input", str(path)])
    assert result.exit_code == 0
    assert "DEV-X\t12.00" in result.output
