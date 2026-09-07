#!/usr/bin/env python3
"""Structural-only T024 reducer; it intentionally never opens velocity.bin."""

import argparse
import hashlib
import json
import pathlib
import struct


HORIZON = 256
SCHEMA_VERSION = "T024-fixed-origin-v1"
RECORD_HEADER = struct.Struct("<iii")


def _kernel(mask):
    if not 0 <= mask <= 15:
        raise ValueError("local mask is outside its four-bit schema")
    degree = bin(mask).count("1")
    if degree == 0:
        return (0.0, 0.0, 0.0, 0.0, 1.0)
    return tuple(float((mask >> direction) & 1) / degree for direction in range(4)) + (0.0,)


def degree_normalized_overlap(initial_mask, later_mask):
    """Outcome-independent q for the frozen fixed-origin kernel definition."""
    initial = _kernel(initial_mask)
    later = _kernel(later_mask)
    denominator = sum(value * value for value in initial)
    if denominator == 0.0:
        raise ValueError("initial transition kernel has zero norm")
    return sum(left * right for left, right in zip(initial, later)) / denominator


def _validate_metadata(metadata, horizon):
    expected = {
        "fixed_origin_schema_version": SCHEMA_VERSION,
        "fixed_origin_file": "fixed_origin_masks.bin",
        "fixed_origin_horizon": horizon,
        "fixed_origin_record_bytes": RECORD_HEADER.size + horizon,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"fixed-origin metadata mismatch: {key}")
    shape = metadata.get("fixed_origin_array_shape")
    if not (isinstance(shape, list) and len(shape) == 3 and shape[2] == horizon):
        raise ValueError("fixed-origin array shape is invalid")
    if shape[0] != metadata.get("record_length") - horizon + 1:
        raise ValueError("fixed-origin origin count disagrees with record length")
    if shape[1] != metadata.get("number_of_walkers_recorded"):
        raise ValueError("fixed-origin walker count disagrees with metadata")
    if metadata.get("fixed_origin_phase") != "bond_renewal; fixed_origin_mask_observation; walker_update; velocity_write":
        raise ValueError("fixed-origin observation phase is not the frozen phase")
    return shape


def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def reduce_structural_run(record_directory, horizon=HORIZON):
    """Return one run's Q_tr and structural provenance without response access."""
    if horizon != HORIZON:
        raise ValueError("T024 permits only the frozen H=256 lag window")
    directory = pathlib.Path(record_directory)
    metadata_path = directory / "metadata.json"
    payload_path = directory / "fixed_origin_masks.bin"
    metadata = json.loads(metadata_path.read_text())
    origins, walkers, _ = _validate_metadata(metadata, horizon)
    expected_bytes = origins * walkers * (RECORD_HEADER.size + horizon)
    if payload_path.stat().st_size != expected_bytes:
        raise ValueError("fixed-origin payload size disagrees with metadata")
    totals = [0.0] * horizon
    records = 0
    with payload_path.open("rb") as payload:
        for origin_index in range(origins):
            for _ in range(walkers):
                header = payload.read(RECORD_HEADER.size)
                if len(header) != RECORD_HEADER.size:
                    raise ValueError("truncated fixed-origin record header")
                stored_index, x, y = RECORD_HEADER.unpack(header)
                if stored_index != origin_index or not (0 <= x < metadata["M"] and 0 <= y < metadata["M"]):
                    raise ValueError("fixed-origin record coordinate/index mismatch")
                masks = payload.read(horizon)
                if len(masks) != horizon:
                    raise ValueError("truncated fixed-origin lag history")
                initial_mask = masks[0]
                for lag, later_mask in enumerate(masks):
                    totals[lag] += degree_normalized_overlap(initial_mask, later_mask)
                records += 1
    if records == 0:
        raise ValueError("fixed-origin structural payload has no complete origins")
    return {
        "run_id": metadata["run_id"],
        "q_tr": [value / records for value in totals],
        "structural_payload_sha256": _sha256(payload_path),
        "metadata_sha256": _sha256(metadata_path),
        "complete_origins": origins,
        "tagged_walkers": walkers,
    }


def main():
    parser = argparse.ArgumentParser(description="Reduce only T024 fixed-origin structural payloads")
    parser.add_argument("record_directory")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = reduce_structural_run(args.record_directory)
    pathlib.Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
