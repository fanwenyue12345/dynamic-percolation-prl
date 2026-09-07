#!/usr/bin/env python3
"""Freeze T025 development-only mask responses; held-out payloads are forbidden."""

import argparse
import hashlib
import json
import pathlib
import struct
import tarfile


TASK_DIR = pathlib.Path(__file__).resolve().parent
ARCHIVE = TASK_DIR / "data/t025_prospective_raw.tar.gz"
RAW_PROVENANCE = TASK_DIR / "PROSPECTIVE_PACKET_PROVENANCE.json"
RESULTS = TASK_DIR / "results/DEVELOPMENT_RESPONSE.json"
RESULT_PROVENANCE = TASK_DIR / "results/DEVELOPMENT_RESPONSE_PROVENANCE.json"
EVENT_RECORD = struct.Struct("<iiBiB")
HORIZON = 256
AUTHORIZATION = "--execute-authorized-t025-development-response"


DEVELOPMENT_PAYLOAD_FILES = ("metadata.json", "event_records.bin", "velocity.bin", "walker_ids.txt")


def development_member_names():
    """Return the only archive payloads this phase is permitted to extract."""
    return tuple(
        f"prospective_raw/dynamic_development/{label}_run{run_id}/{name}"
        for label in ("p030", "p045")
        for run_id in range(301, 307)
        for name in DEVELOPMENT_PAYLOAD_FILES
    )


def dot(left, right):
    return left[0] * right[0] + left[1] * right[1]


def return_budget(velocities, start, horizon):
    if start < 0 or start + horizon > len(velocities):
        raise ValueError("return-budget window exceeds velocity record")
    return 2.0 * sum(
        (horizon - lag) * dot(velocities[start], velocities[start + lag])
        for lag in range(1, horizon)
    )


def run_mask_contrasts(events, velocities, horizon):
    """Compute the frozen within-run, exact-pre-mask contrasts only."""
    if len(events) != len(velocities) or not events:
        raise ValueError("event and velocity records must share a non-empty time axis")
    walkers = len(events[0])
    if walkers == 0 or any(len(row) != walkers for row in events + velocities):
        raise ValueError("event and velocity walker dimensions differ")
    grouped = {}
    for walker in range(walkers):
        for time in range(len(events) - horizon + 1):
            _, _, mask_before, attempts, mask_after = events[time][walker]
            group = grouped.setdefault(mask_before, {"events": [], "controls": []})
            budget = return_budget([row[walker] for row in velocities], time, horizon)
            if mask_before != mask_after:
                group["events"].append(budget)
            elif attempts > 0:
                group["controls"].append(budget)
    return {
        mask: {
            "event_count": len(group["events"]),
            "control_count": len(group["controls"]),
            "delta": (sum(group["events"]) / len(group["events"]) -
                      sum(group["controls"]) / len(group["controls"]))
            if group["events"] and group["controls"] else None,
        }
        for mask, group in grouped.items()
    }


def freeze_deltas(records, horizon=256):
    """Freeze condition-specific S_dev and delta_m from the six development runs."""
    result = {}
    for label in ("p030", "p045"):
        packets = records[label]
        if [packet["run_id"] for packet in packets] != list(range(301, 307)):
            raise ValueError(f"{label} must contain exactly development IDs 301--306")
        by_mask = {}
        for packet in packets:
            for mask, contrast in run_mask_contrasts(
                packet["events"], packet["velocities"], horizon
            ).items():
                if contrast["delta"] is not None:
                    by_mask.setdefault(mask, []).append({"run_id": packet["run_id"], **contrast})
        supported = sorted(mask for mask, values in by_mask.items() if len(values) >= 4)
        result[label] = {
            "S_dev": supported,
            "delta_m": {str(mask): sum(item["delta"] for item in by_mask[mask]) / len(by_mask[mask])
                        for mask in supported},
            "run_level_by_mask": {str(mask): values for mask, values in sorted(by_mask.items())},
        }
    return result


def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_development_records(archive_path, packet_provenance):
    """Open exactly the allowed development members directly from the archive."""
    expected_hashes = {entry["relative_path"]: entry["sha256"]
                       for entry in packet_provenance["raw_file_hashes"]}
    loaded = {"p030": [], "p045": []}
    with tarfile.open(archive_path, "r:gz") as archive:
        for label in ("p030", "p045"):
            for run_id in range(301, 307):
                prefix = f"prospective_raw/dynamic_development/{label}_run{run_id}/"
                payloads = {}
                for name in DEVELOPMENT_PAYLOAD_FILES:
                    member_name = prefix + name
                    relative_name = member_name.removeprefix("prospective_raw/")
                    if relative_name not in expected_hashes:
                        raise ValueError(f"missing provenance hash for {relative_name}")
                    member = archive.getmember(member_name)
                    handle = archive.extractfile(member)
                    if handle is None:
                        raise ValueError(f"archive member cannot be opened: {member_name}")
                    payload = handle.read()
                    if sha256_bytes(payload) != expected_hashes[relative_name]:
                        raise ValueError(f"payload hash mismatch for {relative_name}")
                    payloads[name] = payload
                metadata = json.loads(payloads["metadata.json"])
                expected = {
                    "run_id": run_id, "M": 100, "p": 0.30 if label == "p030" else 0.45,
                    "tau_bond": 50, "gamma": 1, "record_start": 513, "record_length": 1024,
                    "number_of_walkers_recorded": 64, "event_schema_version": "T023-event-v1",
                    "event_record_bytes": EVENT_RECORD.size,
                }
                for key, value in expected.items():
                    if metadata.get(key) != value:
                        raise ValueError(f"metadata mismatch for {label}_run{run_id}:{key}")
                if payloads["walker_ids.txt"] != b"".join(
                    f"{walker}\n".encode() for walker in range(64)
                ):
                    raise ValueError(f"walker ID mismatch for {label}_run{run_id}")
                event_bytes = payloads["event_records.bin"]
                velocity_bytes = payloads["velocity.bin"]
                if len(event_bytes) != 1024 * 64 * EVENT_RECORD.size:
                    raise ValueError(f"event payload length mismatch for {label}_run{run_id}")
                if len(velocity_bytes) != 1024 * 64 * 2:
                    raise ValueError(f"velocity payload length mismatch for {label}_run{run_id}")
                event_flat = [EVENT_RECORD.unpack_from(event_bytes, offset)
                              for offset in range(0, len(event_bytes), EVENT_RECORD.size)]
                signed = [value if value < 128 else value - 256 for value in velocity_bytes]
                velocity_flat = [(signed[index], signed[index + 1])
                                 for index in range(0, len(signed), 2)]
                loaded[label].append({
                    "run_id": run_id,
                    "events": [event_flat[index * 64:(index + 1) * 64] for index in range(1024)],
                    "velocities": [velocity_flat[index * 64:(index + 1) * 64] for index in range(1024)],
                    "payload_sha256": {name: sha256_bytes(payloads[name]) for name in DEVELOPMENT_PAYLOAD_FILES},
                })
    return loaded


def freeze_development_response():
    if RESULTS.exists() or RESULT_PROVENANCE.exists():
        raise FileExistsError("refusing to overwrite T025 development-response artifact")
    archive_hash = sha256_file(ARCHIVE)
    packet_provenance = json.loads(RAW_PROVENANCE.read_text())
    if archive_hash != packet_provenance["archive"]["sha256"]:
        raise ValueError("prospective archive SHA-256 disagrees with raw provenance")
    records = load_development_records(ARCHIVE, packet_provenance)
    frozen = freeze_deltas(records, HORIZON)
    artifact = {
        "task": "T025_event_rate_weighted_green_kubo_accounting",
        "phase": "development_response_only",
        "access_scope": "dynamic-development IDs 301--306 only; no held-out or static payload accessed",
        "horizon": HORIZON,
        "conditions": frozen,
    }
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    provenance = {
        "task": artifact["task"],
        "phase": artifact["phase"],
        "source_archive": {"path": str(ARCHIVE), "sha256": archive_hash},
        "source_packet_provenance_sha256": sha256_file(RAW_PROVENANCE),
        "development_record_payload_sha256": {
            f"{label}_run{packet['run_id']}": packet["payload_sha256"]
            for label in ("p030", "p045") for packet in records[label]
        },
        "development_response_sha256": sha256_file(RESULTS),
        "access_scope": artifact["access_scope"],
    }
    RESULT_PROVENANCE.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(AUTHORIZATION, action="store_true", dest="authorized")
    arguments = parser.parse_args()
    if not arguments.authorized:
        parser.error(f"refusing development response: pass {AUTHORIZATION}")
    print(json.dumps(freeze_development_response(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
