#!/usr/bin/env python3
"""Frozen T003-compatible estimators and scale-audit helpers for T005."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
from pathlib import Path


SOURCE_ID = "6b4c7e050b01d8db95494e5811b66d2ad87b8414"


def kernel_from_mask(mask: int) -> tuple[float, float, float, float, float]:
    """Return (east, south, west, north, hold) for a four-bit local mask."""
    degree = int(mask & 1 > 0) + int(mask & 2 > 0) + int(mask & 4 > 0) + int(mask & 8 > 0)
    if degree == 0:
        return (0.0, 0.0, 0.0, 0.0, 1.0)
    return tuple((1.0 / degree) if mask & (1 << direction) else 0.0 for direction in range(4)) + (0.0,)


def kernel_dot(mask_left: int, mask_right: int) -> float:
    left, right = kernel_from_mask(mask_left), kernel_from_mask(mask_right)
    return sum(a * b for a, b in zip(left, right))


def mean(values: list[float]) -> float:
    if not values:
        raise ValueError("mean of empty sample")
    return statistics.fmean(values)


def same_run_overlap(run: list[list[int]], max_lag: int) -> list[float]:
    """Average fixed-probe kernel overlap for one run at every physical lag."""
    n_time = len(run)
    if n_time <= max_lag:
        raise ValueError("record shorter than requested lag horizon")
    n_probe = len(run[0])
    if n_probe == 0 or any(len(frame) != n_probe for frame in run):
        raise ValueError("inconsistent probe record")
    return [
        mean([kernel_dot(run[t][probe], run[t + lag][probe])
              for t in range(n_time - lag) for probe in range(n_probe)])
        for lag in range(max_lag + 1)
    ]


def structural_q(runs: list[list[list[int]]], max_lag: int, source_labels: list[int] | None = None) -> list[float]:
    """Compute Q using same-run overlaps and an all-distinct-run matched null."""
    if len(runs) < 2:
        raise ValueError("structural null requires at least two independent runs")
    if source_labels is None:
        source_labels = list(range(len(runs)))
    if len(source_labels) != len(runs):
        raise ValueError("source labels must match bootstrap run entries")
    same = [same_run_overlap(run, max_lag) for run in runs]
    n_time, n_probe = len(runs[0]), len(runs[0][0])
    if any(len(run) != n_time or any(len(frame) != n_probe for frame in run) for run in runs):
        raise ValueError("inconsistent raw probe shapes across runs")
    null = []
    for lag in range(max_lag + 1):
        null.append(mean([
            kernel_dot(runs[a][t][probe], runs[b][t + lag][probe])
            for a in range(len(runs)) for b in range(len(runs)) if source_labels[a] != source_labels[b]
            for t in range(n_time - lag) for probe in range(n_probe)
        ]))
    same_mean = [mean([curve[lag] for curve in same]) for lag in range(max_lag + 1)]
    denominator = same_mean[0] - null[0]
    if denominator <= 0.0:
        raise ValueError("non-positive same-run minus null normalization")
    return [(same_mean[lag] - null[lag]) / denominator for lag in range(max_lag + 1)]


def stationary_velocity_correlation(velocities: list[list[tuple[int, int]]], max_lag: int) -> list[float]:
    """Within-run, walker/time-origin averaged velocity dot product."""
    n_time = len(velocities)
    if n_time <= max_lag:
        raise ValueError("velocity record shorter than requested lag horizon")
    n_walkers = len(velocities[0])
    if n_walkers == 0 or any(len(frame) != n_walkers for frame in velocities):
        raise ValueError("inconsistent velocity record")
    return [mean([
        velocities[t][walker][0] * velocities[t + lag][walker][0]
        + velocities[t][walker][1] * velocities[t + lag][walker][1]
        for t in range(n_time - lag) for walker in range(n_walkers)
    ]) for lag in range(max_lag + 1)]


def parity_envelopes(correlation: list[float]) -> tuple[list[tuple[int, float]], list[tuple[int, float]]]:
    """Return (even, odd) two-lag signed envelopes normalized by C(0)."""
    if not correlation or correlation[0] <= 0.0:
        raise ValueError("C(0) must be positive")
    even, odd = [], []
    for lag in range(1, len(correlation) - 2):
        value = mean([correlation[lag], correlation[lag + 2]]) / correlation[0]
        if lag % 2 == 0:
            even.append((lag, value))
        else:
            odd.append((lag, -value))
    return even, odd


def first_persistent_crossing(values: list[float], threshold: float, persistence: int) -> int | None:
    """Return first index below threshold that stays below for `persistence` following entries."""
    for index, value in enumerate(values):
        stop = index + persistence + 1
        if stop <= len(values) and value <= threshold and all(item <= threshold for item in values[index:stop]):
            return index
    return None


def structural_decay_time(q: list[float], persistence: int = 16) -> int | None:
    return first_persistent_crossing(q, math.exp(-1.0), persistence)


def return_decay_time(envelope: list[tuple[int, float]], persistence: int = 8) -> int | None:
    if not envelope:
        return None
    index = first_persistent_crossing([value for _, value in envelope], envelope[0][1] * math.exp(-1.0), persistence)
    return None if index is None else envelope[index][0]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_raw_run(raw_dir: Path) -> tuple[dict, list[list[int]], list[list[tuple[int, int]]]]:
    """Read the fixed-width T003 binary records and enforce their provenance metadata."""
    metadata = json.loads((raw_dir / "metadata.json").read_text())
    if metadata["source_commit"] != SOURCE_ID:
        raise ValueError("unexpected source commit in " + str(raw_dir))
    n_time, n_probe, n_walkers = metadata["record_length"], metadata["n_probes"], metadata["n_walkers"]
    probe_bytes = (raw_dir / "probe_masks.bin").read_bytes()
    velocity_bytes = (raw_dir / "velocities.bin").read_bytes()
    if len(probe_bytes) != n_time * n_probe or len(velocity_bytes) != n_time * n_walkers * 2:
        raise ValueError("raw binary size disagrees with metadata: " + str(raw_dir))
    probes = [list(probe_bytes[t * n_probe:(t + 1) * n_probe]) for t in range(n_time)]
    signed = [value if value < 128 else value - 256 for value in velocity_bytes]
    velocities = [[(signed[(t * n_walkers + walker) * 2], signed[(t * n_walkers + walker) * 2 + 1])
                   for walker in range(n_walkers)] for t in range(n_time)]
    return metadata, probes, velocities


def write_per_run_curve(path: Path, same: list[float], corr: list[float]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("lag", "same_structural_overlap", "velocity_correlation"), lineterminator="\n")
        writer.writeheader()
        writer.writerows({"lag": lag, "same_structural_overlap": same[lag], "velocity_correlation": corr[lag]}
                         for lag in range(len(same)))


def percentile_interval(values: list[int | float | None]) -> tuple[int | float | str, int | float | str, int]:
    """Return the inclusive 95% order-statistic interval and censor count."""
    usable = sorted(value for value in values if value is not None)
    if not usable:
        return "censored", "censored", len(values)
    return usable[round(.025 * (len(usable) - 1))], usable[round(.975 * (len(usable) - 1))], len(values) - len(usable)


def agreement_from_draws(curve_difference_intervals: list[tuple[float, float]],
                         threshold_differences: list[int | float | None],
                         minimum_overlap_fraction: float,
                         nonoverlap_persistence: int) -> bool:
    """Apply T005's rule to curve-difference CIs and run-bootstrap time shifts."""
    if not curve_difference_intervals or any(value is None for value in threshold_differences):
        return False
    overlaps = [low <= 0.0 <= high for low, high in curve_difference_intervals]
    if sum(overlaps) / len(overlaps) < minimum_overlap_fraction:
        return False
    if any(all(not value for value in overlaps[start:start + nonoverlap_persistence])
           for start in range(len(overlaps) - nonoverlap_persistence + 1)):
        return False
    low, high, censored = percentile_interval(threshold_differences)
    return censored == 0 and low <= 0 <= high
