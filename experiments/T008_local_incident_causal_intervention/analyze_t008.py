#!/usr/bin/env python3
"""Apply the frozen T008 two-tau run-ID bootstrap and null controls."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("empty distribution")
    position = (len(ordered) - 1) * q
    low, high = int(position), min(int(position) + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def condition_rows(records: list[dict[str, Any]], tau: int) -> tuple[dict[str, list[float]], list[int]]:
    rows: dict[str, dict[int, float]] = {"gain": {}, "loss": {}, "neutral": {}}
    for record in records:
        if int(record["tau_bond"]) == tau:
            event = str(record["event_class"])
            run_id = int(record["run_id"])
            if event not in rows or run_id in rows[event]:
                raise ValueError(f"duplicate or invalid row at tau={tau}, event={event}, run={run_id}")
            rows[event][run_id] = float(record["paired_delta"])
    run_ids = sorted(set.intersection(*(set(values) for values in rows.values())))
    if run_ids != list(range(1, 17)) or any(len(values) != 16 for values in rows.values()):
        raise ValueError(f"tau={tau} requires exactly one gain/loss/neutral record for each run ID 1..16")
    return {event: [rows[event][run_id] for run_id in run_ids] for event in rows}, run_ids


def bootstrap(rows: dict[str, list[float]], resamples: int, rng: random.Random) -> dict[str, list[float]]:
    output = {"gain": [], "loss": [], "neutral": []}
    n = len(rows["gain"])
    for _ in range(resamples):
        indices = [rng.randrange(n) for _ in range(n)]
        for event in output:
            output[event].append(sum(rows[event][index] for index in indices) / n)
    return output


def label_shuffle(rows: dict[str, list[float]], resamples: int, rng: random.Random) -> tuple[list[float], list[float]]:
    n = len(rows["gain"])
    all_values = rows["gain"] + rows["loss"] + rows["neutral"]
    gain_means, loss_means = [], []
    for _ in range(resamples):
        shuffled = all_values[:]
        rng.shuffle(shuffled)
        gain_means.append(sum(shuffled[:n]) / n)
        loss_means.append(sum(shuffled[n:2 * n]) / n)
    return gain_means, loss_means


def unlabeled_tau_raw_update_null(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the preregistered descriptive control with all local labels removed."""
    return [{
        "tau_bond": int(record["tau_bond"]),
        "run_id": int(record["run_id"]),
        "search_selected_update_ordinal": int(record["search_selected_update_ordinal"]),
        "paired_delta": float(record["paired_delta"]),
    } for record in records]


def evaluate(records: list[dict[str, Any]], bootstrap_resamples: int, seed: int,
             shuffle_resamples: int, margin: float) -> dict[str, Any]:
    result: dict[str, Any] = {"conditions": {}, "tau_raw_update_null": unlabeled_tau_raw_update_null(records)}
    all_pass = True
    for offset, tau in enumerate((100, 200)):
        rows, _ = condition_rows(records, tau)
        means = {event: sum(values) / len(values) for event, values in rows.items()}
        boot = bootstrap(rows, bootstrap_resamples, random.Random(seed + offset))
        shuffled_gain, shuffled_loss = label_shuffle(rows, shuffle_resamples, random.Random(seed + 100 + offset))
        cis = {event: [percentile(boot[event], 0.025), percentile(boot[event], 0.975)] for event in boot}
        probability = {
            "gain_positive": sum(value > 0.0 for value in boot["gain"]) / len(boot["gain"]),
            "loss_negative": sum(value < 0.0 for value in boot["loss"]) / len(boot["loss"]),
        }
        shuffle_limits = {"gain_95th_percentile": percentile(shuffled_gain, 0.95), "loss_5th_percentile": percentile(shuffled_loss, 0.05)}
        passed = (cis["gain"][0] > 0.0 and probability["gain_positive"] >= 0.95
                  and cis["loss"][1] < 0.0 and probability["loss_negative"] >= 0.95
                  and cis["neutral"][0] > -margin and cis["neutral"][1] < margin
                  and means["gain"] > shuffle_limits["gain_95th_percentile"]
                  and means["loss"] < shuffle_limits["loss_5th_percentile"])
        result["conditions"][str(tau)] = {
            "gain_mean_delta": means["gain"], "loss_mean_delta": means["loss"], "neutral_mean_delta": means["neutral"],
            "gain_bootstrap_95_ci": cis["gain"], "loss_bootstrap_95_ci": cis["loss"], "neutral_bootstrap_95_ci": cis["neutral"],
            "P_bootstrap_gain_positive": probability["gain_positive"], "P_bootstrap_loss_negative": probability["loss_negative"],
            "gain_label_shuffle_95th_percentile": shuffle_limits["gain_95th_percentile"],
            "loss_label_shuffle_5th_percentile": shuffle_limits["loss_5th_percentile"],
            "neutral_equivalence_margin": margin, "pass": passed,
        }
        all_pass = all_pass and passed
    result["decision"] = "PASS" if all_pass else "FAIL"
    result["mechanism_route_continues"] = bool(all_pass)
    result["interpretation_boundary"] = "PASS establishes only a technical local paired effect for review; FAIL terminates the frozen effective-renewal causal-mechanism route."
    return result


def main() -> None:
    task = Path(__file__).resolve().parent
    config = json.loads((task / "config.json").read_text())
    records = json.loads((task / "data/processed/paired_records.json").read_text())
    result = evaluate(records, config["bootstrap_resamples"], config["bootstrap_seed"],
                      config["label_shuffle_resamples"], config["neutral_equivalence_margin"])
    output = task / "tables"
    output.mkdir(exist_ok=True)
    (output / "preregistered_outcome.json").write_text(json.dumps(result, indent=2) + "\n")
    (output / "tau_raw_update_null.json").write_text(json.dumps(result["tau_raw_update_null"], indent=2) + "\n")
    with (output / "condition_summary.csv").open("w") as stream:
        stream.write("tau_bond,gain_mean_delta,loss_mean_delta,neutral_mean_delta,gain_ci_low,gain_ci_high,loss_ci_low,loss_ci_high,neutral_ci_low,neutral_ci_high,p_gain_positive,p_loss_negative,gain_shuffle_p95,loss_shuffle_p05,pass\n")
        for tau, row in result["conditions"].items():
            stream.write(f"{tau},{row['gain_mean_delta']},{row['loss_mean_delta']},{row['neutral_mean_delta']},{row['gain_bootstrap_95_ci'][0]},{row['gain_bootstrap_95_ci'][1]},{row['loss_bootstrap_95_ci'][0]},{row['loss_bootstrap_95_ci'][1]},{row['neutral_bootstrap_95_ci'][0]},{row['neutral_bootstrap_95_ci'][1]},{row['P_bootstrap_gain_positive']},{row['P_bootstrap_loss_negative']},{row['gain_label_shuffle_95th_percentile']},{row['loss_label_shuffle_5th_percentile']},{row['pass']}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
