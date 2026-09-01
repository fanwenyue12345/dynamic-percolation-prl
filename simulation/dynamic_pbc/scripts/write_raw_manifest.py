#!/usr/bin/env python3
"""Create a checksummed D001 raw-trajectory manifest and copy small metadata."""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path

FIELDS = ["local_path", "file_size", "sha256", "M", "p", "tau_bond", "seed", "run_id", "record_length", "number_of_recorded_walkers"]

def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--metadata-dir", type=Path, required=True)
    args = parser.parse_args()
    args.metadata_dir.mkdir(parents=True, exist_ok=True)
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for binary in sorted(args.raw_dir.glob("*.bin")):
        metadata_path = Path(str(binary) + ".json")
        metadata = json.loads(metadata_path.read_text())
        shutil.copy2(metadata_path, args.metadata_dir / metadata_path.name)
        try:
            local_path = str(binary.relative_to(Path.cwd()))
        except ValueError:
            local_path = str(binary)
        rows.append({"local_path": local_path, "file_size": binary.stat().st_size, "sha256": sha256(binary),
                     "M": metadata["M"], "p": metadata["p"], "tau_bond": metadata["tau_bond"],
                     "seed": metadata["seed"], "run_id": metadata["run_id"], "record_length": metadata["record_length"],
                     "number_of_recorded_walkers": metadata["number_of_walkers_recorded"]})
    with args.manifest.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

if __name__ == "__main__":
    main()
