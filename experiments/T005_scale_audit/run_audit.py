#!/usr/bin/env python3
"""Compile, safely record, reduce, and aggregate the frozen T005 audit."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


SOURCE_COMMIT = "6b4c7e050b01d8db95494e5811b66d2ad87b8414"


def run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true", help="record/reduce only M100_p038 run 01")
    args = parser.parse_args()
    task = Path(__file__).resolve().parent
    root = task.parents[1]
    config = json.loads((task / "config.json").read_text())
    run(["git", "-C", str(root), "merge-base", "--is-ancestor", SOURCE_COMMIT, "HEAD"], root)
    binary = task / "bin"; binary.mkdir(exist_ok=True)
    runner, reducer = binary / "t005_probe_runner", binary / "t005_raw_reducer"
    run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", f'-DT005_SOURCE_COMMIT=\"{SOURCE_COMMIT}\"', str(task / "t005_probe_runner.cpp"), "-o", str(runner)], root)
    run(["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(task / "t005_raw_reducer.cpp"), "-o", str(reducer)], root)
    conditions = config["conditions"][:1] if args.smoke else config["conditions"]
    for condition in conditions:
        raw_root = task / "data/raw" / condition["label"]
        raw_root.mkdir(parents=True, exist_ok=True)
        runs = [config["run_ids"][0]] if args.smoke else config["run_ids"]
        for run_id in runs:
            raw = raw_root / f"run{run_id:02d}"
            if raw.exists():
                continue
            run([str(runner), "--output", str(raw), "--m", str(condition["M"]), "--p", str(condition["p"]), "--tau", str(config["tau_bond"]), "--gamma", str(config["gamma"]), "--run", str(run_id), "--burn-in", str(condition["burn_in_steps"]), "--record-length", str(condition["record_length"]), "--n-walkers", str(config["n_walkers"]), "--probe-spacing", str(config["probe_spacing"]), "--seed-base", "7"], root)
        if args.smoke:
            continue
        probes = (condition["M"] // config["probe_spacing"]) ** 2
        processed = task / "data/processed/reduced"; processed.mkdir(parents=True, exist_ok=True)
        run([str(reducer), str(raw_root), str(processed / f'{condition["label"]}.csv'), str(len(config["run_ids"])), str(condition["record_length"]), str(probes), str(config["n_walkers"]), str(config["max_lag"]), str(config["origins_per_lag"])], root)
    if not args.smoke:
        run(["python3", str(task / "aggregate_t005.py"), str(task)], root)


if __name__ == "__main__":
    main()
