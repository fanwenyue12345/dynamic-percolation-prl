#!/usr/bin/env python
"""Frozen T014 confirmation using the unchanged historical alpha estimator."""

import csv
import hashlib
import importlib.util
import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def repository_root(task_dir):
    return Path(task_dir).resolve().parents[1]


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_packet(task_dir):
    with (Path(task_dir) / "FROZEN_PACKET.json").open() as handle:
        return json.load(handle)


def verify_sealed_inputs(task_dir, packet):
    root = repository_root(task_dir)
    estimator = packet["historical_estimator"]
    estimator_path = root / estimator["path"]
    if sha256(estimator_path) != estimator["sha256"]:
        raise ValueError("historical estimator SHA-256 does not match frozen packet")
    for item in packet["discovery_inputs"]["files"]:
        if sha256(root / item["path"]) != item["sha256"]:
            raise ValueError(f"discovery SHA-256 does not match frozen packet: {item['path']}")
    return estimator_path


@lru_cache(maxsize=None)
def historical_estimator(task_dir):
    packet = load_packet(task_dir)
    source = verify_sealed_inputs(task_dir, packet)
    spec = importlib.util.spec_from_file_location("t014_historical_alpha", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.local_log_slope


def estimate_alpha(time, msd, task_dir):
    """Call the historical function itself; do not reimplement its algorithm."""
    return historical_estimator(task_dir)(np.asarray(time), np.asarray(msd))


def linear_percentile(values, probability):
    ordered = np.sort(np.asarray(values, dtype=float))
    if ordered.size == 0 or not 0.0 <= probability <= 1.0:
        raise ValueError("invalid percentile request")
    location = (ordered.size - 1) * probability
    left, right = math.floor(location), math.ceil(location)
    if left == right:
        return float(ordered[left])
    return float(ordered[left] + (location - left) * (ordered[right] - ordered[left]))


def read_emsd(path):
    time, msd = [], []
    with Path(path).open() as handle:
        for line in handle:
            if line.startswith("#") or not line.strip():
                continue
            fields = line.split()
            if len(fields) != 2:
                raise ValueError(f"expected two EMSD columns: {path}")
            time.append(float(fields[0]))
            msd.append(float(fields[1]))
    if not time:
        raise ValueError(f"empty EMSD file: {path}")
    return np.asarray(time), np.asarray(msd)


def load_t011_curves(task_dir, tau, run_ids):
    experiments_dir = Path(task_dir).resolve().parent
    t011 = experiments_dir / "T011_alpha_resolution_protocol" / "production" / "raw" / f"tau_{tau}"
    all_times, rows = None, []
    for run_id in run_ids:
        matches = sorted((t011 / f"run{run_id:03d}" / "emsd_all_localmc_pbc").glob("EMSD_localmc_pbc_*.txt"))
        if len(matches) != 1:
            raise ValueError(f"expected one T011 curve for tau={tau}, run={run_id}")
        time, msd = read_emsd(matches[0])
        if all_times is None:
            all_times = time
        elif not np.array_equal(time, all_times):
            raise ValueError(f"non-common T011 time grid for tau={tau}, run={run_id}")
        if not np.all(np.isfinite(msd)) or np.any(msd[time > 0] <= 0):
            raise ValueError(f"invalid T011 MSD values for tau={tau}, run={run_id}")
        rows.append(msd)
    return all_times, np.asarray(rows)


def interval_summary(time, alpha, interval):
    lower, upper = interval
    inside = (time >= lower) & (time <= upper) & np.isfinite(alpha)
    if not np.any(inside):
        raise ValueError(f"no valid alpha centers in frozen interval {interval}")
    return float(np.mean(alpha[inside]))


def summaries_from_msd(time, msd, tau, intervals, task_dir):
    alpha_time, alpha = estimate_alpha(time, msd, task_dir)
    if not np.array_equal(alpha_time, time[time > 0]):
        raise ValueError("historical estimator returned an unexpected alpha time grid")
    return alpha_time, alpha, np.asarray([
        interval_summary(alpha_time, alpha, intervals["early"]),
        interval_summary(alpha_time, alpha, intervals["valley"]),
        interval_summary(alpha_time, alpha, intervals["late"]),
    ])


def simultaneous_lower_bounds(observed, bootstrap):
    observed = np.asarray(observed, dtype=float)
    bootstrap = np.asarray(bootstrap, dtype=float)
    errors = np.max(observed - bootstrap, axis=1)
    q975 = linear_percentile(errors, 0.975)
    return observed - q975, q975


def analyze_condition(task_dir, tau, packet):
    run_ids = packet["confirmation_input"]["parameters"]["run_ids"]
    intervals = packet["intervals"][str(tau)]
    time, curves = load_t011_curves(task_dir, tau, run_ids)
    mean_msd = curves.mean(axis=0)
    alpha_time, mean_alpha, observed = summaries_from_msd(time, mean_msd, tau, intervals, task_dir)
    rng = random.Random(packet["bootstrap"]["seed"])
    n_bootstrap = packet["bootstrap"]["resamples"]
    alpha_bootstrap = np.empty((n_bootstrap, alpha_time.size), dtype=float)
    summary_bootstrap = np.empty((n_bootstrap, 3), dtype=float)
    msd_bootstrap = np.empty((n_bootstrap, time.size), dtype=float)
    for replicate in range(n_bootstrap):
        draw = [rng.randrange(len(run_ids)) for _ in run_ids]
        boot_msd = curves[draw].mean(axis=0)
        boot_time, boot_alpha, boot_summary = summaries_from_msd(time, boot_msd, tau, intervals, task_dir)
        if not np.array_equal(boot_time, alpha_time):
            raise ValueError("bootstrap alpha time grid changed")
        msd_bootstrap[replicate] = boot_msd
        alpha_bootstrap[replicate] = boot_alpha
        summary_bootstrap[replicate] = boot_summary
    observed_contrasts = np.asarray([observed[0] - observed[1], observed[2] - observed[1]])
    bootstrap_contrasts = np.column_stack((
        summary_bootstrap[:, 0] - summary_bootstrap[:, 1],
        summary_bootstrap[:, 2] - summary_bootstrap[:, 1],
    ))
    lower_bounds, q975 = simultaneous_lower_bounds(observed_contrasts, bootstrap_contrasts)
    return {
        "time": time,
        "mean_msd": mean_msd,
        "alpha_time": alpha_time,
        "mean_alpha": mean_alpha,
        "observed_summaries": observed,
        "bootstrap_summaries": summary_bootstrap,
        "observed_contrasts": observed_contrasts,
        "bootstrap_contrasts": bootstrap_contrasts,
        "lower_bounds": lower_bounds,
        "q975": q975,
        "msd_ci": np.percentile(msd_bootstrap, [2.5, 97.5], axis=0),
        "alpha_ci": np.percentile(alpha_bootstrap, [2.5, 97.5], axis=0),
        "condition_decision": "PASS" if np.all(lower_bounds > 0.0) else "FAIL",
    }


def write_outputs(task_dir, packet, analyses):
    output = Path(task_dir) / "production" / "analysis"
    output.mkdir(parents=True, exist_ok=True)
    with (output / "alpha_curves.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["tau_bond", "time", "msd_mean", "msd_ci95_low", "msd_ci95_high", "alpha_mean", "alpha_ci95_low", "alpha_ci95_high"])
        writer.writeheader()
        for tau, result in analyses.items():
            for index, center in enumerate(result["alpha_time"]):
                time_index = np.searchsorted(result["time"], center)
                writer.writerow({"tau_bond": tau, "time": center, "msd_mean": result["mean_msd"][time_index], "msd_ci95_low": result["msd_ci"][0, time_index], "msd_ci95_high": result["msd_ci"][1, time_index], "alpha_mean": result["mean_alpha"][index], "alpha_ci95_low": result["alpha_ci"][0, index], "alpha_ci95_high": result["alpha_ci"][1, index]})
    with (output / "bootstrap_contrasts.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["tau_bond", "replicate", "delta_down", "delta_up"])
        writer.writeheader()
        for tau, result in analyses.items():
            for replicate, values in enumerate(result["bootstrap_contrasts"], start=1):
                writer.writerow({"tau_bond": tau, "replicate": replicate, "delta_down": values[0], "delta_up": values[1]})
    conditions = {}
    for tau, result in analyses.items():
        valley_index = int(np.argmin(result["mean_alpha"]))
        conditions[str(tau)] = {
            "alpha_early": float(result["observed_summaries"][0]),
            "alpha_valley": float(result["observed_summaries"][1]),
            "alpha_late": float(result["observed_summaries"][2]),
            "delta_down": float(result["observed_contrasts"][0]),
            "delta_up": float(result["observed_contrasts"][1]),
            "simultaneous_95_lower_down": float(result["lower_bounds"][0]),
            "simultaneous_95_lower_up": float(result["lower_bounds"][1]),
            "max_t_q975": float(result["q975"]),
            "condition_decision": result["condition_decision"],
            "minimum_alpha_time": float(result["alpha_time"][valley_index]),
            "minimum_alpha": float(result["mean_alpha"][valley_index]),
        }
    summary = {
        "task": packet["task"],
        "frozen_packet_sha256": sha256(Path(task_dir) / "FROZEN_PACKET.json"),
        "estimator_sha256": packet["historical_estimator"]["sha256"],
        "bootstrap": packet["bootstrap"],
        "conditions": conditions,
        "overall_decision": "PASS" if all(value["condition_decision"] == "PASS" for value in conditions.values()) else "FAIL",
        "interpretation_limit": "This result tests reproducibility of the estimator-defined valley only; it makes no mechanism claim.",
    }
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")


def plot_alpha(task_dir, packet, analyses):
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"], "mathtext.fontset": "stix", "legend.frameon": False})
    figure, axes = plt.subplots(1, 2, figsize=(12 / 2.54, 4.8 / 2.54), dpi=600, sharey=True)
    colors = {1000: "#1f4e79", 10000: "#9c3d2e"}
    for axis, (tau, result) in zip(axes, analyses.items()):
        scaled_time = result["alpha_time"] / tau
        axis.fill_between(scaled_time, result["alpha_ci"][0], result["alpha_ci"][1], color=colors[tau], alpha=0.20, linewidth=0)
        axis.plot(scaled_time, result["mean_alpha"], color=colors[tau], linewidth=1.8, label=rf"$\tau_{{\rm bond}}={tau}$")
        for label, (left, right) in packet["intervals"][str(tau)].items():
            axis.axvspan(left / tau, right / tau, color={"early": "#d9ead3", "valley": "#f4cccc", "late": "#cfe2f3"}[label], alpha=0.45, linewidth=0)
        axis.axhline(1.0, color="0.4", linestyle="--", linewidth=1.0)
        axis.set_xscale("log")
        axis.set_xlabel(r"$t/\tau_{\rm bond}$", fontsize=10, fontweight="bold")
        axis.set_title(rf"$\tau_{{\rm bond}}={tau}$", fontsize=10)
        axis.tick_params(direction="out", width=1.0, length=3.2, labelsize=9)
        for spine in axis.spines.values():
            spine.set_linewidth(1.6)
        axis.legend(fontsize=7, loc="best")
    axes[0].set_ylabel(r"original-estimator $\alpha(t)$", fontsize=10, fontweight="bold")
    axes[0].set_ylim(0.0, 1.15)
    figure.tight_layout()
    destination = Path(task_dir) / "production" / "figures" / "original_alpha_bootstrap.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(destination, dpi=600)
    plt.close(figure)


def main(task_dir):
    task_dir = Path(task_dir).resolve()
    packet = load_packet(task_dir)
    verify_sealed_inputs(task_dir, packet)
    analyses = {tau: analyze_condition(task_dir, tau, packet) for tau in (1000, 10000)}
    write_outputs(task_dir, packet, analyses)
    plot_alpha(task_dir, packet, analyses)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: confirm_original_alpha.py T014_TASK_DIRECTORY")
    main(sys.argv[1])
