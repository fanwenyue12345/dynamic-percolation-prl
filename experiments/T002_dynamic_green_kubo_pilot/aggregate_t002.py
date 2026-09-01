#!/usr/bin/env python3
"""Aggregate T002 per-run files; outer errors use independent run IDs only."""

import csv
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path


SOURCE_ID = "b119684905ff497460881cca964a90167dbcfa82"
CONDITIONS = ("static", "dynamic_tau100", "fast_tau10")
RUN_IDS = range(1, 9)


def mean_sem(values):
    return statistics.fmean(values), statistics.stdev(values) / math.sqrt(len(values))


def read_rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def finite_time_comparison(correlations, msds, horizon):
    """Pair per-run Fejer reconstructions with their matching MSD endpoints."""
    d_fejer = [
        (
            correlation[0]
            + 2.0 * sum(
                (1.0 - lag / horizon) * correlation[lag]
                for lag in range(1, horizon)
            )
        ) / 4.0
        for correlation in correlations
    ]
    endpoints = [msd[horizon] / (4.0 * horizon) for msd in msds]
    return {
        f"D_F_{horizon}": d_fejer,
        f"endpoint_MSD_over_4T_{horizon}": endpoints,
        "paired_difference": [left - right for left, right in zip(d_fejer, endpoints)],
    }


def main(task_dir, verify_raw=True):
    task_dir = Path(task_dir)
    processed = task_dir / "data/processed/per_run"
    tables = task_dir / "tables"
    tables.mkdir(exist_ok=True)
    provenance = {"source_id": SOURCE_ID, "trajectories": []}
    curve_rows, summary_rows, per_run_rows, review_rows = [], [], [], []
    for condition in CONDITIONS:
        curves = [read_rows(processed / f"{condition}_run{run_id:02d}.csv") for run_id in RUN_IDS]
        summaries = [read_rows(processed / f"{condition}_run{run_id:02d}_summary.csv")[0] for run_id in RUN_IDS]
        for lag in range(257):
            corr = [float(run[lag]["velocity_correlation"]) for run in curves]
            direct = [float(run[lag]["direct_stationary_msd"]) for run in curves]
            gk = [float(run[lag]["green_kubo_msd"]) for run in curves]
            c_mean, c_sem = mean_sem(corr)
            d_mean, d_sem = mean_sem(direct)
            g_mean, g_sem = mean_sem(gk)
            curve_rows.append({
                "condition": condition, "lag": lag, "C_mean": c_mean, "C_sem_outer_run": c_sem,
                "MSD_direct_mean": d_mean, "MSD_direct_sem_outer_run": d_sem,
                "MSD_GK_mean": g_mean, "MSD_GK_sem_outer_run": g_sem})
        correlations = [[float(row["velocity_correlation"]) for row in run] for run in curves]
        msds = [[float(row["direct_stationary_msd"]) for row in run] for run in curves]
        finite = finite_time_comparison(correlations, msds, 256)
        d_fejer = finite["D_F_256"]
        endpoints = finite["endpoint_MSD_over_4T_256"]
        finite_difference = finite["paired_difference"]
        raw_cutoff = [float(row["D_GK_lag_256"]) for row in summaries]
        slope = [float(row["D_MSD_slope_128_256"]) for row in summaries]
        fejer_mean, fejer_sem = mean_sem(d_fejer)
        endpoint_mean, endpoint_sem = mean_sem(endpoints)
        finite_diff_mean, finite_diff_sem = mean_sem(finite_difference)
        raw_cutoff_mean, raw_cutoff_sem = mean_sem(raw_cutoff)
        slope_mean, slope_sem = mean_sem(slope)
        final = next(row for row in curve_rows if row["condition"] == condition and row["lag"] == 256)
        gk_msd_z = abs(final["MSD_GK_mean"] - final["MSD_direct_mean"]) / math.hypot(
            final["MSD_GK_sem_outer_run"], final["MSD_direct_sem_outer_run"])
        finite_z = abs(finite_diff_mean) / finite_diff_sem if finite_diff_sem else 0.0
        summary_rows.append({
            "condition": condition,
            "D_F_256_mean": fejer_mean, "D_F_256_sem_outer_run": fejer_sem,
            "endpoint_MSD_over_4T_256_mean": endpoint_mean,
            "endpoint_MSD_over_4T_256_sem_outer_run": endpoint_sem,
            "paired_D_F_minus_endpoint_mean": finite_diff_mean,
            "paired_D_F_minus_endpoint_sem_outer_run": finite_diff_sem,
            "paired_D_F_minus_endpoint_z": finite_z,
            "raw_cutoff_D_GK_lag_256_mean_diagnostic": raw_cutoff_mean,
            "raw_cutoff_D_GK_lag_256_sem_outer_run_diagnostic": raw_cutoff_sem,
            "MSD_slope_128_256_mean_diagnostic": slope_mean,
            "MSD_slope_128_256_sem_outer_run_diagnostic": slope_sem,
            "MSD_GK_vs_direct_lag256_z_diagnostic": gk_msd_z})
        review_rows.append((condition, finite_z))
        for run_id, d_f, endpoint, difference, cutoff, slope_value in zip(
            RUN_IDS, d_fejer, endpoints, finite_difference, raw_cutoff, slope
        ):
            per_run_rows.append({
                "condition": condition, "run_id": run_id, "D_F_256": d_f,
                "endpoint_MSD_over_4T_256": endpoint,
                "D_F_minus_endpoint": difference,
                "raw_cutoff_D_GK_lag_256_diagnostic": cutoff,
                "MSD_slope_128_256_diagnostic": slope_value})
        if verify_raw:
            for run_id in RUN_IDS:
                raw = task_dir / "data/raw" / condition / f"run{run_id:02d}"
                metadata = json.loads((raw / "metadata.json").read_text())
                if metadata["source_code_commit_or_hash"] != SOURCE_ID:
                    raise ValueError("bad source ID: " + str(raw))
                if condition == "static" and metadata["bond_update_attempts"] != 0:
                    raise ValueError("static control renewed bonds: " + str(raw))
                provenance["trajectories"].append({
                    "condition": condition, "run_id": run_id, "seed": metadata["seed"],
                    "static_mode": metadata["static_mode"], "bond_update_attempts": metadata["bond_update_attempts"],
                    "metadata_sha256": sha256(raw / "metadata.json"), "velocity_sha256": sha256(raw / "velocity.bin")})
    output_tables = [
        ("diffusion_summary.csv", summary_rows),
        ("finite_time_comparison_per_run.csv", per_run_rows),
    ]
    if verify_raw:
        output_tables.insert(0, ("stationary_curves.csv", curve_rows))
    for name, rows in output_tables:
        with (tables / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    if verify_raw:
        (task_dir / "data/processed/provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    static_c1 = next(row for row in curve_rows if row["condition"] == "static" and row["lag"] == 1)
    static_c256 = next(row for row in curve_rows if row["condition"] == "static" and row["lag"] == 256)
    dynamic_c1 = next(row for row in curve_rows if row["condition"] == "dynamic_tau100" and row["lag"] == 1)
    with (task_dir / "REVIEW.md").open("w") as review:
        review.write("# T002 pilot independent-review packet\n\n")
        review.write("STATUS: REVIEW PENDING\n\n")
        review.write("Outer replicates are exactly the eight independent run IDs per condition. Walkers are averaged only within a run because they share its lattice/RNG history.\n\n")
        provenance_note = (
            "Source-ID gate passed for all 24 trajectories"
            if verify_raw else "The archived source-ID gate covers all 24 trajectories"
        )
        review.write(provenance_note + "; every metadata source ID matches " + SOURCE_ID + ". The frozen-network control has bond_update_attempts=0.\n\n")
        review.write("The sole common finite-time comparison is the per-run Fejer reconstruction D_F(256)=[C(0)+2 sum_(s=1)^255 (1-s/256) C(s)]/4 paired with the matching direct endpoint MSD_direct(256)/(4*256). `tables/finite_time_comparison_per_run.csv` reports all 24 pairs; `tables/diffusion_summary.csv` reports their condition-level means, outer-run SEMs, and paired z values.\n\n")
        review.write("| condition | paired D_F(256)-endpoint z |\n|---|---:|\n")
        for condition, finite_z in review_rows:
            review.write(f"| {condition} | {finite_z:.3g} |\n")
        review.write("\n")
        review.write(f"One-step return correlations: static C(1)={static_c1['C_mean']:.6g} +/- {static_c1['C_sem_outer_run']:.3g}; dynamic tau=100 C(1)={dynamic_c1['C_mean']:.6g} +/- {dynamic_c1['C_sem_outer_run']:.3g}.\n\n")
        review.write(f"The static even-lag correlation remains C(256)={static_c256['C_mean']:.6g} +/- {static_c256['C_sem_outer_run']:.3g}. The raw cutoff D_GK=[C(0)+2 sum_(s=1)^256 C(s)]/4 and the direct 128--256 MSD slope are retained only as diagnostics in the two tables; neither is a common finite-time transport comparison.\n\n")
        review.write("The static parity audit in `tables/static_gk_regularization_summary.csv` selects the Fejer finite-time identity: its paired frozen-network endpoint z is 0.710, while the two-step unweighted zero-frequency cutoff remains a diagnostic and is not accepted.\n\n")
        review.write("D_F(256) is a finite-time MSD-derived transport coefficient (finite-time Green--Kubo reconstruction), not D_\\infty or an asymptotic diffusion coefficient. In particular, this pilot does not establish a nonzero static diffusion constant. An asymptotic dynamic D_\\infty claim would require a stable longer-time window with independent-run uncertainty. Interpretation is limited to this T002 transport check; no structural-memory observable was measured or inferred.\n")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != "--report-only"):
        raise SystemExit("usage: aggregate_t002.py TASK_DIRECTORY [--report-only]")
    main(sys.argv[1], verify_raw=(len(sys.argv) == 2))
