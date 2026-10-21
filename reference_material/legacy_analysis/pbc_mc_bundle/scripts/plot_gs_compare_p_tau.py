#!/usr/bin/env python3
"""Compare van Hove G_s(r,t) across p and tau at three matched lag times.

Reads the already-aggregated ``*.Gs_stats.txt`` tables (v2 lattice norm) and,
for three matched lag times (small / medium / large t), overlays two datasets
that differ in a single control parameter:

    A : p=0.380 fixed, tau=300 (solid) vs tau=30000 (dashed)
    B : p=0.500 fixed, tau=300 (solid) vs tau=30000 (dashed)
    C : tau=300 fixed, p=0.380 (solid) vs p=0.500 (dashed)
    D : tau=30000 fixed, p=0.380 (solid) vs p=0.500 (dashed)

Within each figure the three lag times are distinguished by colour and the two
datasets by line style, so the effect of changing tau (at fixed p) or p (at
fixed tau) is directly visible.  The per-curve display processing (coarse
re-binning to suppress the sublattice parity comb + log-space smoothing) reuses
the exact helpers from ``aggregate_plot_gs_localmc_pbc.py`` so the curves match
the original loglog plots.

Example
-------
python plot_gs_compare_p_tau.py \
  --tables-dir outputs_dynamic_mu_moredata/post_gs_localmc_pbc/tables \
  --outdir outputs_dynamic_mu_moredata/post_gs_localmc_pbc/plots/compare
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np

# Reuse the aggregation module's display pipeline and reference styling.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate_plot_gs_localmc_pbc import (  # noqa: E402
    FIG_DPI,
    FIGSIZE_GS,
    GRADIENT,
    PUB_STYLE,
    Y_MIN,
    _clean_curve,
    _display_curve,
    scientific_time_label,
)

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

# Three matched lag times: small / medium / large t.
TARGET_LAGS = (1326, 91030, 22229963)
CLEAN_WINDOW = 3
XCUT = 0.0

# One font size larger than the aggregate default (PUB_STYLE legend.fontsize=7).
LEGEND_FONTSIZE = 9

# Colours for the three lag times (cool -> warm), sampled from the shared map.
LAG_COLORS = [GRADIENT(v) for v in (0.0, 0.5, 1.0)]


def stats_path(tables_dir: Path, p: float, tau: int) -> Path:
    return tables_dir / (
        f"Gs_localmc_pbc_M200_p{p:.3f}_modetau{tau}_tau{tau}_gamma1.Gs_stats.txt"
    )


def read_stats(path: Path) -> Dict[int, dict]:
    """Return {lag_time: {edges_lo, edges_hi, centers, prob_mass}} from a table."""
    if not path.exists():
        raise SystemExit(f"missing stats table: {path}")
    data = np.loadtxt(path, comments="#")
    if data.ndim != 2 or data.shape[1] < 7:
        raise SystemExit(f"unexpected table shape in {path}: {data.shape}")
    lag_times = data[:, 0].astype(np.int64)
    curves: Dict[int, dict] = {}
    for lag in np.unique(lag_times):
        rows = data[lag_times == lag]
        curves[int(lag)] = {
            "centers": rows[:, 1],
            "edges_lo": rows[:, 2],
            "edges_hi": rows[:, 3],
            "prob_mass": rows[:, 4],
        }
    return curves


def nearest_lag(available: Sequence[int], target: int) -> int:
    return min(available, key=lambda x: abs(x - target))


def display_curve_for_lag(curves: Dict[int, dict], lag: int) -> Tuple[np.ndarray, np.ndarray]:
    d = curves[lag]
    edges = np.r_[d["edges_lo"][0], d["edges_hi"]]
    r, g = _display_curve(d["centers"], d["prob_mass"], edges, XCUT)
    r, g = _clean_curve(r, g, CLEAN_WINDOW, XCUT)
    return r, g


def plot_comparison(
    solid: Dict[int, dict],
    dashed: Dict[int, dict],
    solid_label: str,
    dashed_label: str,
    fixed_label: str,
    output_path: Path,
    static: Dict[int, dict] | None = None,
    static_label: str = r"static",
) -> None:
    """Overlay two datasets (solid vs dashed) at three matched lag times.

    When ``static`` is given (the tau=0 frozen lattice), its three matched
    curves are drawn as sparse star markers in the same per-lag colour.
    """
    solid_lags = [nearest_lag(list(solid), t) for t in TARGET_LAGS]
    dashed_lags = [nearest_lag(list(dashed), t) for t in TARGET_LAGS]
    static_lags = ([nearest_lag(list(static), t) for t in TARGET_LAGS]
                   if static is not None else None)

    with plt.rc_context(PUB_STYLE):
        fig, ax = plt.subplots(figsize=FIGSIZE_GS)
        for color, s_lag, d_lag in zip(LAG_COLORS, solid_lags, dashed_lags):
            rs, gs = display_curve_for_lag(solid, s_lag)
            if len(rs) > 1:
                ax.loglog(rs, gs, color=color, linestyle="-",
                          solid_capstyle="round")
            rd, gd = display_curve_for_lag(dashed, d_lag)
            if len(rd) > 1:
                ax.loglog(rd, gd, color=color, linestyle="--",
                          dash_capstyle="round")

        if static_lags is not None:
            for color, st_lag in zip(LAG_COLORS, static_lags):
                rt, gt = display_curve_for_lag(static, st_lag)
                if len(rt) > 1:
                    ax.loglog(rt, gt, color=color, linestyle=":",
                              linewidth=1.0,
                              marker="*", markersize=7, markevery=0.03,
                              markerfacecolor=color, markeredgecolor="white",
                              markeredgewidth=0.4, zorder=5)

        ax.set_xlim(left=0.5)
        ax.set_ylim(bottom=Y_MIN)
        ax.set_xlabel(r"$r$")
        ax.set_ylabel(r"$G_{\mathrm{s}}(r,t)$")
        ax.grid(False)
        ax.minorticks_on()
        ax.tick_params(which="both", direction="out",
                       left=True, bottom=True, top=False, right=False)

        color_handles = [
            Line2D([0], [0], color=color, linestyle="-",
                   label=scientific_time_label(lag))
            for color, lag in zip(LAG_COLORS, solid_lags)
        ]
        style_handles = [
            Line2D([0], [0], color="0.25", linestyle="-", label=solid_label),
            Line2D([0], [0], color="0.25", linestyle="--", label=dashed_label),
        ]
        if static_lags is not None:
            style_handles.append(
                Line2D([0], [0], color="0.25", linestyle=":", linewidth=1.0,
                       marker="*", markersize=8, markerfacecolor="0.25",
                       markeredgecolor="white", markeredgewidth=0.4,
                       label=static_label))
        first = ax.legend(handles=color_handles, loc="upper right",
                          title=fixed_label, frameon=False, handlelength=2.0,
                          labelspacing=0.3, borderaxespad=0.4,
                          fontsize=LEGEND_FONTSIZE,
                          title_fontsize=LEGEND_FONTSIZE)
        ax.add_artist(first)
        ax.legend(handles=style_handles, loc="lower left", frameon=False,
                  handlelength=2.4, labelspacing=0.3, borderaxespad=0.4,
                  numpoints=1, fontsize=LEGEND_FONTSIZE)

        fig.tight_layout(pad=0.35)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        for target in _output_targets(output_path):
            fig.savefig(target, dpi=FIG_DPI, bbox_inches="tight",
                        facecolor="white")
        plt.close(fig)


def _output_targets(output: Path) -> Sequence[Path]:
    if output.suffix.lower() == ".png":
        return [output]
    return [output, output.with_suffix(".png")]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare G_s(r,t) across p and tau at three matched t.")
    parser.add_argument(
        "--tables-dir",
        type=Path,
        default=Path("outputs_dynamic_mu_moredata/post_gs_localmc_pbc/tables"),
    )
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path("outputs_dynamic_mu_moredata/post_gs_localmc_pbc/plots/compare"),
    )
    parser.add_argument("--ps", type=float, nargs=2, default=[0.380, 0.500])
    parser.add_argument("--taus", type=int, nargs=2, default=[300, 30000])
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    p1, p2 = args.ps
    t1, t2 = args.taus

    tables: Dict[Tuple[float, int], Dict[int, dict]] = {}
    for p in (p1, p2):
        for tau in (t1, t2):
            tables[(p, tau)] = read_stats(stats_path(args.tables_dir, p, tau))

    # tau=0 static reference (fixed lattice) for the fixed-p figures.
    for p in (p1, p2):
        tables[(p, 0)] = read_stats(stats_path(args.tables_dir, p, 0))

    # A/B: fixed p, tau1 (solid) vs tau2 (dashed), with tau=0 static markers.
    for p in (p1, p2):
        plot_comparison(
            tables[(p, t1)], tables[(p, t2)],
            rf"$\tau={t1}$", rf"$\tau={t2}$",
            rf"$p={p:.2f}$",
            args.outdir / f"gs_compare_p{p:.3f}_tau{t1}_vs_tau{t2}.pdf",
            static=tables[(p, 0)],
        )
    # C/D: fixed tau, p1 (solid) vs p2 (dashed).
    for tau in (t1, t2):
        plot_comparison(
            tables[(p1, tau)], tables[(p2, tau)],
            rf"$p={p1:.2f}$", rf"$p={p2:.2f}$",
            rf"$\tau={tau}$",
            args.outdir / f"gs_compare_tau{tau}_p{p1:.3f}_vs_p{p2:.3f}.pdf",
        )

    print(f"wrote 4 comparison figures to {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
