#!/usr/bin/env python3
"""Read-only verification and scratch-only recomputation for the frozen T010 audit."""

import argparse
import hashlib
import importlib.util
import json
import shutil
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_manifest(task_dir, manifest_path=None):
    """Check immutable source, raw, and reported-output hashes without writing."""
    task_dir = Path(task_dir)
    manifest_path = Path(manifest_path or task_dir / "MANIFEST_READONLY.json")
    manifest = json.loads(manifest_path.read_text())
    for item in manifest["required_files"]:
        path = task_dir / item["path"]
        if not path.is_file():
            raise ValueError(f"missing required file: {item['path']}")
        if sha256(path) != item["sha256"]:
            raise ValueError(f"SHA-256 mismatch: {item['path']}")
    raw_provenance = json.loads((task_dir / manifest["production_provenance"]).read_text())
    for item in raw_provenance["raw_files"]:
        path = task_dir / item["path"]
        if not path.is_file():
            raise ValueError(f"missing frozen raw file: {item['path']}")
        if sha256(path) != item["sha256"]:
            raise ValueError(f"raw SHA-256 mismatch: {item['path']}")
    return {"required_files": len(manifest["required_files"]), "raw_files": len(raw_provenance["raw_files"])}


def recompute_in_scratch(task_dir, scratch_root):
    """Run the unchanged aggregator only in a new scratch tree, never in T010."""
    task_dir, scratch_root = Path(task_dir).resolve(), Path(scratch_root).resolve()
    if scratch_root.exists():
        raise ValueError("scratch directory already exists; refuse to overwrite it")
    scratch_task = scratch_root / "experiments" / task_dir.name
    (scratch_task / "scripts").mkdir(parents=True)
    for name in ("aggregate_phase_b.py", "episode_increment_correlations.py"):
        shutil.copy2(task_dir / "scripts" / name, scratch_task / "scripts" / name)
    for name in ("PREREGISTRATION.md", "README.md"):
        shutil.copy2(task_dir / name, scratch_task / name)
    (scratch_task / "production").mkdir()
    for name in ("raw", "emsd"):
        (scratch_task / "production" / name).symlink_to(task_dir / "production" / name, target_is_directory=True)
    source = task_dir.parents[1] / "simulation" / "dynamic_pbc" / "main_localmc_pbc_t002.cpp"
    target = scratch_root / "simulation" / "dynamic_pbc"
    target.mkdir(parents=True)
    (target / source.name).symlink_to(source)
    script = scratch_task / "scripts" / "aggregate_phase_b.py"
    spec = importlib.util.spec_from_file_location("t010_scratch_aggregate", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.aggregate(scratch_task)
    return scratch_task / "production" / "analysis"


def main():
    parser = argparse.ArgumentParser(description="Verify or recompute T010 without modifying frozen artifacts.")
    parser.add_argument("task_directory", type=Path)
    parser.add_argument("--recompute", action="store_true", help="write only to a new explicit scratch directory")
    parser.add_argument("--scratch-dir", type=Path)
    arguments = parser.parse_args()
    checked = verify_manifest(arguments.task_directory)
    if not arguments.recompute:
        print(json.dumps({"verification": "PASS", **checked}, sort_keys=True))
        return
    if arguments.scratch_dir is None:
        raise SystemExit("--recompute requires a new --scratch-dir outside T010")
    output = recompute_in_scratch(arguments.task_directory, arguments.scratch_dir)
    print(json.dumps({"verification": "PASS", **checked, "scratch_output": str(output)}, sort_keys=True))


if __name__ == "__main__":
    main()
