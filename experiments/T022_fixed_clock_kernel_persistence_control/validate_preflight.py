"""Validate non-analysis T022 preflight raw schema and provenance only."""

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def time_fields(path: Path) -> dict:
    values = {}
    for line in path.read_text().splitlines():
        key, value = line.split(maxsplit=1)
        values[key] = float(value)
    return {"wall_seconds": values["real"], "user_cpu_seconds": values["user"], "sys_cpu_seconds": values["sys"]}


def inspect_run(path: Path, mode: str, timing_path: Path, binary_sha256: str) -> dict:
    metadata = json.loads((path / "metadata.json").read_text())
    expected = {
        "source_commit": "d5de2c5", "M": 100, "p": 0.3, "tau_bond": 50,
        "gamma": 1, "run_id": 0, "burn_in_steps": 512, "record_length": 1024,
        "n_walkers": 64, "n_probes": 100, "probe_spacing": 10, "mode": mode,
    }
    for key, value in expected.items():
        if metadata.get(key) != value:
            raise ValueError(f"{path}: {key}={metadata.get(key)!r}, expected {value!r}")
    expected_order = "renew_then_probe_then_walker" if mode == "dynamic" else "probe_then_walker"
    if metadata.get("update_order") != expected_order:
        raise ValueError(f"{path}: wrong update_order")
    if mode == "static" and metadata.get("bond_update_attempts") != 0:
        raise ValueError(f"{path}: static branch renewed bonds")
    if mode == "dynamic" and metadata.get("bond_update_attempts", 0) <= 0:
        raise ValueError(f"{path}: dynamic branch did not renew bonds")
    files = {name: path / name for name in ("probe_masks.bin", "velocities.bin", "metadata.json")}
    if files["probe_masks.bin"].stat().st_size != 1024 * 100:
        raise ValueError(f"{path}: unexpected probe-mask size")
    if files["velocities.bin"].stat().st_size != 1024 * 64 * 2:
        raise ValueError(f"{path}: unexpected velocity size")
    return {"mode": mode, "raw_sha256": {name: sha256(file) for name, file in files.items()}, "binary_sha256": binary_sha256, **time_fields(timing_path)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    binary_sha256 = sha256(arguments.binary)
    report = {
        "kind": "excluded_non_analysis_preflight",
        "production_data": False,
        "source_provenance": json.loads((Path(__file__).with_name("SOURCE_PROVENANCE.json")).read_text()),
        "conditions": [
            inspect_run(arguments.root / "dynamic_run0", "dynamic", arguments.root / "dynamic_time.txt", binary_sha256),
            inspect_run(arguments.root / "static_run0", "static", arguments.root / "static_time.txt", binary_sha256),
        ],
    }
    report["four_condition_wall_seconds_extrapolated"] = 2 * sum(item["wall_seconds"] for item in report["conditions"])
    report["four_condition_cpu_seconds_extrapolated"] = 2 * sum(item["user_cpu_seconds"] + item["sys_cpu_seconds"] for item in report["conditions"])
    arguments.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
