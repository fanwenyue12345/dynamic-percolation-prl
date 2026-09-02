#!/usr/bin/env python3
"""Generate the frozen 96 T007 Stage A paired trials without overwrite."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path


def main() -> None:
    task = Path(__file__).resolve().parent
    root = task.parents[1]
    config = json.loads((task / "config.json").read_text())
    binary = task / "bin" / "t007_intervention_runner"
    binary.parent.mkdir(exist_ok=True)
    subprocess.run(["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(task / "t007_intervention_runner.cpp"), "-o", str(binary)], check=True, cwd=root)
    records = []
    for condition in config["conditions"]:
        for event_class in ("gain", "loss", "neutral"):
            for run_id in config["run_ids"]:
                output = task / "data/raw" / condition["label"] / event_class / f"run{run_id:02d}"
                trial = output / "trial.json"
                if not trial.exists():
                    subprocess.run([str(binary), "--trial", "--event-class", event_class, "--output", str(output),
                                    "--m", str(config["M"]), "--p", str(condition["p"]), "--tau", str(condition["tau_bond"]),
                                    "--gamma", str(config["gamma"]), "--run", str(run_id), "--burn-in", str(config["burn_in_steps"]),
                                    "--search-limit", str(config["search_limit_steps"]), "--horizon", str(config["horizon_steps"]),
                                    "--n-walkers", str(config["n_walkers"]), "--seed-base", str(config["seed_base"])], check=True, cwd=root)
                record = json.loads(trial.read_text())
                record["sha256"] = hashlib.sha256(trial.read_bytes()).hexdigest()
                records.append(record)
    processed = task / "data/processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "trials.json").write_text(json.dumps(records, indent=2) + "\n")
    (processed / "provenance.json").write_text(json.dumps({"config": config, "records": len(records)}, indent=2) + "\n")


if __name__ == "__main__":
    main()
