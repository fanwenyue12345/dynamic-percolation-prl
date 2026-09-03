#!/usr/bin/env python3
"""Outcome-blind T013 confirmation from the sealed T011 raw EMSD records.

The module deliberately separates byte-level provenance verification from
numeric curve parsing.  ``run_confirmation`` must not be invoked until the
T013 preregistration is committed; this run ships the code and tests only.
"""

import argparse
import csv
import hashlib
import json
import math
import random
from pathlib import Path


RUN_IDS = tuple(range(101, 133))
TAUS = (1000, 10000)
BOOTSTRAP_SEED = 20260903
BOOTSTRAPS = 10000
MIN_SAMPLES = 9
DELTA = 0.10
BLOCK_EDGES = (0.05, 0.10, 0.20, 0.40, 0.80, 1.60, 3.20, 6.40, 10.0)
CONTRAST_LABELS = ("down_outer", "down_inner", "up_inner", "up_outer")
CONTRAST_KEYS = tuple((valley, label) for valley in range(3, 7) for label in CONTRAST_LABELS)
T011_PREREGISTRATION_SHA256 = "7441be5eaa618997dc0915ddbb3f56d750947966ceac0e63130667c0f0ef1d76"
T011_PROVENANCE_SHA256 = "dbd539d73496880474fdb609d4d3e24a51668af6a1a40da5210d5ed0550b0d63"
T011_RAW_MANIFEST_SHA256 = "640c8202037cff4872146ae466638c240dc6c0d233edb0bda9f11de36d342613"


def linear_percentile(values, probability):
    """Frozen linear order statistic at index ``(n - 1) * p``."""
    if not values or not 0.0 <= probability <= 1.0:
        raise ValueError("percentile needs nonempty values and probability in [0, 1]")
    ordered = sorted(float(value) for value in values)
    position = (len(ordered) - 1) * probability
    lower, upper = math.floor(position), math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])


def bootstrap_run_ids(n_resamples=BOOTSTRAPS, seed=BOOTSTRAP_SEED):
    """Draw whole curves with the sole resampling unit equal to run ID."""
    generator = random.Random(seed)
    return tuple(
        tuple(RUN_IDS[generator.randrange(len(RUN_IDS))] for _ in RUN_IDS)
        for _ in range(n_resamples)
    )


def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _expected_raw_paths():
    return {
        Path("production/raw") / f"tau_{tau}" / f"run{run_id:03d}" / "emsd_all_localmc_pbc" /
        f"EMSD_localmc_pbc_M200_p0.380_modecustom_tau{tau}_gamma1_run{run_id}.txt"
        for tau in TAUS for run_id in RUN_IDS
    }


def _parse_sha_manifest(path):
    entries = {}
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        try:
            digest, relative = line.split(maxsplit=1)
        except ValueError as error:
            raise ValueError("malformed raw SHA-256 manifest") from error
        if len(digest) != 64 or any(character not in "0123456789abcdef" for character in digest):
            raise ValueError("raw SHA-256 manifest contains an invalid digest")
        relative_path = Path(relative)
        if relative_path in entries:
            raise ValueError("raw SHA-256 manifest contains a duplicate path")
        entries[relative_path] = digest
    return entries


def verify_raw_manifest(t011_root, manifest_path=None):
    """Validate path set and byte hashes before any numeric EMSD parser runs."""
    t011_root = Path(t011_root)
    manifest_path = Path(manifest_path or t011_root / "production" / "raw_sha256.txt")
    preregistration = t011_root / "PREREGISTRATION.md"
    provenance_path = t011_root / "production" / "PROVENANCE.md"
    if not preregistration.is_file() or not provenance_path.is_file() or not manifest_path.is_file():
        raise ValueError("a frozen T011 preregistration, provenance, or raw manifest is missing")
    if _sha256(preregistration) != T011_PREREGISTRATION_SHA256:
        raise ValueError("T011 preregistration hash does not match the frozen input")
    if _sha256(provenance_path) != T011_PROVENANCE_SHA256:
        raise ValueError("T011 provenance hash does not match the frozen input")
    if _sha256(manifest_path) != T011_RAW_MANIFEST_SHA256:
        raise ValueError("T011 raw manifest hash does not match the frozen input")
    entries = _parse_sha_manifest(manifest_path)
    expected = _expected_raw_paths()
    if len(entries) != 64 or set(entries) != expected:
        raise ValueError("raw manifest must contain exactly the 64 frozen run-ID paths")
    for relative_path, digest in entries.items():
        source = t011_root / relative_path
        if not source.is_file():
            raise ValueError(f"missing frozen raw file: {relative_path}")
        if _sha256(source) != digest:
            raise ValueError(f"raw SHA-256 mismatch: {relative_path}")
    provenance = provenance_path.read_text()
    if "Repository source commit: `6b4c7e0`" not in provenance or "--m 200" not in provenance:
        raise ValueError("T011 source/build provenance is not the frozen production record")
    return {"file_count": len(entries), "manifest_sha256": _sha256(manifest_path)}


def block_contrasts(slopes):
    if len(slopes) != 8:
        raise ValueError("T013 requires exactly eight fixed block slopes")
    values = tuple(float(value) for value in slopes)
    contrasts = {}
    for valley in range(3, 7):
        contrasts[(valley, "down_outer")] = values[valley - 3] - values[valley - 2]
        contrasts[(valley, "down_inner")] = values[valley - 2] - values[valley - 1]
        contrasts[(valley, "up_inner")] = values[valley] - values[valley - 1]
        contrasts[(valley, "up_outer")] = values[valley + 1] - values[valley]
    return contrasts


def simultaneous_lower_bounds(observed, bootstrap):
    if set(observed) != set(CONTRAST_KEYS):
        raise ValueError("observed contrasts must be the 16 frozen contrasts")
    deviations = []
    for resample in bootstrap:
        if set(resample) != set(CONTRAST_KEYS):
            raise ValueError("each bootstrap contrast set must be complete")
        deviations.append(max(observed[key] - resample[key] for key in CONTRAST_KEYS))
    q = linear_percentile(deviations, 0.975)
    return q, {key: observed[key] - q for key in CONTRAST_KEYS}


def evaluate_block_decision(slopes, bootstrap_slopes):
    """Apply the sole, simultaneous two-decrease/two-recovery decision rule."""
    observed = block_contrasts(slopes)
    bootstrap = [block_contrasts(sample) for sample in bootstrap_slopes]
    q, lower = simultaneous_lower_bounds(observed, bootstrap)
    passing = tuple(
        valley for valley in range(3, 7)
        if all(lower[(valley, label)] >= DELTA for label in CONTRAST_LABELS)
    )
    return {
        "contrasts": observed,
        "simultaneous_q975": q,
        "simultaneous_lower": lower,
        "passing_valleys": passing,
        "decision": "PASS" if passing else "NO-GO",
    }


def json_ready_decision(outcome):
    """Represent the frozen tuple-indexed contrasts explicitly for JSON output."""
    encoded = dict(outcome)
    encoded["contrasts"] = [
        {"valley_index": valley, "label": label, "value": outcome["contrasts"][(valley, label)]}
        for valley, label in CONTRAST_KEYS
    ]
    encoded["simultaneous_lower"] = [
        {"valley_index": valley, "label": label, "value": outcome["simultaneous_lower"][(valley, label)]}
        for valley, label in CONTRAST_KEYS
    ]
    encoded["passing_valleys"] = list(outcome["passing_valleys"])
    return encoded


def _read_emsd(path):
    curve = {}
    with Path(path).open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.split()
            if len(fields) != 2:
                raise ValueError(f"malformed EMSD row in {path}")
            time, msd = int(fields[0]), float(fields[1])
            if time in curve or time < 0 or not math.isfinite(msd) or (time and msd <= 0):
                raise ValueError(f"invalid EMSD record in {path}")
            curve[time] = msd
    if not curve:
        raise ValueError(f"empty EMSD curve: {path}")
    return curve


def load_condition_after_guard(t011_root, tau):
    """Numeric parsing is intentionally reachable only after ``verify_raw_manifest``."""
    curves = {}
    for run_id in RUN_IDS:
        path = (Path(t011_root) / "production" / "raw" / f"tau_{tau}" / f"run{run_id:03d}" /
                "emsd_all_localmc_pbc" /
                f"EMSD_localmc_pbc_M200_p0.380_modecustom_tau{tau}_gamma1_run{run_id}.txt")
        curves[run_id] = _read_emsd(path)
    grid = tuple(sorted(curves[RUN_IDS[0]]))
    if any(tuple(sorted(curves[run_id])) != grid for run_id in RUN_IDS):
        raise ValueError("all 32 run curves must have the same sample-time grid")
    return grid, curves


def _require_numpy():
    try:
        import numpy as np
    except ImportError as error:
        raise RuntimeError("T013 requires NumPy for the frozen vectorized bootstrap; install requirements.txt") from error
    return np


def _block_indexes(grid, tau):
    blocks = []
    for lower, upper in zip(BLOCK_EDGES[:-1], BLOCK_EDGES[1:]):
        positions = [index for index, time in enumerate(grid) if lower * tau < time < upper * tau]
        if len(positions) < MIN_SAMPLES:
            raise ValueError(f"block ({lower}, {upper}) has fewer than {MIN_SAMPLES} eligible samples")
        blocks.append(positions)
    return blocks


def _slopes_for_means(np, means, grid, blocks):
    result = np.empty((means.shape[0], len(blocks)), dtype=float)
    for block_index, positions in enumerate(blocks):
        x_values = np.log(np.asarray([grid[position] for position in positions], dtype=float))
        centered_x = x_values - x_values.mean()
        result[:, block_index] = (np.log(means[:, positions]) @ centered_x) / (centered_x @ centered_x)
    return result


def analyze_condition_vectorized(grid, curves, tau):
    """Chunked NumPy reduction over 10,000 run-ID-only bootstrap resamples."""
    np = _require_numpy()
    matrix = np.asarray([[curves[run_id][time] for time in grid] for run_id in RUN_IDS], dtype=float)
    if not np.all(np.isfinite(matrix)) or not np.all(matrix[:, 1:] > 0):
        raise ValueError("all positive-time MSD values must be finite and positive")
    blocks = _block_indexes(grid, tau)
    observed_slopes = _slopes_for_means(np, matrix.mean(axis=0, keepdims=True), grid, blocks)[0].tolist()
    draws = np.asarray([[RUN_IDS.index(run_id) for run_id in draw] for draw in bootstrap_run_ids()], dtype=np.intp)
    bootstrap_slopes = []
    for start in range(0, BOOTSTRAPS, 128):
        means = matrix[draws[start:start + 128]].mean(axis=1)
        bootstrap_slopes.extend(_slopes_for_means(np, means, grid, blocks).tolist())
    return evaluate_block_decision(observed_slopes, bootstrap_slopes) | {"block_slopes": observed_slopes}


def run_confirmation(t011_root):
    """Explicit physical-data entry point; it validates all bytes before parsing curves."""
    provenance = verify_raw_manifest(t011_root)
    results = {}
    for tau in TAUS:
        grid, curves = load_condition_after_guard(t011_root, tau)
        results[tau] = json_ready_decision(analyze_condition_vectorized(grid, curves, tau))
    overall = "PASS" if all(results[tau]["decision"] == "PASS" for tau in TAUS) else "NO-GO"
    return {"raw_provenance": provenance, "conditions": results, "overall_decision": overall}


def main():
    parser = argparse.ArgumentParser(description="Run the frozen T013 alpha-valley confirmation.")
    parser.add_argument("t011_task_directory", type=Path)
    parser.add_argument("--execute-physical", action="store_true", help="required acknowledgement before raw EMSD values are parsed")
    parser.add_argument("--output", type=Path, help="write JSON only after an explicit physical execution")
    arguments = parser.parse_args()
    if not arguments.execute_physical:
        raise SystemExit("refusing to load physical curves: pass --execute-physical after reviewing PREREGISTRATION.md")
    result = run_confirmation(arguments.t011_task_directory)
    if arguments.output:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
