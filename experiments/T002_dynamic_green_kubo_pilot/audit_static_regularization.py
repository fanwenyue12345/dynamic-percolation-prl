#!/usr/bin/env python3
"""Audit parity-aware static Green--Kubo estimators against direct stationary MSD."""

import csv
import sys
from pathlib import Path

from static_gk_regularization import (
    direct_endpoint_diffusion,
    fejer_diffusion,
    mean_sem,
    two_step_fejer_diffusion,
    two_step_zero_frequency_diffusion,
)


HORIZON = 256
BLOCKS = HORIZON // 2
RUN_IDS = range(1, 9)
PASS_Z = 2.0


def read_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def paired_summary(values, baseline):
    difference = [value - reference for value, reference in zip(values, baseline)]
    mean, sem = mean_sem(values)
    difference_mean, difference_sem = mean_sem(difference)
    return mean, sem, difference_mean, difference_sem, abs(difference_mean) / difference_sem


def main(task_directory):
    task = Path(task_directory)
    per_run = []
    zero_frequency, one_step_fejer, two_step_fejer, direct_endpoint, direct_slope = [], [], [], [], []
    for run_id in RUN_IDS:
        curve = read_rows(task / "data/processed/per_run" / f"static_run{run_id:02d}.csv")
        summary = read_rows(task / "data/processed/per_run" / f"static_run{run_id:02d}_summary.csv")[0]
        correlation = [float(row["velocity_correlation"]) for row in curve]
        msd = [float(row["direct_stationary_msd"]) for row in curve]
        two_step_zero = two_step_zero_frequency_diffusion(correlation, BLOCKS)
        fejer_one = fejer_diffusion(correlation, HORIZON)
        fejer_two = two_step_fejer_diffusion(correlation, BLOCKS)
        endpoint = direct_endpoint_diffusion(msd, HORIZON)
        slope = float(summary["D_MSD_slope_128_256"])
        zero_frequency.append(two_step_zero)
        one_step_fejer.append(fejer_one)
        two_step_fejer.append(fejer_two)
        direct_endpoint.append(endpoint)
        direct_slope.append(slope)
        per_run.append({
            "run_id": run_id,
            "two_step_zero_frequency_D": two_step_zero,
            "one_step_fejer_D": fejer_one,
            "two_step_fejer_D": fejer_two,
            "direct_endpoint_D": endpoint,
            "direct_slope_D": slope,
        })

    zero_mean, zero_sem = mean_sem(zero_frequency)
    one = paired_summary(one_step_fejer, direct_endpoint)
    two = paired_summary(two_step_fejer, direct_endpoint)
    endpoint_mean, endpoint_sem = mean_sem(direct_endpoint)
    slope_mean, slope_sem = mean_sem(direct_slope)
    summary = [
        {
            "estimator": "two_step_zero_frequency_cutoff_T256",
            "target": "exact_static_asymptotic_D=0",
            "estimate_mean": zero_mean,
            "estimate_sem_outer_run": zero_sem,
            "baseline_mean": 0.0,
            "baseline_sem_outer_run": 0.0,
            "paired_difference_mean": zero_mean,
            "paired_difference_sem_outer_run": zero_sem,
            "comparison_z": abs(zero_mean) / zero_sem,
            "passes_predeclared_z_le_2": abs(zero_mean) / zero_sem <= PASS_Z,
        },
        {
            "estimator": "one_step_fejer_T256",
            "target": "direct_stationary_MSD(256)/(4*256)",
            "estimate_mean": one[0], "estimate_sem_outer_run": one[1],
            "baseline_mean": endpoint_mean, "baseline_sem_outer_run": endpoint_sem,
            "paired_difference_mean": one[2], "paired_difference_sem_outer_run": one[3],
            "comparison_z": one[4], "passes_predeclared_z_le_2": one[4] <= PASS_Z,
        },
        {
            "estimator": "two_step_fejer_T256",
            "target": "direct_stationary_MSD(256)/(4*256)",
            "estimate_mean": two[0], "estimate_sem_outer_run": two[1],
            "baseline_mean": endpoint_mean, "baseline_sem_outer_run": endpoint_sem,
            "paired_difference_mean": two[2], "paired_difference_sem_outer_run": two[3],
            "comparison_z": two[4], "passes_predeclared_z_le_2": two[4] <= PASS_Z,
        },
        {
            "estimator": "direct_stationary_MSD_slope_128_256",
            "target": "diagnostic_only_not_an_asymptotic_static_D",
            "estimate_mean": slope_mean, "estimate_sem_outer_run": slope_sem,
            "baseline_mean": 0.0, "baseline_sem_outer_run": 0.0,
            "paired_difference_mean": slope_mean, "paired_difference_sem_outer_run": slope_sem,
            "comparison_z": abs(slope_mean) / slope_sem,
            "passes_predeclared_z_le_2": False,
        },
    ]
    tables = task / "tables"
    tables.mkdir(exist_ok=True)
    for name, rows in (("static_gk_regularization_per_run.csv", per_run),
                       ("static_gk_regularization_summary.csv", summary)):
        with (tables / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: audit_static_regularization.py TASK_DIRECTORY")
    main(sys.argv[1])
