#!/usr/bin/env python3
"""Compile, record without overwrite, reduce, and aggregate the frozen T006 test."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def main() -> None:
    task = Path(__file__).resolve().parent
    root, t005 = task.parents[1], task.parent / "T005_scale_audit"
    config = json.loads((task / "config.json").read_text())
    run(["git", "-C", str(root), "merge-base", "--is-ancestor", config["baseline_t005_commit"], "HEAD"], root)
    binary = task / "bin"; binary.mkdir(exist_ok=True)
    source = config["simulator_source_commit"]
    dynamic, static, reducer = binary / "t006_dynamic_runner", binary / "t006_static_runner", binary / "t006_raw_reducer"
    run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", f'-DT005_SOURCE_COMMIT="{source}"', str(t005 / "t005_probe_runner.cpp"), "-o", str(dynamic)], root)
    run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", f'-DT005_SOURCE_COMMIT="{source}"', str(task / "t006_static_runner.cpp"), "-o", str(static)], root)
    run(["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(t005 / "t005_raw_reducer.cpp"), "-o", str(reducer)], root)
    for static_mode, conditions, runner in ((True, config["static_conditions"], static), (False, config["holdout_conditions"], dynamic)):
        for condition in conditions:
            raw_root = task / "data/raw" / condition["label"]; raw_root.mkdir(parents=True, exist_ok=True)
            for run_id in config["run_ids"]:
                raw = raw_root / f"run{run_id:02d}"
                if raw.exists(): continue
                command = [str(runner), "--output", str(raw), "--m", str(config["M"]), "--p", str(condition["p"]), "--tau", str(condition.get("tau_bond", 100)), "--gamma", str(config["gamma"]), "--run", str(run_id), "--burn-in", str(condition["burn_in_steps"]), "--record-length", str(condition["record_length"]), "--n-walkers", str(config["n_walkers"]), "--probe-spacing", str(config["probe_spacing"]), "--seed-base", str(condition["seed_base"])]
                run(command, root)
            probes = (config["M"] // config["probe_spacing"]) ** 2
            processed = task / "data/processed/reduced"; processed.mkdir(parents=True, exist_ok=True)
            run([str(reducer), str(raw_root), str(processed / f'{condition["label"]}.csv'), str(len(config["run_ids"])), str(condition["record_length"]), str(probes), str(config["n_walkers"]), str(config["max_lag"]), str(config["origins_per_lag"])], root)
    run(["python3", str(task / "aggregate_t006.py")], root)


if __name__ == "__main__":
    main()
