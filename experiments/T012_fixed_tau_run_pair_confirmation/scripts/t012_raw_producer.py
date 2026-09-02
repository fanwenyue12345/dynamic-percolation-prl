#!/usr/bin/env python3
"""Simulator-side, outcome-blind producer for the T012 raw-artifact contract.

The physical path is intentionally opt-in at the CLI layer.  This module has
no analysis code: it records PBC observables, finalizes the directed raw kernel,
and writes only the three contract-defined files per run plus one manifest.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import pathlib
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scripts.t012_inference import RunPacket, evaluate_slots, first_persistent_crossing
from scripts.t012_physical_adapter import (
    MANIFEST_SCHEMA_VERSION, RAW_SCHEMA_VERSION, REQUIRED_IDS, RETURN_SPAN,
    SEALED_INFERENCE_SHA256, STRUCTURAL_SPAN,
)


PRODUCER_PROTOCOL = "T012 canonical-localmc recorder v2"
FIXED_M = 200
FIXED_P = 0.38
FIXED_GAMMA = 1
FIXED_TAU_BOND = 50
FIXED_WALKERS = 64
# This is intentionally not a CLI default.  It is the immutable, reviewed
# production grid: 4096 integer ticks = 81.92 tau_bond.  It provides 256
# structural-persistence windows and 512 return-persistence windows without
# looking at any T012 physical value to choose it.
PRODUCTION_HORIZON = 4_096
PAIR_KERNEL_GRID_POINTS = PRODUCTION_HORIZON + 1
UNORDERED_RUN_PAIRS_PER_GRID_POINT = len(REQUIRED_IDS) * (len(REQUIRED_IDS) - 1) // 2
EDGE_STATE_TERMS_PER_CENTERED_CORRELATION = 2 * FIXED_M * FIXED_M
PAIR_KERNEL_CENTERED_CORRELATIONS = (
    PAIR_KERNEL_GRID_POINTS * UNORDERED_RUN_PAIRS_PER_GRID_POINT
)
PAIR_KERNEL_EDGE_STATE_TERMS = (
    PAIR_KERNEL_CENTERED_CORRELATIONS * EDGE_STATE_TERMS_PER_CENTERED_CORRELATION
)
# Planning rate only, deliberately far below a hardware benchmark. It makes
# the authorization-facing reservation explicit without running a trajectory.
CONSERVATIVE_PAIR_KERNEL_TERMS_PER_SECOND = 10_000_000
CANONICAL_SIMULATOR = (
    pathlib.Path(__file__).resolve().parents[3] / "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
)
CANONICAL_RECORDER = pathlib.Path(__file__).resolve().parents[1] / "cpp/t012_localmc_raw_recorder.cpp"


@dataclass(frozen=True)
class RecordedRun:
    """Unwritten recorder result; edge signatures are needed only for K(left,right)."""

    run_id: int
    time_grid: Tuple[int, ...]
    same_run: Tuple[float, ...]
    return_even: Tuple[float, ...]
    return_odd: Tuple[float, ...]
    edge_signatures: Tuple[Tuple[float, ...], ...]
    run_seed: int


def _sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_json(path: pathlib.Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _source_hash() -> str:
    return _sha256(pathlib.Path(__file__).resolve())


def production_configuration() -> Dict[str, Any]:
    """Return, but do not execute, the frozen physical-recorder configuration."""
    return {
        "producer_protocol": PRODUCER_PROTOCOL,
        "M": FIXED_M,
        "p": FIXED_P,
        "gamma": FIXED_GAMMA,
        "tau_bond": FIXED_TAU_BOND,
        "number_of_walkers": FIXED_WALKERS,
        "time_horizon": PRODUCTION_HORIZON,
        "time_grid": "all_integer_ticks_0_through_time_horizon",
        "update_order": "initial sample; Poisson local-MC renewal; walker step; post-walker sample",
        "renewal_protocol": {
            "attempt_count": "Poisson(2*M*M/tau_bond) per positive tick",
            "edge_selection": "uniform stored-edge selection with replacement, sequential",
            "transition": "gamma=1 heat-bath: open->closed 1-p; closed->open p",
            "source": "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp",
        },
        "seed_protocol": "canonical build_run_seed(seed_base=7, run_index=0..23)",
        "cost_budget": {
            "expected_local_mc_attempts": 24 * PRODUCTION_HORIZON * (2 * FIXED_M * FIXED_M) // FIXED_TAU_BOND,
            "pair_kernel_grid_points": PAIR_KERNEL_GRID_POINTS,
            "unordered_run_pairs_per_grid_point": UNORDERED_RUN_PAIRS_PER_GRID_POINT,
            "edge_state_terms_per_centered_correlation": EDGE_STATE_TERMS_PER_CENTERED_CORRELATION,
            "pair_kernel_centered_correlations": PAIR_KERNEL_CENTERED_CORRELATIONS,
            "pair_kernel_edge_state_terms": PAIR_KERNEL_EDGE_STATE_TERMS,
            "conservative_pair_kernel_terms_per_second": CONSERVATIVE_PAIR_KERNEL_TERMS_PER_SECOND,
            "conservative_pair_kernel_wall_seconds": math.ceil(
                PAIR_KERNEL_EDGE_STATE_TERMS / CONSERVATIVE_PAIR_KERNEL_TERMS_PER_SECOND
            ),
            "single_process_wall_time_reservation_hours": 4,
            "single_process_cpu_time_reservation_hours": 4,
            "artifact_and_transient_storage_reservation_mib": 512,
            "estimate_scope": "authorization planning only; not a physical-run benchmark or override",
            "maximum_runs": 24,
            "launch_requires_independent_production_authorization": True,
        },
        "run_ids": list(REQUIRED_IDS),
        "requires_explicit_execute_physical": True,
    }




def _cross_kernel(left: RecordedRun, right: RecordedRun, p: float) -> Tuple[float, ...]:
    if left.time_grid != right.time_grid:
        raise ValueError("all production runs must have the same time grid")
    if not left.edge_signatures or len(left.edge_signatures[0]) != len(right.edge_signatures[0]):
        raise ValueError("directed kernel requires equal PBC edge dimensions")
    normalization = len(left.edge_signatures[0]) * p * (1.0 - p)
    return tuple(
        sum(a * b for a, b in zip(left_vector, right_vector)) / normalization
        for left_vector, right_vector in zip(left.edge_signatures, right.edge_signatures)
    )


def _crossing_payload(value: Optional[int]) -> Dict[str, Any]:
    return {"status": "right_censored", "time": None} if value is None else {"status": "observed", "time": value}


def _metadata(run: RecordedRun, crossings: Dict[str, Optional[int]], data_class: str) -> Dict[str, Any]:
    source = _source_hash()
    return {
        "schema_version": RAW_SCHEMA_VERSION,
        "data_class": data_class,
        "run_id": run.run_id,
        "time_grid": list(run.time_grid),
        "parameters": {
            "M": FIXED_M,
            "p": FIXED_P,
            "tau_bond": FIXED_TAU_BOND,
            "gamma": FIXED_GAMMA,
            "walker_rule": "uniform_connected_neighbor_or_stay_if_isolated",
            "run_seed": run.run_seed,
        },
        "provenance": {
            "simulator_source_sha256": source,
            "recorder_source_sha256": source,
            "recorder_protocol": PRODUCER_PROTOCOL,
        },
        "crossing_conventions": {
            "threshold": "exp(-1)",
            "structural_persistence_span": STRUCTURAL_SPAN,
            "return_persistence_span": RETURN_SPAN,
            "censoring": {key: _crossing_payload(value) for key, value in crossings.items()},
        },
    }


def _artifact_entry(root: pathlib.Path, path: pathlib.Path, role: str) -> Dict[str, str]:
    return {"role": role, "relative_path": str(path.relative_to(root)), "sha256": _sha256(path)}


def write_raw_batch(records: Sequence[RecordedRun], output: pathlib.Path, data_class: str) -> pathlib.Path:
    """Finalize 24 in-memory PBC records into the immutable reader contract."""
    if data_class not in {"physical", "synthetic_raw_shaped_fixture"}:
        raise ValueError("unsupported data_class")
    if tuple(record.run_id for record in records) != REQUIRED_IDS:
        raise ValueError("records must be exactly IDs 201--224 in order")
    if output.exists() and any(output.iterdir()):
        raise ValueError("producer output must be absent or empty")
    output.mkdir(parents=True, exist_ok=True)
    by_id = {record.run_id: record for record in records}
    kernels = {}
    for left_id in REQUIRED_IDS:
        directed = {}
        for right_id in REQUIRED_IDS:
            if right_id == left_id:
                continue
            curve = _cross_kernel(by_id[left_id], by_id[right_id], FIXED_P)
            # The raw contract is sparse: an absent directed component means
            # the exact zero curve. This preserves the sealed estimator's
            # zero-kernel fast path for deterministic fixture data.
            if any(value != 0.0 for value in curve):
                directed[right_id] = curve
        kernels[left_id] = directed
    packets = {
        run_id: RunPacket(run_id, by_id[run_id].same_run, kernels[run_id],
                          by_id[run_id].return_even, by_id[run_id].return_odd)
        for run_id in REQUIRED_IDS
    }
    estimates = evaluate_slots(packets, REQUIRED_IDS, STRUCTURAL_SPAN, RETURN_SPAN).estimates
    estimate_by_id = {item.source_run_id: item for item in estimates}
    runs = []
    for run_id in REQUIRED_IDS:
        record = by_id[run_id]
        estimate = estimate_by_id[run_id]
        crossings = {
            "T_S": estimate.structural_crossing,
            "T_E": first_persistent_crossing(record.return_even, RETURN_SPAN),
            "T_O": first_persistent_crossing(record.return_odd, RETURN_SPAN),
        }
        directory = output / f"run{run_id}"
        directory.mkdir()
        metadata = directory / "run_metadata.json"
        structural = directory / "structural_curves.json"
        returns = directory / "return_curves.json"
        _write_json(metadata, _metadata(record, crossings, data_class))
        _write_json(structural, {
            "same_run": list(record.same_run),
            "donor_pair_components": {str(other): list(curve) for other, curve in kernels[run_id].items()},
        })
        _write_json(returns, {"return_even": list(record.return_even), "return_odd": list(record.return_odd)})
        runs.append({"run_id": run_id, "artifacts": [
            _artifact_entry(output, metadata, "metadata"),
            _artifact_entry(output, structural, "structural"),
            _artifact_entry(output, returns, "returns"),
        ]})
    manifest = output / "t012_manifest.json"
    _write_json(manifest, {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "data_class": data_class,
        "immutable": True,
        "sealed_estimator_sha256": SEALED_INFERENCE_SHA256,
        "run_ids": list(REQUIRED_IDS),
        "runs": runs,
    })
    return manifest


def write_synthetic_raw_fixture(output: pathlib.Path) -> pathlib.Path:
    """Create contract-shaped deterministic fixture data, never physical outcomes."""
    grid = tuple(range(64))
    zeros = tuple((0.0,) for _ in grid)
    records = []
    for offset, run_id in enumerate(REQUIRED_IDS):
        structural_tau = 3 + offset
        even_tau = 4 + offset
        odd_tau = 5 + offset
        records.append(RecordedRun(
            run_id=run_id,
            time_grid=grid,
            same_run=tuple(math.exp(-time / structural_tau) for time in grid),
            return_even=tuple(math.exp(-time / even_tau) for time in grid),
            return_odd=tuple(math.exp(-time / odd_tau) for time in grid),
            edge_signatures=zeros,
            run_seed=700_000 + run_id,
        ))
    return write_raw_batch(records, output, "synthetic_raw_shaped_fixture")


def _manifest_for_existing_raw_artifacts(output: pathlib.Path) -> pathlib.Path:
    """Hash only the exact raw tree produced by the canonical C++ recorder."""
    if not output.is_dir():
        raise ValueError("canonical recorder did not create an output directory")
    runs = []
    for run_id in REQUIRED_IDS:
        directory = output / f"run{run_id}"
        artifacts = [
            _artifact_entry(output, directory / "run_metadata.json", "metadata"),
            _artifact_entry(output, directory / "structural_curves.json", "structural"),
            _artifact_entry(output, directory / "return_curves.json", "returns"),
        ]
        if not all((directory / f).is_file() for f in ("run_metadata.json", "structural_curves.json", "return_curves.json")):
            raise ValueError(f"canonical recorder omitted a required artifact for run {run_id}")
        runs.append({"run_id": run_id, "artifacts": artifacts})
    unexpected = [path for path in output.iterdir() if path.name != "t012_manifest.json" and path.name not in {f"run{x}" for x in REQUIRED_IDS}]
    if unexpected:
        raise ValueError("canonical recorder created a non-contract raw artifact")
    manifest = output / "t012_manifest.json"
    _write_json(manifest, {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "data_class": "physical",
        "immutable": True,
        "sealed_estimator_sha256": SEALED_INFERENCE_SHA256,
        "run_ids": list(REQUIRED_IDS),
        "runs": runs,
    })
    return manifest


def _compile_canonical_recorder(binary: pathlib.Path) -> None:
    compiler = shutil.which("g++")
    if compiler is None:
        raise RuntimeError("g++ is required to build the source-faithful T012 recorder")
    subprocess.run(
        [compiler, "-std=c++11", "-O3", str(CANONICAL_RECORDER), "-o", str(binary)],
        check=True,
    )


def write_physical_raw_batch(output: pathlib.Path) -> pathlib.Path:
    """Explicitly run the canonical C++ recorder, then pin its 72 raw hashes.

    This is intentionally never used by synthetic tests or preflight.  It is
    the only execution path capable of creating physical T012 raw artifacts.
    """
    if output.exists() and any(output.iterdir()):
        raise ValueError("physical producer output must be absent or empty")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="t012-canonical-recorder-") as temporary:
        binary = pathlib.Path(temporary) / "t012_localmc_raw_recorder"
        _compile_canonical_recorder(binary)
        subprocess.run([
            str(binary), "--execute", "--output", str(output),
            "--simulator-sha", _sha256(CANONICAL_SIMULATOR),
            "--recorder-sha", _sha256(CANONICAL_RECORDER),
        ], check=True)
    manifest = _manifest_for_existing_raw_artifacts(output)
    # Fail closed before returning a nominally physical product: this reads the
    # raw tree only through the fixed contract reader and catches any schema or
    # crossing inconsistency from the separately compiled producer.
    from scripts.t012_physical_adapter import validate_manifest
    validate_manifest(manifest)
    return manifest
