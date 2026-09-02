#!/usr/bin/env python3
"""Apply the frozen run-ID bootstrap and label-shuffle decision to T007."""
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
    lower, upper = int(position), min(int(position) + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _condition_rows(records: list[dict[str, Any]], tau: int) -> dict[str, list[float]]:
    rows: dict[str, dict[int, float]] = {"gain": {}, "loss": {}, "neutral": {}}
    for record in records:
        if int(record["tau_bond"]) == tau:
            rows[str(record["event_class"])][int(record["run_id"])] = float(record["paired_delta"])
    run_ids = sorted(set.intersection(*(set(item) for item in rows.values())))
    if len(run_ids) != 16 or any(len(item) != len(run_ids) for item in rows.values()):
        raise ValueError(f"tau={tau} requires exactly one gain/loss/neutral row for each of 16 run IDs")
    return {event: [rows[event][run_id] for run_id in run_ids] for event in rows}


def _bootstrap(rows: dict[str, list[float]], resamples: int, rng: random.Random) -> tuple[list[float], list[float]]:
    n = len(rows["gain"])
    topological, neutral = [], []
    for _ in range(resamples):
        indices = [rng.randrange(n) for _ in range(n)]
        gain = sum(rows["gain"][i] for i in indices) / n
        loss = sum(rows["loss"][i] for i in indices) / n
        neutral.append(sum(rows["neutral"][i] for i in indices) / n)
        topological.append((gain - loss) / 2.0)
    return topological, neutral


def _label_shuffle(rows: dict[str, list[float]], resamples: int, rng: random.Random) -> list[float]:
    n = len(rows["gain"])
    all_values = rows["gain"] + rows["loss"] + rows["neutral"]
    shuffled_scores = []
    for _ in range(resamples):
        shuffled = all_values[:]
        rng.shuffle(shuffled)
        gain = sum(shuffled[:n]) / n
        loss = sum(shuffled[n:2 * n]) / n
        shuffled_scores.append((gain - loss) / 2.0)
    return shuffled_scores


def evaluate(records: list[dict[str, Any]], bootstrap_resamples: int, seed: int,
             shuffle_resamples: int, margin: float) -> dict[str, Any]:
    result: dict[str, Any] = {"conditions": {}}
    all_pass = True
    for offset, tau in enumerate((100, 200)):
        rows = _condition_rows(records, tau)
        observed_t = (sum(rows["gain"]) / 16 - sum(rows["loss"]) / 16) / 2.0
        rng = random.Random(seed + offset)
        bootstrap_t, bootstrap_neutral = _bootstrap(rows, bootstrap_resamples, rng)
        shuffle = _label_shuffle(rows, shuffle_resamples, random.Random(seed + 100 + offset))
        t_ci = [percentile(bootstrap_t, 0.025), percentile(bootstrap_t, 0.975)]
        neutral_ci = [percentile(bootstrap_neutral, 0.025), percentile(bootstrap_neutral, 0.975)]
        p_positive = sum(value > 0.0 for value in bootstrap_t) / len(bootstrap_t)
        shuffle_p95 = percentile(shuffle, 0.95)
        passed = t_ci[0] > 0.0 and p_positive >= 0.95 and observed_t > shuffle_p95 and neutral_ci[0] > -margin and neutral_ci[1] < margin
        result["conditions"][str(tau)] = {
            "gain_mean_delta": sum(rows["gain"]) / 16,
            "loss_mean_delta": sum(rows["loss"]) / 16,
            "neutral_mean_delta": sum(rows["neutral"]) / 16,
            "topology_aligned_T": observed_t,
            "T_bootstrap_95_ci": t_ci,
            "P_bootstrap_T_positive": p_positive,
            "label_shuffle_T_95th_percentile": shuffle_p95,
            "neutral_bootstrap_95_ci": neutral_ci,
            "neutral_equivalence_margin": margin,
            "pass": passed,
        }
        all_pass = all_pass and passed
    result["stage_a_decision"] = "PASS" if all_pass else "FAIL"
    result["stage_b_permitted"] = bool(all_pass)
    return result


def main() -> None:
    task = Path(__file__).resolve().parent
    config = json.loads((task / "config.json").read_text())
    records = json.loads((task / "data/processed/trials.json").read_text())
    result = evaluate(records, config["bootstrap_resamples"], config["bootstrap_seed"],
                      config["label_shuffle_resamples"], config["neutral_equivalence_margin"])
    output = task / "tables"
    output.mkdir(exist_ok=True)
    (output / "preregistered_outcome.json").write_text(json.dumps(result, indent=2) + "\n")
    with (output / "condition_summary.csv").open("w") as stream:
        stream.write("tau_bond,gain_mean_delta,loss_mean_delta,neutral_mean_delta,T,T_ci_low,T_ci_high,P_T_positive,label_shuffle_T_p95,neutral_ci_low,neutral_ci_high,pass\n")
        for tau, row in result["conditions"].items():
            stream.write(f"{tau},{row['gain_mean_delta']},{row['loss_mean_delta']},{row['neutral_mean_delta']},{row['topology_aligned_T']},{row['T_bootstrap_95_ci'][0]},{row['T_bootstrap_95_ci'][1]},{row['P_bootstrap_T_positive']},{row['label_shuffle_T_95th_percentile']},{row['neutral_bootstrap_95_ci'][0]},{row['neutral_bootstrap_95_ci'][1]},{row['pass']}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
