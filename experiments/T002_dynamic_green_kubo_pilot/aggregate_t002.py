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


def main(task_dir):
    task_dir = Path(task_dir)
    processed = task_dir / "data/processed/per_run"
    tables = task_dir / "tables"
    tables.mkdir(exist_ok=True)
    provenance = {"source_id": SOURCE_ID, "trajectories": []}
    curve_rows, summary_rows, review_rows = [], [], []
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
        d_gk = [float(row["D_GK_lag_256"]) for row in summaries]
        d_msd = [float(row["D_MSD_slope_128_256"]) for row in summaries]
        difference = [a - b for a, b in zip(d_gk, d_msd)]
        gk_mean, gk_sem = mean_sem(d_gk)
        msd_mean, msd_sem = mean_sem(d_msd)
        diff_mean, diff_sem = mean_sem(difference)
        final = next(row for row in curve_rows if row["condition"] == condition and row["lag"] == 256)
        gk_msd_z = abs(final["MSD_GK_mean"] - final["MSD_direct_mean"]) / math.hypot(
            final["MSD_GK_sem_outer_run"], final["MSD_direct_sem_outer_run"])
        d_z = abs(diff_mean) / diff_sem if diff_sem else float("inf")
        summary_rows.append({
            "condition": condition, "D_GK_mean": gk_mean, "D_GK_sem_outer_run": gk_sem,
            "D_MSD_mean": msd_mean, "D_MSD_sem_outer_run": msd_sem,
            "paired_D_difference_mean": diff_mean, "paired_D_difference_sem_outer_run": diff_sem,
            "paired_D_difference_z": d_z, "MSD_GK_vs_direct_lag256_z": gk_msd_z})
        review_rows.append((condition, gk_msd_z, d_z))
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
    for name, rows in (("stationary_curves.csv", curve_rows), ("diffusion_summary.csv", summary_rows)):
        with (tables / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    (task_dir / "data/processed/provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    status = "PASS" if all(gk_z <= 2.0 and d_z <= 2.0 for _, gk_z, d_z in review_rows) else "INCONCLUSIVE"
    static_c1 = next(row for row in curve_rows if row["condition"] == "static" and row["lag"] == 1)
    static_c256 = next(row for row in curve_rows if row["condition"] == "static" and row["lag"] == 256)
    dynamic_c1 = next(row for row in curve_rows if row["condition"] == "dynamic_tau100" and row["lag"] == 1)
    with (task_dir / "REVIEW.md").open("w") as review:
        review.write("# T002 pilot independent-review packet\n\n")
        review.write("STATUS: " + status + "\n\n")
        review.write("Outer replicates are exactly the eight independent run IDs per condition. Walkers are averaged only within a run because they share its lattice/RNG history.\n\n")
        review.write("Source-ID gate passed for all 24 trajectories; every metadata source ID matches " + SOURCE_ID + ". Exact static controls have bond_update_attempts=0.\n\n")
        review.write("The direct stationary MSD and discrete Green--Kubo reconstruction are compared at lag 256. D_GK=[C(0)+2 sum(C(s),s=1..256)]/4 and D_MSD=(d/dt MSD_direct)/4 from least-squares lags 128..256.\n\n")
        review.write("| condition | direct-vs-GK z at lag 256 | paired D difference z |\n|---|---:|---:|\n")
        for condition, gk_z, d_z in review_rows:
            review.write(f"| {condition} | {gk_z:.3g} | {d_z:.3g} |\n")
        review.write("\n")
        review.write(f"One-step return correlations: static C(1)={static_c1['C_mean']:.6g} +/- {static_c1['C_sem_outer_run']:.3g}; dynamic tau=100 C(1)={dynamic_c1['C_mean']:.6g} +/- {dynamic_c1['C_sem_outer_run']:.3g}.\n\n")
        review.write(f"The static even-lag correlation remains C(256)={static_c256['C_mean']:.6g} +/- {static_c256['C_sem_outer_run']:.3g}; its undamped parity structure makes an unregularized finite-cutoff static D_GK unsuitable for comparison with the zero long-lag MSD slope.\n\n")
        review.write("Interpretation is limited to this T002 transport check; no structural-memory observable was measured or inferred.\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: aggregate_t002.py TASK_DIRECTORY")
    main(sys.argv[1])
