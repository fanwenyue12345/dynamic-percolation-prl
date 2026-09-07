#!/usr/bin/env python3
"""Collect the sole authorised T026 raw packet without decoding it."""
import argparse
import hashlib
import json
import pathlib
import subprocess
import tarfile
from datetime import datetime, timezone

TASK = pathlib.Path(__file__).resolve().parent
RAW = TASK / "data/t026_raw"
ARCHIVE = TASK / "data/t026_raw.tar.gz"
PROVENANCE = TASK / "RAW_PACKET_PROVENANCE.json"
AUTH = "--execute-authorized-t026-raw-collection"


def packet_layout():
    result = []
    for mode, ids in (("dynamic_development", range(501, 507)),
                      ("dynamic_confirmation", range(507, 513)),
                      ("static_reference", range(601, 607))):
        for run_id in ids:
            result.append({"mode": mode, "p": 0.45, "run_id": run_id,
                           "relative_path": f"{mode}/p045_run{run_id}"})
    return tuple(result)


def _hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return {"bytes": path.stat().st_size, "sha256": digest.hexdigest()}


def _file_hashes(root):
    return [{"relative_path": str(path.relative_to(root)), **_hash(path)}
            for path in sorted(root.rglob("*")) if path.is_file()]


def _command(binary, item):
    output = RAW / item["relative_path"]
    command = [str(binary), "--m", "100", "--p", "0.45", "--tau", "50", "--gamma", "1",
               "--run", str(item["run_id"]), "--max-time", "1536", "--n-particles", "64",
               "--runs-dir", str(output / "legacy"), "--no-emsd", "--record-start", "513",
               "--record-length", "1024", "--record-walkers", "64", "--record-stride", "1",
               "--trajectory-output", str(output)]
    if item["mode"] == "static_reference":
        command.append("--static")
    else:
        command.append("--record-events")
    return command


def collect(repository):
    if any(path.exists() for path in (RAW, ARCHIVE, PROVENANCE)):
        raise FileExistsError("refusing to overwrite a T026 raw target")
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repository, text=True).strip()
    binary = TASK / "work/t026_dynamic_pbc"
    binary.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic",
                    f'-DD001_SOURCE_CODE_ID="{source}"', "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp",
                    "-o", str(binary)], cwd=repository, check=True)
    RAW.mkdir(parents=True)
    layout = packet_layout()
    for item in layout:
        subprocess.run(_command(binary, item), cwd=repository, check=True)
    for item in layout:
        record = RAW / item["relative_path"]
        required = {"metadata.json", "velocity.bin", "walker_ids.txt"}
        if item["mode"] != "static_reference": required.add("event_records.bin")
        missing = required - {path.name for path in record.iterdir()}
        if missing: raise RuntimeError(f"incomplete T026 record {record}: {sorted(missing)}")
    with tarfile.open(ARCHIVE, "w:gz") as output: output.add(RAW, arcname=RAW.name)
    PROVENANCE.write_text(json.dumps({"task": "T026_ordered_event_interaction_accounting",
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "source_commit": source,
        "parameters": {"p": 0.45, "M": 100, "gamma": 1, "tau_bond": 50, "H": 256,
                       "walkers": 64, "burn_in_steps": 512, "recorded_steps": 1024},
        "packet_layout": layout, "raw_file_hashes": _file_hashes(RAW),
        "archive": {"relative_path": str(ARCHIVE.relative_to(TASK)), **_hash(ARCHIVE)}}, indent=2, sort_keys=True)+"\n")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument(AUTH, action="store_true")
    if not getattr(parser.parse_args(), AUTH.lstrip("-").replace("-", "_")):
        parser.error(f"refusing collection: pass {AUTH}")
    collect(TASK.parents[1])
