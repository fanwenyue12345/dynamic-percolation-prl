#!/usr/bin/env python3
"""Aggregate T004 with the frozen T003 estimators and joint rank criterion."""

import csv
import json
import random
import sys
from pathlib import Path

from analyze_t003 import (
    SOURCE_ID,
    parity_envelopes,
    return_decay_time,
    sha256,
    structural_decay_time,
)


def mean_curves(curves, weights):
    total = sum(weights)
    return [sum(weight * curve[lag] for weight, curve in zip(weights, curves)) / total
            for lag in range(len(curves[0]))]


def read_reduced(path, n_runs, max_lag):
    structural = [[[0.0] * (max_lag + 1) for _ in range(n_runs)] for _ in range(n_runs)]
    velocity = [[0.0] * (max_lag + 1) for _ in range(n_runs)]
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            lag, value = int(row["lag"]), float(row["value"])
            if row["kind"] == "struct":
                structural[int(row["source_run"]) - 1][int(row["target_run"]) - 1][lag] = value
            else:
                velocity[int(row["source_run"]) - 1][lag] = value
    return structural, velocity


def weighted_q(structural, weights):
    total = sum(weights)
    pair_weight = total * total - sum(weight * weight for weight in weights)
    if pair_weight <= 0:
        raise ValueError("bootstrap has fewer than two source run IDs")
    same = mean_curves([structural[index][index] for index in range(len(weights))], weights)
    null = [sum(weights[left] * weights[right] * structural[left][right][lag]
                for left in range(len(weights)) for right in range(len(weights)) if left != right) / pair_weight
            for lag in range(len(same))]
    normalizer = same[0] - null[0]
    if normalizer <= 0:
        raise ValueError("non-positive structural normalization")
    return [(same_value - null_value) / normalizer for same_value, null_value in zip(same, null)]


def condition_outcome(structural, velocity, weights):
    q = weighted_q(structural, weights)
    correlation = mean_curves(velocity, weights)
    even, odd = parity_envelopes(correlation)
    return q, correlation, structural_decay_time(q), return_decay_time(even), return_decay_time(odd)


def bootstrap(structural, velocity, n_resamples, rng):
    outcomes = []
    n_runs = len(velocity)
    while len(outcomes) < n_resamples:
        weights = [0] * n_runs
        for _ in range(n_runs):
            weights[rng.randrange(n_runs)] += 1
        if sum(weight > 0 for weight in weights) > 1:
            outcomes.append(condition_outcome(structural, velocity, weights)[2:])
    return outcomes


def strict_rank(values):
    if any(value is None for value in values) or len(set(values)) != len(values):
        return None
    return tuple(sorted(range(len(values)), key=lambda index: values[index]))


def matching_strict_ranks(structural, even, odd):
    structural_rank = strict_rank(structural)
    return structural_rank is not None and structural_rank == strict_rank(even) == strict_rank(odd)


def interval(values):
    usable = sorted(value for value in values if value is not None)
    if not usable:
        return "censored", "censored", len(values)
    return usable[round(0.025 * (len(usable) - 1))], usable[round(0.975 * (len(usable) - 1))], len(values) - len(usable)


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def raw_provenance(raw_dir, condition, expected):
    metadata = json.loads((raw_dir / "metadata.json").read_text())
    for key, value in expected.items():
        if metadata[key] != value:
            raise ValueError(f"bad raw provenance ({key}) in {raw_dir}")
    return {
        "condition": condition,
        "run_id": metadata["run_id"],
        "seed": metadata["seed"],
        "local_path": str(raw_dir),
        "metadata_sha256": sha256(raw_dir / "metadata.json"),
        "probe_masks_sha256": sha256(raw_dir / "probe_masks.bin"),
        "velocities_sha256": sha256(raw_dir / "velocities.bin"),
        "file_size_bytes": sum((raw_dir / name).stat().st_size for name in ("metadata.json", "probe_masks.bin", "velocities.bin")),
    }


def main(task_directory):
    task = Path(task_directory)
    config = json.loads((task / "config.json").read_text())
    if config["source_commit"] != SOURCE_ID:
        raise ValueError("unexpected source identity")
    n_runs, max_lag = len(config["run_ids"]), config["max_lag"]
    conditions, provenance = {}, {"source_commit": SOURCE_ID, "raw_runs": []}
    for condition in config["conditions"]:
        label = condition["label"]
        expected = {"source_commit": SOURCE_ID, "tau_bond": condition["tau_bond"], "p": condition["p"]}
        for run_id in config["run_ids"]:
            raw_dir = task / "data/raw" / label / f"run{run_id:02d}"
            expected["run_id"] = run_id
            provenance["raw_runs"].append(raw_provenance(raw_dir, label, expected))
        structural, velocity = read_reduced(task / "data/processed/reduced" / f"{label}.csv", n_runs, max_lag)
        q, correlation, t_struct, t_even, t_odd = condition_outcome(structural, velocity, [1] * n_runs)
        conditions[label] = {"structural": structural, "velocity": velocity, "q": q, "correlation": correlation,
                             "result": (t_struct, t_even, t_odd), "condition": condition}
    rng = random.Random(config["bootstrap_seed"])
    draws = {label: bootstrap(item["structural"], item["velocity"], config["bootstrap_resamples"], rng)
             for label, item in conditions.items()}
    labels = [item["label"] for item in config["conditions"]]
    observed = [[conditions[label]["result"][index] for label in labels] for index in range(3)]
    support = sum(matching_strict_ranks(
        [draws[label][sample][0] for label in labels],
        [draws[label][sample][1] for label in labels],
        [draws[label][sample][2] for label in labels],
    ) for sample in range(config["bootstrap_resamples"])) / config["bootstrap_resamples"]
    accepted = matching_strict_ranks(*observed) and support >= config["support_threshold"]
    summary, curves = [], []
    for label in labels:
        item = conditions[label]
        t_struct, t_even, t_odd = item["result"]
        ci = [interval([draw[index] for draw in draws[label]]) for index in range(3)]
        summary.append({"condition": label, "p": item["condition"]["p"], "tau_bond": item["condition"]["tau_bond"],
                        "t_struct": t_struct, "t_struct_ci95_low_uncensored": ci[0][0], "t_struct_ci95_high_uncensored": ci[0][1], "t_struct_bootstrap_censored": ci[0][2],
                        "t_ret_even": t_even, "t_ret_even_ci95_low_uncensored": ci[1][0], "t_ret_even_ci95_high_uncensored": ci[1][1], "t_ret_even_bootstrap_censored": ci[1][2],
                        "t_ret_odd": t_odd, "t_ret_odd_ci95_low_uncensored": ci[2][0], "t_ret_odd_ci95_high_uncensored": ci[2][1], "t_ret_odd_bootstrap_censored": ci[2][2]})
        curves.extend({"condition": label, "lag": lag, "Q_structural": item["q"][lag], "C_velocity": item["correlation"][lag], "parity": "even" if lag % 2 == 0 else "odd"} for lag in range(max_lag + 1))
    write_csv(task / "tables/condition_curves.csv", curves)
    write_csv(task / "tables/decay_summary.csv", summary)
    processed = task / "data/processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    (task / "REPORT.md").write_text(
        "# T004 fixed-clock density control report\n\nSTATUS: " +
        ("FIXED-CLOCK ASSOCIATION SUPPORTED" if accepted else "FIXED-CLOCK ASSOCIATION NOT SUPPORTED") +
        "\n\nObserved ranks (structural, even return, odd return): `" + str([strict_rank(values) for values in observed]) +
        "`. Bootstrap matching-rank support fraction: `" + format(support, ".3f") + "` (threshold " + str(config["support_threshold"]) + ").\n\n" +
        "This finite-horizon density control tests only the preregistered association after holding `tau_bond=50` fixed. It does not establish structural causation, escape, topology-change dynamics, `D_infinity`, or asymptotic diffusion.\n")
    print("accepted=" + str(accepted).lower() + " matching_rank_fraction=" + format(support, ".6f"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: aggregate_t004.py TASK_DIRECTORY")
    main(sys.argv[1])
