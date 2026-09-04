#!/usr/bin/env python3
"""Validate T023 excluded preflights without computing a transport response."""

import json
import pathlib
import struct


EVENT_RECORD = struct.Struct("<iiBiB")
EXPECTED = {"p030": 0.30, "p045": 0.45}


def validate_record(directory, expected_p):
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
    return {"event_records": 1024 * 64, "kernel_changed": changed, "attempted_unchanged": unchanged}


def main():
    task = pathlib.Path(__file__).resolve().parent
    root = task / "data" / "preflight_excluded"
    report = {label: validate_record(root / f"{label}_run0", occupancy) for label, occupancy in EXPECTED.items()}
    output = root / "preflight_report.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
