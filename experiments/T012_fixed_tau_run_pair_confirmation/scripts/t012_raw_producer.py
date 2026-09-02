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
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

from scripts.t012_inference import RunPacket, evaluate_slots, first_persistent_crossing
from scripts.t012_physical_adapter import (
    MANIFEST_SCHEMA_VERSION, RAW_SCHEMA_VERSION, REQUIRED_IDS, RETURN_SPAN,
    SEALED_INFERENCE_SHA256, STRUCTURAL_SPAN,
)


PRODUCER_PROTOCOL = "T012 PBC raw producer v1"
FIXED_M = 200
FIXED_P = 0.38
FIXED_GAMMA = 1
FIXED_TAU_BOND = 50
FIXED_WALKERS = 64
DEFAULT_HORIZON = 100_000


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
        "time_horizon": DEFAULT_HORIZON,
        "time_grid": "all_integer_ticks_0_through_time_horizon",
        "update_order": "initial sample; bond renewal; walker step; post-walker sample",
        "run_ids": list(REQUIRED_IDS),
        "requires_explicit_execute_physical": True,
    }


class PbcRecorder:
    """Exact discrete-time renewing-bond PBC recorder.

    At every positive integer tick each open/closed bond is independently
    switched with probabilities (1-p)/tau and p/tau respectively.  Structural
    and return curves are sampled only after that renewal and the walker step.
    """

    def __init__(self, m: int, p: float, gamma: int, tau_bond: int,
                 walkers: int, seed: int):
        if m < 2 or not 0.0 < p < 1.0 or gamma != 1 or tau_bond <= 0 or walkers < 2:
            raise ValueError("invalid PBC recorder configuration")
        self.m = m
        self.p = p
        self.tau_bond = tau_bond
        self.walkers = walkers
        self.rng = random.Random(seed)
        self.edges = [self.rng.random() < p for _ in range(2 * m * m)]
        self.positions = [(index % m, (index // m) % m) for index in range(walkers)]
        self.initial_positions = list(self.positions)
        self.events: Optional[List[str]] = None

    def _edge_index(self, row: int, column: int, direction: int) -> int:
        return 2 * (row * self.m + column) + direction

    def _neighbors(self, row: int, column: int) -> List[Tuple[int, int]]:
        neighbors: List[Tuple[int, int]] = []
        if self.edges[self._edge_index(row, column, 0)]:
            neighbors.append((row, (column + 1) % self.m))
        if self.edges[self._edge_index(row, (column - 1) % self.m, 0)]:
            neighbors.append((row, (column - 1) % self.m))
        if self.edges[self._edge_index(row, column, 1)]:
            neighbors.append(((row + 1) % self.m, column))
        if self.edges[self._edge_index((row - 1) % self.m, column, 1)]:
            neighbors.append(((row - 1) % self.m, column))
        return neighbors

    def renew_bonds(self) -> None:
        if self.events is not None:
            self.events.append("renew_bonds")
        open_to_closed = (1.0 - self.p) / self.tau_bond
        closed_to_open = self.p / self.tau_bond
        for index, open_bond in enumerate(self.edges):
            threshold = open_to_closed if open_bond else closed_to_open
            if self.rng.random() < threshold:
                self.edges[index] = not open_bond

    def step_walkers(self) -> None:
        if self.events is not None:
            self.events.append("walker_step")
        moved: List[Tuple[int, int]] = []
        for row, column in self.positions:
            neighbors = self._neighbors(row, column)
            moved.append(neighbors[self.rng.randrange(len(neighbors))] if neighbors else (row, column))
        self.positions = moved

    def _signature(self) -> Tuple[float, ...]:
        return tuple((1.0 - self.p) if bond else -self.p for bond in self.edges)

    def _returns(self) -> Tuple[float, float]:
        even = [index for index in range(self.walkers) if index % 2 == 0]
        odd = [index for index in range(self.walkers) if index % 2 == 1]
        return (
            sum(self.positions[index] == self.initial_positions[index] for index in even) / len(even),
            sum(self.positions[index] == self.initial_positions[index] for index in odd) / len(odd),
        )

    def record(self, run_id: int, horizon: int, event_log: Optional[List[str]] = None) -> RecordedRun:
        if horizon < 1:
            raise ValueError("horizon must be positive")
        self.events = event_log
        signatures: List[Tuple[float, ...]] = []
        returns_even: List[float] = []
        returns_odd: List[float] = []
        if self.events is not None:
            self.events.append("initial_sample")
        initial = self._signature()
        signatures.append(initial)
        even, odd = self._returns()
        returns_even.append(even)
        returns_odd.append(odd)
        normalization = len(initial) * self.p * (1.0 - self.p)
        same_run = [1.0]
        for _time in range(1, horizon + 1):
            self.renew_bonds()
            self.step_walkers()
            if self.events is not None:
                self.events.append("post_walker_sample")
            signature = self._signature()
            signatures.append(signature)
            same_run.append(sum(left * right for left, right in zip(initial, signature)) / normalization)
            even, odd = self._returns()
            returns_even.append(even)
            returns_odd.append(odd)
        return RecordedRun(
            run_id=run_id,
            time_grid=tuple(range(horizon + 1)),
            same_run=tuple(same_run),
            return_even=tuple(returns_even),
            return_odd=tuple(returns_odd),
            edge_signatures=tuple(signatures),
            run_seed=0,
        )


def record_toy_pbc_run(run_id: int, horizon: int, event_log: Optional[List[str]] = None) -> RecordedRun:
    """Small deterministic recorder path used solely for ordering tests."""
    seed = 900_000 + run_id
    recorder = PbcRecorder(m=4, p=FIXED_P, gamma=FIXED_GAMMA, tau_bond=FIXED_TAU_BOND,
                           walkers=8, seed=seed)
    result = recorder.record(run_id, horizon, event_log)
    return RecordedRun(result.run_id, result.time_grid, result.same_run, result.return_even,
                       result.return_odd, result.edge_signatures, seed)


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


def write_physical_raw_batch(output: pathlib.Path, horizon: int = DEFAULT_HORIZON) -> pathlib.Path:
    """Execute the fixed physical PBC recorder; callers must enforce explicit authorization."""
    records = []
    for run_id in REQUIRED_IDS:
        seed = 1_200_000 + run_id
        recorder = PbcRecorder(FIXED_M, FIXED_P, FIXED_GAMMA, FIXED_TAU_BOND, FIXED_WALKERS, seed)
        result = recorder.record(run_id, horizon)
        records.append(RecordedRun(result.run_id, result.time_grid, result.same_run, result.return_even,
                                   result.return_odd, result.edge_signatures, seed))
    return write_raw_batch(records, output, "physical")
