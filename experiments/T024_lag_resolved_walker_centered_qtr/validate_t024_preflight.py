#!/usr/bin/env python3
"""Technical-only schema/hash validation for the excluded T024 preflight."""

import hashlib
import json
import pathlib


TASK = pathlib.Path(__file__).resolve().parent
RAW_ROOT = TASK / "data" / "preflight_excluded"
OCCUPANCIES = (("p030", 0.30), ("p045", 0.45))
HORIZON, RECORD_LENGTH, WALKERS = 256, 1024, 64
FIXED_BYTES = 12 + HORIZON
ORIGINS = RECORD_LENGTH - HORIZON + 1


def sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _check_common(metadata, run_id, occupancy, static):
    expected = {
        "run_id": run_id, "M": 100, "p": occupancy, "tau_bond": 50,
        "gamma": 1, "record_start": 513, "record_length": RECORD_LENGTH,
        "number_of_walkers_recorded": WALKERS, "static_mode": static,
        "trajectory_array_shape": [RECORD_LENGTH, WALKERS, 2],
        "velocity_file_bytes": RECORD_LENGTH * WALKERS * 2,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"metadata mismatch: {key}")
    if metadata.get("source_code_commit_or_hash") in (None, "", "unversioned-build"):
        raise ValueError("source identifier is absent")


def _entry(directory, run_id, occupancy, static):
    metadata = json.loads((directory / "metadata.json").read_text())
    _check_common(metadata, run_id, occupancy, static)
    velocity = directory / "velocity.bin"
    if velocity.stat().st_size != RECORD_LENGTH * WALKERS * 2:
        raise ValueError("velocity payload size mismatch")
    files = ["metadata.json", "walker_ids.txt", "velocity.bin"]
    payload_bytes = {"velocity.bin": velocity.stat().st_size}
    if static:
        if "fixed_origin_schema_version" in metadata or (directory / "fixed_origin_masks.bin").exists():
            raise ValueError("frozen reference must not include dynamic fixed-origin masks")
    else:
        fixed = directory / "fixed_origin_masks.bin"
        expected_bytes = ORIGINS * WALKERS * FIXED_BYTES
        expected = {
            "fixed_origin_schema_version": "T024-fixed-origin-v1",
            "fixed_origin_horizon": HORIZON,
            "fixed_origin_record_bytes": FIXED_BYTES,
            "fixed_origin_file_bytes": expected_bytes,
            "fixed_origin_array_shape": [ORIGINS, WALKERS, HORIZON],
            "fixed_origin_phase": "bond_renewal; fixed_origin_mask_observation; walker_update; velocity_write",
        }
        for key, value in expected.items():
            if metadata.get(key) != value:
                raise ValueError(f"fixed-origin metadata mismatch: {key}")
        if fixed.stat().st_size != expected_bytes:
            raise ValueError("fixed-origin payload size mismatch")
        files.append("fixed_origin_masks.bin")
        payload_bytes["fixed_origin_masks.bin"] = expected_bytes
    result = {
        "run_id": run_id, "occupancy": occupancy, "static_mode": static,
        "source_code_commit_or_hash": metadata["source_code_commit_or_hash"],
        "payload_bytes": payload_bytes,
    }
    result.update({name + "_sha256": sha256(directory / name) for name in files})
    return result


def validate_preflight(root=RAW_ROOT):
    """Read only metadata and raw payload lengths/hashes, never a response or Q_tr."""
    root = pathlib.Path(root)
    expected_names = set()
    records = {}
    for label, occupancy in OCCUPANCIES:
        dynamic_name, frozen_name = f"dynamic_{label}_id100", f"frozen_{label}_id200"
        expected_names.update((dynamic_name, frozen_name))
        records[dynamic_name] = _entry(root / dynamic_name, 100, occupancy, False)
        records[frozen_name] = _entry(root / frozen_name, 200, occupancy, True)
    found_names = {path.name for path in root.iterdir() if path.is_dir()}
    if found_names != expected_names:
        raise ValueError("preflight must contain exactly one dynamic and frozen record per occupancy")
    return {"task": "T024", "scope": "excluded technical schema/hash preflight", "records": records}


def main():
    report = validate_preflight()
    (TASK / "PREFLIGHT_REPORT.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"validated_records": sorted(report["records"])}, sort_keys=True))


if __name__ == "__main__":
    main()
