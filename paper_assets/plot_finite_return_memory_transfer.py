#!/usr/bin/env python3
"""Render the single manuscript evidence figure from frozen T017/T019 tables.

No numerical fit, extrapolation, or inference is performed here. The script
only renders values sealed in the T017 finite-horizon correlation summary and
the T019 held-out MSD-transfer table. Their reports record T002 provenance.
"""

from __future__ import annotations

import csv
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T017 = ROOT / "experiments/T017_dynamic_return_memory_transfer/tables/condition_summary.csv"
T019 = ROOT / "experiments/T019_finite_time_msd_transfer/tables/heldout_msd_curve.csv"
OUTPUT_SVG = ROOT / "paper_assets/finite_return_memory_transfer.svg"
OUTPUT_PDF = ROOT / "paper_assets/finite_return_memory_transfer.pdf"
OUTPUT_PNG = ROOT / "paper_assets/finite_return_memory_transfer.png"
COLORS = {"static": "#222222", "dynamic_tau100": "#c64e36", "fast_tau10": "#2775a8"}
LABELS = {"static": "frozen", "dynamic_tau100": "tau_bond = 100", "fast_tau10": "tau_bond = 10"}


def read_t017() -> dict[str, dict[str, list[float]]]:
    curves: dict[str, dict[str, list[float]]] = {}
    fields = ("lag", "C_mean", "C_bootstrap_low", "C_bootstrap_high", "S_mean", "S_bootstrap_low", "S_bootstrap_high")
    with T017.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            data = curves.setdefault(row["condition"], {field: [] for field in fields})
            for field in fields:
                data[field].append(float(row[field]))
    return curves


def read_t019() -> dict[str, list[float]]:
    fields = ("horizon", "direct_stationary_msd_mean", "direct_stationary_msd_run_sem", "predicted_msd_mean")
    data = {field: [] for field in fields}
    with T019.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for field in fields:
                data[field].append(float(row[field]))
    return data


def esc(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def panel_transform(left, top, width, height, xmin, xmax, ymin, ymax):
    return lambda x, y: (left + width * (x - xmin) / (xmax - xmin), top + height * (ymax - y) / (ymax - ymin))


def points(transform, xs, ys) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in (transform(xv, yv) for xv, yv in zip(xs, ys)))


def band(transform, xs, low, high) -> str:
    forward = [transform(xv, yv) for xv, yv in zip(xs, high)]
    backward = [transform(xv, yv) for xv, yv in zip(reversed(xs), reversed(low))]
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in forward + backward)


def svg_text(x, y, value, size, anchor="start", weight="normal", fill="#111") -> str:
    return f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{fill}">{esc(value)}</text>'


def axes(parts, left, top, width, height, title, xlabel, ylabel, ymin, ymax, y_ticks):
    transform = panel_transform(left, top, width, height, 0, 256, ymin, ymax)
    parts.append(f'<rect x="{left}" y="{top}" width="{width}" height="{height}" fill="none" stroke="#111" stroke-width="2.4"/>')
    parts.append(svg_text(left + width / 2, top - 18, title, 23, "middle", "bold"))
    for tick in (0, 64, 128, 192, 256):
        x, y = transform(tick, ymin)
        parts.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x:.2f}" y2="{y + 8:.2f}" stroke="#111" stroke-width="1.6"/>')
        parts.append(svg_text(x, y + 30, str(tick), 18, "middle"))
    for tick in y_ticks:
        x, y = transform(0, tick)
        parts.append(f'<line x1="{x - 8:.2f}" y1="{y:.2f}" x2="{x:.2f}" y2="{y:.2f}" stroke="#111" stroke-width="1.6"/>')
        parts.append(svg_text(x - 14, y + 6, f"{tick:g}", 18, "end"))
    parts.append(svg_text(left + width / 2, top + height + 58, xlabel, 21, "middle", "bold"))
    parts.append(f'<text x="{left - 58:.2f}" y="{top + height / 2:.2f}" text-anchor="middle" font-size="21" font-weight="bold" transform="rotate(-90 {left - 58:.2f} {top + height / 2:.2f})">{esc(ylabel)}</text>')
    return transform


def main() -> None:
    correlation, msd = read_t017(), read_t019()
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="570" viewBox="0 0 1800 570">', '<rect width="1800" height="570" fill="white"/>', '<style>text { font-family: Times New Roman, Times, STIXGeneral, serif; }</style>']
    transforms = [
        axes(parts, 115, 70, 430, 350, "(a) Return correlation", "lag k", "C(k)", -0.52, 1.01, [-0.5, 0, 0.5, 1.0]),
        axes(parts, 685, 70, 430, 350, "(b) Finite correlation budget", "horizon T", "S(T)", -0.27, 0.99, [-0.25, 0, 0.25, 0.5, 0.75]),
        axes(parts, 1255, 70, 430, 350, "(c) Held-out MSD transfer", "observed horizon s", "MSD(s)", 0, 112, [0, 25, 50, 75, 100]),
    ]
    for condition in ("static", "dynamic_tau100", "fast_tau10"):
        data = correlation[condition]
        for transform, mean, low, high in ((transforms[0], data["C_mean"], data["C_bootstrap_low"], data["C_bootstrap_high"]), (transforms[1], data["S_mean"], data["S_bootstrap_low"], data["S_bootstrap_high"])):
            parts.append(f'<polygon points="{band(transform, data["lag"], low, high)}" fill="{COLORS[condition]}" opacity="0.13"/>')
            parts.append(f'<polyline points="{points(transform, data["lag"], mean)}" fill="none" stroke="{COLORS[condition]}" stroke-width="2.4"/>')
    for index, condition in enumerate(("static", "dynamic_tau100", "fast_tau10")):
        x, y = 358, 105 + index * 25
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x + 30}" y2="{y}" stroke="{COLORS[condition]}" stroke-width="3.0"/>')
        parts.append(svg_text(x + 38, y + 6, LABELS[condition], 16))
    direct, sem, horizon = msd["direct_stationary_msd_mean"], msd["direct_stationary_msd_run_sem"], msd["horizon"]
    parts.append(f'<polygon points="{band(transforms[2], horizon, [v-e for v, e in zip(direct, sem)], [v+e for v, e in zip(direct, sem)])}" fill="#b23a48" opacity="0.15"/>')
    parts.append(f'<polyline points="{points(transforms[2], horizon, direct)}" fill="none" stroke="#b23a48" stroke-width="3.0"/>')
    parts.append(f'<polyline points="{points(transforms[2], horizon, msd["predicted_msd_mean"])}" fill="none" stroke="#355c9a" stroke-width="2.8" stroke-dasharray="11,6"/>')
    parts.append('<line x1="1280" y1="108" x2="1312" y2="108" stroke="#b23a48" stroke-width="3.0"/>')
    parts.append(svg_text(1321, 114, "stored direct MSD", 16, fill="#b23a48"))
    parts.append('<line x1="1280" y1="133" x2="1312" y2="133" stroke="#355c9a" stroke-width="2.8" stroke-dasharray="11,6"/>')
    parts.append(svg_text(1321, 139, "frozen candidate", 16, fill="#355c9a"))
    parts.append(svg_text(1665, 368, "held-out C(k): R² = 0.939562", 16, "end"))
    parts.append(svg_text(1665, 392, "held-out MSD: R² = 0.289224", 16, "end"))
    parts.append('</svg>')
    OUTPUT_SVG.write_text("\n".join(parts) + "\n", encoding="utf-8")
    for target, kind in ((OUTPUT_PDF, "pdf"), (OUTPUT_PNG, "png")):
        subprocess.run(["sips", "-s", "format", kind, str(OUTPUT_SVG), "--out", str(target)], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
