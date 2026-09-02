#!/usr/bin/env python3
"""Run only the frozen T008 local-event availability scout."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def main() -> None:
    task = Path(__file__).resolve().parent
    root = task.parents[1]
    config = json.loads((task / "config.json").read_text())
    binary = task / "bin" / "t008_local_scout"
    binary.parent.mkdir(exist_ok=True)
    subprocess.run(["g++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(task / "t008_local_scout.cpp"), "-o", str(binary)], cwd=root, check=True)
    records = []
    for tau in config["tau_bond"]:
        for run_id in config["run_ids"]:
            output = task / "data" / "scout" / f"tau{tau}" / f"run{run_id:02d}"
            record_path = output / "local_event_counts.json"
            if not record_path.exists():
                subprocess.run([str(binary), "--scout", "--output", str(output), "--m", str(config["M"]), "--p", str(config["p"]), "--tau", str(tau), "--gamma", str(config["gamma"]), "--run", str(run_id), "--burn-in", str(config["burn_in_steps"]), "--steps", str(config["search_limit_steps"]), "--n-walkers", str(config["n_walkers"]), "--seed-base", str(config["seed_base"])], cwd=root, check=True)
            records.append(json.loads(record_path.read_text()))
    availability = {
        "mode": "effect_blind_local_event_availability",
        "records": records,
        "all_run_ids_have_gain_loss_neutral": all(item["local_gain_events"] > 0 and item["local_loss_events"] > 0 and item["local_neutral_events"] > 0 for item in records),
        "rule": config["local_feasibility_rule"],
    }
    processed = task / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    (processed / "availability.json").write_text(json.dumps(availability, indent=2) + "\n")


if __name__ == "__main__":
    main()
