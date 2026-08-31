"""Reproducible V1--V6 diagnostic figures for the T001 validation."""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def _style() -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "legend.frameon": False,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.linewidth": 1.6,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.width": 1.0,
        "ytick.major.width": 1.0,
    })


def _finish(fig: plt.Figure, output_dir: Path, name: str) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_dir / f"{name}.png", dpi=600, facecolor="white")
    fig.savefig(output_dir / f"{name}.pdf", facecolor="white")
    plt.close(fig)


def parity_figure(result: dict, output_dir: Path) -> None:
    _style()
    time = np.arange(len(result["direct_msd"]))
    fig, axis = plt.subplots(figsize=(6.2, 4.4))
    axis.plot(time, result["direct_msd"], "o", ms=4, color="#1f4e79", label="direct MSD")
    axis.plot(time, result["spectral_msd"], "-", lw=1.8, color="#c44e52", label="spectral MSD")
    axis.plot(time, result["parity_direct"], "s-", ms=3, lw=1.4, color="#55a868", label="adjacent-time average")
    axis.axhline(2 * result["mode_weights"].Rpi2, color="#333333", ls="--", lw=1.5, label=r"$2R_{\pi,C}^2$")
    axis.set(xlabel=r"step $t$", ylabel=r"$m_C(t)$", xlim=(-0.25, time[-1] + 0.25))
    axis.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8.5)
    _finish(fig, output_dir, "V1_canonical_parity_check")


def msd_figure(result: dict, output_dir: Path) -> None:
    _style()
    time = np.arange(len(result["direct_msd"]))
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.1))
    left, right = axes
    left.plot(time, result["direct_msd"], "o", ms=3.5, color="#1f4e79", label="direct")
    left.plot(time, result["spectral_msd"], "-", lw=1.8, color="#c44e52", label="spectral")
    left.plot(time, result["gk_msd"], "--", lw=1.6, color="#55a868", label="Green--Kubo")
    left.set(xlabel=r"step $t$", ylabel=r"$m_C(t)$")
    left.legend(fontsize=8)
    residual = np.maximum(np.abs(result["direct_msd"] - result["spectral_msd"]), 1e-18)
    residual_gk = np.maximum(np.abs(result["direct_msd"] - result["gk_msd"]), 1e-18)
    right.semilogy(time, residual, "o-", ms=3, lw=1.2, color="#c44e52", label="direct--spectral")
    right.semilogy(time, residual_gk, "s--", ms=3, lw=1.2, color="#55a868", label="direct--GK")
    right.set(xlabel=r"step $t$", ylabel="absolute residual")
    right.legend(fontsize=8)
    _finish(fig, output_dir, "V2_irregular_cluster_msd")


def correlation_figure(result: dict, output_dir: Path) -> None:
    _style()
    lag = np.arange(1, len(result["correlation"]))
    fig, axis = plt.subplots(figsize=(6.2, 4.4))
    axis.plot(lag, result["correlation_from_msd"], "o", ms=3.5, color="#1f4e79", label="MSD second difference")
    axis.plot(lag, result["correlation"][1:], "-", lw=1.8, color="#c44e52", label="spectral correlation")
    axis.axhline(0.0, color="#555555", lw=0.8)
    axis.set(xlabel=r"lag $\ell$", ylabel=r"$C_C(\ell)$")
    axis.legend(fontsize=9)
    _finish(fig, output_dir, "V3_step_correlation")


def cancellation_figure(result: dict, output_dir: Path) -> None:
    _style()
    time = np.arange(len(result["slope_direct"]))
    fig, axis = plt.subplots(figsize=(6.2, 4.4))
    axis.plot(time, result["slope_direct"], "o", ms=3.5, color="#1f4e79", label=r"$m(n+1)-m(n)$")
    axis.plot(time, result["slope_cumulative"], "-", lw=1.8, color="#c44e52", label=r"$C(0)+2\sum_{\ell=1}^{n}C(\ell)$")
    axis.plot(time, result["slope_spectral"], "--", lw=1.5, color="#55a868", label="spectral slope")
    axis.axhline(0.0, color="#555555", lw=0.8)
    axis.set(xlabel=r"step $n$", ylabel="uncompensated correlation")
    axis.legend(fontsize=8)
    _finish(fig, output_dir, "V4_correlation_cancellation")


def abel_figure(results: Sequence[dict], output_dir: Path) -> None:
    _style()
    z = np.asarray([0.9, 0.95, 0.98, 0.99, 0.995, 0.999])
    fig, axis = plt.subplots(figsize=(6.2, 4.4))
    for result in results:
        y = [result["abel_values"][str(value)] for value in z]
        axis.plot(1.0 - z, y, "o-", ms=3.5, lw=1.4, label=result["cluster_id"])
    axis.axhline(0.0, color="#555555", lw=0.8)
    axis.set_xscale("log")
    axis.set(xlabel=r"$1-z$", ylabel=r"$S(z)$")
    axis.legend(fontsize=7)
    _finish(fig, output_dir, "V5_abel_test")


def batch_error_figure(rows: Sequence[dict], output_dir: Path) -> None:
    _style()
    size = np.asarray([row["size"] for row in rows])
    msd = np.maximum(np.asarray([row["msd_error"] for row in rows]), 1e-18)
    gk = np.maximum(np.asarray([row["gk_error"] for row in rows]), 1e-18)
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.1), sharex=True)
    axes[0].semilogy(size, msd, "o", ms=3.5, color="#c44e52")
    axes[0].set(xlabel=r"cluster size $s$", ylabel="max MSD spectral error")
    axes[1].semilogy(size, gk, "o", ms=3.5, color="#55a868")
    axes[1].set(xlabel=r"cluster size $s$", ylabel="max Green--Kubo error")
    _finish(fig, output_dir, "V6_batch_validation_errors")
