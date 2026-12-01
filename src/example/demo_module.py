"""Module for summarizing daily device counts from CSV files."""

from pathlib import Path
from typing import Union

import pandas as pd


def summarize_devices(csv_path: Union[str, Path]) -> dict[str, float]:
    """Calculate the mean daily count per device from a CSV file.

    Rows sharing the same device and date are summed before taking the daily mean.
    """
    counts = pd.read_csv(csv_path)
    if "daily_count" not in counts.columns:
        raise ValueError("no daily_count column in the CSV")

    device_col = "device_id" if "device_id" in counts.columns else "device"
    if device_col not in counts.columns:
        raise ValueError("no device column in the CSV")

    if "date" in counts.columns:
        per_day = counts.groupby([device_col, "date"])["daily_count"].sum()
        return per_day.groupby(device_col).mean().to_dict()

    return counts.groupby(device_col)["daily_count"].mean().to_dict()
