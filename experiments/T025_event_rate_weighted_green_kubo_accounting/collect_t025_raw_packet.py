#!/usr/bin/env python3
"""Collect the frozen T025 prospective packet without reading trajectory values."""

import argparse
import hashlib
import json
import pathlib
import subprocess
import tarfile
from datetime import datetime, timezone


TASK_DIR = pathlib.Path(__file__).resolve().parent
RAW_RELATIVE_PATH = pathlib.Path("data/prospective_raw")
ARCHIVE_RELATIVE_PATH = pathlib.Path("data/t025_prospective_raw.tar.gz")
PROVENANCE_NAME = "PROSPECTIVE_PACKET_PROVENANCE.json"
EXECUTION_TOKEN = "--execute-authorized-t025-raw-collection"


def frozen_packet_layout():
    """Return the sole T025 packet, ordered deterministically by phase and run."""
    layout = []
    for label, occupancy in (("p030", 0.30), ("p045", 0.45)):
        for mode, run_ids in (
            ("dynamic_development", range(301, 307)),
            ("dynamic_heldout", range(307, 313)),
            ("static_reference", range(401, 407)),
        ):
            for run_id in run_ids:
                layout.append({
                    "mode": mode,
                    "p": occupancy,
                    "run_id": run_id,
                    "relative_path": f"{mode}/{label}_run{run_id}",
                })
    return tuple(layout)


def simulator_command(binary, raw_root, item):
    """Build the frozen simulator invocation for one prospective raw record."""
    output = raw_root / item["relative_path"]
    command = [
        str(binary),
        "--m", "100", "--p", f'{item["p"]:.2f}', "--tau", "50", "--gamma", "1",
        "--run", str(item["run_id"]), "--max-time", "1536", "--n-particles", "64",
        "--runs-dir", str(output / "legacy"), "--no-emsd",
        "--record-start", "513", "--record-length", "1024", "--record-walkers", "64",
        "--record-stride", "1", "--trajectory-output", str(output),
    ]
    if item["mode"] == "static_reference":
        command.append("--static")
    else:
        command.append("--record-events")
    return command


def hash_packet_files(raw_root):
    """Return byte-level hashes; this deliberately never interprets file payloads."""
    entries = []
    for path in sorted(raw_root.rglob("*")):
        if not path.is_file():
            continue
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
        entries.append({
            "relative_path": str(path.relative_to(raw_root)),
            "bytes": path.stat().st_size,
            "sha256": digest.hexdigest(),
        })
    return entries


def require_new_targets(task_root):
    """Reject any target that would overwrite or blend a prospective packet."""
    targets = (
        task_root / RAW_RELATIVE_PATH,
        task_root / ARCHIVE_RELATIVE_PATH,
        task_root / PROVENANCE_NAME,
    )
    existing = [str(path) for path in targets if path.exists()]
    if existing:
        raise FileExistsError("refusing to overwrite prospective T025 target(s): " + ", ".join(existing))
    return targets


def validate_raw_file_layout(raw_root, layout):
    """Check names and presence only; no trajectory payload is decoded."""
    for item in layout:
        record = raw_root / item["relative_path"]
        required = {"metadata.json", "velocity.bin", "walker_ids.txt"}
        if item["mode"] != "static_reference":
            required.add("event_records.bin")
        missing = sorted(name for name in required if not (record / name).is_file())
        if missing:
            raise RuntimeError(f"incomplete raw record {record}: missing {', '.join(missing)}")
        if item["mode"] == "static_reference" and (record / "event_records.bin").exists():
            raise RuntimeError(f"static record unexpectedly contains T023 event payload: {record}")


def git_source_id(repository_root):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repository_root, text=True
    ).strip()


def compile_simulator(repository_root, binary, source_id):
    binary.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic",
        f'-DD001_SOURCE_CODE_ID="{source_id}"',
        "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp", "-o", str(binary),
    ], cwd=repository_root, check=True)


def create_archive(raw_root, archive):
    with tarfile.open(archive, "w:gz") as output:
        output.add(raw_root, arcname=raw_root.name, recursive=True)


def single_file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return {"bytes": path.stat().st_size, "sha256": digest.hexdigest()}


def collect(repository_root):
    task_root = TASK_DIR
    raw_root, archive, provenance_path = require_new_targets(task_root)
    layout = frozen_packet_layout()
    source_id = git_source_id(repository_root)
    binary = task_root / "work" / "t025_dynamic_pbc"
    compile_simulator(repository_root, binary, source_id)

    raw_root.mkdir(parents=True)
    for item in layout:
        subprocess.run(simulator_command(binary, raw_root, item), cwd=repository_root, check=True)

    validate_raw_file_layout(raw_root, layout)
    create_archive(raw_root, archive)
    provenance = {
        "task": "T025_event_rate_weighted_green_kubo_accounting",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "collection_scope": "raw-only; no velocity decoding, response reduction, prediction, or held-out transport access",
        "source_commit": source_id,
        "simulator_source": "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp",
        "parameters": {
            "M": 100, "gamma": 1, "tau_bond": 50, "occupancies": [0.30, 0.45],
            "walkers": 64, "burn_in_steps": 512, "recorded_steps": 1024,
        },
        "packet_layout": layout,
        "raw_file_hashes": hash_packet_files(raw_root),
        "archive": {"relative_path": str(ARCHIVE_RELATIVE_PATH), **single_file_hash(archive)},
    }
    provenance_path.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return provenance_path


def parse_authorization(arguments):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(EXECUTION_TOKEN, action="store_true", dest="authorized")
    parsed = parser.parse_args(arguments)
    if not parsed.authorized:
        parser.error(f"refusing collection: pass the exact authorization token {EXECUTION_TOKEN}")
    return True


def main():
    parse_authorization(None)
    repository_root = TASK_DIR.parents[1]
    provenance_path = collect(repository_root)
    print(f"raw prospective packet locked in {provenance_path}")


if __name__ == "__main__":
    main()
