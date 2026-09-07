#!/usr/bin/env python3
"""Validate T023 excluded preflights without computing a transport response."""

import hashlib
import json
import pathlib
import struct
import tarfile
import tempfile


EVENT_RECORD = struct.Struct("<iiBiB")
EXPECTED = {"p030": 0.30, "p045": 0.45}
ARCHIVE_NAME = "t023_preflight_raw.tar.gz"
REPORT_NAME = "PREFLIGHT_REPORT.json"
PAYLOAD_FILES = ("metadata.json", "event_records.bin", "velocity.bin", "walker_ids.txt")


def sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_record(directory, expected_p, expected_report):
    directory = pathlib.Path(directory)
    metadata = json.loads((directory / "metadata.json").read_text())
    if metadata["event_schema_version"] != "T023-event-v1":
        raise ValueError("unexpected event schema")
    if metadata["run_id"] != 0 or metadata["M"] != 100 or metadata["p"] != expected_p:
        raise ValueError("preflight parameters disagree with the frozen protocol")
    if metadata["tau_bond"] != 50 or metadata["gamma"] != 1:
        raise ValueError("preflight dynamics disagree with the frozen protocol")
    if metadata["record_start"] != 513 or metadata["record_length"] != 1024:
        raise ValueError("preflight record bounds disagree with the frozen protocol")
    if metadata["number_of_walkers_recorded"] != 64 or metadata["event_record_bytes"] != EVENT_RECORD.size:
        raise ValueError("unexpected tagged-walker or event-record shape")
    event_bytes = (directory / "event_records.bin").read_bytes()
    velocity_bytes = (directory / "velocity.bin").read_bytes()
    expected_events = 1024 * 64 * EVENT_RECORD.size
    if len(event_bytes) != expected_events or len(velocity_bytes) != 1024 * 64 * 2:
        raise ValueError("preflight payload byte count mismatch")
    records = (EVENT_RECORD.unpack_from(event_bytes, offset) for offset in range(0, len(event_bytes), EVENT_RECORD.size))
    changed = unchanged = 0
    for x_pre, y_pre, before, attempts, after in records:
        if not (0 <= x_pre < 100 and 0 <= y_pre < 100 and before <= 15 and after <= 15 and attempts >= 0):
            raise ValueError("invalid passive event record")
        changed += int(before != after)
        unchanged += int(attempts > 0 and before == after)
    observed = {"event_records": 1024 * 64, "kernel_changed": changed, "attempted_unchanged": unchanged}
    expected_hashes = {
        "metadata_sha256": sha256(directory / "metadata.json"),
        "event_records_sha256": sha256(directory / "event_records.bin"),
        "velocity_sha256": sha256(directory / "velocity.bin"),
    }
    for key, observed_value in {**observed, **expected_hashes}.items():
        if expected_report.get(key) != observed_value:
            raise ValueError(f"PREFLIGHT_REPORT.json mismatch for {directory.name}:{key}")
    return observed


def _expected_archive_members():
    members = set()
    for label in EXPECTED:
        members.add(f"{label}_run0")
        members.update(f"{label}_run0/{name}" for name in PAYLOAD_FILES)
    return members


def validate_preflight_archive(task):
    """Extract tracked immutable preflight bytes and verify report hashes/counts."""
    task = pathlib.Path(task)
    report = json.loads((task / REPORT_NAME).read_text())
    records = report.get("records")
    expected_record_names = {f"{label}_run0" for label in EXPECTED}
    if not isinstance(records, dict) or set(records) != expected_record_names:
        raise ValueError("PREFLIGHT_REPORT.json does not contain exactly the two frozen records")
    archive = task / "data" / ARCHIVE_NAME
    archive_report = report.get("archive")
    if archive_report != {"path": f"data/{ARCHIVE_NAME}", "sha256": sha256(archive)}:
        raise ValueError("PREFLIGHT_REPORT.json archive provenance mismatch")
    with tarfile.open(archive, "r:gz") as packet:
        members = packet.getmembers()
        names = {member.name for member in members}
        if names != _expected_archive_members() or any(not (member.isdir() or member.isfile()) for member in members):
            raise ValueError("unexpected member set in immutable T023 preflight archive")
        if any(pathlib.PurePosixPath(member.name).is_absolute() or ".." in pathlib.PurePosixPath(member.name).parts for member in members):
            raise ValueError("unsafe member in immutable T023 preflight archive")
        with tempfile.TemporaryDirectory() as temporary:
            packet.extractall(temporary)
            root = pathlib.Path(temporary)
            return {
                label: validate_record(root / f"{label}_run0", occupancy, records[f"{label}_run0"])
                for label, occupancy in EXPECTED.items()
            }


def main():
    task = pathlib.Path(__file__).resolve().parent
    report = validate_preflight_archive(task)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
