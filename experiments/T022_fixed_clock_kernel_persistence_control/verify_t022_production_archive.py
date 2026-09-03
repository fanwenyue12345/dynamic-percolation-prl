#!/usr/bin/env python3
"""Verify the immutable T022 raw-record archive against its frozen manifest."""

import argparse
import hashlib
import json
import pathlib
import tarfile


CONDITIONS = ("p030_dynamic", "p030_static", "p045_dynamic", "p045_static")
RUN_IDS = tuple(range(1, 9))
FILES_AND_MANIFEST_KEYS = (
    ("metadata.json", "metadata_sha256"),
    ("probe_masks.bin", "probe_masks_sha256"),
    ("velocities.bin", "velocities_sha256"),
)


def expected_member_names():
    return [
        f"production_raw/{condition}/run{run_id:02d}/{filename}"
        for condition in CONDITIONS
        for run_id in RUN_IDS
        for filename, _ in FILES_AND_MANIFEST_KEYS
    ]


def manifest_records(manifest_path):
    with pathlib.Path(manifest_path).open(encoding="utf-8") as handle:
        records = json.load(handle)["raw_records"]
    expected_keys = {(condition, run_id) for condition in CONDITIONS for run_id in RUN_IDS}
    by_key = {(record["condition"], record["run_id"]): record for record in records}
    if len(by_key) != len(records) or set(by_key) != expected_keys:
        raise ValueError("provenance manifest does not contain exactly the preregistered 32 records")
    return by_key


def sha256_stream(handle):
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def verify_archive(archive_path, manifest_path):
    records = manifest_records(manifest_path)
    expected_names = expected_member_names()
    with tarfile.open(archive_path, "r:gz") as archive:
        members = archive.getmembers()
        files = [member for member in members if member.isfile()]
        names = [member.name for member in files]
        if len(names) != len(expected_names) or set(names) != set(expected_names):
            raise ValueError("archive does not contain exactly the expected 96 raw member files")
        if len(set(names)) != len(names):
            raise ValueError("archive contains duplicate raw member files")
        for condition in CONDITIONS:
            for run_id in RUN_IDS:
                record = records[(condition, run_id)]
                prefix = f"production_raw/{condition}/run{run_id:02d}/"
                for filename, manifest_key in FILES_AND_MANIFEST_KEYS:
                    member = archive.getmember(prefix + filename)
                    extracted = archive.extractfile(member)
                    if extracted is None:
                        raise ValueError(f"cannot extract {member.name}")
                    with extracted:
                        actual_hash = sha256_stream(extracted)
                    if actual_hash != record[manifest_key]:
                        raise ValueError(f"SHA-256 mismatch for {member.name}")
    return {
        "record_count": len(records),
        "file_count": len(expected_names),
        "conditions": list(CONDITIONS),
        "run_ids": list(RUN_IDS),
    }


def main():
    task_dir = pathlib.Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        type=pathlib.Path,
        default=task_dir / "data" / "t022_production_raw.tar.gz",
    )
    parser.add_argument(
        "--manifest",
        type=pathlib.Path,
        default=task_dir / "data" / "processed" / "provenance.json",
    )
    arguments = parser.parse_args()
    print(json.dumps(verify_archive(arguments.archive, arguments.manifest), sort_keys=True))


if __name__ == "__main__":
    main()
