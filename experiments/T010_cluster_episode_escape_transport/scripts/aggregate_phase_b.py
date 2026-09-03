#!/usr/bin/env python3
"""Frozen Phase-B aggregation for T010 cluster-episode transport.

This program deliberately implements only the estimators and cutoffs in
PREREGISTRATION.md.  Run IDs are the only resampled uncertainty units.
"""

import csv
import hashlib
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path


HORIZON = 100000
RUN_IDS = tuple(range(1, 17))
TAUS = (1000, 10000)
MAX_LAG = 32
BOOTSTRAPS = 10000
SOURCE_ID = "5cc7f7446dc00531fe534d0f2d1024eabfab7cba"


def _mean(values):
    if not values:
        raise ValueError("mean of empty collection")
    return statistics.fmean(values)


def _quantile(values, probability):
    ordered = sorted(values)
    if not ordered:
        raise ValueError("quantile of empty collection")
    position = (len(ordered) - 1) * probability
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])


def bootstrap_mean_interval(values, seed):
    """Fixed 10,000-resample percentile interval for run-level values."""
    if len(values) != len(RUN_IDS):
        raise ValueError("bootstrap input must have exactly 16 run-level values")
    generator = random.Random(seed)
    samples = []
    for _ in range(BOOTSTRAPS):
        samples.append(_mean([values[generator.randrange(len(values))] for _ in values]))
    return _mean(values), _quantile(samples, 0.025), _quantile(samples, 0.975)


def read_csv_rows(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def unweighted_ols_slope(points):
    """OLS slope with intercept; no fit weighting or adaptive windowing."""
    if len(points) < 2:
        raise ValueError("at least two OLS points are required")
    mean_x = _mean([float(point[0]) for point in points])
    mean_y = _mean([float(point[1]) for point in points])
    numerator = sum((float(x) - mean_x) * (float(y) - mean_y) for x, y in points)
    denominator = sum((float(x) - mean_x) ** 2 for x, _ in points)
    if denominator == 0:
        raise ValueError("OLS time values are degenerate")
    return numerator / denominator


def _sequences(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[int(row["walker_id"])].append(row)
    sequences = {}
    for walker, sequence in grouped.items():
        sequence = sorted(sequence, key=lambda row: int(row["episode_index"]))
        indices = [int(row["episode_index"]) for row in sequence]
        if len(indices) != len(set(indices)):
            raise ValueError(f"duplicate episode index for walker {walker}")
        sequences[walker] = sequence
    return sequences


def decomposition_at_samples(completed, ages, sample_times):
    """Mean walker decomposition at requested times for one run.

    Every age record belongs to its current episode.  The prefix increment is
    therefore the sum of completed increments with a lower episode index.
    """
    prefixes = {}
    for walker, sequence in _sequences(completed).items():
        prefix_x = prefix_y = 0
        for row in sequence:
            index = int(row["episode_index"])
            prefixes[(walker, index)] = (prefix_x, prefix_y)
            prefix_x += int(row["dx"])
            prefix_y += int(row["dy"])
        prefixes[(walker, len(sequence))] = (prefix_x, prefix_y)
    values = defaultdict(list)
    for row in ages:
        time = int(row["time"])
        if time not in sample_times:
            continue
        walker, index = int(row["walker_id"]), int(row["episode_index"])
        if (walker, index) not in prefixes:
            raise ValueError(f"missing completed-increment prefix for walker={walker}, episode={index}")
        ax, ay = prefixes[(walker, index)]
        yx, yy = int(row["dx"]), int(row["dy"])
        escape = float(ax * ax + ay * ay)
        internal = float(yx * yx + yy * yy)
        cross = float(2 * (ax * yx + ay * yy))
        values[time].append({
            "direct": float((ax + yx) ** 2 + (ay + yy) ** 2),
            "escape": escape,
            "internal": internal,
            "cross": cross,
        })
    result = {}
    for time, rows in values.items():
        result[time] = {key: _mean([row[key] for row in rows]) for key in rows[0]}
    if set(result) != set(sample_times):
        raise ValueError("age records do not cover all EMSD sample times")
    return result


def bartlett_run_terms(rows, max_lag=MAX_LAG):
    """Walker-local, equal-walker-weighted lag terms for a single run."""
    sequences = _sequences(rows)
    second_moments = []
    lag_values = {lag: [] for lag in range(1, max_lag + 1)}
    for sequence in sequences.values():
        increments = [(int(row["dx"]), int(row["dy"])) for row in sequence]
        if increments:
            second_moments.append(_mean([dx * dx + dy * dy for dx, dy in increments]))
        for lag in lag_values:
            products = [
                increments[index][0] * increments[index + lag][0]
                + increments[index][1] * increments[index + lag][1]
                for index in range(len(increments) - lag)
            ]
            if products:
                lag_values[lag].append(_mean(products))
    if not second_moments:
        raise ValueError("run has no completed increments")
    lag_terms = {lag: (_mean(values) if values else None) for lag, values in lag_values.items()}
    if any(value is None for value in lag_terms.values()):
        raise ValueError("a frozen Bartlett lag has no eligible walker-specific pairs")
    second_moment = _mean(second_moments)
    sigma = second_moment + 2.0 * sum(
        (1.0 - lag / (max_lag + 1.0)) * lag_terms[lag] for lag in lag_terms
    )
    return {"second_moment": second_moment, "lag_terms": lag_terms, "sigma": sigma}


def restricted_km(records, horizon=HORIZON):
    """Discrete Kaplan--Meier, including censoring in each same-time risk set."""
    if not records:
        raise ValueError("KM needs at least one episode start")
    complete_at = defaultdict(int)
    duration_at = defaultdict(int)
    censored = 0
    for row in records:
        duration = int(row["duration"])
        if duration < 0 or duration > horizon:
            raise ValueError("episode duration outside frozen horizon")
        duration_at[duration] += 1
        if int(row["right_censored"]) == 0:
            complete_at[duration] += 1
        else:
            censored += 1
    at_risk = len(records)
    survival = 1.0
    restricted_mean = 0.0
    hazards, survivals = {}, {0: 1.0}
    for time in range(1, horizon + 1):
        restricted_mean += survival
        deaths = complete_at[time]
        hazard = deaths / at_risk if at_risk else 0.0
        hazards[time] = hazard
        survival *= 1.0 - hazard
        survivals[time] = survival
        at_risk -= duration_at[time]
    return {
        "hazard": hazards,
        "survival": survivals,
        "restricted_mean": restricted_mean,
        "terminal_censoring_fraction": censored / len(records),
    }


def bin_label(size):
    size = int(size)
    if size < 1:
        raise ValueError("cluster size must be positive")
    if size == 1:
        return "[1]"
    lower = 1 << int(math.floor(math.log2(size)))
    return f"[{lower},{2 * lower - 1}]"


def read_emsd(path):
    data = {}
    with Path(path).open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            time, msd = line.split()
            data[int(time)] = float(msd)
    return data


def local_alpha(curve):
    times = sorted(curve)
    alpha = {}
    for index in range(1, len(times) - 1):
        left, time, right = times[index - 1], times[index], times[index + 1]
        if curve[left] <= 0 or curve[right] <= 0:
            alpha[time] = None
        else:
            alpha[time] = math.log(curve[right] / curve[left]) / math.log(right / left)
    return alpha


def _write_csv(path, rows, fieldnames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def repository_root(task_dir):
    """Resolve a T010 task path before locating the repository source tree."""
    return Path(task_dir).resolve().parents[1]


def _run_paths(task_dir, tau, run):
    raw = task_dir / "production" / "raw" / f"tau_{tau}" / f"run{run:02d}"
    emsd_dir = task_dir / "production" / "emsd" / f"tau_{tau}" / f"run{run:02d}" / "emsd_all_localmc_pbc"
    emsd = list(emsd_dir.glob("EMSD_localmc_pbc_*.txt"))
    if len(emsd) != 1:
        raise ValueError(f"expected one EMSD file for tau={tau}, run={run}")
    return raw / f"episodes_run{run:02d}.csv", raw / f"episode_age_run{run:02d}.csv", emsd[0]


def aggregate(task_dir):
    task_dir = Path(task_dir).resolve()
    output = task_dir / "production" / "analysis"
    summary_rows, decomposition_rows, correlation_rows, survival_rows, hazard_rows, closure_rows = [], [], [], [], [], []
    all_results = {}
    for tau in TAUS:
        run_data = {}
        for run in RUN_IDS:
            episode_path, age_path, emsd_path = _run_paths(task_dir, tau, run)
            all_records = read_csv_rows(episode_path)
            completed = [row for row in all_records if int(row["right_censored"]) == 0]
            if any(int(row["run_id"]) != run for row in all_records):
                raise ValueError("episode record run ID disagrees with path")
            emsd = read_emsd(emsd_path)
            ages = read_csv_rows(age_path)
            decomposition = decomposition_at_samples(completed, ages, set(emsd))
            km = restricted_km(all_records)
            bartlett = bartlett_run_terms(completed)
            direct_slope = unweighted_ols_slope([(time, msd) for time, msd in emsd.items() if 25000 <= time <= HORIZON]) / 4.0
            d_episode = bartlett["sigma"] / (4.0 * km["restricted_mean"])
            d_uncorrelated = bartlett["second_moment"] / (4.0 * km["restricted_mean"])
            run_data[run] = {
                "records": all_records, "completed": completed, "emsd": emsd, "decomposition": decomposition,
                "km": km, "bartlett": bartlett, "direct": direct_slope,
                "episode": d_episode, "uncorrelated": d_uncorrelated,
            }
            summary_rows.append({
                "tau_bond": tau, "run_id": run, "episode_starts": len(all_records),
                "completed_episodes": len(completed), "right_censored_episodes": len(all_records) - len(completed),
                "terminal_censoring_fraction": km["terminal_censoring_fraction"],
                "restricted_km_mean_escape_time_H": km["restricted_mean"],
                "increment_second_moment_equal_walker": bartlett["second_moment"],
                "bartlett_sigma_lag32": bartlett["sigma"], "D_episode": d_episode,
                "D_uncorrelated": d_uncorrelated, "D_direct_H": direct_slope,
            })
            for lag, value in bartlett["lag_terms"].items():
                correlation_rows.append({
                    "tau_bond": tau, "run_id": run, "lag": lag, "walker_local_dot_mean": value,
                    "bartlett_weight": 1.0 - lag / (MAX_LAG + 1.0),
                })

        sample_times = sorted(run_data[1]["emsd"])
        for run in RUN_IDS:
            if sorted(run_data[run]["emsd"]) != sample_times:
                raise ValueError("EMSD sample-time grids differ across runs")
        direct_curve = {time: _mean([run_data[run]["emsd"][time] for run in RUN_IDS]) for time in sample_times}
        components = {
            key: {time: _mean([run_data[run]["decomposition"][time][key] for run in RUN_IDS]) for time in sample_times}
            for key in ("direct", "escape", "internal", "cross")
        }
        reconstructed = {
            time: components["escape"][time] + components["internal"][time] + components["cross"][time]
            for time in sample_times
        }
        alpha_direct, alpha_reconstructed, alpha_internal = local_alpha(direct_curve), local_alpha(reconstructed), local_alpha(components["internal"])
        ensemble_residual = max(abs(direct_curve[time] - reconstructed[time]) for time in sample_times)
        direct_age_residual = max(abs(direct_curve[time] - components["direct"][time]) for time in sample_times)
        for time in sample_times:
            decomposition_rows.append({
                "tau_bond": tau, "time": time, "M_direct": direct_curve[time],
                "M_direct_from_age_records": components["direct"][time], "M_escape": components["escape"][time],
                "M_internal": components["internal"][time], "M_cross": components["cross"][time],
                "M_reconstructed": reconstructed[time], "ensemble_residual": direct_curve[time] - reconstructed[time],
                "alpha_direct": alpha_direct.get(time), "alpha_reconstructed": alpha_reconstructed.get(time),
                "alpha_internal": alpha_internal.get(time),
            })

        # Overall and preregistered eligible size-conditioned KM curves.
        bins = {"all": {run: run_data[run]["records"] for run in RUN_IDS}}
        candidates = defaultdict(lambda: {run: [] for run in RUN_IDS})
        for run in RUN_IDS:
            for record in run_data[run]["records"]:
                candidates[bin_label(record["initial_cluster_size"])][run].append(record)
        for label, per_run in candidates.items():
            completed_count = sum(sum(int(row["right_censored"]) == 0 for row in rows) for rows in per_run.values())
            represented_runs = sum(any(int(row["right_censored"]) == 0 for row in rows) for rows in per_run.values())
            if completed_count >= 800 and represented_runs >= 12:
                bins[label] = per_run
        for label, per_run in bins.items():
            km_by_run = {run: restricted_km(rows) for run, rows in per_run.items() if rows}
            max_duration = max(int(row["duration"]) for rows in per_run.values() for row in rows)
            for time in range(1, max_duration + 1):
                valid = [km_by_run[run] for run in km_by_run]
                survival_rows.append({
                    "tau_bond": tau, "size_bin": label, "time": time,
                    "survival_mean_outer_run": _mean([item["survival"][time] for item in valid]),
                    "run_count": len(valid),
                })
                hazard_rows.append({
                    "tau_bond": tau, "size_bin": label, "time": time,
                    "hazard_mean_outer_run": _mean([item["hazard"][time] for item in valid]),
                    "run_count": len(valid),
                })

        episode_values = [run_data[run]["episode"] for run in RUN_IDS]
        uncorr_values = [run_data[run]["uncorrelated"] for run in RUN_IDS]
        direct_values = [run_data[run]["direct"] for run in RUN_IDS]
        difference_values = [left - right for left, right in zip(episode_values, direct_values)]
        censoring_values = [run_data[run]["km"]["terminal_censoring_fraction"] for run in RUN_IDS]
        episode_stats = bootstrap_mean_interval(episode_values, 10000 + tau)
        uncorr_stats = bootstrap_mean_interval(uncorr_values, 20000 + tau)
        direct_stats = bootstrap_mean_interval(direct_values, 30000 + tau)
        difference_stats = bootstrap_mean_interval(difference_values, 40000 + tau)
        censoring_stats = bootstrap_mean_interval(censoring_values, 50000 + tau)
        t_window = [time for time in sample_times if 100 <= time <= 10000 and alpha_direct.get(time) is not None]
        t_min = min(t_window, key=lambda time: (alpha_direct[time], time))
        target = alpha_direct[t_min] + 0.25 * (1.0 - alpha_direct[t_min])
        later = [time for time in sample_times if time > t_min and alpha_direct.get(time) is not None and alpha_direct[time] >= target]
        t_rec = later[0] if later else None
        alpha_match = all(
            alpha_direct.get(time) is None or abs(alpha_direct[time] - alpha_reconstructed[time]) <= 1e-12
            for time in alpha_direct if alpha_reconstructed.get(time) is not None
        )
        internal_drop = alpha_internal[100] - alpha_internal[t_min]
        decomposition_pass = ensemble_residual <= 1e-12 * max(1.0, max(direct_curve.values())) and direct_age_residual <= 1e-12 * max(1.0, max(direct_curve.values()))
        escape_pass = min(len(run_data[run]["completed"]) for run in RUN_IDS) >= 50 and censoring_stats[2] <= 0.05
        closure_pass = difference_stats[1] <= 0.0 <= difference_stats[2]
        alpha_pass = bool(t_rec is not None and alpha_match and internal_drop >= 0.10 and components["escape"][t_rec] >= components["internal"][t_rec])
        decision = "PASS" if decomposition_pass and escape_pass and closure_pass and alpha_pass else "NO-GO"
        closure_rows.append({
            "tau_bond": tau,
            "D_episode_mean": episode_stats[0], "D_episode_ci95_low": episode_stats[1], "D_episode_ci95_high": episode_stats[2],
            "D_uncorrelated_mean": uncorr_stats[0], "D_uncorrelated_ci95_low": uncorr_stats[1], "D_uncorrelated_ci95_high": uncorr_stats[2],
            "D_direct_H_mean": direct_stats[0], "D_direct_H_ci95_low": direct_stats[1], "D_direct_H_ci95_high": direct_stats[2],
            "D_episode_minus_direct_mean": difference_stats[0], "difference_ci95_low": difference_stats[1], "difference_ci95_high": difference_stats[2],
            "terminal_censoring_mean": censoring_stats[0], "terminal_censoring_ci95_high": censoring_stats[2],
            "pathwise_residual_max": 0.0, "ensemble_residual_max": ensemble_residual,
            "t_min": t_min, "alpha_min": alpha_direct[t_min], "t_rec": t_rec, "internal_alpha_drop_100_to_tmin": internal_drop,
            "M_escape_at_trec": components["escape"][t_rec] if t_rec else None,
            "M_internal_at_trec": components["internal"][t_rec] if t_rec else None,
            "decomposition_pass": decomposition_pass, "escape_statistics_pass": escape_pass,
            "closure_pass": closure_pass, "alpha_valley_pass": alpha_pass, "decision": decision,
        })
        all_results[tau] = closure_rows[-1]

    _write_csv(output / "episode_summary_by_run.csv", summary_rows, list(summary_rows[0]))
    _write_csv(output / "msd_episode_decomposition.csv", decomposition_rows, list(decomposition_rows[0]))
    _write_csv(output / "episode_increment_correlations.csv", correlation_rows, list(correlation_rows[0]))
    _write_csv(output / "escape_survival.csv", survival_rows, list(survival_rows[0]))
    _write_csv(output / "escape_hazard.csv", hazard_rows, list(hazard_rows[0]))
    _write_csv(output / "diffusion_closure.csv", closure_rows, list(closure_rows[0]))
    provenance_paths = sorted((task_dir / "production").glob("raw/tau_*/run*/*.csv")) + sorted((task_dir / "production").glob("emsd/tau_*/run*/*/*.txt"))
    provenance = {
        "frozen_source_commit": SOURCE_ID,
        "source_file_sha256": _sha256(repository_root(task_dir) / "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"),
        "aggregation_script_sha256": _sha256(Path(__file__)),
        "parameters": {"M": 200, "p": 0.38, "gamma": 1, "horizon": HORIZON, "run_ids": list(RUN_IDS), "tau_bond": list(TAUS)},
        "raw_files": [{"path": str(path.relative_to(task_dir)), "sha256": _sha256(path)} for path in provenance_paths],
    }
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    return all_results


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: aggregate_phase_b.py T010_TASK_DIRECTORY")
    aggregate(sys.argv[1])
