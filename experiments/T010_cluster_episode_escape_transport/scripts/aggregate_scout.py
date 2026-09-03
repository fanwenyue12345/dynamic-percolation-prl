#!/usr/bin/env python3
"""Aggregate permitted outcome-blind T010 scout diagnostics only."""

import csv
import statistics
import sys
from pathlib import Path


FIELDS = (
    "tau_bond",
    "run_count",
    "completed_episode_count_mean",
    "censoring_fraction_mean",
    "duration_q10_median",
    "duration_q50_median",
    "duration_q90_median",
    "wall_seconds_median",
)


def aggregate(raw_root: Path, output: Path) -> None:
    rows = []
    for tau_directory in sorted(raw_root.glob("tau_*")):
        tau = int(tau_directory.name.split("_", 1)[1])
        summaries = []
        for path in sorted(tau_directory.glob("run*/episode_scout_run*.csv")):
            with path.open(newline="") as handle:
                summaries.extend(csv.DictReader(handle))
        if not summaries:
            continue
        number = lambda field: [float(row[field]) for row in summaries]
        rows.append({
            "tau_bond": tau,
            "run_count": len(summaries),
            "completed_episode_count_mean": statistics.mean(number("completed_episode_count")),
            "censoring_fraction_mean": statistics.mean(number("censoring_fraction")),
            "duration_q10_median": statistics.median(number("duration_q10")),
            "duration_q50_median": statistics.median(number("duration_q50")),
            "duration_q90_median": statistics.median(number("duration_q90")),
            "wall_seconds_median": statistics.median(number("wall_seconds")),
        })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: aggregate_scout.py RAW_SCOUT_DIR OUTPUT_CSV")
    aggregate(Path(sys.argv[1]), Path(sys.argv[2]))
