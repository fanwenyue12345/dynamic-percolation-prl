#!/usr/bin/env python3
"""Run the sealed, synthetic-only T012 preflight twice and compare bytes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys
import time
from typing import Any

from scripts.t012_inference import (
    BOOTSTRAP_SEED,
    PERMUTATION_SEED,
    bootstrap_results,
    evaluate_slots,
    full_permutation_pvalue,
    full_permutations,
    synthetic_packets,
)


PACKAGE = pathlib.Path(__file__).resolve().parents[1]
REPOSITORY = pathlib.Path(__file__).resolve().parents[3]
SIMULATOR = REPOSITORY / "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
INFERENCE = PACKAGE / "scripts/t012_inference.py"
RUNNER = pathlib.Path(__file__).resolve()


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write_json(path: pathlib.Path, payload: Any) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")


def write_synthetic_raw(root: pathlib.Path) -> list[dict[str, str]]:
    """Write exactly 24 x 3 deterministic fake records; no physical reader exists."""
    entries = []
    for run_id in range(201, 225):
        run_directory = root / f"run{run_id}"
        run_directory.mkdir(parents=True, exist_ok=True)
        metadata = run_directory / "metadata.json"
        with metadata.open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps({"fixture": "synthetic-only", "run_id": run_id, "shape": [64, 64, 2]}, sort_keys=True) + "\n")
        (run_directory / "probe_masks.bin").write_bytes(bytes((run_id + index) % 256 for index in range(64)))
        (run_directory / "velocities.bin").write_bytes(bytes((run_id * 3 + index) % 256 for index in range(128)))
        for filename in ("metadata.json", "probe_masks.bin", "velocities.bin"):
            path = run_directory / filename
            entries.append({"path": str(path.relative_to(root)), "sha256": sha256(path)})
    if len(entries) != 72:
        raise AssertionError("synthetic manifest must have exactly 72 entries")
    return entries


def write_tree(destination: pathlib.Path) -> dict[str, Any]:
    destination.mkdir(parents=True, exist_ok=False)
    manifest = write_synthetic_raw(destination / "synthetic_raw")
    write_json(destination / "manifest.json", {"entries": manifest, "synthetic_only": True})
    packets = synthetic_packets()
    ids = tuple(sorted(packets))
    observed = evaluate_slots(packets, ids)
    if observed.failure:
        raise AssertionError(f"positive synthetic observed fixture failed: {observed.failure}")
    bootstrap = bootstrap_results(packets)
    with (destination / "bootstrap_draws.csv").open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["draw", "slot_ids", "rho_even", "rho_odd", "failure"])
        for index, draw in enumerate(bootstrap, start=1):
            writer.writerow([
                index, ";".join(str(run_id) for run_id in draw.slot_ids),
                "UNDEFINED" if draw.rho_even is None else format(draw.rho_even, ".17g"),
                "UNDEFINED" if draw.rho_odd is None else format(draw.rho_odd, ".17g"),
                draw.failure or "",
            ])
    permutation_list = list(full_permutations(20_000, len(ids)))
    even_observed, even_pvalue, even_statistics = full_permutation_pvalue(
        [item.structural_crossing for item in observed.estimates],
        [item.even_crossing for item in observed.estimates],
        permutation_list,
    )
    odd_observed, odd_pvalue, odd_statistics = full_permutation_pvalue(
        [item.structural_crossing for item in observed.estimates],
        [item.odd_crossing for item in observed.estimates],
        permutation_list,
    )
    with (destination / "permutation_draws.csv").open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["draw", "permutation", "rho_even", "rho_odd"])
        for index, (permutation, even, odd) in enumerate(zip(permutation_list, even_statistics, odd_statistics), start=1):
            writer.writerow([index, ";".join(str(value) for value in permutation), format(even, ".17g"), format(odd, ".17g")])
    failures = [draw.failure for draw in bootstrap if draw.failure]
    lower_even = None if failures else sorted(draw.rho_even for draw in bootstrap if draw.rho_even is not None)[249]
    lower_odd = None if failures else sorted(draw.rho_odd for draw in bootstrap if draw.rho_odd is not None)[249]
    pass_statistics = (
        observed.rho_even is not None and observed.rho_odd is not None
        and observed.rho_even >= 0.40 and observed.rho_odd >= 0.40
        and lower_even is not None and lower_odd is not None and lower_even > 0.0 and lower_odd > 0.0
        and even_pvalue <= 0.025 and odd_pvalue <= 0.025
    )
    decision = {
        "decision": "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW" if pass_statistics else "NOT_ELIGIBLE_FOR_PRODUCTION",
        "synthetic_only": True,
        "observed_rho_even": observed.rho_even,
        "observed_rho_odd": observed.rho_odd,
        "bootstrap_lower_95_even": lower_even,
        "bootstrap_lower_95_odd": lower_odd,
        "bootstrap_undefined_draws": len(failures),
        "full_permutation_p_even": even_pvalue,
        "full_permutation_p_odd": odd_pvalue,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "permutation_seed": PERMUTATION_SEED,
        "full_permutations": 20_000,
        "bootstrap_draws": 10_000,
    }
    write_json(destination / "estimator_table.json", {"estimates": [item.__dict__ for item in observed.estimates]})
    write_json(destination / "decision.json", decision)
    return decision


def tree_hashes(root: pathlib.Path) -> dict[str, str]:
    return {str(path.relative_to(root)): sha256(path) for path in sorted(root.rglob("*")) if path.is_file()}


def compile_pinned_simulator(work: pathlib.Path) -> dict[str, str]:
    binary = work / "pinned_simulator_compile_check"
    command = ["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic", str(SIMULATOR), "-o", str(binary)]
    completed = subprocess.run(command, text=True, capture_output=True, check=True)
    return {"command": " ".join(command), "stdout": completed.stdout, "stderr": completed.stderr, "binary_sha256": sha256(binary)}


def run_preflight(output: pathlib.Path) -> dict[str, Any]:
    """Create two complete synthetic runs, compare their artifact bytes, and decide."""
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("preflight output directory must be empty")
    start = time.monotonic()
    build_directory = output / ".compile"
    build_directory.mkdir()
    compilation = compile_pinned_simulator(build_directory)
    source_hashes = {"files": [{"path": str(path.relative_to(REPOSITORY)), "sha256": sha256(path)} for path in (SIMULATOR, INFERENCE, RUNNER)]}
    write_json(output / "source_hashes.json", source_hashes)
    write_json(output / "compile_check.json", compilation)
    first = write_tree(output / "run_one")
    second = write_tree(output / "run_two")
    first_hashes = tree_hashes(output / "run_one")
    second_hashes = tree_hashes(output / "run_two")
    evidence = {"artifact_count": len(first_hashes), "byte_identical": first_hashes == second_hashes, "first_hashes": first_hashes, "second_hashes": second_hashes}
    write_json(output / "rerun_evidence.json", evidence)
    elapsed = time.monotonic() - start
    timing = {
        "elapsed_seconds": elapsed,
        "limit_seconds": 1800,
        "within_limit": elapsed < 1800,
        "platform": platform.platform(),
        "python": sys.version,
        "cpu_count": os.cpu_count(),
        "single_analysis_process": True,
    }
    write_json(output / "timing.json", timing)
    eligible = evidence["byte_identical"] and timing["within_limit"] and first == second and first["decision"] == "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW"
    final = dict(first)
    final["decision"] = "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW" if eligible else "NOT_ELIGIBLE_FOR_PRODUCTION"
    final["byte_identical_rerun"] = evidence["byte_identical"]
    final["within_30_minutes"] = timing["within_limit"]
    write_json(output / "decision.json", final)
    return final


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=pathlib.Path, default=PACKAGE / "preflight_artifacts")
    parser.add_argument("--clean", action="store_true", help="remove only the requested preflight output directory before running")
    arguments = parser.parse_args()
    output = arguments.output.resolve()
    expected = (PACKAGE / "preflight_artifacts").resolve()
    if arguments.clean:
        if output != expected:
            raise SystemExit("--clean is permitted only for this package's preflight_artifacts directory")
        if output.exists():
            shutil.rmtree(output)
    result = run_preflight(output)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["decision"] == "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW" else 1


if __name__ == "__main__":
    raise SystemExit(main())
