#!/usr/bin/env python3
"""Evaluate only the pre-sealed T016 finite-horizon candidate relations."""

import csv
import hashlib
import json
import math
import sys
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def candidate_time(candidate_id, t_explore, tau_bond):
    if candidate_id == "C1_static_exploration":
        return t_explore
    if candidate_id == "C2_bond_renewal":
        return tau_bond
    if candidate_id == "C3_serial_exploration_plus_renewal":
        return t_explore + tau_bond
    raise ValueError(f"unknown frozen candidate: {candidate_id}")


def read_csv(path):
    with Path(path).open(newline="") as handle:
        return list(csv.DictReader(handle))


def finite_or_none(value):
    return None if value in (None, "") else float(value)


def main(task_arg):
    task = Path(task_arg).resolve()
    root = task.parents[1]
    packet = json.loads((task / "FROZEN_CANDIDATES.json").read_text())
    for item in packet["inputs"].values():
        path = root / item["path"]
        if sha256(path) != item["sha256"]:
            raise ValueError(f"frozen input hash mismatch: {item['path']}")

    summary_rows = read_csv(root / packet["inputs"]["t015_summary"]["path"])
    candidates = packet["candidates"]
    output_rows = []
    candidate_counts = {item["id"]: {"eligible": 0, "compatible": 0, "incompatible": 0} for item in candidates}
    overlap = {}

    for row in summary_rows:
        t_explore = finite_or_none(row["static_t_explore_spectral"])
        if t_explore is None:
            continue
        tau_bond = float(row["tau_bond"])
        rmst = float(row["restricted_mean_H"])
        rmst_low = float(row["rmst_ci95_low"])
        rmst_high = float(row["rmst_ci95_high"])
        k_observed = 1.0 / rmst
        x = tau_bond / t_explore
        K_observed = t_explore * k_observed
        K_low = t_explore / rmst_high
        K_high = t_explore / rmst_low
        m2 = float(row["displacement_m2"])
        g_corr = finite_or_none(row["g_corr_lag32"])
        resolved = row["correlation_status"] == "resolved" and g_corr is not None
        D_episode = k_observed * m2 * g_corr / 4.0 if resolved else None

        overlap.setdefault(row["size_bin"], set()).add(int(tau_bond))
        for candidate in candidates:
            t_candidate = candidate_time(candidate["id"], t_explore, tau_bond)
            K_predicted = t_explore / t_candidate
            compatible = K_low <= K_predicted <= K_high
            counts = candidate_counts[candidate["id"]]
            counts["eligible"] += 1
            counts["compatible" if compatible else "incompatible"] += 1
            D_candidate = m2 * g_corr / (4.0 * t_candidate) if resolved else None
            output_rows.append(
                {
                    "candidate_id": candidate["id"],
                    "tau_bond": int(tau_bond),
                    "size_bin": row["size_bin"],
                    "t_explore": t_explore,
                    "x_tau_over_t_explore": x,
                    "restricted_mean_H": rmst,
                    "K_observed": K_observed,
                    "K_ci95_proxy_low": K_low,
                    "K_ci95_proxy_high": K_high,
                    "K_predicted": K_predicted,
                    "rate_compatible": compatible,
                    "displacement_m2": m2,
                    "g_corr_lag32": g_corr,
                    "correlation_status": row["correlation_status"],
                    "D_episode_H": D_episode,
                    "D_candidate": D_candidate,
                    "D_status": "resolved" if resolved else "NA (unresolved g_corr)",
                }
            )

    if not output_rows:
        raise ValueError("no T015 rows with supported static exploration time")
    out = task / "production" / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    fields = list(output_rows[0])
    with (out / "candidate_comparison.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(output_rows)

    shared_bins = sorted(name for name, taus in overlap.items() if taus == {1000, 10000})
    any_falsified = any(counts["incompatible"] for counts in candidate_counts.values())
    result = {
        "frozen_candidate_packet_sha256": sha256(task / "FROZEN_CANDIDATES.json"),
        "eligible_rate_rows": len({(row["tau_bond"], row["size_bin"]) for row in output_rows}),
        "eligible_diffusivity_rows": sum(1 for row in output_rows if row["D_status"] == "resolved") // len(candidates),
        "candidate_counts": candidate_counts,
        "two_tau_shared_size_bins": shared_bins,
        "existing_data_discrimination": "sufficient to falsify at least one frozen no-fit candidate" if any_falsified else "insufficient to falsify a frozen candidate",
        "additional_tau_required": False if any_falsified else True,
        "scope_limit": "This compares only the three frozen finite-horizon no-fit candidates; it neither fits nor selects an unrestricted law.",
    }
    (out / "comparison_summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
