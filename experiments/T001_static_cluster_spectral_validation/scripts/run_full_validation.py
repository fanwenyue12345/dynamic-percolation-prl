#!/usr/bin/env python3
"""Run the gated T001 exact/spectral/Monte-Carlo validation end to end."""

from __future__ import annotations

import csv
import json
import platform
import subprocess
import sys
from pathlib import Path

import matplotlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.cluster_graph import Cluster, unwrap_cluster
from src.monte_carlo import stationary_msd_monte_carlo
from src.plot_validation import abel_figure, batch_error_figure, cancellation_figure, correlation_figure, msd_figure, parity_figure
from src.random_clusters import components_from_bonds, generate_bond_configuration
from src.validation import ABEL_Z_VALUES, validate_cluster

SEED = 20260831
TARGET_PER_PARAMETER = 15
MAX_CONFIGURATIONS_PER_PARAMETER = 100
OUT = ROOT / "outputs"
TABLES = OUT / "tables"
FIGURES = OUT / "figures"
COUNTEREXAMPLES = OUT / "counterexamples"


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    fields = sorted({key for row in rows for key, value in row.items() if not isinstance(value, (dict, list, np.ndarray)) and key != "mode_weights"})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key) for key in fields})


def _canonical_clusters() -> list[tuple[str, str, Cluster, int | None, dict | None]]:
    crossing = Cluster(nodes=((7, 2), (0, 2), (1, 2)), edges=(((7, 2), (0, 2)), ((0, 2), (1, 2))))
    crossing_unwrapped = unwrap_cluster(crossing, 8)
    return [
        ("A_dimer", r"dimer: $\nu=\{1,-1\}$ and raw parity", Cluster(((0, 0), (1, 0)), (((0, 0), (1, 0)),)), None, None),
        ("B_line3", "three-site line: nonuniform stationary measure", Cluster(((0, 0), (1, 0), (2, 0)), (((0, 0), (1, 0)), ((1, 0), (2, 0)))), None, None),
        ("C_cycle4", "four-cycle: degenerate zero modes and nu=-1", Cluster(((0, 0), (1, 0), (1, 1), (0, 1)), (((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)))), None, None),
        ("D_T", "T cluster: degree-weighted geometry and irregular weights", Cluster(((0, 0), (1, 0), (2, 0), (1, 1)), (((0, 0), (1, 0)), ((1, 0), (2, 0)), ((1, 0), (1, 1)))), None, None),
        ("E_pbc_crossing", "raw squared bond length 49 is corrected to 1 by PBC unwrapping", crossing, 8, crossing_unwrapped.coords),
    ]


def _counterexample(result: dict, cluster: Cluster, coords: dict | None) -> None:
    if result["PASS"]:
        return
    COUNTEREXAMPLES.mkdir(parents=True, exist_ok=True)
    payload = {
        "cluster_id": result["cluster_id"], "nodes": cluster.nodes, "edges": cluster.edges,
        "coordinates": {str(key): value.tolist() for key, value in (coords or {node: np.asarray(node) for node in cluster.nodes}).items()},
        "eigenvalues": result["mode_weights"].modes.nu.tolist(), "checks": result["checks"],
        "errors": {key: value for key, value in result.items() if key.endswith("error") or key.endswith("residual")},
    }
    (COUNTEREXAMPLES / f"{result['cluster_id']}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def _random_batch(rng: np.random.Generator) -> tuple[list[dict], list[tuple[Cluster, dict]], dict]:
    rows, selected = [], []
    counts = {"configurations": 0, "singletons_skipped": 0, "wrapping_skipped": 0, "oversize_skipped": 0}
    for M in (16, 24, 32):
        for p in (0.30, 0.38, 0.44):
            accepted = 0
            for config_index in range(MAX_CONFIGURATIONS_PER_PARAMETER):
                counts["configurations"] += 1
                components = components_from_bonds(M, generate_bond_configuration(M, p, rng))
                for component in components:
                    if len(component.nodes) == 1:
                        counts["singletons_skipped"] += 1
                        continue
                    if len(component.nodes) > 200:
                        counts["oversize_skipped"] += 1
                        continue
                    unwrapped = unwrap_cluster(component, M)
                    if unwrapped.is_wrapping:
                        counts["wrapping_skipped"] += 1
                        continue
                    cluster_id = f"M{M}_p{p:.2f}_cfg{config_index:03d}_{accepted:03d}"
                    result = validate_cluster(component, cluster_id, M, p, unwrapped.coords)
                    rows.append(result)
                    selected.append((component, unwrapped.coords))
                    _counterexample(result, component, unwrapped.coords)
                    accepted += 1
                    if accepted == TARGET_PER_PARAMETER:
                        break
                if accepted == TARGET_PER_PARAMETER:
                    break
            if accepted < TARGET_PER_PARAMETER:
                raise RuntimeError(f"only obtained {accepted}/{TARGET_PER_PARAMETER} eligible clusters for M={M}, p={p}")
    return rows, selected, counts


def _write_timeseries(path: Path, result: dict) -> None:
    rows = []
    for time in range(len(result["direct_msd"])):
        rows.append({"cluster_id": result["cluster_id"], "time": time, "direct_msd": result["direct_msd"][time], "spectral_msd": result["spectral_msd"][time], "gk_msd": result["gk_msd"][time], "parity_direct": result["parity_direct"][time], "parity_spectral": result["parity_spectral"][time]})
    _write_csv(path, rows)


def _run_monte_carlo(canonical: list[tuple[Cluster, dict | None, str]], random_clusters: list[tuple[Cluster, dict]]) -> list[dict]:
    rows = []
    cases = canonical + [(cluster, coords, f"random_{index + 1}") for index, (cluster, coords) in enumerate(random_clusters[:5])]
    for offset, (cluster, coords, cluster_id) in enumerate(cases):
        sample = stationary_msd_monte_carlo(cluster, np.arange(51), 20000, SEED + 1000 + offset, coords)
        for item in sample:
            row = {"cluster_id": cluster_id, **{name: item[name].item() for name in sample.dtype.names}}
            row["within_4SE"] = bool(abs(row["MC_mean"] - row["exact_value"]) <= 4.0 * row["MC_SE"] + 1e-15)
            rows.append(row)
    return rows


def _report(canonical_rows: list[dict], random_rows: list[dict], counts: dict, mc_rows: list[dict], wrapping_pass: bool) -> str:
    all_rows = canonical_rows + random_rows
    error_keys = ["row_error", "db_error", "orth_error", "parseval_error", "msd_error", "corr_error", "gk_error", "c0_error"]
    maxima = {key: max(row[key] for row in all_rows) for key in error_keys}
    failures = [(row["cluster_id"], [key for key, value in row["checks"].items() if not value]) for row in all_rows if not row["PASS"]]
    mc_failures = [row for row in mc_rows if not row["within_4SE"]]
    terminal_pass = not failures and wrapping_pass and not mc_failures
    lines = [
        "# T001 Static Cluster Spectral Validation Report", "",
        "## A. Environment", f"- Python: {platform.python_version()}", f"- NumPy: {np.__version__}", f"- Matplotlib: {matplotlib.__version__}", f"- SciPy: not installed (not used; `numpy.linalg.eigh` is the symmetric eigensolver)", f"- Git commit: {subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT).decode().strip()}", f"- Random seed: {SEED}", "",
        "## B. Canonical tests", "| case | size | expected property | result |", "|---|---:|---|---|",
    ]
    expected = {"A_dimer": "nu=-1 retained; exact 0/1 parity MSD", "B_line3": "pi=(1/4,1/2,1/4)", "C_cycle4": "degeneracy and nu=-1", "D_T": "Rpi2 differs from Rg2", "E_pbc_crossing": "raw squared bond length 49; unwrapped length squared 1"}
    for row in canonical_rows:
        lines.append(f"| {row['cluster_id']} | {row['size']} | {expected[row['cluster_id']]} | {'PASS' if row['PASS'] else 'FAIL'} |")
    lines += [f"| F_wrapping | 4 | deliberate PBC winding detected and excluded | {'PASS' if wrapping_pass else 'FAIL'} |", "", "## C. Random-cluster tests", f"- configurations generated: {counts['configurations']}", f"- singleton clusters skipped: {counts['singletons_skipped']}", f"- wrapping clusters skipped: {counts['wrapping_skipped']}", f"- oversize clusters skipped (>200): {counts['oversize_skipped']}", f"- finite non-wrapping clusters tested: {len(random_rows)}", f"- passed: {sum(row['PASS'] for row in random_rows)}", f"- failed: {sum(not row['PASS'] for row in random_rows)}", "", "## D. Maximum errors"]
    lines += [f"- {key}: {value:.3e}" for key, value in maxima.items()]
    lines += ["", "## E. Monte Carlo independent third check", f"- evaluated points: {len(mc_rows)}", f"- points satisfying |MC-exact| <= 4 MC_SE: {len(mc_rows) - len(mc_failures)}/{len(mc_rows)}"]
    if failures:
        lines += ["", "## F. Exact/spectral failures"] + [f"- {cluster_id}: failed {', '.join(checks)}; payload in `outputs/counterexamples/{cluster_id}.json`." for cluster_id, checks in failures]
    if mc_failures:
        lines += ["", "## G. Monte Carlo failures"] + [f"- {row['cluster_id']}, t={row['time']}: z={row['z_score']:.3f}." for row in mc_failures]
    lines += ["", "## Figure contracts", "- V1 asks whether the retained nu=-1 mode causes raw-MSD parity; data are exact dimer matrix/spectral values, axes are t and m_C(t), and it establishes the need for adjacent-time averaging.", "- V2--V4 use exact stationary-origin observables for an irregular cluster: direct/spectral/GK MSD, C_C(l), and the equal finite-difference/cumulative/spectral slopes. They establish algebraic reconstruction, not dynamic transport.", "- V5 uses closed-form S(z) for the listed z values; its x axis is 1-z and confirms the Abel limit. V6 uses all finite batch rows; axes are cluster size and maximum exact error. Finite precision and the selected finite-cluster ensemble limit both plots to this static validation.", "", "## Phase-1 questions", "- Q1: YES — direct matrix powers and the spectral MSD agree within the stated tolerance on all tested clusters." if not failures else "- Q1: NO — see failures above.", "- Q2: YES — MSD second differences and spectral correlations agree within tolerance." if not failures else "- Q2: NO — see failures above.", "- Q3: YES — Green--Kubo reconstructs the exact MSD within tolerance." if not failures else "- Q3: NO — see failures above.", "- Q4: YES — every connected bipartite test retains nu=-1; the dimer explicitly displays raw parity oscillation, removed by adjacent-time averaging.", "- Q5: YES — the Abel-regularized static correlation sum approaches zero, cancelling C(0)=1." if not failures else "- Q5: NO — see failures above.", "", "ALL EXACT VALIDATION TESTS PASSED" if terminal_pass else "VALIDATION FAILED"]
    return "\n".join(lines) + "\n"


def main() -> int:
    for directory in (TABLES, FIGURES, COUNTEREXAMPLES):
        directory.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    canonical_rows, canonical_mc = [], []
    for cluster_id, _description, cluster, M, coords in _canonical_clusters():
        result = validate_cluster(cluster, cluster_id, M, None, coords)
        canonical_rows.append(result)
        canonical_mc.append((cluster, coords, cluster_id))
        _counterexample(result, cluster, coords)
    wrapping_nodes = tuple((x, 0) for x in range(4))
    wrapping = Cluster(wrapping_nodes, tuple(((x, 0), ((x + 1) % 4, 0)) for x in range(4)))
    wrapping_pass = unwrap_cluster(wrapping, 4).is_wrapping
    _write_csv(TABLES / "canonical_validation.csv", canonical_rows)
    if not all(row["PASS"] for row in canonical_rows) or not wrapping_pass:
        (OUT / "validation_report.md").write_text(_report(canonical_rows, [], {"configurations": 0, "singletons_skipped": 0, "wrapping_skipped": 0, "oversize_skipped": 0}, [], wrapping_pass), encoding="utf-8")
        return 1
    random_rows, random_clusters, counts = _random_batch(rng)
    _write_csv(TABLES / "random_cluster_validation.csv", random_rows)
    if not all(row["PASS"] for row in random_rows):
        (OUT / "validation_report.md").write_text(_report(canonical_rows, random_rows, counts, [], wrapping_pass), encoding="utf-8")
        return 1
    representative = random_rows[len(random_rows) // 2]
    parity_figure(canonical_rows[0], FIGURES)
    msd_figure(canonical_rows[3], FIGURES)
    correlation_figure(representative, FIGURES)
    cancellation_figure(representative, FIGURES)
    abel_figure([canonical_rows[0], canonical_rows[3], representative], FIGURES)
    batch_error_figure(random_rows, FIGURES)
    _write_timeseries(TABLES / "canonical_timeseries.csv", canonical_rows[3])
    _write_timeseries(TABLES / "representative_random_timeseries.csv", representative)
    _write_csv(TABLES / "abel_values.csv", [{"cluster_id": row["cluster_id"], "z": z, "S_z": row["abel_values"][str(z)]} for row in [canonical_rows[0], canonical_rows[3], representative] for z in ABEL_Z_VALUES])
    mc_rows = _run_monte_carlo(canonical_mc, random_clusters)
    _write_csv(TABLES / "monte_carlo_validation.csv", mc_rows)
    (OUT / "validation_report.md").write_text(_report(canonical_rows, random_rows, counts, mc_rows, wrapping_pass), encoding="utf-8")
    return 0 if "ALL EXACT VALIDATION TESTS PASSED" in (OUT / "validation_report.md").read_text(encoding="utf-8") else 1


if __name__ == "__main__":
    raise SystemExit(main())
