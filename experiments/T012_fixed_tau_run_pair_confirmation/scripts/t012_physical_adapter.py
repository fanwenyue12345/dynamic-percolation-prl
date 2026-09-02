#!/usr/bin/env python3
"""Strict outcome-blind raw-artifact reader for the sealed T012 estimator.

This module neither discovers files nor starts the simulator.  A caller gives
one manifest path; every accepted raw byte is named and SHA-256 pinned there.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
from typing import Any

from scripts.t012_inference import RunPacket, evaluate_slots, first_persistent_crossing


MANIFEST_SCHEMA_VERSION = "t012-physical-manifest-v1"
RAW_SCHEMA_VERSION = "t012-raw-artifact-v1"
SEALED_INFERENCE_SHA256 = "3be67d18272728e1b1d0163a8706faea7b90a989fa4e6ade3959031921cee18a"
REQUIRED_IDS = tuple(range(201, 225))
REQUIRED_ROLES = ("metadata", "structural", "returns")
STRUCTURAL_SPAN = 16
RETURN_SPAN = 8


class ContractError(ValueError):
    """A raw manifest violates the sealed T012 adapter contract."""


def _sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_json(path: pathlib.Path, label: str) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ContractError(f"{label} is not valid UTF-8 JSON: {path}") from error
    if not isinstance(payload, dict):
        raise ContractError(f"{label} must be a JSON object")
    return payload


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def _checked_path(root: pathlib.Path, relative_path: Any) -> pathlib.Path:
    _require(isinstance(relative_path, str) and relative_path, "artifact relative_path is required")
    candidate = (root / relative_path).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError as error:
        raise ContractError("artifact relative_path escapes the manifest directory") from error
    return candidate


def validate_manifest(manifest_path: pathlib.Path) -> dict[str, Any]:
    """Validate the exact immutable input universe before reading any curves."""
    manifest_path = manifest_path.resolve()
    payload = _read_json(manifest_path, "manifest")
    _require(payload.get("schema_version") == MANIFEST_SCHEMA_VERSION, "unsupported manifest schema_version")
    _require(payload.get("immutable") is True, "manifest must declare immutable=true")
    _require(payload.get("data_class") in {"physical", "synthetic_raw_shaped_fixture"}, "unsupported manifest data_class")
    _require(payload.get("sealed_estimator_sha256") == SEALED_INFERENCE_SHA256, "sealed estimator sha256 mismatch")
    _require(payload.get("run_ids") == list(REQUIRED_IDS), "run_ids must be exactly IDs 201--224 in order")
    runs = payload.get("runs")
    _require(isinstance(runs, list) and len(runs) == len(REQUIRED_IDS), "manifest must contain exactly 24 runs")
    _require([run.get("run_id") if isinstance(run, dict) else None for run in runs] == list(REQUIRED_IDS), "runs must be exactly IDs 201--224 in order")

    by_role: dict[int, dict[str, pathlib.Path]] = {}
    hashes: list[dict[str, str]] = []
    seen_paths: set[str] = set()
    for run in runs:
        run_id = run["run_id"]
        artifacts = run.get("artifacts")
        _require(isinstance(artifacts, list) and len(artifacts) == 3, f"run {run_id} must declare exactly three artifacts")
        roles = [item.get("role") if isinstance(item, dict) else None for item in artifacts]
        _require(sorted(roles) == sorted(REQUIRED_ROLES), f"run {run_id} artifact roles must be metadata, structural, returns")
        role_paths: dict[str, pathlib.Path] = {}
        for item in artifacts:
            role = item["role"]
            path = _checked_path(manifest_path.parent, item.get("relative_path"))
            key = str(path)
            _require(key not in seen_paths, "artifact paths must be unique across the manifest")
            seen_paths.add(key)
            _require(path.is_file(), f"missing artifact: {item.get('relative_path')}")
            expected = item.get("sha256")
            _require(isinstance(expected, str) and len(expected) == 64 and all(char in "0123456789abcdef" for char in expected), "artifact sha256 must be lowercase hexadecimal")
            actual = _sha256(path)
            _require(actual == expected, f"artifact sha256 mismatch: {item.get('relative_path')}")
            role_paths[role] = path
            hashes.append({"relative_path": item["relative_path"], "sha256": actual})
        by_role[run_id] = role_paths
    _require(len(hashes) == 72, "manifest must hash exactly 72 raw artifacts")
    return {
        "manifest": payload,
        "manifest_path": manifest_path,
        "manifest_sha256": _sha256(manifest_path),
        "artifacts": by_role,
        "raw_artifact_hashes": hashes,
    }


def _finite_curve(value: Any, name: str, grid: tuple[int, ...]) -> tuple[float, ...]:
    _require(isinstance(value, list) and len(value) == len(grid), f"{name} must match the time_grid length")
    curve = tuple(float(item) for item in value)
    _require(all(math.isfinite(item) for item in curve), f"{name} contains a non-finite value")
    return curve


def _check_crossing(declared: Any, actual: int | None, label: str) -> None:
    _require(isinstance(declared, dict), f"{label} censoring declaration is required")
    status = declared.get("status")
    if status == "observed":
        _require(isinstance(declared.get("time"), int), f"{label} observed crossing requires an integer time")
        _require(actual == declared["time"], f"{label} declared crossing does not match its curves")
    elif status == "right_censored":
        _require(declared.get("time") is None, f"{label} right-censored crossing must use time=null")
        _require(actual is None, f"{label} right-censored curves contain a persistent crossing")
    else:
        raise ContractError(f"{label} status must be observed or right_censored")


def _read_one_run(run_id: int, paths: dict[str, pathlib.Path], data_class: str) -> tuple[RunPacket, dict[str, Any]]:
    metadata = _read_json(paths["metadata"], f"run {run_id} metadata")
    structural = _read_json(paths["structural"], f"run {run_id} structural artifact")
    returns = _read_json(paths["returns"], f"run {run_id} return artifact")
    _require(metadata.get("schema_version") == RAW_SCHEMA_VERSION, f"run {run_id} has wrong raw schema_version")
    _require(metadata.get("data_class") == data_class, f"run {run_id} metadata data_class disagrees with manifest")
    _require(metadata.get("run_id") == run_id, f"run {run_id} metadata run_id mismatch")
    grid_raw = metadata.get("time_grid")
    _require(isinstance(grid_raw, list) and all(isinstance(tick, int) for tick in grid_raw), f"run {run_id} time_grid must be integer ticks")
    grid = tuple(grid_raw)
    _require(len(grid) >= max(STRUCTURAL_SPAN, RETURN_SPAN) and grid[0] == 0 and all(right > left for left, right in zip(grid, grid[1:])), f"run {run_id} time_grid must start at 0 and strictly increase")
    parameters = metadata.get("parameters")
    _require(isinstance(parameters, dict), f"run {run_id} parameters are required")
    _require(parameters.get("M") == 200 and parameters.get("p") == 0.38 and parameters.get("tau_bond") == 50 and parameters.get("gamma") == 1, f"run {run_id} does not match fixed T012 parameters")
    _require(parameters.get("walker_rule") == "uniform_connected_neighbor_or_stay_if_isolated", f"run {run_id} walker rule mismatch")
    _require(isinstance(parameters.get("run_seed"), int), f"run {run_id} requires integer run_seed")
    provenance = metadata.get("provenance")
    _require(isinstance(provenance, dict), f"run {run_id} provenance is required")
    for key in ("simulator_source_sha256", "recorder_source_sha256"):
        value = provenance.get(key)
        _require(isinstance(value, str) and len(value) == 64 and all(char in "0123456789abcdef" for char in value), f"run {run_id} provenance {key} must be SHA-256")
    _require(isinstance(provenance.get("recorder_protocol"), str) and provenance["recorder_protocol"], f"run {run_id} recorder protocol is required")
    convention = metadata.get("crossing_conventions")
    _require(isinstance(convention, dict), f"run {run_id} crossing_conventions are required")
    _require(convention.get("threshold") == "exp(-1)", f"run {run_id} threshold convention mismatch")
    _require(convention.get("structural_persistence_span") == STRUCTURAL_SPAN, f"run {run_id} structural persistence span mismatch")
    _require(convention.get("return_persistence_span") == RETURN_SPAN, f"run {run_id} return persistence span mismatch")
    censoring = convention.get("censoring")
    _require(isinstance(censoring, dict) and set(censoring) == {"T_S", "T_E", "T_O"}, f"run {run_id} must declare T_S, T_E, T_O censoring")
    same_run = _finite_curve(structural.get("same_run"), f"run {run_id} same_run", grid)
    pair_components = structural.get("donor_pair_components")
    _require(isinstance(pair_components, dict), f"run {run_id} donor_pair_components must be an object")
    donors: dict[int, tuple[float, ...]] = {}
    for donor_id, curve in pair_components.items():
        _require(isinstance(donor_id, str) and donor_id.isdigit() and int(donor_id) in REQUIRED_IDS and int(donor_id) != run_id, f"run {run_id} donor-pair key is invalid")
        donors[int(donor_id)] = _finite_curve(curve, f"run {run_id} donor-pair curve {donor_id}", grid)
    return_even = _finite_curve(returns.get("return_even"), f"run {run_id} return_even", grid)
    return_odd = _finite_curve(returns.get("return_odd"), f"run {run_id} return_odd", grid)
    return RunPacket(run_id, same_run, donors, return_even, return_odd), censoring


def load_run_packets(validated: dict[str, Any]) -> dict[int, RunPacket]:
    """Convert only validated raw artifacts to exact sealed-estimator packets."""
    data_class = validated["manifest"]["data_class"]
    packets: dict[int, RunPacket] = {}
    declarations: dict[int, dict[str, Any]] = {}
    for run_id in REQUIRED_IDS:
        packets[run_id], declarations[run_id] = _read_one_run(run_id, validated["artifacts"][run_id], data_class)
    estimates = evaluate_slots(packets, REQUIRED_IDS, STRUCTURAL_SPAN, RETURN_SPAN).estimates
    by_id = {estimate.source_run_id: estimate for estimate in estimates}
    for run_id in REQUIRED_IDS:
        packet = packets[run_id]
        estimate = by_id[run_id]
        _check_crossing(declarations[run_id]["T_S"], estimate.structural_crossing, f"run {run_id} T_S")
        _check_crossing(declarations[run_id]["T_E"], first_persistent_crossing(packet.return_even, RETURN_SPAN), f"run {run_id} T_E")
        _check_crossing(declarations[run_id]["T_O"], first_persistent_crossing(packet.return_odd, RETURN_SPAN), f"run {run_id} T_O")
    return packets
