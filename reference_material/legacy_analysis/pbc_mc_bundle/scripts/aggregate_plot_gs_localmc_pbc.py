#!/usr/bin/env python3
"""
aggregate_plot_gs_localmc_pbc.py   (v2 per-site lattice normalization)

聚合 localmc_pbc_cpp 输出的 G_s(r,t) 单 run 文件，对多个 run 加权平均，
然后用 v2 格点计数归一化（与 aggregate_plot_gs_pbc_v2.py 相同标准），
输出统计表格和对比图。

输入目录: outputs_dynamic_mu/gs_all_localmc_pbc/
输入文件: Gs_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1_run01.txt
          ...
          Gs_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1_run20.txt

输入文件格式（C++ 写出）:
  # 2D self-part van Hove G_s(r,t) -- ...
  # M=..., p=..., ...
  # N_PARTICLES=..., MAX_TIME=...
  # lag_time=1000  binning=log  rmin=0.5  rmax=...  n_bins=...  n_valid=5
  #   norm=0.999...  MSD_direct=1.23e+02  MSD_Gs=1.23e+02
  1.234567890e+00 5.678901234567e-04
  ...
  # lag_time=5000  ...
  ...

C++ 归一化方式（当前版本）:
  Gs_cpp = counts / (n_valid * N_PARTICLES * shell_lattice)
  其中 shell_lattice = 落在该 bin 内的整数 (dx,dy) 格点数（rmax>1500 时退回连续环面积）。
  header 里写 normalization=per_site_lattice 标记。
  旧文件（无该标记）用 shell_continuous = π * (r_hi² - r_lo²) 归一化，本脚本按标记区分。

本脚本:
  1) 用每个 lag 的精确 bin 元数据 + header 的 normalization 标记反推
     prob_mass = Gs_cpp * shell_used (≈ count/n_valid/N)
  2) 跨 run 以 n_valid 加权平均：prob_mass_avg = Σ(pm * n_valid) / Σ(n_valid)
  3) 用格点壳层计数重归一化：Gs_v2 = prob_mass_avg / lattice_shell_area
     （旧文件缺元数据时回退到 center 重建，并给出 RuntimeWarning）

输出:
  post_gs_localmc_pbc/
        tables/  -- Gs_summary.txt, and optional Gs_stats.txt with --write-stats
        plots/   -- _gs_loglog.png, and optional _gs_loglog.pdf with --write-pdf

用法:
    python aggregate_plot_gs_localmc_pbc.py "outputs_dynamic_mu/gs_all_localmc_pbc/Gs_localmc_pbc_M*_p*.txt" --outdir post_gs_localmc_pbc --cleanup
"""

from __future__ import annotations

import argparse
import glob
import math
import os
import re
import warnings
from collections import defaultdict
from typing import Dict, List, Optional, Tuple

import matplotlib
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

matplotlib.use("Agg")

BOUNDARY_LABEL  = "PBC"
DEFAULT_PATTERN = "outputs_dynamic_mu/gs_all_localmc_pbc/Gs_localmc_pbc_M*_p*.txt"

PI = math.pi

# rmax 阈値：超过此値改用连续壳层面积（避免格点计数网格过大）
LATTICE_RMAX_THRESHOLD = 1500.0

# 显示用最小径向 bin 宽度（格距单位）。存储的直方图在小 r 处比格距更细，
# 会分辨出单个格壳，叠加固定宇称（dx+dy 奇偶）导致满/空交替的锯齿梳。
# 绘图前把细 bin 合并到至少这么宽，使每个 bin 同时覆盖两种宇称、锯齿被平均掉。
_DISPLAY_MIN_BIN_WIDTH = 1.0

Y_MIN = 1e-10
FIG_DPI = 600
LINE_WIDTH = 1.8
FIGSIZE_GS = (12 / 2.54, 9 / 2.54)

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


# ─────────────────────────────────── CLI ──────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Aggregate localmc_pbc_cpp G_s run files and plot (v2 lattice norm)")
    p.add_argument("pattern", nargs="?", default=DEFAULT_PATTERN,
                   help="Glob pattern to match Gs run files")
    p.add_argument("--outdir", default="post_gs_localmc_pbc")
    p.add_argument("--max-plot-lags", type=int, default=12,
                   help="max number of log-spaced lag curves to show; 0=no cap")
    p.add_argument("--clean-window", type=int, default=3,
                   help="moving-average window in log space for smoothing "
                        "the small-r residual wiggle (1=off)")
    p.add_argument("--xcut", type=float, default=0.0,
                   help="minimum r when plotting")
    p.add_argument("--plot-lag-min", type=int, default=250)
    p.add_argument("--plot-lag-max", type=int, default=100_000_000)
    p.add_argument("--write-stats", action="store_true", default=False,
                   help="write large per-bin Gs_stats.txt files")
    p.add_argument("--no-stats", dest="write_stats", action="store_false",
                   help="skip large per-bin Gs_stats.txt files (default)")
    p.add_argument("--write-pdf", action="store_true", default=False,
                   help="also save PDF figures; default only writes PNG")
    p.add_argument("--replot-stats", action="store_true", default=False,
                   help="treat pattern as aggregated *.Gs_stats.txt files and redraw only")
    p.add_argument("--cleanup", action="store_true", default=False,
                   help="聚合成功后删除原始 run 文件；默认不删除")
    return p.parse_args()


# ──────────────────────────── Filename utilities ───────────────────────────────

def group_stem_from_path(path: str) -> str:
    """
    Strip _runXX suffix from filename stem.
    Gs_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1_run01.txt
    → Gs_localmc_pbc_M500_p0.492_modeslow_tau10000_gamma1
    """
    base = os.path.basename(path)
    stem = base[:-4] if base.endswith(".txt") else base
    stem = re.sub(r"_run\d+$", "", stem)
    return stem


def parse_group_meta(stem: str) -> Dict[str, object]:
    meta: Dict[str, object] = {"stem": stem, "boundary": BOUNDARY_LABEL}
    m_M    = re.search(r"_M(\d+)", stem)
    m_p    = re.search(r"_p([0-9.]+)", stem)
    m_mode = re.search(r"_mode(\w+?)_tau", stem)
    m_tau  = re.search(r"_tau(\d+)", stem)
    m_g    = re.search(r"_gamma([0-9.]+)", stem)
    if m_M:    meta["M"]    = int(m_M.group(1))
    if m_p:    meta["p"]    = float(m_p.group(1))
    if m_mode: meta["mode"] = m_mode.group(1)
    if m_tau:  meta["tau"]  = int(m_tau.group(1))
    if m_g:    meta["gamma"]= float(m_g.group(1))
    return meta


# ──────────────────────────── File reader ──────────────────────────────────────

def read_one_gs(path: str) -> Dict[int, dict]:
    """
    Parse a single run Gs file (C++ format):
      # lag_time=T  binning=log  rmin=...  rmax=...  n_bins=...
      #   n_valid=N  norm=...  MSD_direct=...  MSD_Gs=...
      center  Gs_value
      ...

    Returns dict keyed by lag_time:
      {
        "centers":     np.ndarray,
        "Gs_values":   np.ndarray,   # normalized by the shell area named in header
        "n_valid":     int,
        "msd_direct":  float,
        "msd_from_gs": float,
        "binning":     str,
        "normalization": str,        # "per_site_lattice" (new) or "continuous" (legacy)
        "edges":       np.ndarray,
      }
    """
    out: Dict[int, dict] = {}
    current_lag: Optional[int] = None
    cur_n_valid   = 0
    cur_msd_dir   = float("nan")
    cur_msd_gs    = float("nan")
    cur_binning   = "legacy"
    cur_normalization = "continuous"
    cur_edges: Optional[np.ndarray] = None
    cur_centers:  List[float] = []
    cur_gs_vals:  List[float] = []

    def flush():
        nonlocal cur_edges
        if current_lag is not None and cur_centers:
            centers = np.asarray(cur_centers, dtype=float)
            if cur_edges is None:
                warnings.warn(
                    f"legacy center-only GS header in {path} at lag={current_lag}; "
                    "using approximate reconstructed bin edges",
                    RuntimeWarning,
                    stacklevel=2,
                )
                cur_edges = _reconstruct_edges(centers)
            out[current_lag] = {
                "centers":     centers,
                "Gs_values":   np.asarray(cur_gs_vals,  dtype=float),
                "n_valid":     cur_n_valid,
                "msd_direct":  cur_msd_dir,
                "msd_from_gs": cur_msd_gs,
                "binning":     cur_binning,
                "normalization": cur_normalization,
                "edges":       cur_edges,
            }

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#"):
                fields = dict(re.findall(r"([A-Za-z_]+)=([^\s]+)", line))
                if "lag_time" in fields and "n_valid" in fields:
                    flush()
                    current_lag   = int(fields["lag_time"])
                    cur_n_valid   = int(fields["n_valid"])
                    cur_msd_dir   = float(fields.get("MSD_direct", "nan"))
                    cur_msd_gs    = float(fields.get("MSD_Gs", "nan"))
                    cur_binning   = fields.get("binning", "legacy")
                    cur_normalization = fields.get("normalization", "continuous")
                    cur_edges     = None
                    if cur_binning in {"log", "uniform"}:
                        try:
                            rmin = float(fields["rmin"])
                            rmax = float(fields["rmax"])
                            n_bins = int(fields["n_bins"])
                            if not (n_bins > 0 and rmax > rmin >= 0.0):
                                raise ValueError("invalid bin metadata")
                            if cur_binning == "log":
                                if rmin <= 0.0:
                                    raise ValueError("log bins require rmin > 0")
                                cur_edges = rmin * np.exp(
                                    np.linspace(0.0, math.log(rmax / rmin), n_bins + 1))
                            else:
                                cur_edges = np.linspace(rmin, rmax, n_bins + 1)
                        except (KeyError, ValueError) as exc:
                            warnings.warn(
                                f"invalid GS bin metadata in {path} at lag={current_lag}: {exc}; "
                                "using approximate reconstructed bin edges",
                                RuntimeWarning,
                                stacklevel=2,
                            )
                            cur_binning = "legacy"
                    cur_centers   = []
                    cur_gs_vals   = []
            else:
                parts = line.split()
                if len(parts) >= 2 and current_lag is not None:
                    try:
                        cur_centers.append(float(parts[0]))
                        cur_gs_vals.append(float(parts[1]))
                    except ValueError:
                        pass
    flush()
    return out


# ──────────────────────── Lattice shell area (v2) ─────────────────────────────

def _reconstruct_edges(centers: np.ndarray) -> np.ndarray:
    """Reconstruct bin edges from bin centers."""
    if len(centers) == 0:
        return np.zeros(1, dtype=float)
    if len(centers) == 1:
        hi = 2.0 * float(centers[0]) if centers[0] > 0 else 1.0
        return np.asarray([0.0, hi], dtype=float)

    edges = np.empty(len(centers) + 1, dtype=float)
    edges[1:-1] = 0.5 * (centers[:-1] + centers[1:])
    edges[0] = max(0.0, centers[0] - (edges[1] - centers[0]))
    edges[-1] = centers[-1] + (centers[-1] - edges[-2])
    return edges


def compute_lattice_full_shell_areas(edges: np.ndarray) -> np.ndarray:
    """
    Count integer (dx,dy) pairs in each bin [edges[b], edges[b+1]).
    PBC: unfolded displacements → no boundary constraint, translation-invariant.
    Uses np.searchsorted so it works correctly for both uniform and log-spaced bins.
    """
    n_bins = len(edges) - 1
    if n_bins <= 0:
        return np.zeros(max(n_bins, 0))
    rmin = float(edges[0])
    rmax = float(edges[-1])
    if rmax <= 0:
        return np.zeros(n_bins)
    max_r = int(np.ceil(rmax))

    dx_arr = np.arange(-max_r, max_r + 1)
    DX, DY = np.meshgrid(dx_arr, dx_arr, indexing="ij")
    R = np.sqrt(DX.astype(float) ** 2 + DY.astype(float) ** 2)
    # respect lower edge (rmin > 0 for log bins starting at rmin=0.5)
    mask = (R >= rmin) & (R < rmax)
    r_valid = R[mask]
    # searchsorted correctly handles non-uniform (log-spaced) bin edges
    bins = np.searchsorted(edges, r_valid, side="right") - 1
    bins = np.clip(bins, 0, n_bins - 1)
    areas = np.bincount(bins, minlength=n_bins).astype(float)
    return areas


def compute_shell_areas(edges: np.ndarray) -> np.ndarray:
    """Use lattice shell counts at modest rmax, continuous areas at large rmax."""
    n_bins = len(edges) - 1
    if n_bins <= 0:
        return np.zeros(max(n_bins, 0))
    rmax = float(edges[-1])
    if rmax <= 0:
        return np.zeros(n_bins)
    if rmax <= LATTICE_RMAX_THRESHOLD:
        return compute_lattice_full_shell_areas(edges)
    return PI * (edges[1:] ** 2 - edges[:-1] ** 2)


# ──────────────────────────── Aggregation ──────────────────────────────────────

def _continuous_shell_areas(edges: np.ndarray) -> np.ndarray:
    """Continuous ring areas for supplied histogram edges."""
    return PI * (edges[1:] ** 2 - edges[:-1] ** 2)


def aggregate_files(paths: List[str]) -> Dict[int, dict]:
    """
    Aggregate multiple run files for one parameter combination.

    Strategy (weighted by n_valid):
      For each lag:
        prob_mass  = Gs_cpp * shell_continuous   (recover raw probability per bin)
        total_pm  += prob_mass * n_valid
        total_nv  += n_valid
        total_msd_weighted += msd_direct * n_valid
      Then:
        avg_prob_mass   = total_pm / total_nv
        avg_msd_direct  = total_msd_weighted / total_nv
        Gs_v2           = avg_prob_mass / lattice_shell_area
    """
    # First pass: collect all data per lag
    lag_data: Dict[int, dict] = defaultdict(lambda: {
        "total_pm":       None,
        "total_nv":       0,
        "total_msd_w":    0.0,
        "total_msd_gs_w": 0.0,
        "n_files":        0,
        "centers":        None,
        "edges":          None,
        "cont_areas":     None,
    })

    for p in sorted(paths):
        one = read_one_gs(p)
        for lag, info in one.items():
            ctrs  = info["centers"]
            gs    = info["Gs_values"]
            nv    = info["n_valid"]
            if nv <= 0 or len(ctrs) == 0:
                continue
            edges = info["edges"]
            if len(edges) != len(ctrs) + 1:
                warnings.warn(
                    f"skipping {p} at lag={lag}: bin-edge count does not match centers",
                    RuntimeWarning,
                    stacklevel=2,
                )
                continue
            cont = _continuous_shell_areas(edges)
            # Recover the raw per-bin probability mass by multiplying back the
            # *same* shell area the C++ used. New files normalize per lattice
            # site; legacy files used the continuous ring area.
            if info.get("normalization", "continuous") == "per_site_lattice":
                area_used = compute_shell_areas(edges)
            else:
                area_used = cont
            pm = gs * area_used  # prob mass per bin

            d = lag_data[lag]
            if d["centers"] is None:
                d["centers"]    = ctrs
                d["cont_areas"] = cont
                d["edges"] = edges
                d["total_pm"] = pm * nv
            else:
                if len(pm) != len(d["total_pm"]) or not np.allclose(
                        edges, d["edges"], rtol=1e-12, atol=1e-14):
                    warnings.warn(
                        f"skipping {p} at lag={lag}: bin grid differs from prior runs",
                        RuntimeWarning,
                        stacklevel=2,
                    )
                    continue  # bin count mismatch — skip
                d["total_pm"] += pm * nv

            d["total_nv"]       += nv
            d["total_msd_w"]    += info["msd_direct"] * nv
            d["total_msd_gs_w"] += info["msd_from_gs"] * nv
            d["n_files"]        += 1

    if not lag_data:
        return {}

    # Compute lattice shell areas once per lag (rmax differs per lag)
    out: Dict[int, dict] = {}
    for lag, d in lag_data.items():
        if d["total_pm"] is None or d["total_nv"] == 0:
            continue
        nv = d["total_nv"]
        avg_pm        = d["total_pm"] / nv
        msd_direct    = d["total_msd_w"] / nv
        msd_gs_direct = d["total_msd_gs_w"] / nv

        edges = d["edges"]
        lat   = compute_shell_areas(edges)
        lat_safe = np.where(lat > 0, lat, 1e-30)

        Gs_v2 = avg_pm / lat_safe
        cum   = np.cumsum(avg_pm)
        msd_from_gs_v2 = float(np.sum(avg_pm * d["centers"] ** 2))

        out[lag] = {
            "centers":     d["centers"],
            "edges_lo":    edges[:-1],
            "edges_hi":    edges[1:],
            "prob_mass":   avg_pm,
            "shell_area":  lat,
            "Gs_v2":       Gs_v2,
            "cumulative":  cum,
            "norm":        float(np.sum(avg_pm)),
            "n_origins":   nv,
            "n_files":     d["n_files"],
            "msd_direct":  msd_direct,
            "msd_from_gs": msd_gs_direct,
            "msd_from_gs_v2": msd_from_gs_v2,
        }
    return out


# ───────────────────────────── Output helpers ─────────────────────────────────

def write_stats(path: str, aggregated: Dict[int, dict], meta: dict,
                src_files: List[str]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Aggregated G_s(r,t) statistics (localmc_pbc_cpp, v2 lattice norm)\n")
        f.write(f"# boundary={meta['boundary']}\n")
        f.write(f"# stem={meta['stem']}\n")
        f.write(f"# source_files={len(src_files)}\n")
        f.write("# normalization=per_site_lattice_count (full ring, PBC, translation-invariant)\n")
        f.write("# Gs_v2 units = 1/site  (probability per lattice site per bin)\n")
        f.write("# columns: lag_time bin_center bin_lo bin_hi prob_mass shell_area_lattice "
                "Gs_per_site cumulative_prob n_origins_total n_runs "
                "msd_direct msd_from_gs_v2\n")
        for lag in sorted(aggregated):
            d = aggregated[lag]
            for i in range(len(d["centers"])):
                f.write(
                    f"{lag} "
                    f"{d['centers'][i]:.9e} "
                    f"{d['edges_lo'][i]:.9e} "
                    f"{d['edges_hi'][i]:.9e} "
                    f"{d['prob_mass'][i]:.12e} "
                    f"{d['shell_area'][i]:.9e} "
                    f"{d['Gs_v2'][i]:.12e} "
                    f"{d['cumulative'][i]:.12e} "
                    f"{d['n_origins']} "
                    f"{d['n_files']} "
                    f"{d['msd_direct']:.12e} "
                    f"{d['msd_from_gs_v2']:.12e}\n"
                )


def write_summary(path: str, aggregated: Dict[int, dict]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write("# lag_time n_bins n_origins n_runs norm "
                "msd_direct msd_from_gs_v2 rel_msd_err\n")
        for lag in sorted(aggregated):
            d = aggregated[lag]
            md = d["msd_direct"]
            mg = d["msd_from_gs_v2"]
            rel = (abs(mg - md) / abs(md)
                   if math.isfinite(md) and abs(md) > 1e-15 else float("nan"))
            f.write(
                f"{lag} {len(d['centers'])} {d['n_origins']} {d['n_files']} "
                f"{d['norm']:.12e} {md:.12e} {mg:.12e} {rel:.12e}\n"
            )


def group_stem_from_stats_path(path: str) -> str:
    """Return the standard Gs output stem from a saved per-bin stats table."""
    base = os.path.basename(path)
    suffix = ".Gs_stats.txt"
    if not base.endswith(suffix):
        raise ValueError(f"expected a {suffix} file: {path}")
    return base[:-len(suffix)]


def read_gs_stats(path: str) -> Dict[int, dict]:
    """Load the aggregated per-bin data needed to redraw a Gs plot.

    ``write_stats`` persists the probability mass and exact bin edges, so this
    reader can regenerate visualizations without the much larger run files.
    """
    rows: Dict[int, dict] = defaultdict(lambda: {
        "centers": [], "edges_lo": [], "edges_hi": [], "prob_mass": [],
    })
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line_number, raw in enumerate(f, start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 5:
                raise ValueError(f"{path}:{line_number}: expected at least 5 columns")
            try:
                lag = int(parts[0])
                center = float(parts[1])
                edge_lo = float(parts[2])
                edge_hi = float(parts[3])
                prob_mass = float(parts[4])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: invalid Gs_stats row") from exc
            d = rows[lag]
            d["centers"].append(center)
            d["edges_lo"].append(edge_lo)
            d["edges_hi"].append(edge_hi)
            d["prob_mass"].append(prob_mass)

    out: Dict[int, dict] = {}
    for lag, d in rows.items():
        centers = np.asarray(d["centers"], dtype=float)
        edges_lo = np.asarray(d["edges_lo"], dtype=float)
        edges_hi = np.asarray(d["edges_hi"], dtype=float)
        prob_mass = np.asarray(d["prob_mass"], dtype=float)
        if (len(centers) == 0 or len(centers) != len(edges_lo) or
                len(centers) != len(edges_hi) or len(centers) != len(prob_mass)):
            raise ValueError(f"{path}: inconsistent bins at lag={lag}")
        out[lag] = {
            "centers": centers,
            "edges_lo": edges_lo,
            "edges_hi": edges_hi,
            "prob_mass": prob_mass,
        }
    if not out:
        raise ValueError(f"{path}: no per-bin Gs data found")
    return out


# ─────────────────────────────── Plotting ─────────────────────────────────────

def _clean_curve(r: np.ndarray, g: np.ndarray, window: int, xcut: float
                 ) -> Tuple[np.ndarray, np.ndarray]:
    mask = (r >= xcut) & (r > 0) & (g > 0)
    r1, g1 = r[mask], g[mask]
    if len(r1) < 3 or window <= 1:
        return r1, g1
    y = np.log10(g1)
    half = window // 2
    y2 = y.copy()
    for i in range(len(y)):
        lo = max(0, i - half)
        hi = min(len(y), i + half + 1)
        y2[i] = np.mean(y[lo:hi])
    return r1, np.power(10.0, y2)


def _display_curve(centers: np.ndarray, prob_mass: np.ndarray,
                   edges: np.ndarray, xcut: float
                   ) -> Tuple[np.ndarray, np.ndarray]:
    """Return the display G_s curve, coarse-rebinned to suppress parity comb.

    At a fixed lag time the walker displacement has a fixed sublattice parity
    (dx+dy even *or* odd), so the "wrong" parity shells carry ~zero probability.
    The stored histogram bins are finer than the lattice spacing at small r, so
    they resolve individual shells and the plotted curve combs violently between
    populated (correct-parity) and near-empty (wrong-parity) shells.

    To recover the smooth van Hove envelope we merge the fine bins into coarse
    bins of width >= ``_DISPLAY_MIN_BIN_WIDTH`` lattice units, summing the
    probability mass and the (continuous) annulus area separately before taking
    the ratio.  Each coarse bin then spans both parities and the comb averages
    out, while large-r bins (already >= the width) are left essentially intact.
    """
    edges = np.asarray(edges, dtype=float)
    prob_mass = np.asarray(prob_mass, dtype=float)
    coarse_lo, coarse_hi, pm_sum = _merge_fine_bins(
        edges, prob_mass, _DISPLAY_MIN_BIN_WIDTH)
    cont_area = PI * (coarse_hi ** 2 - coarse_lo ** 2)
    centers_c = 0.5 * (coarse_lo + coarse_hi)
    values = pm_sum / np.where(cont_area > 0.0, cont_area, np.nan)
    mask = ((centers_c >= xcut) & (centers_c > 0.0) &
            np.isfinite(values) & (values > 0.0))
    return centers_c[mask], values[mask]


def _merge_fine_bins(edges: np.ndarray, prob_mass: np.ndarray,
                     min_width: float
                     ) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Greedily merge adjacent bins until each spans at least ``min_width``.

    Returns (coarse_lo, coarse_hi, prob_mass_sum) arrays.  Bins are combined so
    that every output bin is at least ``min_width`` wide (the final bin may be
    narrower if the input does not extend far enough).  Probability mass is
    additive, so summing it and dividing by the merged annulus area yields the
    correctly normalized coarse-grained density.
    """
    n = len(prob_mass)
    if n == 0:
        return (np.empty(0), np.empty(0), np.empty(0))
    lo_out: List[float] = []
    hi_out: List[float] = []
    pm_out: List[float] = []
    i = 0
    while i < n:
        lo = edges[i]
        acc = 0.0
        j = i
        while j < n:
            acc += prob_mass[j]
            hi = edges[j + 1]
            j += 1
            if hi - lo >= min_width:
                break
        lo_out.append(lo)
        hi_out.append(hi)
        pm_out.append(acc)
        i = j
    return (np.asarray(lo_out), np.asarray(hi_out), np.asarray(pm_out))


def _select_log_lags(available: List[int], n_pick: int) -> List[int]:
    lags = sorted(set(available))
    if len(lags) <= n_pick:
        return lags
    lo, hi = float(lags[0]), float(lags[-1])
    if lo <= 0 or hi <= 0:
        idx = np.linspace(0, len(lags) - 1, n_pick)
        return sorted({lags[int(round(i))] for i in idx})
    targets = np.exp(np.linspace(np.log(lo), np.log(hi), n_pick))
    return sorted({min(lags, key=lambda x: abs(x - t)) for t in targets})


def _lags_for_plot(available: List[int], args: argparse.Namespace) -> List[int]:
    lags = [x for x in sorted(set(available))
            if args.plot_lag_min <= x <= args.plot_lag_max]
    if args.max_plot_lags > 0 and len(lags) > args.max_plot_lags:
        lags = _select_log_lags(lags, args.max_plot_lags)
    return lags


def scientific_time_label(lag_time: int) -> str:
    """Format a lag time as compact scientific notation for the legend."""
    mantissa_text, exponent_text = f"{lag_time:.2e}".split("e")
    mantissa = mantissa_text.rstrip("0").rstrip(".")
    exponent = int(exponent_text)
    return rf"$t={mantissa}\times10^{{{exponent}}}$"


def tau_legend_label(tau: int, p: float) -> str:
    """Format the dataset renewal time and vacancy fraction for the legend."""
    return rf"$p={p:.2f},\ \tau={tau}$"


def time_colors(n_lags: int) -> List[tuple]:
    """Return the shared time-color sequence for G_s plots."""
    return [GRADIENT(v) for v in np.linspace(0.0, 1.0, max(n_lags, 2))][:n_lags]


def plot_group(aggregated: Dict[int, dict], meta: dict,
               out_prefix: str, args: argparse.Namespace) -> None:
    lags = _lags_for_plot(sorted(aggregated.keys()), args)
    if not lags:
        return
    colors = time_colors(len(lags))

    with plt.rc_context(PUB_STYLE):
        fig, ax = plt.subplots(figsize=FIGSIZE_GS)
        time_handles = []
        for color, lag in zip(colors, lags):
            d = aggregated[lag]
            edges = np.r_[d["edges_lo"][0], d["edges_hi"]]
            r, g = _display_curve(d["centers"], d["prob_mass"], edges, args.xcut)
            r, g = _clean_curve(r, g, args.clean_window, args.xcut)
            if len(r) > 1:
                line, = ax.loglog(
                    r,
                    g,
                    color=color,
                    solid_capstyle="round",
                    label=scientific_time_label(lag),
                )
                time_handles.append(line)

        ax.set_xlim(left=max(0.5, args.xcut))
        ax.set_ylim(bottom=Y_MIN)
        ax.set_xlabel(r"$r$")
        ax.set_ylabel(r"$G_{\mathrm{s}}(r,t)$")
        ax.grid(False)
        ax.minorticks_on()
        ax.tick_params(which="both", direction="out",
                       left=True, bottom=True, top=False, right=False,
                       width=0.65)
        ax.tick_params(which="major", length=3.2)
        ax.tick_params(which="minor", length=1.8)

        time_handles.append(
            Line2D([], [], color="none", linewidth=0,
                   label=tau_legend_label(int(meta["tau"]), float(meta["p"]))))
        ax.legend(
            handles=time_handles,
            ncol=1,
            loc="upper right",
            frameon=False,
            handlelength=1.7,
            columnspacing=0.8,
            labelspacing=0.25,
            borderaxespad=0.3,
        )
        fig.tight_layout(pad=0.35)
        fig.savefig(f"{out_prefix}_gs_loglog.png", dpi=FIG_DPI, bbox_inches="tight",
                    facecolor="white")
        if args.write_pdf:
            fig.savefig(f"{out_prefix}_gs_loglog.pdf", bbox_inches="tight",
                        facecolor="white")
        plt.close(fig)


# ───────────────────────────────── Main ───────────────────────────────────────

def main() -> int:
    args = parse_args()
    files = sorted(glob.glob(args.pattern))
    if not files:
        print(f"[error] no files matched: {args.pattern}")
        return 1

    os.makedirs(args.outdir, exist_ok=True)
    txt_dir = os.path.join(args.outdir, "tables")
    fig_dir = os.path.join(args.outdir, "plots")
    os.makedirs(txt_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    groups: Dict[str, List[str]] = defaultdict(list)
    for f in files:
        groups[group_stem_from_path(f)].append(f)

    print(f"[info] boundary={BOUNDARY_LABEL} (v2 lattice norm), "
          f"files={len(files)}, groups={len(groups)}")

    if args.replot_stats:
        for stats_path in files:
            try:
                stem = group_stem_from_stats_path(stats_path)
                meta = parse_group_meta(stem)
                agg = read_gs_stats(stats_path)
            except ValueError as exc:
                print(f"[skip] {stats_path}: {exc}")
                continue
            plot_group(agg, meta, os.path.join(fig_dir, stem), args)
            print(f"[ok] {stem}: redrew from {os.path.basename(stats_path)}")
        print(f"[done] outputs in: {args.outdir}")
        return 0

    for stem in sorted(groups.keys()):
        src  = sorted(groups[stem])
        meta = parse_group_meta(stem)
        agg  = aggregate_files(src)
        if not agg:
            print(f"[skip] {stem}: no data")
            continue
        if args.write_stats:
            write_stats(
                os.path.join(txt_dir, f"{stem}.Gs_stats.txt"), agg, meta, src)
        write_summary(
            os.path.join(txt_dir, f"{stem}.Gs_summary.txt"), agg)
        plot_group(agg, meta, os.path.join(fig_dir, stem), args)
        run_counts = [d["n_files"] for d in agg.values()]
        min_runs = min(run_counts)
        max_runs = max(run_counts)
        print(f"[ok] {stem}: files={len(src)}, lags={len(agg)}, run_range={min_runs}-{max_runs}")
        if min_runs < len(src):
            print(f"[warn] {stem}: some lag times used fewer runs than files "
                  f"({min_runs}/{len(src)})")
        if args.cleanup:
            for f in src:
                try:
                    os.remove(f)
                except OSError as e:
                    print(f"[warn] could not delete {f}: {e}")
            print(f"[cleanup] deleted {len(src)} source files for {stem}")

    print(f"[done] outputs in: {args.outdir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
