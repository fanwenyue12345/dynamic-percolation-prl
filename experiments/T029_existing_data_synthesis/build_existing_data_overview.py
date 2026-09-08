"""Build a provenance-limited overview from immutable p=0.38 MSD tables."""

import argparse
import csv
from pathlib import Path
from typing import Dict, List, Optional, Tuple


CONDITIONS = (
    ("fast_renewal", 100, r"$10^2$"),
    ("tau_1e3", 1000, r"$10^3$"),
    ("tau_1e4", 10000, r"$10^4$"),
    ("tau_1e5", 100000, r"$10^5$"),
    ("tau_1e6", 1000000, r"$10^6$"),
    ("static", 100000001, "quasi-static"),
)

COLORS = ("#377eb8", "#4daf4a", "#ff7f00", "#e41a1c", "#984ea3", "#555555")


def load_msd_table(path: Path) -> List[Tuple[float, float, float, int]]:
    """Load the documented ``t, MSD, SEM, n_runs`` text table without altering it."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        time, msd, sem, n_runs = line.split()
        rows.append((float(time), float(msd), float(sem), int(n_runs)))
    return rows


def load_alpha_table(path: Path) -> List[Tuple[float, float]]:
    """Load the documented derived-alpha table without recalculating it."""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        time, alpha = line.split()
        rows.append((float(time), float(alpha)))
    return rows


def summarize_alpha_crossover(
    rows: List[Tuple[float, float]], recovery_threshold: float
) -> Tuple[float, float, Optional[float]]:
    """Return the minimum alpha, its time, and first post-minimum recovery time."""
    minimum_index = min(range(len(rows)), key=lambda index: rows[index][1])
    minimum_time, minimum_alpha = rows[minimum_index]
    recovered = next(
        (time for time, alpha in rows[minimum_index:] if alpha >= recovery_threshold),
        None,
    )
    return minimum_alpha, minimum_time, recovered


def _single_file(directory: Path, pattern: str) -> Path:
    matches = sorted(directory.glob(pattern))
    if len(matches) != 1:
        raise ValueError("expected one {} file in {}; found {}".format(pattern, directory, len(matches)))
    return matches[0]


def build_overview(repo_root: Path, output_directory: Path) -> List[Dict[str, object]]:
    """Write a CSV and 600-dpi overview of the existing aggregate observables.

    The figure reproduces only stored single-origin ensemble MSD and its existing
    derived local exponent. It never estimates a velocity correlation, applies a
    fit, or interprets the curves as stationary multiple-origin observables.
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_directory.mkdir(parents=True, exist_ok=True)
    data_root = repo_root / "data" / "dynamic_pilot"
    summary = []

    plt.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "legend.frameon": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )
    figure, axes = plt.subplots(1, 2, figsize=(6.38, 3.54), constrained_layout=True)
    msd_axis, alpha_axis = axes

    for (folder, tau_bond, label), color in zip(CONDITIONS, COLORS):
        directory = data_root / folder
        msd_path = _single_file(directory, "*gamma1.txt")
        if "alpha_avg" in msd_path.name:
            msd_path = _single_file(directory, "*tau*_gamma1.txt")
        alpha_path = _single_file(directory, "*alpha_avg.txt")
        msd_rows = load_msd_table(msd_path)
        alpha_rows = load_alpha_table(alpha_path)
        minimum_alpha, minimum_time, recovered_time = summarize_alpha_crossover(alpha_rows, 0.8)
        summary.append(
            {
                "tau_bond": tau_bond,
                "label": label,
                "alpha_min": minimum_alpha,
                "alpha_min_time": int(minimum_time),
                "alpha_recovery_0p8_time": None if recovered_time is None else int(recovered_time),
                "msd_source": str(msd_path.relative_to(repo_root)),
                "alpha_source": str(alpha_path.relative_to(repo_root)),
            }
        )
        line_width = 2.2 if tau_bond == 100000 else 1.5
        msd_axis.plot(
            [time for time, _, _, _ in msd_rows if time > 0],
            [msd for time, msd, _, _ in msd_rows if time > 0],
            color=color,
            linewidth=line_width,
            label=label,
        )
        alpha_axis.plot(
            [time for time, _ in alpha_rows],
            [alpha for _, alpha in alpha_rows],
            color=color,
            linewidth=line_width,
            label=label,
        )

    msd_axis.set_xscale("log")
    msd_axis.set_yscale("log")
    msd_axis.set_xlabel(r"time $t$", fontsize=13, fontweight="bold")
    msd_axis.set_ylabel(r"single-origin $\langle\Delta r^2(t)\rangle$", fontsize=13, fontweight="bold")
    alpha_axis.set_xscale("log")
    alpha_axis.axhline(1.0, color="#333333", linestyle=":", linewidth=1.2, zorder=0)
    alpha_axis.set_xlabel(r"time $t$", fontsize=13, fontweight="bold")
    alpha_axis.set_ylabel(r"stored $\alpha_{\mathrm{eff}}(t)$", fontsize=13, fontweight="bold")
    alpha_axis.set_ylim(-0.1, 1.15)
    alpha_axis.text(0.04, 0.08, r"$p=0.380$, $M=200$, $\gamma=1$", transform=alpha_axis.transAxes, fontsize=8)

    for axis, panel in zip(axes, ("(a)", "(b)")):
        axis.tick_params(axis="both", which="major", direction="out", width=1.0, length=3.2, labelsize=11)
        axis.tick_params(axis="both", which="minor", direction="out", width=0.8, length=1.8)
        for spine in axis.spines.values():
            spine.set_linewidth(1.6)
        axis.text(0.03, 0.95, panel, transform=axis.transAxes, va="top", fontsize=11)
    alpha_axis.legend(title=r"$\tau_{\mathrm{bond}}$", fontsize=7, title_fontsize=8, loc="lower right")

    png_path = output_directory / "p038_existing_data_overview.png"
    pdf_path = output_directory / "p038_existing_data_overview.pdf"
    figure.savefig(png_path, dpi=600, facecolor="white")
    figure.savefig(pdf_path, facecolor="white")
    plt.close(figure)

    csv_path = output_directory / "p038_crossover_landmarks.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(summary[0].keys()), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    arguments = parser.parse_args()
    build_overview(arguments.repo_root.resolve(), arguments.output.resolve())


if __name__ == "__main__":
    main()
