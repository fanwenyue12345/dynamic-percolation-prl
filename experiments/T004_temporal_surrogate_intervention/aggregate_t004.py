#!/usr/bin/env python3
"""Aggregate the frozen T004 paired temporal-surrogate intervention."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_t004 import (condition_outcome, paired_bootstrap_draws,
                          strict_fraction, temporal_necessity_signature)

ARMS = ("chronological", "surrogate")
RECORDER_COMMIT = "8359f1770264e5719bd5b17a6c3a5e3e3e3a08e5"
CONFIG_COMMIT = "f5bebb307f88cac71daf53c1e7d1808c7e9ea7c3"
RECORDER_SOURCE_SHA256 = "f9c6f888b63c4b17698981dcbeaa2a1ff955313c9dbc48d02739c3d8bb186265"
CONFIG_SHA256 = "7553f37fd7bda14b57d59968ba49fa3515177a6acdde93e77737a0ccd7b43ab4"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def frozen_protocol_identity(task: Path) -> dict:
    """Reject changed recorder/config files before accepting raw T004 output."""
    recorder = task / "t004_surrogate_runner.cpp"
    config = task / "config.json"
    recorder_sha, config_sha = sha256(recorder), sha256(config)
    if recorder_sha != RECORDER_SOURCE_SHA256:
        raise ValueError("recorder source differs from frozen T004 commit")
    if config_sha != CONFIG_SHA256:
        raise ValueError("configuration differs from frozen T004 commit")
    return {"recorder_commit": RECORDER_COMMIT, "config_commit": CONFIG_COMMIT,
            "recorder_source_sha256": recorder_sha, "config_sha256": config_sha,
            "recorder_compile_command": "g++ -std=c++17 -O2 -Wall -Wextra -pedantic -DT004_SOURCE_COMMIT=<source_commit> t004_surrogate_runner.cpp"}


def read_reduced(path: Path, n_runs: int, max_lag: int):
    structural = {arm: [[[None] * (max_lag + 1) for _ in range(n_runs)] for _ in range(n_runs)] for arm in ARMS}
    velocity = {arm: [[None] * (max_lag + 1) for _ in range(n_runs)] for arm in ARMS}
    with path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            arm, kind, lag = row["arm"], row["kind"], int(row["lag"])
            source, target, value = int(row["source_run"]) - 1, int(row["target_run"]) - 1, float(row["value"])
            if arm not in ARMS or not 0 <= source < n_runs or not 0 <= lag <= max_lag:
                raise ValueError("invalid reduced row")
            if kind == "struct":
                if not 0 <= target < n_runs: raise ValueError("invalid structural target")
                if structural[arm][source][target][lag] is not None: raise ValueError("duplicate structural row")
                structural[arm][source][target][lag] = value
            elif kind == "velocity":
                if target != -1 or velocity[arm][source][lag] is not None: raise ValueError("invalid velocity row")
                velocity[arm][source][lag] = value
            else:
                raise ValueError("unknown reduced kind")
    if any(value is None for arm in ARMS for source in structural[arm] for target in source for value in target):
        raise ValueError("incomplete structural reduced data")
    if any(value is None for arm in ARMS for source in velocity[arm] for value in source):
        raise ValueError("incomplete velocity reduced data")
    return structural, velocity


def validate_raw(task: Path, config: dict) -> list[dict]:
    provenance = []
    expected_frame_bytes = config["record_length"] * config["M"] * config["M"] * 2
    expected_perm_bytes = config["record_length"] * 4
    expected_velocity_bytes = config["record_length"] * config["n_walkers"] * 2
    for run in config["run_ids"]:
        raw = task / "data/raw/tau100" / f"run{run:02d}"
        metadata_path = raw / "metadata.json"
        metadata = json.loads(metadata_path.read_text())
        for key in ("source_commit", "M", "p", "tau_bond", "record_length"):
            expected = config["source_commit"] if key == "source_commit" else config[key]
            if metadata.get(key) != expected: raise ValueError(f"raw metadata mismatch for {raw}: {key}")
        if metadata.get("run_id") != run: raise ValueError(f"raw run ID mismatch for {raw}")
        files = {"frames": raw / "frames.bin", "permutation": raw / "permutation.bin",
                 "velocity_chronological": raw / "velocities_chron.bin", "velocity_surrogate": raw / "velocities_surrogate.bin"}
        expected_sizes = {"frames": expected_frame_bytes, "permutation": expected_perm_bytes,
                          "velocity_chronological": expected_velocity_bytes, "velocity_surrogate": expected_velocity_bytes}
        for label, path in files.items():
            if path.stat().st_size != expected_sizes[label]: raise ValueError(f"raw byte count mismatch for {path}")
        permutation = list(int.from_bytes((files["permutation"].read_bytes())[4*i:4*i+4], "little", signed=True)
                           for i in range(config["record_length"]))
        if sorted(permutation) != list(range(config["record_length"])) or any(i == item for i, item in enumerate(permutation)):
            raise ValueError(f"raw permutation is not a derangement for {raw}")
        provenance.append({"run_id": run, "frame_seed": metadata["frame_seed"], "permutation_seed": metadata["permutation_seed"],
                           "walker_seed": metadata["walker_seed"], "metadata_sha256": sha256(metadata_path),
                           **{f"{label}_sha256": sha256(path) for label, path in files.items()}})
    return provenance


def interval(values: list[int | None]) -> tuple[int | str, int | str, int]:
    usable = sorted(value for value in values if value is not None)
    if not usable: return "censored", "censored", len(values)
    return usable[round(.025 * (len(usable)-1))], usable[round(.975 * (len(usable)-1))], len(values)-len(usable)


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)


def main(task_dir: str) -> None:
    task = Path(task_dir); config = json.loads((task / "config.json").read_text())
    n_runs, max_lag = len(config["run_ids"]), config["max_lag"]
    frozen_identity = frozen_protocol_identity(task)
    raw_runs = validate_raw(task, config)
    structural, velocity = read_reduced(task / "data/processed/reduced/tau100.csv", n_runs, max_lag)
    weights = [1] * n_runs
    outcomes = {arm: condition_outcome(structural[arm], velocity[arm], weights)[2:] for arm in ARMS}
    draws = []
    for draw_index, draw_weights in enumerate(paired_bootstrap_draws(n_runs, config["bootstrap_resamples"], config["bootstrap_seed"])):
        chronological = condition_outcome(structural["chronological"], velocity["chronological"], draw_weights)[2:]
        surrogate = condition_outcome(structural["surrogate"], velocity["surrogate"], draw_weights)[2:]
        draws.append({"draw": draw_index + 1, "weights": ";".join(map(str, draw_weights)),
                      "chronological_t_struct": chronological[0], "chronological_t_ret_even": chronological[1], "chronological_t_ret_odd": chronological[2],
                      "surrogate_t_struct": surrogate[0], "surrogate_t_ret_even": surrogate[1], "surrogate_t_ret_odd": surrogate[2]})
    chronological_draws = [(row["chronological_t_struct"], row["chronological_t_ret_even"], row["chronological_t_ret_odd"]) for row in draws]
    surrogate_draws = [(row["surrogate_t_struct"], row["surrogate_t_ret_even"], row["surrogate_t_ret_odd"]) for row in draws]
    structural_fraction = strict_fraction(chronological_draws, surrogate_draws, (0,))
    return_fraction = strict_fraction(chronological_draws, surrogate_draws, (1, 2))
    accepted = temporal_necessity_signature(outcomes["chronological"], outcomes["surrogate"], structural_fraction, return_fraction, config["structural_bootstrap_min_fraction"])
    curves = []
    for arm in ARMS:
        q, correlation, *_ = condition_outcome(structural[arm], velocity[arm], weights)
        curves.extend({"arm": arm, "lag": lag, "Q_structural": q[lag], "C_velocity": correlation[lag],
                       "parity": "even" if lag % 2 == 0 else "odd"} for lag in range(max_lag + 1))
    summary = []
    for arm in ARMS:
        cis = [interval([row[f"{arm}_t_struct"] for row in draws]), interval([row[f"{arm}_t_ret_even"] for row in draws]), interval([row[f"{arm}_t_ret_odd"] for row in draws])]
        observed = outcomes[arm]
        summary.append({"arm": arm, "t_struct": observed[0], "t_struct_ci95_low_uncensored": cis[0][0], "t_struct_ci95_high_uncensored": cis[0][1], "t_struct_bootstrap_censored": cis[0][2],
                        "t_ret_even": observed[1], "t_ret_even_ci95_low_uncensored": cis[1][0], "t_ret_even_ci95_high_uncensored": cis[1][1], "t_ret_even_bootstrap_censored": cis[1][2],
                        "t_ret_odd": observed[2], "t_ret_odd_ci95_low_uncensored": cis[2][0], "t_ret_odd_ci95_high_uncensored": cis[2][1], "t_ret_odd_bootstrap_censored": cis[2][2]})
    write_csv(task / "tables/condition_curves.csv", curves); write_csv(task / "tables/paired_bootstrap.csv", draws); write_csv(task / "tables/decay_summary.csv", summary)
    provenance = {"source_commit": config["source_commit"], "frozen_protocol": frozen_identity,
                  "raw_layout": {"frames_bytes": config["record_length"] * config["M"] * config["M"] * 2,
                                 "permutation_bytes": config["record_length"] * 4,
                                 "velocity_bytes_per_arm": config["record_length"] * config["n_walkers"] * 2},
                  "raw_runs": raw_runs,
                  "reduced_tau100_sha256": sha256(task / "data/processed/reduced/tau100.csv")}
    processed = task / "data/processed"; processed.mkdir(parents=True, exist_ok=True)
    (processed / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    outcome = (f"accepted={str(accepted).lower()} structural_fraction={structural_fraction:.6f} "
               f"return_fraction={return_fraction:.6f} bootstrap_draws={len(draws)}\n")
    (task / "tables/preregistered_outcome.txt").write_text(outcome)
    print(outcome, end="")


if __name__ == "__main__":
    if len(sys.argv) != 2: raise SystemExit("usage: aggregate_t004.py TASK_DIRECTORY")
    main(sys.argv[1])
