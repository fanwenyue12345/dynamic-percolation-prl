#!/usr/bin/env python3
"""Build the bounded T017 return-memory comparison from sealed T002 curves.

This program deliberately has no trajectory reader, fit, tail extrapolation, or
transport-model inference.  Its only numerical input is the frozen processed
per-run T002 correlation table identified in ../FROZEN_INPUTS.json.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import pathlib
import random
import shutil
import subprocess
import sys
from collections import defaultdict


TASK = pathlib.Path(__file__).resolve().parents[1]
REPOSITORY = TASK.parents[1]


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def percentile(values: list[float], quantile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * quantile
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (position - lower) * (ordered[upper] - ordered[lower])


def write_csv(path: pathlib.Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def cumulative(curve: list[float]) -> list[float]:
    output = [curve[0]]
    for value in curve[1:]:
        output.append(output[-1] + 2.0 * value)
    return output


def parity_components(curve: list[float], late_start: int, late_end: int) -> dict[str, float]:
    return {
        "C0": curve[0],
        "odd_1_255": sum(2.0 * curve[k] for k in range(1, len(curve), 2)),
        "even_2_256": sum(2.0 * curve[k] for k in range(2, len(curve), 2)),
        "late_odd_129_255": sum(2.0 * curve[k] for k in range(late_start, late_end + 1) if k % 2),
        "late_even_128_256": sum(2.0 * curve[k] for k in range(late_start, late_end + 1) if k and not k % 2),
    }


def mean_curve(curves: list[list[float]]) -> list[float]:
    return [sum(values) / len(curves) for values in zip(*curves)]


def bootstrap_condition(curves: list[list[float]], seed: int, replicates: int, late_start: int, late_end: int) -> dict:
    """Independent run-ID bootstrap for one condition."""
    rng = random.Random(seed)
    n_runs = len(curves)
    n_lags = len(curves[0])
    c_samples = [[] for _ in range(n_lags)]
    s_samples = [[] for _ in range(n_lags)]
    component_samples = defaultdict(list)
    for _ in range(replicates):
        totals = [0.0] * n_lags
        for index in (rng.randrange(n_runs) for _ in range(n_runs)):
            curve = curves[index]
            for lag, value in enumerate(curve):
                totals[lag] += value
        averaged = [value / n_runs for value in totals]
        partial = cumulative(averaged)
        for lag in range(n_lags):
            c_samples[lag].append(averaged[lag])
            s_samples[lag].append(partial[lag])
        for name, value in parity_components(averaged, late_start, late_end).items():
            component_samples[name].append(value)
    alpha = 0.025
    return {
        "C_low": [percentile(samples, alpha) for samples in c_samples],
        "C_high": [percentile(samples, 1.0 - alpha) for samples in c_samples],
        "S_low": [percentile(samples, alpha) for samples in s_samples],
        "S_high": [percentile(samples, 1.0 - alpha) for samples in s_samples],
        "component_low": {name: percentile(samples, alpha) for name, samples in component_samples.items()},
        "component_high": {name: percentile(samples, 1.0 - alpha) for name, samples in component_samples.items()},
    }


def bootstrap_difference(dynamic: list[list[float]], static: list[list[float]], seed: int, replicates: int, paired: bool) -> dict:
    """Run-ID bootstrap of dynamic-minus-static curves and their partial sums."""
    rng = random.Random(seed)
    n_runs = len(static)
    n_lags = len(static[0])
    c_samples = [[] for _ in range(n_lags)]
    s_samples = [[] for _ in range(n_lags)]
    for _ in range(replicates):
        dynamic_total = [0.0] * n_lags
        static_total = [0.0] * n_lags
        if paired:
            selections = [rng.randrange(n_runs) for _ in range(n_runs)]
            dynamic_selection = selections
            static_selection = selections
        else:
            dynamic_selection = [rng.randrange(n_runs) for _ in range(n_runs)]
            static_selection = [rng.randrange(n_runs) for _ in range(n_runs)]
        for index in dynamic_selection:
            for lag, value in enumerate(dynamic[index]):
                dynamic_total[lag] += value
        for index in static_selection:
            for lag, value in enumerate(static[index]):
                static_total[lag] += value
        difference = [(dynamic_total[k] - static_total[k]) / n_runs for k in range(n_lags)]
        partial = cumulative(difference)
        for lag in range(n_lags):
            c_samples[lag].append(difference[lag])
            s_samples[lag].append(partial[lag])
    alpha = 0.025
    return {
        "C_low": [percentile(samples, alpha) for samples in c_samples],
        "C_high": [percentile(samples, 1.0 - alpha) for samples in c_samples],
        "S_low": [percentile(samples, alpha) for samples in s_samples],
        "S_high": [percentile(samples, 1.0 - alpha) for samples in s_samples],
    }


def validate_and_read(packet: dict) -> tuple[dict, list[dict], dict]:
    """Verify frozen hashes/schema and return curves indexed by condition/run."""
    config = REPOSITORY / packet["config_path"]
    provenance_path = REPOSITORY / packet["processed_provenance_path"]
    if sha256(config) != packet["config_sha256"]:
        raise ValueError("T002 config SHA-256 disagrees with FROZEN_INPUTS.json")
    if sha256(provenance_path) != packet["processed_provenance_sha256"]:
        raise ValueError("T002 processed provenance SHA-256 disagrees with FROZEN_INPUTS.json")
    config_json = json.loads(config.read_text())
    provenance = json.loads(provenance_path.read_text())
    if config_json["source_commit"] != packet["t002_source_id"] or provenance["source_id"] != packet["t002_source_id"]:
        raise ValueError("T002 source identifier differs from the frozen packet")
    required_lags = list(range(packet["lag_range"][0], packet["lag_range"][1] + 1))
    validation_rows = []
    curves = defaultdict(dict)
    for relative, expected_hash in sorted(packet["input_sha256"].items()):
        path = REPOSITORY / relative
        actual_hash = sha256(path)
        with path.open(newline="") as handle:
            reader = csv.DictReader(handle)
            schema = reader.fieldnames
            rows = list(reader)
        if schema != packet["expected_schema"]:
            raise ValueError(f"schema mismatch for {relative}: {schema}")
        condition = path.name.rsplit("_run", 1)[0]
        run_id = int(path.stem.rsplit("run", 1)[1])
        lags = [int(row["lag"]) for row in rows]
        ids = {int(row["run_id"]) for row in rows}
        if lags != required_lags or ids != {run_id}:
            raise ValueError(f"incomplete or inconsistent lags/run ID in {relative}")
        curves[condition][run_id] = [float(row["velocity_correlation"]) for row in rows]
        validation_rows.append({
            "condition": condition, "run_id": run_id, "path": relative,
            "sha256_frozen": expected_hash, "sha256_observed": actual_hash,
            "sha256_matches_frozen": str(actual_hash == expected_hash).lower(),
            "schema_matches_frozen": "true", "lag_complete_0_256": "true", "row_count": len(rows),
        })
    if set(curves) != set(packet["conditions"]):
        raise ValueError("condition set differs from frozen input packet")
    for condition, by_run in curves.items():
        if sorted(by_run) != packet["run_ids"]:
            raise ValueError(f"run IDs differ from frozen packet for {condition}")
    trajectories = {(item["condition"], item["run_id"]): item for item in provenance["trajectories"]}
    for condition in packet["conditions"]:
        for run_id in packet["run_ids"]:
            item = trajectories.get((condition, run_id))
            if item is None or item["static_mode"] != packet["conditions"][condition]["static"]:
                raise ValueError("processed provenance does not agree with frozen condition metadata")
    checks = {
        "t002_data_commit_present": git_commit_exists(packet["t002_data_commit"]),
        "t002_reviewed_correction_commit_present": git_commit_exists(packet["t002_reviewed_correction_commit"]),
        "source_id": provenance["source_id"],
        "processed_curve_count": len(validation_rows),
        "schema": packet["expected_schema"],
    }
    return curves, validation_rows, checks


def git_commit_exists(revision: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", f"{revision}^{{commit}}"], cwd=REPOSITORY).returncode == 0


def tag(label: str) -> str:
    return {"static": "static", "dynamic_tau100": "dynamic tau=100", "fast_tau10": "dynamic tau=10"}[label]


def svg_line(points: list[tuple[float, float]], color: str, width: float = 2.2, dash: str = "") -> str:
    data = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    style = f"stroke:{color};stroke-width:{width};fill:none"
    if dash:
        style += f";stroke-dasharray:{dash}"
    return f'<polyline points="{data}" style="{style}"/>'


def svg_band(transform, low: list[float], high: list[float], color: str) -> str:
    upper = [transform(lag, value) for lag, value in enumerate(high)]
    lower = [transform(lag, value) for lag, value in reversed(list(enumerate(low)))]
    data = " ".join(f"{x:.2f},{y:.2f}" for x, y in upper + lower)
    return f'<polygon points="{data}" fill="{color}" opacity="0.13" stroke="none"/>'


def svg_text(x: float, y: float, value: str, size: int = 22, anchor: str = "start", weight: str = "normal") -> str:
    escaped = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="Times New Roman, Times, serif" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{escaped}</text>'


def panel_axes(parts: list[str], x0: float, y0: float, width: float, height: float, title: str, xlabel: str, ylabel: str, xmin: float, xmax: float, ymin: float, ymax: float) -> tuple:
    parts.append(f'<rect x="{x0}" y="{y0}" width="{width}" height="{height}" fill="white" stroke="#111" stroke-width="2"/>')
    parts.append(svg_text(x0 + width / 2, y0 - 16, title, 23, "middle", "bold"))
    if xlabel:
        parts.append(svg_text(x0 + width / 2, y0 + height + 48, xlabel, 20, "middle"))
    parts.append(f'<text x="{x0 - 58}" y="{y0 + height / 2}" font-family="Times New Roman, Times, serif" font-size="20" text-anchor="middle" transform="rotate(-90 {x0 - 58} {y0 + height / 2})">{ylabel}</text>')
    def transform(x: float, y: float) -> tuple[float, float]:
        return x0 + (x - xmin) * width / (xmax - xmin), y0 + height - (y - ymin) * height / (ymax - ymin)
    for fraction in range(5):
        value = xmin + fraction * (xmax - xmin) / 4
        px, py = transform(value, ymin)
        parts.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{py + 8:.1f}" stroke="#111" stroke-width="1.5"/>')
        parts.append(svg_text(px, py + 30, f"{value:.0f}", 16, "middle"))
    for fraction in range(5):
        value = ymin + fraction * (ymax - ymin) / 4
        px, py = transform(xmin, value)
        parts.append(f'<line x1="{px - 8:.1f}" y1="{py:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="#111" stroke-width="1.5"/>')
        parts.append(svg_text(px - 13, py + 6, f"{value:.2f}", 16, "end"))
    return transform


def write_figures(summaries: dict, differences: dict, parity_rows: list[dict], packet: dict) -> None:
    """Write two vector figures and, when macOS sips is available, PDF/PNG copies."""
    figure_dir = TASK / "figures"
    colors = {"static": "#1B1B1B", "dynamic_tau100": "#B44E3A", "fast_tau10": "#2C6E9B"}
    n_lags = len(summaries["static"]["C"])
    all_c = [value for summary in summaries.values() for values in (summary["bootstrap"]["C_low"], summary["bootstrap"]["C_high"]) for value in values]
    all_s = [value for summary in summaries.values() for values in (summary["bootstrap"]["S_low"], summary["bootstrap"]["S_high"]) for value in values]
    delta_values = [value for summary in differences.values() for values in (summary["bootstrap"]["C_low"], summary["bootstrap"]["C_high"]) for value in values]
    def padded(values: list[float]) -> tuple[float, float]:
        extent = max(values) - min(values)
        pad = max(0.03, 0.08 * extent)
        return min(values) - pad, max(values) + pad
    cmin, cmax = padded(all_c)
    smin, smax = padded(all_s)
    dmin, dmax = padded(delta_values)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="740" viewBox="0 0 1800 740">', '<rect x="0" y="0" width="1800" height="740" fill="#FFFFFF"/>']
    transforms = [
        panel_axes(parts, 105, 100, 430, 500, "A. Per-run mean C(k)", "lag k", "C(k)", 0, 256, cmin, cmax),
        panel_axes(parts, 685, 100, 430, 500, "B. Dynamic minus static", "lag k", "Delta C(k)", 0, 256, dmin, dmax),
        panel_axes(parts, 1265, 100, 430, 500, "C. Finite partial sum", "horizon T", "S(T)", 0, 256, smin, smax),
    ]
    for transform, x0 in zip(transforms, (105, 685, 1265)):
        x_a, y_a = transform(128, cmin if x0 == 105 else dmin if x0 == 685 else smin)
        x_b, y_b = transform(256, cmin if x0 == 105 else dmin if x0 == 685 else smin)
        parts.append(f'<rect x="{x_a:.1f}" y="100" width="{x_b - x_a:.1f}" height="500" fill="#E8E8E8" opacity="0.65"/>')
    for condition, summary in summaries.items():
        parts.append(svg_band(transforms[0], summary["bootstrap"]["C_low"], summary["bootstrap"]["C_high"], colors[condition]))
        parts.append(svg_band(transforms[2], summary["bootstrap"]["S_low"], summary["bootstrap"]["S_high"], colors[condition]))
        points_c = [transforms[0](lag, value) for lag, value in enumerate(summary["C"])]
        points_s = [transforms[2](lag, value) for lag, value in enumerate(summary["S"])]
        parts.append(svg_line(points_c, colors[condition]))
        parts.append(svg_line(points_s, colors[condition]))
    for condition, summary in differences.items():
        parts.append(svg_band(transforms[1], summary["bootstrap"]["C_low"], summary["bootstrap"]["C_high"], colors[condition]))
        points_d = [transforms[1](lag, value) for lag, value in enumerate(summary["C"])]
        parts.append(svg_line(points_d, colors[condition]))
    for transform, ymin, ymax in ((transforms[1], dmin, dmax),):
        x1, y = transform(0, 0.0)
        x2, _ = transform(256, 0.0)
        if 100 <= y <= 600:
            parts.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="#555" stroke-width="1.3" stroke-dasharray="6,4"/>')
    legend_y = 635
    for index, condition in enumerate(("static", "dynamic_tau100", "fast_tau10")):
        x = 140 + index * 350
        parts.append(f'<line x1="{x}" y1="{legend_y}" x2="{x + 40}" y2="{legend_y}" stroke="{colors[condition]}" stroke-width="3"/>')
        parts.append(svg_text(x + 50, legend_y + 6, tag(condition), 18))
    parts.append(svg_text(900, 705, "Shaded bands: primary independent-bootstrap 95% intervals. Gray: observed 128–256; no k→∞ inference.", 18, "middle"))
    parts.append('</svg>')
    correlation_svg = figure_dir / "correlation_and_partial_sum.svg"
    correlation_svg.write_text("\n".join(parts))

    components = ["C0", "odd_1_255", "even_2_256"]
    lookup = {(row["condition"], row["component"]): row for row in parity_rows if row["window"] == "S_0_256"}
    values = [float(lookup[(condition, component)]["mean"]) for condition in summaries for component in components]
    ymin, ymax = padded(values)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1450" height="760" viewBox="0 0 1450 760">', '<rect x="0" y="0" width="1450" height="760" fill="#FFFFFF"/>']
    transform = panel_axes(parts, 125, 105, 1200, 500, "Parity-resolved exact contributions to S(256)", "", "contribution", 0, 9, ymin, ymax)
    bar_width = 78
    positions = {"static": 1.5, "dynamic_tau100": 4.5, "fast_tau10": 7.5}
    zero_y = transform(0, 0.0)[1]
    for condition, center in positions.items():
        for offset, component in zip((-0.9, 0.0, 0.9), components):
            row = lookup[(condition, component)]
            mean = float(row["mean"])
            low = float(row["bootstrap_low"])
            high = float(row["bootstrap_high"])
            x, y = transform(center + offset, mean)
            _, low_y = transform(center + offset, low)
            _, high_y = transform(center + offset, high)
            left = x - bar_width / 2
            top, bottom = sorted((y, zero_y))
            parts.append(f'<rect x="{left:.1f}" y="{top:.1f}" width="{bar_width}" height="{bottom - top:.1f}" fill="{colors[condition]}" opacity="0.82"/>')
            parts.append(f'<line x1="{x:.1f}" y1="{low_y:.1f}" x2="{x:.1f}" y2="{high_y:.1f}" stroke="#111" stroke-width="2"/>')
            parts.append(f'<line x1="{x - 8:.1f}" y1="{low_y:.1f}" x2="{x + 8:.1f}" y2="{low_y:.1f}" stroke="#111" stroke-width="2"/>')
            parts.append(f'<line x1="{x - 8:.1f}" y1="{high_y:.1f}" x2="{x + 8:.1f}" y2="{high_y:.1f}" stroke="#111" stroke-width="2"/>')
    for condition, center in positions.items():
        parts.append(svg_text(transform(center, ymin)[0], 646, tag(condition), 19, "middle"))
        for offset, component_label in zip((-0.9, 0.0, 0.9), ("C(0)", "odd", "even k>0")):
            parts.append(svg_text(transform(center + offset, ymin)[0], 675, component_label, 16, "middle"))
    parts.append(svg_text(725, 730, "Bars are observed finite sums; 95% intervals use independently resampled run IDs (primary inference).", 18, "middle"))
    parts.append('</svg>')
    parity_svg = figure_dir / "parity_contributions.svg"
    parity_svg.write_text("\n".join(parts))
    for svg in (correlation_svg, parity_svg):
        if shutil.which("sips"):
            subprocess.run(["sips", "-s", "format", "png", str(svg), "--out", str(svg.with_suffix(".png"))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            subprocess.run(["sips", "-s", "format", "pdf", str(svg), "--out", str(svg.with_suffix(".pdf"))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="recompute all deterministic outputs")
    args = parser.parse_args()
    packet_path = TASK / "FROZEN_INPUTS.json"
    packet = json.loads(packet_path.read_text())
    tables = TASK / "tables"
    figures = TASK / "figures"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    provenance_existing = TASK / "PROVENANCE.json"
    required_outputs = [
        tables / "input_validation.csv", tables / "run_resolved_correlations.csv", tables / "condition_summary.csv",
        tables / "delta_summary.csv", tables / "parity_summary.csv", tables / "paired_tau100_sensitivity.csv",
        TASK / "REPORT.md", figures / "correlation_and_partial_sum.svg", figures / "parity_contributions.svg",
    ]
    if provenance_existing.exists() and not args.force:
        existing = json.loads(provenance_existing.read_text())
        if (existing.get("analysis_script_sha256") == sha256(pathlib.Path(__file__))
                and existing.get("frozen_input_packet_sha256") == sha256(packet_path)
                and all(path.exists() for path in required_outputs)):
            print("T017 packet already matches the frozen input packet and analysis script; use --force to recompute.")
            return
    curves_by_condition, validation_rows, checks = validate_and_read(packet)
    write_csv(tables / "input_validation.csv", list(validation_rows[0]), validation_rows)
    curves = {condition: [curves_by_condition[condition][run_id] for run_id in packet["run_ids"]] for condition in packet["conditions"]}
    late_start, late_end = packet["late_lag_reporting_window"]
    boot = packet["bootstrap"]
    summaries = {}
    for condition, condition_curves in curves.items():
        summaries[condition] = {
            "C": mean_curve(condition_curves),
            "S": cumulative(mean_curve(condition_curves)),
            "bootstrap": bootstrap_condition(condition_curves, boot["condition_seeds"][condition], boot["replicates"], late_start, late_end),
        }
    differences = {}
    for condition in ("dynamic_tau100", "fast_tau10"):
        difference_curve = [dynamic - frozen for dynamic, frozen in zip(summaries[condition]["C"], summaries["static"]["C"])]
        differences[condition] = {
            "C": difference_curve,
            "S": cumulative(difference_curve),
            "bootstrap": bootstrap_difference(curves[condition], curves["static"], boot["difference_seeds"][f"{condition}_minus_static"], boot["replicates"], paired=False),
        }
    paired = bootstrap_difference(curves["dynamic_tau100"], curves["static"], boot["paired_sensitivity_seed"], boot["replicates"], paired=True)

    run_rows = []
    for condition, condition_curves in curves.items():
        for run_id, curve in zip(packet["run_ids"], condition_curves):
            for lag, (value, partial) in enumerate(zip(curve, cumulative(curve))):
                run_rows.append({"condition": condition, "run_id": run_id, "lag": lag, "parity": "zero" if lag == 0 else "odd" if lag % 2 else "even_nonzero", "velocity_correlation": f"{value:.17g}", "contribution_to_S": f"{value if lag == 0 else 2.0 * value:.17g}", "S_run": f"{partial:.17g}"})
    write_csv(tables / "run_resolved_correlations.csv", list(run_rows[0]), run_rows)

    summary_rows = []
    for condition, summary in summaries.items():
        interval = summary["bootstrap"]
        for lag, value in enumerate(summary["C"]):
            factor = 1.0 if lag == 0 else 2.0
            summary_rows.append({
                "condition": condition, "lag": lag, "parity": "zero" if lag == 0 else "odd" if lag % 2 else "even_nonzero",
                "C_mean": f"{value:.17g}", "C_bootstrap_low": f"{interval['C_low'][lag]:.17g}", "C_bootstrap_high": f"{interval['C_high'][lag]:.17g}",
                "contribution_to_S_mean": f"{factor * value:.17g}", "contribution_bootstrap_low": f"{factor * interval['C_low'][lag]:.17g}", "contribution_bootstrap_high": f"{factor * interval['C_high'][lag]:.17g}",
                "S_mean": f"{summary['S'][lag]:.17g}", "S_bootstrap_low": f"{interval['S_low'][lag]:.17g}", "S_bootstrap_high": f"{interval['S_high'][lag]:.17g}",
                "inference": "primary_independent_run_bootstrap",
            })
    write_csv(tables / "condition_summary.csv", list(summary_rows[0]), summary_rows)

    delta_rows = []
    for condition, summary in differences.items():
        interval = summary["bootstrap"]
        for lag, value in enumerate(summary["C"]):
            factor = 1.0 if lag == 0 else 2.0
            delta_rows.append({
                "dynamic_condition": condition, "reference_condition": "static", "lag": lag, "parity": "zero" if lag == 0 else "odd" if lag % 2 else "even_nonzero",
                "delta_C_mean": f"{value:.17g}", "delta_C_bootstrap_low": f"{interval['C_low'][lag]:.17g}", "delta_C_bootstrap_high": f"{interval['C_high'][lag]:.17g}",
                "delta_contribution_to_S_mean": f"{factor * value:.17g}", "delta_S_mean": f"{summary['S'][lag]:.17g}", "delta_S_bootstrap_low": f"{interval['S_low'][lag]:.17g}", "delta_S_bootstrap_high": f"{interval['S_high'][lag]:.17g}",
                "inference": "primary_independent_condition_bootstrap",
            })
    write_csv(tables / "delta_summary.csv", list(delta_rows[0]), delta_rows)

    parity_rows = []
    for condition, summary in summaries.items():
        components = parity_components(summary["C"], late_start, late_end)
        interval = summary["bootstrap"]
        for component in ("C0", "odd_1_255", "even_2_256"):
            parity_rows.append({"condition": condition, "window": "S_0_256", "component": component, "mean": f"{components[component]:.17g}", "bootstrap_low": f"{interval['component_low'][component]:.17g}", "bootstrap_high": f"{interval['component_high'][component]:.17g}", "inference": "primary_independent_run_bootstrap"})
        for component in ("late_odd_129_255", "late_even_128_256"):
            parity_rows.append({"condition": condition, "window": "observed_lags_128_256", "component": component, "mean": f"{components[component]:.17g}", "bootstrap_low": f"{interval['component_low'][component]:.17g}", "bootstrap_high": f"{interval['component_high'][component]:.17g}", "inference": "primary_independent_run_bootstrap"})
    write_csv(tables / "parity_summary.csv", list(parity_rows[0]), parity_rows)

    paired_rows = []
    tau100_delta = differences["dynamic_tau100"]
    for lag, value in enumerate(tau100_delta["C"]):
        paired_rows.append({"dynamic_condition": "dynamic_tau100", "reference_condition": "static", "lag": lag, "paired_delta_C_mean": f"{value:.17g}", "paired_delta_C_bootstrap_low": f"{paired['C_low'][lag]:.17g}", "paired_delta_C_bootstrap_high": f"{paired['C_high'][lag]:.17g}", "paired_delta_S_mean": f"{tau100_delta['S'][lag]:.17g}", "paired_delta_S_bootstrap_low": f"{paired['S_low'][lag]:.17g}", "paired_delta_S_bootstrap_high": f"{paired['S_high'][lag]:.17g}", "inference": "secondary_paired_common_seed_sensitivity_not_primary"})
    write_csv(tables / "paired_tau100_sensitivity.csv", list(paired_rows[0]), paired_rows)

    write_figures(summaries, differences, parity_rows, packet)
    final_lines = []
    for condition in ("static", "dynamic_tau100", "fast_tau10"):
        summary = summaries[condition]
        interval = summary["bootstrap"]
        late_c = sum(summary["C"][late_start:late_end + 1]) / (late_end - late_start + 1)
        final_lines.append(f"| {condition} | {summary['S'][-1]:.6f} | [{interval['S_low'][-1]:.6f}, {interval['S_high'][-1]:.6f}] | {late_c:.6f} |")
    report = f"""# T017 finite-horizon descriptive correlation packet

## Scope and immutable inputs

This packet uses only the 24 frozen T002 processed per-run correlation curves (three conditions x eight run IDs). The sealed input data commit is `{packet['t002_data_commit']}`; the reviewed correction commit is `{packet['t002_reviewed_correction_commit']}`; the source identifier is `{packet['t002_source_id']}`. `input_validation.csv` records a SHA-256, exact-schema, complete-lag check for every curve. `provenance.json` from T002 is checked for every condition/run and no raw velocity archive is retrieved.

## Definitions and inference frozen before calculation

For each run, `C(k)` is the stored `velocity_correlation`. The exact reported finite partial sum is `S(T) = C(0) + 2 sum_(k=1)^T C(k)`, evaluated only for `0 <= T <= 256`. Odd and nonzero-even contributions use `2 C(k)`. The observed lag interval `{late_start}..{late_end}` was frozen before calculation and is reported as a descriptive finite-lag window only. It is **not** a tail fit, a `k -> infinity` limit, or an asymptotic transport estimate.

The primary 95% uncertainty intervals are `{boot['replicates']}` independently resampled condition-level run-ID bootstrap replicates; differences independently resample their dynamic and static conditions. `paired_tau100_sensitivity.csv` is a distinctly secondary matched-run common-seed sensitivity and is not used for primary inference.

## Finite-horizon summaries

| condition | S(256) mean | primary 95% interval | mean C(k), observed k=128..256 |
|---|---:|---:|---:|
{chr(10).join(final_lines)}

The full lag-resolved values and all parity decompositions are in the CSV tables. The terminal values above are finite-horizon summaries only. They neither establish a long-lag limit nor identify `Q_tr`, a mechanism, a prediction, or `D_infinity`.

## Figure contracts and validation

`figures/correlation_and_partial_sum.svg` asks how the three observed correlation curves, their dynamic-minus-static differences, and their exact finite partial sums vary across all stored lags. Its x axes are lag/horizon `0..256`; y axes are the plotted correlation or partial sum; gray regions mark the predeclared observed `128..256` window. It provides no extrapolation.

`figures/parity_contributions.svg` asks how `C(0)`, odd-lag, and nonzero-even-lag terms contribute exactly to observed `S(256)`. Bars are condition means and whiskers are the primary independently resampled run-ID 95% intervals. This is a parity-resolved accounting of the finite sum, not a mechanism assignment.

The vector SVG files are the authoritative figures. PDF and PNG renderings are generated when the local `sips` renderer accepts the SVG input. The plotting source uses a white background, full frame, serif typography, and no grid, following `docs/figure_style/PLOT_STYLE_GUIDE.md`.

## Limitations

T002 archived raw velocity records are intentionally absent from this checkout, so this packet is reproducible from sealed processed curves rather than a fresh raw-trajectory reconstruction. That is a strengthening reproducibility limitation. The data are at `M=100`, while T010's episode packet is at another scale and is untouched here. No claim is made about a correlation/escape bridge.
"""
    (TASK / "REPORT.md").write_text(report)
    provenance_output = {
        "frozen_input_packet_sha256": sha256(packet_path), "analysis_script_sha256": sha256(pathlib.Path(__file__)),
        "input_checks": checks, "bootstrap": boot, "generated_outputs": ["input_validation.csv", "run_resolved_correlations.csv", "condition_summary.csv", "delta_summary.csv", "parity_summary.csv", "paired_tau100_sensitivity.csv", "REPORT.md", "figures/correlation_and_partial_sum.svg", "figures/parity_contributions.svg"],
        "scope_limit": "Descriptive finite-horizon processed-curve calculation only; no Q_tr, mechanism, prediction, or D_infinity inference.",
    }
    (TASK / "PROVENANCE.json").write_text(json.dumps(provenance_output, indent=2, sort_keys=True) + "\n")
    print("T017 packet written from frozen processed T002 inputs.")


if __name__ == "__main__":
    main()
