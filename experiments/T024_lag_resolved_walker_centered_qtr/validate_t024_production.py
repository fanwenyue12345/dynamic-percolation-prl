#!/usr/bin/env python3
"""Validate and freeze only the exact blinded T024 raw production packet."""

import argparse
import gzip
import hashlib
import json
import pathlib
import tarfile


TASK = pathlib.Path(__file__).resolve().parent
OCCUPANCIES = (("p030", 0.30), ("p045", 0.45))
M, GAMMA, TAU_BOND = 100, 1, 50
RECORD_START, RECORD_LENGTH, WALKERS, HORIZON = 513, 1024, 64, 256
VELOCITY_BYTES = RECORD_LENGTH * WALKERS * 2
FIXED_RECORD_BYTES = 12 + HORIZON
FIXED_ORIGINS = RECORD_LENGTH - HORIZON + 1
FIXED_BYTES = FIXED_ORIGINS * WALKERS * FIXED_RECORD_BYTES


def refusal_token():
    return "--execute-authorized-t024-production"


def production_packet_layout():
    """Return the sole reviewer-authorized 36-record layout in archive order."""
    names = []
    for label, _ in OCCUPANCIES:
        names.extend(f"dynamic_{label}_id{run_id}" for run_id in range(101, 113))
        names.extend(f"frozen_{label}_id{run_id}" for run_id in range(201, 207))
    return names


def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _occupancy_for_name(name):
    for label, occupancy in OCCUPANCIES:
        if f"_{label}_" in name:
            return occupancy
    raise ValueError(f"record name lacks a frozen occupancy: {name}")


def _validate_common(metadata, run_id, occupancy, static):
    expected = {
        "run_id": run_id, "M": M, "p": occupancy, "tau_bond": TAU_BOND,
        "gamma": GAMMA, "record_start": RECORD_START,
        "record_length": RECORD_LENGTH, "number_of_walkers_recorded": WALKERS,
        "static_mode": static, "trajectory_array_shape": [RECORD_LENGTH, WALKERS, 2],
        "velocity_file_bytes": VELOCITY_BYTES,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"metadata mismatch for run {run_id}: {key}")
    if metadata.get("source_code_commit_or_hash") in (None, "", "unversioned-build"):
        raise ValueError(f"source identifier is absent for run {run_id}")


def _validate_record(directory):
    directory = pathlib.Path(directory)
    name = directory.name
    dynamic = name.startswith("dynamic_")
    frozen = name.startswith("frozen_")
    if dynamic == frozen:
        raise ValueError(f"record class is invalid: {name}")
    run_id = int(name.rsplit("id", 1)[1])
    occupancy = _occupancy_for_name(name)
    metadata_path = directory / "metadata.json"
    metadata = json.loads(metadata_path.read_text())
    _validate_common(metadata, run_id, occupancy, frozen)

    files = ["metadata.json", "walker_ids.txt", "velocity.bin"]
    velocity = directory / "velocity.bin"
    if velocity.stat().st_size != VELOCITY_BYTES:
        raise ValueError(f"velocity payload size mismatch for {name}")
    if dynamic:
        expected = {
            "fixed_origin_schema_version": "T024-fixed-origin-v1",
            "fixed_origin_file": "fixed_origin_masks.bin",
            "fixed_origin_horizon": HORIZON,
            "fixed_origin_record_bytes": FIXED_RECORD_BYTES,
            "fixed_origin_file_bytes": FIXED_BYTES,
            "fixed_origin_array_shape": [FIXED_ORIGINS, WALKERS, HORIZON],
            "fixed_origin_phase": "bond_renewal; fixed_origin_mask_observation; walker_update; velocity_write",
        }
        for key, value in expected.items():
            if metadata.get(key) != value:
                raise ValueError(f"fixed-origin metadata mismatch for {name}: {key}")
        fixed = directory / "fixed_origin_masks.bin"
        if fixed.stat().st_size != FIXED_BYTES:
            raise ValueError(f"fixed-origin payload size mismatch for {name}")
        files.append("fixed_origin_masks.bin")
    elif "fixed_origin_schema_version" in metadata or (directory / "fixed_origin_masks.bin").exists():
        raise ValueError(f"frozen-reference record includes forbidden structural payload: {name}")

    return {
        "record": name,
        "run_id": run_id,
        "occupancy": occupancy,
        "static_mode": frozen,
        "source_code_commit_or_hash": metadata["source_code_commit_or_hash"],
        "payloads": [{
            "name": filename,
            "bytes": (directory / filename).stat().st_size,
            "sha256": _sha256(directory / filename),
        } for filename in files],
    }


def validate_production_packet(raw_root):
    """Return provenance after metadata/length/hash validation only."""
    root = pathlib.Path(raw_root)
    if root.name != "production_raw":
        raise ValueError("refusing non-production input")
    expected = production_packet_layout()
    found = sorted(path.name for path in root.iterdir() if path.is_dir())
    if found != sorted(expected):
        raise ValueError("production packet must contain exactly the 36 frozen records")
    records = [_validate_record(root / name) for name in expected]
    return {
        "task": "T024",
        "scope": "immutable blinded raw production packet",
        "validation_scope": "metadata, byte counts, and SHA-256 only",
        "record_count": len(records),
        "records": records,
    }


def write_deterministic_archive(raw_root, archive_path):
    root, archive = pathlib.Path(raw_root), pathlib.Path(archive_path)
    with archive.open("wb") as raw_handle:
        with gzip.GzipFile(fileobj=raw_handle, mode="wb", mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w") as tar:
                for record in production_packet_layout():
                    for path in sorted((root / record).iterdir(), key=lambda item: item.name):
                        info = tar.gettarinfo(str(path), arcname=f"{record}/{path.name}")
                        info.uid = info.gid = 0
                        info.uname = info.gname = ""
                        info.mtime = 0
                        with path.open("rb") as handle:
                            tar.addfile(info, handle)


def freeze_production_packet(raw_root, archive_path, output_path):
    archive, output = pathlib.Path(archive_path), pathlib.Path(output_path)
    if archive.exists() or output.exists():
        raise ValueError("refusing to overwrite frozen production provenance")
    provenance = validate_production_packet(raw_root)
    write_deterministic_archive(raw_root, archive)
    provenance["archive"] = {
        "filename": archive.name,
        "bytes": archive.stat().st_size,
        "sha256": _sha256(archive),
        "layout": "record directories directly at archive root",
    }
    output.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return provenance


def main():
    parser = argparse.ArgumentParser(description="Freeze the blinded T024 raw production packet")
    parser.add_argument("raw_root", type=pathlib.Path)
    parser.add_argument("--archive", required=True, type=pathlib.Path)
    parser.add_argument("--output", required=True, type=pathlib.Path)
    args = parser.parse_args()
    result = freeze_production_packet(args.raw_root, args.archive, args.output)
    print(json.dumps({"archive_sha256": result["archive"]["sha256"], "record_count": result["record_count"]}))


if __name__ == "__main__":
    main()
