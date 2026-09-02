#!/usr/bin/env python3
"""Aggregate T005 with run-ID bootstrap uncertainty and frozen size rule."""
from __future__ import annotations

import csv
import hashlib
import json
import random
import sys
from array import array
from pathlib import Path

from analyze_t005 import parity_envelopes, percentile_interval, return_decay_time, structural_decay_time

SOURCE_COMMIT = "6b4c7e050b01d8db95494e5811b66d2ad87b8414"
RECORDER_SHA256 = "c25a846c950e75d436e0dee92590513844dc543407837a5c6c476c7db6f32636"
CONFIG_SHA256 = "a5d59e8b4574b095dea101201f3d3805687b9fba3e51616085591159c86a9b00"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_reduced(path: Path, n_runs: int, max_lag: int):
    structural = [[[None] * (max_lag + 1) for _ in range(n_runs)] for _ in range(n_runs)]
    velocity = [[None] * (max_lag + 1) for _ in range(n_runs)]
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            lag, value = int(row["lag"]), float(row["value"])
            source, target = int(row["source_run"]) - 1, int(row["target_run"]) - 1
            if not 0 <= lag <= max_lag or not 0 <= source < n_runs:
                raise ValueError(f"invalid reduced row in {path}")
            if row["kind"] == "struct":
                if not 0 <= target < n_runs or structural[source][target][lag] is not None:
                    raise ValueError(f"invalid structural reduced row in {path}")
                structural[source][target][lag] = value
            elif row["kind"] == "velocity":
                if target != -1 or velocity[source][lag] is not None:
                    raise ValueError(f"invalid velocity reduced row in {path}")
                velocity[source][lag] = value
            else:
                raise ValueError(f"unknown reduced kind in {path}")
    if any(value is None for pair in structural for curve in pair for value in curve):
        raise ValueError(f"incomplete structural data in {path}")
    if any(value is None for curve in velocity for value in curve):
        raise ValueError(f"incomplete velocity data in {path}")
    return structural, velocity


def condition_outcome(structural, velocity, weights):
    total = sum(weights)
    pair_weight = total * total - sum(weight * weight for weight in weights)
    if pair_weight <= 0:
        raise ValueError("bootstrap has fewer than two source run IDs")
    q, corr = [], []
    for lag in range(len(velocity[0])):
        same = sum(weights[run] * structural[run][run][lag] for run in range(len(weights))) / total
        null = sum(weights[left] * weights[right] * structural[left][right][lag]
                   for left in range(len(weights)) for right in range(len(weights)) if left != right) / pair_weight
        q.append((same, null))
        corr.append(sum(weights[run] * velocity[run][lag] for run in range(len(weights))) / total)
    normalizer = q[0][0] - q[0][1]
    if normalizer <= 0:
        raise ValueError("non-positive structural normalization")
    structural_q = [(same - null) / normalizer for same, null in q]
    even, odd = parity_envelopes(corr)
    return structural_q, even, odd, structural_decay_time(structural_q), return_decay_time(even), return_decay_time(odd)


def bootstrap_weights(n_runs: int, n_draws: int, seed: int):
    rng = random.Random(seed)
    draws = []
    while len(draws) < n_draws:
        weights = [0] * n_runs
        for _ in range(n_runs):
            weights[rng.randrange(n_runs)] += 1
        if sum(weight > 0 for weight in weights) > 1:
            draws.append(weights)
    return draws


def validate_raw(task: Path, config: dict, condition: dict) -> list[dict]:
    n_probe = (condition["M"] // config["probe_spacing"]) ** 2
    expected_masks = condition["record_length"] * n_probe
    expected_velocities = condition["record_length"] * config["n_walkers"] * 2
    output = []
    for run in config["run_ids"]:
        raw = task / "data/raw" / condition["label"] / f"run{run:02d}"
        metadata_path = raw / "metadata.json"
        metadata = json.loads(metadata_path.read_text())
        expected = {"source_commit": SOURCE_COMMIT, "M": condition["M"], "p": condition["p"], "tau_bond": config["tau_bond"], "gamma": config["gamma"], "run_id": run, "burn_in_steps": condition["burn_in_steps"], "record_length": condition["record_length"], "n_walkers": config["n_walkers"], "n_probes": n_probe, "probe_spacing": config["probe_spacing"]}
        for key, value in expected.items():
            if metadata.get(key) != value:
                raise ValueError(f"raw metadata mismatch for {raw}: {key}")
        masks, velocities = raw / "probe_masks.bin", raw / "velocities.bin"
        if masks.stat().st_size != expected_masks or velocities.stat().st_size != expected_velocities:
            raise ValueError(f"raw byte count mismatch for {raw}")
        output.append({"condition": condition["label"], "run_id": run, "seed": metadata["seed"], "metadata_sha256": sha256(metadata_path), "probe_masks_sha256": sha256(masks), "velocities_sha256": sha256(velocities), "probe_mask_bytes": expected_masks, "velocity_bytes": expected_velocities})
    return output


def condition_bootstrap(structural, velocity, config: dict, seed: int):
    observed = condition_outcome(structural, velocity, [1] * len(velocity))
    q_samples = [array("d") for _ in observed[0]]
    even_samples = {lag: array("d") for lag, _ in observed[1]}
    odd_samples = {lag: array("d") for lag, _ in observed[2]}
    time_draws = []
    for weights in bootstrap_weights(len(velocity), config["bootstrap_resamples"], seed):
        q, even, odd, t_struct, t_even, t_odd = condition_outcome(structural, velocity, weights)
        for lag, value in enumerate(q): q_samples[lag].append(value)
        for lag, value in even: even_samples[lag].append(value)
        for lag, value in odd: odd_samples[lag].append(value)
        time_draws.append((t_struct, t_even, t_odd))
    return observed, q_samples, even_samples, odd_samples, time_draws


def curve_rows(label: str, metric: str, curve, samples) -> list[dict]:
    return [{"condition": label, "metric": metric, "lag": lag, "mean": value,
             "ci95_low": percentile_interval(list(samples[lag]))[0], "ci95_high": percentile_interval(list(samples[lag]))[1]}
            for lag, value in curve.items()] if isinstance(curve, dict) else [
                {"condition": label, "metric": metric, "lag": lag, "mean": value,
                 "ci95_low": percentile_interval(list(samples[lag]))[0], "ci95_high": percentile_interval(list(samples[lag]))[1]}
                for lag, value in enumerate(curve)]


def metric_agreement(left_samples, right_samples, left_times, right_times, minimum: float, persistence: int):
    intervals = [percentile_interval([left - right for left, right in zip(a, b)])[:2]
                 for a, b in zip(left_samples, right_samples)]
    overlaps = [low <= 0 <= high for low, high in intervals]
    persistent_nonoverlap = any(all(not value for value in overlaps[start:start + persistence])
                                  for start in range(len(overlaps) - persistence + 1))
    pairs = list(zip(left_times, right_times))
    differences = [left - right for left, right in pairs if left is not None and right is not None]
    low, high, _ = percentile_interval(differences)
    censored = len(pairs) - len(differences)
    agree = bool(differences) and censored == 0 and sum(overlaps) / len(overlaps) >= minimum and not persistent_nonoverlap and low <= 0 <= high
    return {"curve_overlap_fraction": sum(overlaps) / len(overlaps), "time_difference_ci95_low": low, "time_difference_ci95_high": high, "time_difference_censored": censored, "agree": agree}


def main(task_dir: str) -> None:
    task = Path(task_dir)
    config = json.loads((task / "config.json").read_text())
    if sha256(task / "t005_probe_runner.cpp") != RECORDER_SHA256 or sha256(task / "config.json") != CONFIG_SHA256:
        raise ValueError("recorder or configuration differs from frozen T005 protocol")
    n_runs, max_lag = len(config["run_ids"]), config["max_lag"]
    raw_runs, data, rows, summary = [], {}, [], []
    for index, condition in enumerate(config["conditions"]):
        label = condition["label"]
        raw_runs.extend(validate_raw(task, config, condition))
        structural, velocity = read_reduced(task / "data/processed/reduced" / f"{label}.csv", n_runs, max_lag)
        observed, q_samples, even_samples, odd_samples, time_draws = condition_bootstrap(structural, velocity, config, config["bootstrap_seed"] + 7919 * (index + 1))
        q, even_pairs, odd_pairs, t_struct, t_even, t_odd = observed
        even, odd = dict(even_pairs), dict(odd_pairs)
        data[label] = {"q_samples": q_samples, "even_samples": [even_samples[lag] for lag in sorted(even_samples)], "odd_samples": [odd_samples[lag] for lag in sorted(odd_samples)], "time_draws": time_draws}
        rows.extend(curve_rows(label, "Q_structural", q, q_samples))
        rows.extend(curve_rows(label, "R_even", even, even_samples))
        rows.extend(curve_rows(label, "R_odd", odd, odd_samples))
        for metric, observed_time, column in (("t_struct", t_struct, 0), ("t_ret_even", t_even, 1), ("t_ret_odd", t_odd, 2)):
            low, high, censored = percentile_interval([draw[column] for draw in time_draws])
            summary.append({"condition": label, "M": condition["M"], "p": condition["p"], "metric": metric, "observed": observed_time if observed_time is not None else "censored", "ci95_low_uncensored": low, "ci95_high_uncensored": high, "bootstrap_censored": censored})
    comparisons, density_agreement = [], {}
    for p, left_label, right_label in ((0.38, "M100_p038", "M200_p038"), (0.50, "M100_p050", "M200_p050")):
        results = []
        for metric, samples, persistence, time_column in (("Q_structural", "q_samples", config["agreement_rule"]["structural_nonoverlap_persistence"], 0), ("R_even", "even_samples", config["agreement_rule"]["return_nonoverlap_persistence"], 1), ("R_odd", "odd_samples", config["agreement_rule"]["return_nonoverlap_persistence"], 2)):
            left, right = data[left_label], data[right_label]
            result = metric_agreement(left[samples], right[samples], [draw[time_column] for draw in left["time_draws"]], [draw[time_column] for draw in right["time_draws"]], config["agreement_rule"]["curve_overlap_fraction_min"], persistence)
            result.update({"p": p, "metric": metric})
            comparisons.append(result); results.append(result["agree"])
        density_agreement[p] = all(results)
    overall_agreement = all(density_agreement.values())
    recommendation = "M100 may be used for inexpensive model development; M200 remains required for manuscript confirmation." if overall_agreement else "Use M200 for all subsequent scientific tests; M100 is insufficient for the production mechanism."
    write_csv(task / "tables/condition_curves.csv", rows)
    write_csv(task / "tables/decay_summary.csv", summary)
    write_csv(task / "tables/size_comparison.csv", comparisons)
    provenance = {"source_commit": SOURCE_COMMIT, "frozen_protocol": {"recorder_sha256": RECORDER_SHA256, "config_sha256": CONFIG_SHA256, "origin_sampling": f"min(available,{config['origins_per_lag']}) evenly spaced origins"}, "raw_runs": raw_runs, "reduced_sha256": {condition["label"]: sha256(task / "data/processed/reduced" / f"{condition['label']}.csv") for condition in config["conditions"]}}
    processed = task / "data/processed"; processed.mkdir(parents=True, exist_ok=True)
    (processed / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    outcome = {"p038_size_agree": density_agreement[0.38], "p050_size_agree": density_agreement[0.50], "overall_size_agree": overall_agreement, "recommendation": recommendation, "t004_scope": "T004 remains accepted only within its frozen temporal-surrogate scope; this audit does not restore the fixed-probe predictor."}
    (task / "tables/preregistered_outcome.json").write_text(json.dumps(outcome, indent=2) + "\n")
    print(json.dumps(outcome, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2: raise SystemExit("usage: aggregate_t005.py TASK_DIRECTORY")
    main(sys.argv[1])
