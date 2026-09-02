#!/usr/bin/env python3
"""Generate the one frozen T008 outcome matrix, preserving all raw paired records."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


def main() -> None:
    task = Path(__file__).resolve().parent
    root = task.parents[1]
    config = json.loads((task / "config.json").read_text())
    binary = task / "bin" / "t008_local_intervention_runner"
    binary.parent.mkdir(exist_ok=True)
    subprocess.run(["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(task / "t008_local_intervention_runner.cpp"), "-o", str(binary)], check=True, cwd=root)
    records = []
    for tau in config["tau_bond"]:
        for event_class in ("gain", "loss", "neutral"):
            for run_id in config["run_ids"]:
                output = task / "data" / "raw" / f"tau{tau}" / event_class / f"run{run_id:02d}"
                trial = output / "trial.json"
                if not trial.exists():
                    subprocess.run([str(binary), "--trial", "--event-class", event_class, "--output", str(output),
                                    "--m", str(config["M"]), "--p", str(config["p"]), "--tau", str(tau),
                                    "--gamma", str(config["gamma"]), "--run", str(run_id), "--burn-in", str(config["burn_in_steps"]),
                                    "--search-limit", str(config["search_limit_steps"]), "--horizon", str(config["H"]),
                                    "--n-walkers", str(config["n_walkers"]), "--seed-base", str(config["seed_base"])], check=True, cwd=root)
                record = json.loads(trial.read_text())
                record["sha256"] = hashlib.sha256(trial.read_bytes()).hexdigest()
                records.append(record)
    processed = task / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "paired_records.json").write_text(json.dumps(records, indent=2) + "\n")
    (processed / "provenance.json").write_text(json.dumps({"config": config, "raw_records": len(records)}, indent=2) + "\n")
    subprocess.run(["python3", str(task / "analyze_t008.py")], check=True, cwd=root)


if __name__ == "__main__":
    main()
