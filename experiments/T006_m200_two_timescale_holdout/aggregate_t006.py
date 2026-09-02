#!/usr/bin/env python3
"""Aggregate frozen inputs and independently generated T006 hold-out records."""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent
T005 = TASK.parent / "T005_scale_audit"
sys.path.insert(0, str(T005))
from aggregate_t005 import condition_bootstrap, read_reduced  # noqa: E402
from analyze_t005 import percentile_interval  # noqa: E402
from analyze_t006 import common_clock_prediction, two_timescale_prediction  # noqa: E402


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else [])
        writer.writeheader()
        writer.writerows(rows)


def condition_data(path: Path, max_lag: int, config: dict, seed: int) -> dict:
    structural, velocity = read_reduced(path, len(config["run_ids"]), max_lag)
    observed, q_samples, even_samples, odd_samples, time_draws = condition_bootstrap(
        structural, velocity, config, seed
    )
    q, even, odd, t_struct, t_even, t_odd = observed
    return {
        "observed": (t_struct, t_even, t_odd),
        "draws": time_draws,
        "curves": {
            "Q_structural": (q, q_samples),
            "R_even": (dict(even), even_samples),
            "R_odd": (dict(odd), odd_samples),
        },
    }


def validate_raw(config: dict, condition: dict, static: bool) -> list[dict]:
    label = condition["label"]
    expected_probe_bytes = condition["record_length"] * (config["M"] // config["probe_spacing"]) ** 2
    expected_velocity_bytes = condition["record_length"] * config["n_walkers"] * 2
    rows = []
    for run_id in config["run_ids"]:
        raw = TASK / "data/raw" / label / f"run{run_id:02d}"
        metadata_path, masks, velocities = raw / "metadata.json", raw / "probe_masks.bin", raw / "velocities.bin"
        metadata = json.loads(metadata_path.read_text())
        expected = {
            "source_commit": config["simulator_source_commit"], "M": config["M"], "p": condition["p"],
            "run_id": run_id, "burn_in_steps": condition["burn_in_steps"], "record_length": condition["record_length"],
            "n_walkers": config["n_walkers"], "probe_spacing": config["probe_spacing"],
        }
        if static:
            expected["static_mode"] = True
        else:
            expected.update({"tau_bond": condition["tau_bond"], "gamma": config["gamma"]})
        for key, value in expected.items():
            if metadata.get(key) != value:
                raise ValueError(f"metadata mismatch for {raw}: {key}")
        if masks.stat().st_size != expected_probe_bytes or velocities.stat().st_size != expected_velocity_bytes:
            raise ValueError(f"raw byte count mismatch for {raw}")
        rows.append({"condition": label, "run_id": run_id, "seed": metadata["seed"],
                     "metadata_sha256": sha256(metadata_path), "probe_masks_sha256": sha256(masks),
                     "velocities_sha256": sha256(velocities), "probe_mask_bytes": expected_probe_bytes,
                     "velocity_bytes": expected_velocity_bytes})
    return rows


def curve_rows(label: str, metric: str, curve, samples) -> list[dict]:
    if isinstance(curve, dict):
        pairs = [(lag, curve[lag], samples[lag]) for lag in sorted(curve)]
    else:
        pairs = [(lag, value, samples[lag]) for lag, value in enumerate(curve)]
    return [{"condition": label, "metric": metric, "lag": lag, "mean": value,
             "ci95_low": percentile_interval(list(draws))[0], "ci95_high": percentile_interval(list(draws))[1]}
            for lag, value, draws in pairs]


def main() -> None:
    config = json.loads((TASK / "config.json").read_text())
    tables = TASK / "tables"
    static, train, holdout, raw_rows = {}, {}, {}, []
    for index, condition in enumerate(config["static_conditions"]):
        label = condition["label"]
        raw_rows.extend(validate_raw(config, condition, static=True))
        static[condition["p"]] = condition_data(
            TASK / "data/processed/reduced" / f"{label}.csv", config["max_lag"], config, config["bootstrap_seed"] + 101 * index
        )
    for index, p in enumerate((0.38, 0.50)):
        train[p] = condition_data(
            (TASK / config["training"]["processed_paths"][str(p)]).resolve(), config["training"]["max_lag"], config,
            config["bootstrap_seed"] + 1009 + 101 * index
        )
    for index, condition in enumerate(config["holdout_conditions"]):
        label = condition["label"]
        raw_rows.extend(validate_raw(config, condition, static=False))
        holdout[condition["p"]] = condition_data(
            TASK / "data/processed/reduced" / f"{label}.csv", config["max_lag"], config, config["bootstrap_seed"] + 2003 + 101 * index
        )

    summary, draws_out, curves = [], [], []
    pass_rows = []
    for p in (0.38, 0.50):
        for metric, column in (("R_even", 1), ("R_odd", 2)):
            static_time = static[p]["observed"][column]
            train_struct, train_return = train[p]["observed"][0], train[p]["observed"][column]
            hold_struct, observed = holdout[p]["observed"][0], holdout[p]["observed"][column]
            try:
                primary, coupling = two_timescale_prediction(static_time, train_struct, train_return, hold_struct)
                null = common_clock_prediction(train_return, train_struct, hold_struct)
            except (TypeError, ValueError):
                primary = coupling = null = None
            residual_primary, residual_null, primary_draws, null_draws, coupling_draws = [], [], [], [], []
            for index in range(config["bootstrap_resamples"]):
                values = (static[p]["draws"][index][column], train[p]["draws"][index][0], train[p]["draws"][index][column], holdout[p]["draws"][index][0], holdout[p]["draws"][index][column])
                try:
                    predicted, draw_coupling = two_timescale_prediction(values[0], values[1], values[2], values[3])
                    predicted_null = common_clock_prediction(values[2], values[1], values[3])
                except (TypeError, ValueError):
                    continue
                residual_primary.append(values[4] - predicted)
                residual_null.append(values[4] - predicted_null)
                primary_draws.append(predicted); null_draws.append(predicted_null); coupling_draws.append(draw_coupling)
                draws_out.append({"p": p, "metric": metric, "draw": index, "observed": values[4], "primary_prediction": predicted,
                                  "null_prediction": predicted_null, "primary_residual": values[4] - predicted,
                                  "null_residual": values[4] - predicted_null, "coupling": draw_coupling})
            low, high, censored = percentile_interval(residual_primary)
            win_probability = sum(abs(a) < abs(b) for a, b in zip(residual_primary, residual_null)) / len(residual_primary) if residual_primary else 0.0
            compatible = len(residual_primary) == config["bootstrap_resamples"] and censored == 0 and low <= 0 <= high
            wins_null = win_probability >= 0.80
            pass_rows.append({"p": p, "metric": metric, "compatible": compatible, "wins_null": wins_null})
            summary.append({"p": p, "metric": metric, "static_time": static_time, "train_structural_time": train_struct,
                            "train_return_time": train_return, "holdout_structural_time": hold_struct, "observed_holdout_time": observed,
                            "primary_prediction": primary, "primary_coupling": coupling, "null_prediction": null,
                            "primary_prediction_ci95_low": percentile_interval(primary_draws)[0], "primary_prediction_ci95_high": percentile_interval(primary_draws)[1],
                            "primary_residual_ci95_low": low, "primary_residual_ci95_high": high,
                            "null_residual_ci95_low": percentile_interval(residual_null)[0], "null_residual_ci95_high": percentile_interval(residual_null)[1],
                            "valid_bootstrap_draws": len(residual_primary), "primary_beats_null_fraction": win_probability,
                            "compatible": compatible, "wins_null": wins_null})
        for label, item in ((f"static_p{int(p*100):03d}", static[p]), (f"train_p{int(p*100):03d}", train[p]), (f"holdout_p{int(p*100):03d}", holdout[p])):
            for metric, (curve, samples) in item["curves"].items(): curves.extend(curve_rows(label, metric, curve, samples))
    all_compatible = all(row["compatible"] for row in pass_rows)
    wins_by_p = {p: any(row["wins_null"] for row in pass_rows if row["p"] == p) for p in (0.38, 0.50)}
    accepted = all_compatible and sum(row["wins_null"] for row in pass_rows) >= 3 and all(wins_by_p.values())
    outcome = {"accepted": accepted, "decision": "PASS" if accepted else "FAIL", "all_primary_predictions_compatible": all_compatible,
               "metrics_beating_null": sum(row["wins_null"] for row in pass_rows), "per_density_null_win": wins_by_p,
               "scope": "Finite-horizon M200 return-memory hold-out only; not an escape or asymptotic-transport claim."}
    write_csv(tables / "prediction_summary.csv", summary)
    write_csv(tables / "bootstrap_prediction_draws.csv", draws_out)
    write_csv(tables / "condition_curves.csv", curves)
    (tables / "preregistered_outcome.json").write_text(json.dumps(outcome, indent=2) + "\n")
    provenance = {"baseline_t005_commit": config["baseline_t005_commit"], "simulator_source_commit": config["simulator_source_commit"],
                  "static_and_holdout_raw_runs": raw_rows,
                  "training_reduced_sha256": {p: sha256((TASK / path).resolve()) for p, path in config["training"]["processed_paths"].items()},
                  "reduced_sha256": {path.stem: sha256(path) for path in sorted((TASK / "data/processed/reduced").glob("*.csv"))}}
    processed = TASK / "data/processed"; processed.mkdir(parents=True, exist_ok=True)
    (processed / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    print(json.dumps(outcome, sort_keys=True))


if __name__ == "__main__":
    main()
