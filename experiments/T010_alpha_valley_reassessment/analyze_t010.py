#!/usr/bin/env python3
"""Frozen-inventory alpha-valley master-law reassessment (T010).

This script reads only the committed T002 run-resolved curves.  It never opens
or produces trajectories.  The two-step convention removes the known
bipartite parity oscillation before forming the finite-difference slope.
"""

from __future__ import annotations

import csv
import json
import math
import random
import statistics
from pathlib import Path


TASK_DIR = Path(__file__).resolve().parent
SOURCE_DIR = TASK_DIR.parent / "T002_dynamic_green_kubo_pilot"
PER_RUN = SOURCE_DIR / "data" / "processed" / "per_run"
OUT_DIR = TASK_DIR / "tables"
N_BOOTSTRAP = 2000
TAIL_START_TIME = 193.0
RNG_SEED = 20260902


def mean(values):
    return sum(values) / len(values)


def sem(values):
    if len(values) < 2:
        return 0.0
    return statistics.stdev(values) / math.sqrt(len(values))


def block_parity_resolved_msd(lag, msd):
    """Return midpoint time, physical slope, and parity-regularized MSD.

    For each even pair [2m,2m+2], K is its increment divided by two physical
    steps and M is the midpoint linear interpolation.  Thus a linear MSD has
    exactly constant K and alpha=1.
    """
    times, slopes, midpoint_msd = [], [], []
    for index in range(0, len(lag) - 2, 2):
        if lag[index + 2] != lag[index] + 2:
            raise ValueError("lags must contain consecutive integer steps")
        times.append(float(lag[index] + 1))
        slopes.append((msd[index + 2] - msd[index]) / 2.0)
        midpoint_msd.append((msd[index + 2] + msd[index]) / 2.0)
    return times, slopes, midpoint_msd


def reconstruct_alpha_from_k(time, k, midpoint_msd):
    """Documented two-step version of alpha(t)=t K(t)/M(t)."""
    return [t * slope / displacement for t, slope, displacement in zip(time, k, midpoint_msd)]


def integrate_midpoint_slopes(time, k):
    """Integrate midpoint slopes with M(0)=0 under the two-step convention."""
    reconstructed = [time[0] * k[0]]
    for index in range(1, len(time)):
        delta_t = time[index] - time[index - 1]
        reconstructed.append(reconstructed[-1] + delta_t * (k[index - 1] + k[index]) / 2.0)
    return reconstructed


def normalized_master_curve(k, k0, k_infinity):
    denominator = k0 - k_infinity
    if abs(denominator) < 1e-14:
        raise ValueError("normalization is undefined when K(0)=K_infinity")
    return [(value - k_infinity) / denominator for value in k]


def read_run_curve(condition, run_id):
    filename = PER_RUN / f"{condition}_run{run_id:02d}.csv"
    with filename.open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    return [int(row["lag"]) for row in rows], [float(row["green_kubo_msd"]) for row in rows], [float(row["velocity_correlation"]) for row in rows]


def load_condition(condition):
    return [read_run_curve(condition, run_id) for run_id in range(1, 9)]


def averaged_curve(runs, indices):
    lag = runs[0][0]
    msd = [mean([runs[index][1][point] for index in indices]) for point in range(len(lag))]
    corr = [mean([runs[index][2][point] for index in indices]) for point in range(len(lag))]
    return lag, msd, corr


def first_half_time(time, phi):
    """Frozen t_m: first linearly interpolated downward crossing Phi=1/2."""
    for index in range(1, len(phi)):
        if phi[index] <= 0.5 <= phi[index - 1] and phi[index] != phi[index - 1]:
            fraction = (0.5 - phi[index - 1]) / (phi[index] - phi[index - 1])
            return time[index - 1] + fraction * (time[index] - time[index - 1])
    raise ValueError("training normalized K never reaches the frozen half-height")


def interpolate_master(x_values, y_values, x):
    """Piecewise-linear frozen training master, anchored to Phi=1 and Phi=0."""
    if x <= x_values[0]:
        return 1.0
    if x >= x_values[-1]:
        return 0.0
    for index in range(1, len(x_values)):
        if x <= x_values[index]:
            fraction = (x - x_values[index - 1]) / (x_values[index] - x_values[index - 1])
            return y_values[index - 1] + fraction * (y_values[index] - y_values[index - 1])
    return 0.0


def summarize_condition(runs, indices):
    lag, msd, corr = averaged_curve(runs, indices)
    time, k, midpoint = block_parity_resolved_msd(lag, msd)
    tail = [value for t, value in zip(time, k) if t >= TAIL_START_TIME]
    k_infinity = mean(tail)
    alpha = reconstruct_alpha_from_k(time, k, midpoint)
    phi = normalized_master_curve(k, k[0], k_infinity)
    raw_k_last = corr[0] + 2.0 * sum(corr[1:])
    return {
        "lag": lag,
        "msd": msd,
        "corr": corr,
        "time": time,
        "k": k,
        "midpoint": midpoint,
        "alpha": alpha,
        "phi": phi,
        "k0": k[0],
        "k_tail": k_infinity,
        "raw_k_last": raw_k_last,
    }


def bootstrap_reanalysis(train_runs, holdout_runs):
    rng = random.Random(RNG_SEED)
    records = []
    for _ in range(N_BOOTSTRAP):
        train_indices = [rng.randrange(8) for _ in range(8)]
        holdout_indices = [rng.randrange(8) for _ in range(8)]
        train = summarize_condition(train_runs, train_indices)
        holdout = summarize_condition(holdout_runs, holdout_indices)
        t_m_train = first_half_time(train["time"], train["phi"])
        t_m_holdout = 10.0 * t_m_train
        x_train = [value / t_m_train for value in train["time"]]
        predicted_k = [
            holdout["k_tail"] + (holdout["k0"] - holdout["k_tail"]) * interpolate_master(x_train, train["phi"], value / t_m_holdout)
            for value in holdout["time"]
        ]
        predicted_msd = integrate_midpoint_slopes(holdout["time"], predicted_k)
        predicted_alpha = reconstruct_alpha_from_k(holdout["time"], predicted_k, predicted_msd)
        observed_min_index = min(range(len(holdout["alpha"])), key=lambda index: holdout["alpha"][index])
        predicted_min_index = min(range(len(predicted_alpha)), key=lambda index: predicted_alpha[index])
        records.append({
            "observed_alpha": holdout["alpha"],
            "predicted_alpha": predicted_alpha,
            "observed_k": holdout["k"],
            "predicted_k": predicted_k,
            "observed_msd": holdout["midpoint"],
            "predicted_msd": predicted_msd,
            "observed_t_min": holdout["time"][observed_min_index],
            "observed_alpha_min": holdout["alpha"][observed_min_index],
            "predicted_t_min": holdout["time"][predicted_min_index],
            "predicted_alpha_min": predicted_alpha[predicted_min_index],
            "t_m_train": t_m_train,
            "t_m_holdout": t_m_holdout,
            "observed_k_tail": holdout["k_tail"],
            "predicted_k_tail": predicted_k[-1],
        })
    return records


def bootstrap_column(records, name, point=None):
    if point is None:
        return [record[name] for record in records]
    return [record[name][point] for record in records]


def write_csv(path, fieldnames, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    train_runs = load_condition("fast_tau10")
    holdout_runs = load_condition("dynamic_tau100")
    static_runs = load_condition("static")
    all_indices = list(range(8))
    summaries = {
        "static": summarize_condition(static_runs, all_indices),
        "fast_tau10": summarize_condition(train_runs, all_indices),
        "dynamic_tau100": summarize_condition(holdout_runs, all_indices),
    }
    records = bootstrap_reanalysis(train_runs, holdout_runs)

    cancellation_rows = []
    for condition, runs in (("static", static_runs), ("fast_tau10", train_runs), ("dynamic_tau100", holdout_runs)):
        for run_index in range(8):
            summary = summarize_condition(runs, [run_index])
            cancellation_rows.append({
                "condition": condition,
                "run_id": run_index + 1,
                "K_block_initial": summary["k0"],
                "K_block_tail_193_255": summary["k_tail"],
                "finite_window_return_cancellation": summary["k0"] - summary["k_tail"],
                "K_raw_lag256": summary["raw_k_last"],
                "raw_correlation_sum_1_256": (summary["raw_k_last"] - summary["corr"][0]) / 2.0,
            })
    write_csv(OUT_DIR / "cancellation_sum_rule.csv", list(cancellation_rows[0]), cancellation_rows)

    master_rows = []
    train_t_m = first_half_time(summaries["fast_tau10"]["time"], summaries["fast_tau10"]["phi"])
    for condition, tau in (("fast_tau10", 10.0), ("dynamic_tau100", 100.0)):
        summary = summaries[condition]
        condition_t_m = train_t_m * tau / 10.0
        for t, k, phi in zip(summary["time"], summary["k"], summary["phi"]):
            master_rows.append({
                "condition": condition,
                "role": "training" if condition == "fast_tau10" else "holdout",
                "tau_bond": tau,
                "time_midpoint": t,
                "t_over_predicted_t_m": t / condition_t_m,
                "K_block": k,
                "K_block_initial": summary["k0"],
                "K_block_tail_193_255": summary["k_tail"],
                "Phi_observed_tail_normalized": phi,
            })
    write_csv(OUT_DIR / "normalized_K_master_curves.csv", list(master_rows[0]), master_rows)

    alpha_rows = []
    number_points = len(summaries["dynamic_tau100"]["time"])
    for point in range(number_points):
        t = summaries["dynamic_tau100"]["time"][point]
        obs_alpha = bootstrap_column(records, "observed_alpha", point)
        pred_alpha = bootstrap_column(records, "predicted_alpha", point)
        obs_k = bootstrap_column(records, "observed_k", point)
        pred_k = bootstrap_column(records, "predicted_k", point)
        obs_msd = bootstrap_column(records, "observed_msd", point)
        pred_msd = bootstrap_column(records, "predicted_msd", point)
        residual = [a - b for a, b in zip(pred_alpha, obs_alpha)]
        alpha_rows.append({
            "time_midpoint": t,
            "alpha_observed_mean": mean(obs_alpha),
            "alpha_observed_sem_bootstrap_runs": sem(obs_alpha),
            "alpha_predicted_mean": mean(pred_alpha),
            "alpha_predicted_sem_bootstrap_runs": sem(pred_alpha),
            "alpha_prediction_minus_observed_mean": mean(residual),
            "alpha_prediction_minus_observed_sem_bootstrap_runs": sem(residual),
            "K_observed_mean": mean(obs_k),
            "K_predicted_mean": mean(pred_k),
            "MSD_observed_mean": mean(obs_msd),
            "MSD_predicted_from_master_mean": mean(pred_msd),
            "t_m_training_mean": mean(bootstrap_column(records, "t_m_train")),
            "t_m_holdout_predicted_mean": mean(bootstrap_column(records, "t_m_holdout")),
            "alpha_min_observed_mean": mean(bootstrap_column(records, "observed_alpha_min")),
            "t_min_observed_mean": mean(bootstrap_column(records, "observed_t_min")),
            "alpha_min_predicted_mean": mean(bootstrap_column(records, "predicted_alpha_min")),
            "t_min_predicted_mean": mean(bootstrap_column(records, "predicted_t_min")),
            "K_tail_observed_mean": mean(bootstrap_column(records, "observed_k_tail")),
            "K_tail_predicted_at_255_mean": mean(bootstrap_column(records, "predicted_k_tail")),
        })
    write_csv(OUT_DIR / "alpha_holdout_predictions.csv", list(alpha_rows[0]), alpha_rows)

    summary = {
        "inventory": {"training": "fast_tau10", "holdout": "dynamic_tau100", "outer_runs_each": 8, "p": 0.38, "horizon": 256},
        "frozen_scaling": "t_m(tau)=b*tau; b is calibrated only from fast_tau10 half-height",
        "bootstrap": {"resamples": N_BOOTSTRAP, "seed": RNG_SEED, "outer_replicate": "run_id"},
        "tail_note": "K_tail_193_255 is a finite-window normalization diagnostic, not validated 4D_infinity.",
        "t_m_training_mean": mean(bootstrap_column(records, "t_m_train")),
        "t_m_training_sem": sem(bootstrap_column(records, "t_m_train")),
        "holdout_t_min_observed_mean": mean(bootstrap_column(records, "observed_t_min")),
        "holdout_t_min_observed_sem": sem(bootstrap_column(records, "observed_t_min")),
        "holdout_alpha_min_observed_mean": mean(bootstrap_column(records, "observed_alpha_min")),
        "holdout_alpha_min_observed_sem": sem(bootstrap_column(records, "observed_alpha_min")),
        "holdout_t_min_predicted_mean": mean(bootstrap_column(records, "predicted_t_min")),
        "holdout_t_min_predicted_sem": sem(bootstrap_column(records, "predicted_t_min")),
        "holdout_alpha_min_predicted_mean": mean(bootstrap_column(records, "predicted_alpha_min")),
        "holdout_alpha_min_predicted_sem": sem(bootstrap_column(records, "predicted_alpha_min")),
        "decision": "NO-GO",
        "decision_reason": "The frozen inventory has no validated D_infinity and hence cannot meet the predeclared long-time Green--Kubo-residual requirement. Tail-normalized diagnostic predictions are reported but cannot upgrade that missing prerequisite.",
    }
    with (OUT_DIR / "analysis_summary.json").open("w") as handle:
        json.dump(summary, handle, indent=2)


if __name__ == "__main__":
    main()
