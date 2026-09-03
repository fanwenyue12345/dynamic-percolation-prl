#!/usr/bin/env python3
"""Deterministic reduction for the frozen T022 control; no fit or diagnostics."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import statistics
import subprocess
import sys
from pathlib import Path


HORIZON = 256
MAX_LAG = HORIZON
N_RUNS = 8
RECORD_LENGTH = 1024
N_PROBES = 100
N_WALKERS = 64
BOOTSTRAP_RESAMPLES = 2000
BOOTSTRAP_SEED = 20260903
T003_SOURCE_COMMIT = "d5de2c5"
CONDITIONS = (
    ("p030_static", 0.30, "static"),
    ("p030_dynamic", 0.30, "dynamic"),
    ("p045_static", 0.45, "static"),
    ("p045_dynamic", 0.45, "dynamic"),
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def kernel_dot(left: int, right: int) -> float:
    left_degree = sum((left >> bit) & 1 for bit in range(4))
    right_degree = sum((right >> bit) & 1 for bit in range(4))
    if left_degree == 0 and right_degree == 0:
        return 1.0
    if left_degree == 0 or right_degree == 0:
        return 0.0
    common = sum(((left >> bit) & 1) * ((right >> bit) & 1) for bit in range(4))
    return common / (left_degree * right_degree)


def velocity_correlation(velocities: list[list[tuple[int, int]]], horizon: int) -> list[float]:
    return [
        statistics.fmean(
            vx * ux + vy * uy
            for time in range(len(velocities) - lag)
            for (vx, vy), (ux, uy) in zip(velocities[time], velocities[time + lag])
        )
        for lag in range(horizon)
    ]


def direct_msd_at_horizon(velocities: list[list[tuple[int, int]]], horizon: int) -> float:
    walkers = len(velocities[0])
    positions = [[(0, 0) for _ in range(walkers)]]
    for frame in velocities:
        positions.append([(x + dx, y + dy) for (x, y), (dx, dy) in zip(positions[-1], frame)])
    return statistics.fmean(
        (x1 - x0) ** 2 + (y1 - y0) ** 2
        for time in range(len(positions) - horizon)
        for (x0, y0), (x1, y1) in zip(positions[time], positions[time + horizon])
    )


def green_kubo_msd(correlation: list[float], horizon: int) -> float:
    return horizon * correlation[0] + 2.0 * sum(
        (horizon - lag) * correlation[lag] for lag in range(1, horizon)
    )


def first_persistent_crossing(values: list[float], threshold: float, persistence: int) -> int | None:
    for index, value in enumerate(values):
        stop = index + persistence + 1
        if stop <= len(values) and value <= threshold and all(item <= threshold for item in values[index:stop]):
            return index
    return None


def structural_decay_time(q: list[float], persistence: int = 16) -> int | None:
    return first_persistent_crossing(q, math.exp(-1.0), persistence)


def weighted_mean(curves: list[list[float]], weights: list[int]) -> list[float]:
    total = sum(weights)
    return [sum(weight * curve[lag] for weight, curve in zip(weights, curves)) / total for lag in range(len(curves[0]))]


def weighted_structural_q(structural: list[list[list[float]]], weights: list[int]) -> list[float]:
    pair_weight = sum(weights) ** 2 - sum(weight * weight for weight in weights)
    if pair_weight <= 0:
        raise ValueError("bootstrap structural null has fewer than two distinct source runs")
    same = weighted_mean([structural[index][index] for index in range(len(weights))], weights)
    null = [
        sum(
            weights[left] * weights[right] * structural[left][right][lag]
            for left in range(len(weights))
            for right in range(len(weights))
            if left != right
        ) / pair_weight
        for lag in range(len(same))
    ]
    normalizer = same[0] - null[0]
    if normalizer <= 0.0:
        raise ValueError("non-positive same-run minus all-distinct-run structural normalization")
    return [(value - baseline) / normalizer for value, baseline in zip(same, null)]


def mean_sem(values: list[float]) -> tuple[float, float]:
    return statistics.fmean(values), statistics.stdev(values) / math.sqrt(len(values))


def paired_z(left: list[float], right: list[float]) -> float:
    difference = [a - b for a, b in zip(left, right)]
    average, sem = mean_sem(difference)
    if sem == 0.0:
        return 0.0 if average == 0.0 else math.inf
    return abs(average) / sem


def read_velocities(path: Path) -> list[list[tuple[int, int]]]:
    raw = path.read_bytes()
    if len(raw) != RECORD_LENGTH * N_WALKERS * 2:
        raise ValueError("unexpected velocity length: " + str(path))
    signed = [value if value < 128 else value - 256 for value in raw]
    return [
        [(signed[(time * N_WALKERS + walker) * 2], signed[(time * N_WALKERS + walker) * 2 + 1])
         for walker in range(N_WALKERS)]
        for time in range(RECORD_LENGTH)
    ]


def validate_raw_condition(root: Path, label: str, p: float, mode: str) -> tuple[list[list[tuple[int, int]]], list[dict]]:
    velocities, provenance = [], []
    for run_id in range(1, N_RUNS + 1):
        raw = root / label / f"run{run_id:02d}"
        metadata_path, masks_path, velocity_path = raw / "metadata.json", raw / "probe_masks.bin", raw / "velocities.bin"
        metadata = json.loads(metadata_path.read_text())
        expected = {
            "source_commit": T003_SOURCE_COMMIT, "M": 100, "p": p, "tau_bond": 50, "gamma": 1,
            "run_id": run_id, "burn_in_steps": 512, "record_length": RECORD_LENGTH,
            "n_walkers": N_WALKERS, "n_probes": N_PROBES, "probe_spacing": 10, "mode": mode,
        }
        if any(metadata.get(key) != value for key, value in expected.items()):
            raise ValueError("frozen metadata mismatch: " + str(raw))
        if mode == "static":
            if metadata.get("bond_update_attempts") != 0:
                raise ValueError("static raw record renewed bonds: " + str(raw))
        elif metadata.get("bond_update_attempts", 0) <= 0:
            raise ValueError("dynamic raw record did not renew bonds: " + str(raw))
        if masks_path.stat().st_size != RECORD_LENGTH * N_PROBES:
            raise ValueError("unexpected probe-mask length: " + str(masks_path))
        velocities.append(read_velocities(velocity_path))
        provenance.append({
            "condition": label, "run_id": run_id, "seed": metadata["seed"],
            "metadata_sha256": sha256(metadata_path), "probe_masks_sha256": sha256(masks_path),
            "velocities_sha256": sha256(velocity_path),
        })
    return velocities, provenance


def run_historical_reducer(task: Path, label: str) -> tuple[list[list[list[float]]], list[list[float]]]:
    raw_root = task / "data" / "production_raw" / label
    reduced = task / "work" / f"{label}_reduced.csv"
    subprocess.run([
        str(task / "bin" / "t022_raw_reducer"), str(raw_root), str(reduced), str(N_RUNS),
        str(RECORD_LENGTH), str(N_PROBES), str(MAX_LAG),
    ], check=True)
    structural = [[[0.0] * (MAX_LAG + 1) for _ in range(N_RUNS)] for _ in range(N_RUNS)]
    velocity = [[0.0] * (MAX_LAG + 1) for _ in range(N_RUNS)]
    with reduced.open(newline="") as handle:
        for row in csv.DictReader(handle):
            lag, value = int(row["lag"]), float(row["value"])
            if row["kind"] == "struct":
                structural[int(row["source_run"]) - 1][int(row["target_run"]) - 1][lag] = value
            else:
                velocity[int(row["source_run"]) - 1][lag] = value
    return structural, velocity


def random_weights(rng: random.Random) -> list[int]:
    weights = [0] * N_RUNS
    for _ in range(N_RUNS):
        weights[rng.randrange(N_RUNS)] += 1
    return weights


def joint_anti_ordering_fractions(draws: list[tuple[tuple[int | None, float, float], tuple[int | None, float, float]]]) -> dict[str, float]:
    anti_delta, anti_w = 0, 0
    for left, right in draws:
        t_left, delta_left, w_left = left
        t_right, delta_right, w_right = right
        anti_delta += int(t_left is not None and t_right is not None and (t_left - t_right) * (delta_left - delta_right) < 0.0)
        anti_w += int(t_left is not None and t_right is not None and (t_left - t_right) * (w_left - w_right) < 0.0)
    return {"delta_m": anti_delta / len(draws), "w": anti_w / len(draws)}


def main(task: Path) -> None:
    task = task.resolve()
    raw_root = task / "data" / "production_raw"
    all_data, provenance = {}, []
    for label, p, mode in CONDITIONS:
        velocities, records = validate_raw_condition(raw_root, label, p, mode)
        structural, correlation = run_historical_reducer(task, label)
        direct = [direct_msd_at_horizon(run, HORIZON) for run in velocities]
        reconstructed = [green_kubo_msd(run, HORIZON) for run in correlation]
        all_data[label] = {"p": p, "mode": mode, "structural": structural, "correlation": correlation,
                           "direct": direct, "reconstructed": reconstructed}
        provenance.extend(records)

    condition_summary = []
    for label, p, mode in CONDITIONS:
        data = all_data[label]
        direct_mean, direct_sem = mean_sem(data["direct"])
        gk_mean, gk_sem = mean_sem(data["reconstructed"])
        condition_summary.append({
            "condition": label, "p": p, "mode": mode, "direct_msd_h256": direct_mean,
            "direct_msd_h256_sem_outer_run": direct_sem, "green_kubo_msd_h256": gk_mean,
            "green_kubo_msd_h256_sem_outer_run": gk_sem,
            "reconstruction_z": paired_z(data["reconstructed"], data["direct"]),
        })

    observed_structural = {}
    for label in ("p030_dynamic", "p045_dynamic"):
        data = all_data[label]
        observed_structural[label] = structural_decay_time(weighted_structural_q(data["structural"], [1] * N_RUNS))

    transport = {}
    for prefix in ("p030", "p045"):
        frozen, dynamic = all_data[f"{prefix}_static"], all_data[f"{prefix}_dynamic"]
        transport[prefix] = {
            "delta_m": statistics.fmean(dynamic["direct"]) - statistics.fmean(frozen["direct"]),
            "w": statistics.fmean(dynamic["reconstructed"]) - statistics.fmean(frozen["reconstructed"]),
        }

    rng = random.Random(BOOTSTRAP_SEED)
    draws = []
    while len(draws) < BOOTSTRAP_RESAMPLES:
        weights = {label: random_weights(rng) for label, _, _ in CONDITIONS}
        try:
            t030 = structural_decay_time(weighted_structural_q(all_data["p030_dynamic"]["structural"], weights["p030_dynamic"]))
            t045 = structural_decay_time(weighted_structural_q(all_data["p045_dynamic"]["structural"], weights["p045_dynamic"]))
        except ValueError:
            continue
        values = {}
        for prefix in ("p030", "p045"):
            frozen, dynamic = all_data[f"{prefix}_static"], all_data[f"{prefix}_dynamic"]
            values[prefix] = (
                statistics.fmean(value for value, weight in zip(dynamic["direct"], weights[f"{prefix}_dynamic"]) for _ in range(weight))
                - statistics.fmean(value for value, weight in zip(frozen["direct"], weights[f"{prefix}_static"]) for _ in range(weight)),
                statistics.fmean(value for value, weight in zip(dynamic["reconstructed"], weights[f"{prefix}_dynamic"]) for _ in range(weight))
                - statistics.fmean(value for value, weight in zip(frozen["reconstructed"], weights[f"{prefix}_static"]) for _ in range(weight)),
            )
        draws.append(((t030, *values["p030"]), (t045, *values["p045"])))
    fractions = joint_anti_ordering_fractions(draws)
    reconstruction_ok = all(row["reconstruction_z"] <= 2.0 for row in condition_summary)
    resolvable_structural_contrast = None not in observed_structural.values() and observed_structural["p030_dynamic"] != observed_structural["p045_dynamic"]
    if not reconstruction_ok or not resolvable_structural_contrast:
        outcome = "INCONCLUSIVE"
    elif fractions["delta_m"] <= 0.20 or fractions["w"] <= 0.20:
        outcome = "FALSIFIED"
    elif fractions["delta_m"] >= 0.80 and fractions["w"] >= 0.80:
        outcome = "PASS"
    else:
        outcome = "INCONCLUSIVE"
    results = {
        "task": "T022_fixed_clock_kernel_persistence_control", "horizon": HORIZON,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES, "bootstrap_seed": BOOTSTRAP_SEED,
        "condition_reconstruction": condition_summary,
        "t_struct": {"p0.30_dynamic": observed_structural["p030_dynamic"], "p0.45_dynamic": observed_structural["p045_dynamic"]},
        "transport_release": {"p0.30": transport["p030"], "p0.45": transport["p045"]},
        "joint_anti_ordering_fraction": fractions, "outcome": outcome,
    }
    processed = task / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "provenance.json").write_text(json.dumps({
        "source_commit": T003_SOURCE_COMMIT, "raw_records": provenance,
        "reducer_source_sha256": sha256(task / "t022_raw_reducer.cpp"),
        "analysis_source_sha256": sha256(Path(__file__)),
    }, indent=2) + "\n")
    (task / "RESULTS.json").write_text(json.dumps(results, indent=2) + "\n")
    print("T022 reduction complete; results written to RESULTS.json")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: reduce_t022.py TASK_DIRECTORY")
    main(Path(sys.argv[1]))
