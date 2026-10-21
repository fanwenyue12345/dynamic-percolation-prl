#!/usr/bin/env python3
"""Plot measured x/y directional self van Hove functions.

The program reads the real directional statistics directly. It does not
use a radial projection, isotropic averaging, smoothing, or tail extension.
Zero-count bins are represented as gaps instead of being connected across.
"""

from pathlib import Path

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
TABLE_DIR = BASE_DIR / "tables"
PLOT_DIR = BASE_DIR / "plots"

SIZES = [200, 300, 500]
P = 0.50

SELECTED_T = [45, 304, 2043, 13738, 92367, 621015, 4175335, 28072140]
AVERAGED_T = [
    45, 304, 2043, 13738, 92367,
    621015, 4175335, 14873520, 28072140, 52983254,
]
Y_MIN = 1e-8
FIG_DPI = 600
LINE_WIDTH = 1.8
FIGSIZE_SINGLE = (12 / 2.54, 9 / 2.54)
FIGSIZE_XY = (24 / 2.54, 9 / 2.54)
FIGSIZE_AVERAGE = (12 / 2.54, 9 / 2.54)

COLS = [
    "lag_time", "bin_center", "bin_edge_lo", "bin_edge_hi",
    "raw_count", "prob_mass", "shell_area", "gs_per_site",
    "cumulative_prob", "n_origins", "msd_direct", "msd_from_gs",
]

GRADIENT = mcolors.LinearSegmentedColormap.from_list(
    "bwr_grad", ["#2D4FA0", "#3A9ABA", "#5BBE8A", "#F0C040", "#E05A20", "#B81C1C"])

PUB_STYLE = {
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10,
    "axes.labelsize": 13,
    "axes.labelweight": "bold",
    "axes.linewidth": 0.7,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "legend.fontsize": 7,
    "lines.linewidth": LINE_WIDTH,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}


def read_direction(path):
    """Read one measured directional statistics table."""
    return pd.read_csv(path, sep=r"\s+", comment="#", names=COLS)


def scientific_time_label(lag_time):
    """Format a lag time as compact scientific notation for the legend."""
    mantissa_text, exponent_text = f"{lag_time:.2e}".split("e")
    mantissa = mantissa_text.rstrip("0").rstrip(".")
    exponent = int(exponent_text)
    return rf"$t={mantissa}\times10^{{{exponent}}}$"


def time_colors(n_lags):
    """Return the shared time-color sequence for G_s plots."""
    return [GRADIENT(v) for v in np.linspace(0.0, 1.0, max(n_lags, 2))][:n_lags]


def select_available_times(df_x, df_y):
    """Keep requested lag times available in both directions."""
    common = set(df_x["lag_time"].unique()) & set(df_y["lag_time"].unique())
    return [lag for lag in SELECTED_T if lag in common]


def average_directions(df_x, df_y, selected):
    """Pointwise-average x/y statistics after validating bin alignment."""
    selected = list(selected)
    selected_x = (
        df_x[df_x["lag_time"].isin(selected)]
        .sort_values(["lag_time", "bin_center"])
        .reset_index(drop=True)
    )
    selected_y = (
        df_y[df_y["lag_time"].isin(selected)]
        .sort_values(["lag_time", "bin_center"])
        .reset_index(drop=True)
    )

    missing_x = sorted(set(selected) - set(selected_x["lag_time"].unique()))
    missing_y = sorted(set(selected) - set(selected_y["lag_time"].unique()))
    if missing_x or missing_y:
        raise ValueError(
            f"Requested lag times are missing: x={missing_x}, y={missing_y}"
        )

    geometry = [
        "lag_time", "bin_center", "bin_edge_lo", "bin_edge_hi", "shell_area"
    ]
    if len(selected_x) != len(selected_y) or not selected_x[geometry].equals(
        selected_y[geometry]
    ):
        raise ValueError("x/y directional tables have mismatched bin geometry")

    averaged = selected_x[geometry].copy()
    averaged["gs_per_site"] = 0.5 * (
        selected_x["gs_per_site"].to_numpy(dtype=float)
        + selected_y["gs_per_site"].to_numpy(dtype=float)
    )
    return averaged


def style_axes(ax, direction, size):
    """Apply common signed-linear-x/log-y styling."""
    ax.set_xlim(-size, size)
    ax.set_ylim(bottom=Y_MIN, top=1.0)
    ax.set_xlabel(rf"$\Delta {direction}$")
    ax.set_ylabel(rf"$G_s^{{{direction}}}(\Delta {direction},t)$")
    ax.grid(False)
    ax.minorticks_on()
    ax.tick_params(which="both", direction="out",
                   left=True, bottom=True, top=False, right=False,
                   width=0.65)
    ax.tick_params(which="major", length=3.2)
    ax.tick_params(which="minor", length=1.8)
    ax.tick_params(axis="x", which="minor", length=0)


def plot_direction(ax, df, direction, size, selected, colors, show_legend=True):
    """Plot unmodified measured values; zeros remain visible as gaps."""
    time_handles = []
    for color, lag_time in zip(colors, selected):
        sub = df[df["lag_time"] == lag_time].sort_values("bin_center")
        coordinate = sub["bin_center"].to_numpy(dtype=float)
        gs = sub["gs_per_site"].to_numpy(dtype=float)
        shell_area = sub["shell_area"].to_numpy(dtype=float)
        measured = np.where((gs > 0) & (shell_area > 0), gs, np.nan)
        line, = ax.semilogy(
            coordinate,
            measured,
            color=color,
            solid_capstyle="round",
            label=scientific_time_label(lag_time),
        )
        time_handles.append(line)

    style_axes(ax, direction, size)
    if show_legend:
        ax.legend(
            handles=time_handles,
            ncol=2,
            loc="upper right",
            frameon=False,
            handlelength=1.7,
            columnspacing=0.8,
            labelspacing=0.25,
            borderaxespad=0.3,
        )


def save_single(df, direction, size, selected, colors):
    """Save one full-size figure for a measured direction."""
    with plt.rc_context(PUB_STYLE):
        fig, ax = plt.subplots(figsize=FIGSIZE_SINGLE)
        plot_direction(ax, df, direction, size, selected, colors)
        fig.tight_layout(pad=0.35)
        stem = PLOT_DIR / f"real_Gs_{direction}_L{size}_p{P:.2f}"
        fig.savefig(f"{stem}.png", dpi=FIG_DPI, bbox_inches="tight",
                    facecolor="white")
        fig.savefig(f"{stem}.pdf", bbox_inches="tight", facecolor="white")
        plt.close(fig)
    return stem


def save_xy(df_x, df_y, size, selected, colors):
    """Save a two-panel x/y comparison using the same colors and scales."""
    with plt.rc_context(PUB_STYLE):
        fig, axes = plt.subplots(1, 2, figsize=FIGSIZE_XY, sharex=True, sharey=True)
        plot_direction(axes[0], df_x, "x", size, selected, colors, show_legend=False)
        plot_direction(axes[1], df_y, "y", size, selected, colors, show_legend=False)
        axes[1].set_ylabel("")

        time_handles = [
            Line2D(
                [0], [0], color=color, lw=LINE_WIDTH,
                label=scientific_time_label(lag),
            )
            for color, lag in zip(colors, selected)
        ]
        fig.legend(
            handles=time_handles,
            ncol=5,
            loc="upper center",
            bbox_to_anchor=(0.5, 1.03),
            frameon=False,
            handlelength=1.7,
            columnspacing=0.8,
            labelspacing=0.25,
        )
        fig.tight_layout(pad=0.35, rect=(0, 0, 1, 0.90))
        stem = PLOT_DIR / f"real_Gs_xy_L{size}_p{P:.2f}"
        fig.savefig(f"{stem}.png", dpi=FIG_DPI, bbox_inches="tight",
                    facecolor="white")
        fig.savefig(f"{stem}.pdf", bbox_inches="tight", facecolor="white")
        plt.close(fig)
    return stem


def save_direction_average(df_x, df_y, size, selected, colors):
    """Save one x/y-direction-averaged figure with its legend below."""
    averaged = average_directions(df_x, df_y, selected)
    with plt.rc_context(PUB_STYLE):
        fig, ax = plt.subplots(figsize=FIGSIZE_AVERAGE)
        time_handles = []
        for color, lag_time in zip(colors, selected):
            sub = averaged[averaged["lag_time"] == lag_time].sort_values(
                "bin_center"
            )
            coordinate = sub["bin_center"].to_numpy(dtype=float)
            gs = sub["gs_per_site"].to_numpy(dtype=float)
            shell_area = sub["shell_area"].to_numpy(dtype=float)
            measured = np.where((gs > 0) & (shell_area > 0), gs, np.nan)
            line, = ax.semilogy(
                coordinate,
                measured,
                color=color,
                solid_capstyle="round",
                label=scientific_time_label(lag_time),
            )
            time_handles.append(line)

        ax.set_xlim(-size, size)
        ax.set_ylim(bottom=Y_MIN, top=1.0)
        ax.set_xlabel(r"$\Delta x$")
        ax.set_ylabel(r"$G_{\mathrm{s}}(\Delta x,t)$")
        ax.grid(False)
        ax.minorticks_on()
        ax.tick_params(which="both", direction="out",
                       left=True, bottom=True, top=False, right=False,
                       width=0.65)
        ax.tick_params(which="major", length=3.2)
        ax.tick_params(which="minor", length=1.8)
        ax.tick_params(axis="x", which="minor", length=0)

        ax.legend(
            handles=time_handles,
            ncol=2,
            loc="upper right",
            frameon=False,
            handlelength=1.7,
            columnspacing=0.8,
            labelspacing=0.25,
            borderaxespad=0.3,
        )

        fig.tight_layout(pad=0.35)
        stem = PLOT_DIR / f"real_Gs_avg_L{size}_p{P:.2f}"
        fig.savefig(f"{stem}.png", dpi=FIG_DPI, bbox_inches="tight",
                    facecolor="white")
        fig.savefig(f"{stem}.pdf", bbox_inches="tight", facecolor="white")
        plt.close(fig)
    return stem


def main():
    PLOT_DIR.mkdir(parents=True, exist_ok=True)
    for size in SIZES:
        stem = f"ref-sweepLP-L{size}-p{P:.2f}"
        df_x = read_direction(TABLE_DIR / f"{stem}.Gs_x_stats.txt")
        df_y = read_direction(TABLE_DIR / f"{stem}.Gs_y_stats.txt")
        selected = select_available_times(df_x, df_y)
        if not selected:
            raise RuntimeError(f"No requested lag times are available for L={size}")

        colors = time_colors(len(selected))
        x_stem = save_single(df_x, "x", size, selected, colors)
        y_stem = save_single(df_y, "y", size, selected, colors)
        xy_stem = save_xy(df_x, df_y, size, selected, colors)
        output_stems = [x_stem, y_stem, xy_stem]

        if size == 200:
            common = set(df_x["lag_time"].unique()) & set(
                df_y["lag_time"].unique()
            )
            missing = [lag for lag in AVERAGED_T if lag not in common]
            if missing:
                raise RuntimeError(
                    f"Requested direction-average lag times are missing: {missing}"
                )
            averaged_colors = time_colors(len(AVERAGED_T))
            averaged_stem = save_direction_average(
                df_x, df_y, size, AVERAGED_T, averaged_colors
            )
            output_stems.append(averaged_stem)

        print(f"L={size}, plotted measured lag times:", selected)
        for output_stem in output_stems:
            print(f"Saved: {output_stem}.png")
            print(f"Saved: {output_stem}.pdf")


if __name__ == "__main__":
    main()
