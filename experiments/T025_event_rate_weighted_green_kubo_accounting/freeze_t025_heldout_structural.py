#!/usr/bin/env python3
"""Freeze T025 held-out structural predictions from event records only."""

import argparse
import hashlib
import json
import pathlib
import struct
import tarfile


AUTHORIZATION = "--execute-authorized-t025-heldout-structural"
TASK_DIR = pathlib.Path(__file__).resolve().parent
ARCHIVE = TASK_DIR / "data/t025_prospective_raw.tar.gz"
RAW_PROVENANCE = TASK_DIR / "PROSPECTIVE_PACKET_PROVENANCE.json"
DEVELOPMENT_RESPONSE = TASK_DIR / "results/DEVELOPMENT_RESPONSE.json"
DEVELOPMENT_PROVENANCE = TASK_DIR / "results/DEVELOPMENT_RESPONSE_PROVENANCE.json"
RESULTS = TASK_DIR / "results/HELDOUT_STRUCTURAL_PREDICTIONS.json"
RESULT_PROVENANCE = TASK_DIR / "results/HELDOUT_STRUCTURAL_PREDICTIONS_PROVENANCE.json"
EVENT_RECORD = struct.Struct("<iiBiB")
HORIZON = 256


def heldout_event_member_names():
    """Return the sole archive members the structural phase may open."""
    return tuple(
        f"prospective_raw/dynamic_heldout/{label}_run{run_id}/{name}"
        for label in ("p030", "p045")
        for run_id in range(307, 313)
        for name in ("metadata.json", "event_records.bin")
    )


def classify_eligible_events(events, horizon, supported_deltas):
    """Classify held-out eligible origins and calculate the one frozen prediction."""
    if horizon < 1 or len(events) < horizon:
        raise ValueError("event record is shorter than the frozen horizon")
    if not events or not events[0]:
        raise ValueError("event record has no walkers")
    walkers = len(events[0])
    if any(len(row) != walkers for row in events):
        raise ValueError("event record has inconsistent walker dimensions")

    eligible = [row for row in events[:len(events) - horizon + 1]]
    controls_by_mask = {}
    for row in eligible:
        for record in row:
            _, _, mask_before, attempts, mask_after = record
            if not 0 <= mask_before <= 15 or not 0 <= mask_after <= 15 or attempts < 0:
                raise ValueError("malformed held-out event record")
            if mask_before == mask_after and attempts > 0:
                controls_by_mask[mask_before] = controls_by_mask.get(mask_before, 0) + 1

    class_counts = {"E_m": 0, "U_m": 0, "N": 0, "E_unmatched": 0, "X": 0}
    event_counts_by_mask = {}
    for row in eligible:
        for record in row:
            _, _, mask_before, attempts, mask_after = record
            if mask_before != mask_after:
                if controls_by_mask.get(mask_before, 0):
                    class_counts["E_m"] += 1
                    event_counts_by_mask[mask_before] = event_counts_by_mask.get(mask_before, 0) + 1
                else:
                    class_counts["E_unmatched"] += 1
            elif attempts > 0:
                class_counts["U_m"] += 1
            elif attempts == 0:
                class_counts["N"] += 1
            else:
                class_counts["X"] += 1

    origin_count = len(eligible) * walkers
    if sum(class_counts.values()) != origin_count or class_counts["X"]:
        raise ValueError("held-out class partition is not valid")
    pi = {
        str(mask): event_counts_by_mask.get(mask, 0) / origin_count
        for mask in sorted(supported_deltas)
    }
    prediction = sum(pi[str(mask)] * supported_deltas[mask] for mask in sorted(supported_deltas))
    changed_count = class_counts["E_m"] + class_counts["E_unmatched"]
    return {
        "origin_count": origin_count,
        "class_counts": class_counts,
        "event_counts_by_mask": {str(mask): event_counts_by_mask[mask] for mask in sorted(event_counts_by_mask)},
        "pi": pi,
        "prediction_P": prediction,
        "q_event": class_counts["E_m"] / changed_count if changed_count else None,
    }


def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_development_lock():
    """Verify the immutable development response and its archive link before access."""
    response = json.loads(DEVELOPMENT_RESPONSE.read_text())
    provenance = json.loads(DEVELOPMENT_PROVENANCE.read_text())
    raw_provenance = json.loads(RAW_PROVENANCE.read_text())
    if sha256_file(DEVELOPMENT_RESPONSE) != provenance.get("development_response_sha256"):
        raise ValueError("development response SHA-256 disagrees with its provenance")
    if sha256_file(ARCHIVE) != provenance.get("source_archive", {}).get("sha256"):
        raise ValueError("development provenance archive link does not match the archive")
    if sha256_file(ARCHIVE) != raw_provenance.get("archive", {}).get("sha256"):
        raise ValueError("raw archive SHA-256 disagrees with raw provenance")
    if response.get("phase") != "development_response_only" or response.get("horizon") != HORIZON:
        raise ValueError("development response contract is not the frozen T025 artifact")
    return response, provenance, raw_provenance


def load_heldout_event_records(archive_path, packet_provenance):
    """Open only held-out metadata and event records, never any velocity payload."""
    expected_hashes = {entry["relative_path"]: entry["sha256"]
                       for entry in packet_provenance["raw_file_hashes"]}
    loaded = {"p030": [], "p045": []}
    with tarfile.open(archive_path, "r:gz") as archive:
        for label in ("p030", "p045"):
            for run_id in range(307, 313):
                prefix = f"prospective_raw/dynamic_heldout/{label}_run{run_id}/"
                payloads = {}
                for name in ("metadata.json", "event_records.bin"):
                    member_name = prefix + name
                    relative_name = member_name.removeprefix("prospective_raw/")
                    expected_hash = expected_hashes.get(relative_name)
                    if expected_hash is None:
                        raise ValueError(f"missing provenance hash for {relative_name}")
                    handle = archive.extractfile(archive.getmember(member_name))
                    if handle is None:
                        raise ValueError(f"archive member cannot be opened: {member_name}")
                    payload = handle.read()
                    if sha256_bytes(payload) != expected_hash:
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
                event_bytes = payloads["event_records.bin"]
                if len(event_bytes) != 1024 * 64 * EVENT_RECORD.size:
                    raise ValueError(f"event payload length mismatch for {label}_run{run_id}")
                event_flat = [EVENT_RECORD.unpack_from(event_bytes, offset)
                              for offset in range(0, len(event_bytes), EVENT_RECORD.size)]
                loaded[label].append({
                    "run_id": run_id,
                    "events": [event_flat[index * 64:(index + 1) * 64] for index in range(1024)],
                    "payload_sha256": {name: sha256_bytes(payload) for name, payload in payloads.items()},
                })
    return loaded


def freeze_heldout_structural_predictions():
    if RESULTS.exists() or RESULT_PROVENANCE.exists():
        raise FileExistsError("refusing to overwrite T025 held-out structural artifact")
    development, development_provenance, raw_provenance = verify_development_lock()
    records = load_heldout_event_records(ARCHIVE, raw_provenance)
    conditions = {}
    for label in ("p030", "p045"):
        condition = development["conditions"].get(label)
        if condition is None:
            raise ValueError(f"development response lacks condition {label}")
        supported_deltas = {int(mask): value for mask, value in condition["delta_m"].items()}
        if sorted(supported_deltas) != condition["S_dev"]:
            raise ValueError(f"development support/delta mismatch for {label}")
        conditions[label] = {
            "S_dev": condition["S_dev"],
            "delta_m": condition["delta_m"],
            "runs": [
                {"run_id": packet["run_id"], **classify_eligible_events(
                    packet["events"], HORIZON, supported_deltas
                )}
                for packet in records[label]
            ],
        }
    artifact = {
        "task": "T025_event_rate_weighted_green_kubo_accounting",
        "phase": "heldout_structural_only",
        "access_scope": "dynamic-held-out IDs 307--312 event records and metadata only; no velocity or static payload accessed",
        "horizon": HORIZON,
        "conditions": conditions,
    }
    RESULTS.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    provenance = {
        "task": artifact["task"],
        "phase": artifact["phase"],
        "access_scope": artifact["access_scope"],
        "source_archive": {"path": str(ARCHIVE), "sha256": sha256_file(ARCHIVE)},
        "source_packet_provenance_sha256": sha256_file(RAW_PROVENANCE),
        "frozen_development_response_sha256": sha256_file(DEVELOPMENT_RESPONSE),
        "frozen_development_provenance_sha256": sha256_file(DEVELOPMENT_PROVENANCE),
        "heldout_event_payload_sha256": {
            f"{label}_run{packet['run_id']}": packet["payload_sha256"]
            for label in ("p030", "p045") for packet in records[label]
        },
        "heldout_structural_predictions_sha256": sha256_file(RESULTS),
    }
    RESULT_PROVENANCE.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(AUTHORIZATION, action="store_true", dest="authorized")
    arguments = parser.parse_args()
    if not arguments.authorized:
        parser.error(f"refusing held-out structural reduction: pass {AUTHORIZATION}")
    print(json.dumps(freeze_heldout_structural_predictions(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
