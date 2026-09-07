#!/usr/bin/env python3
"""One-shot T025 final response reduction from the authorised velocity payloads."""

import argparse
import hashlib
import json
import math
import pathlib
import random
import statistics
import tarfile


AUTHORIZATION = "--execute-authorized-t025-final-response"
TASK_DIR = pathlib.Path(__file__).resolve().parent
ARCHIVE = TASK_DIR / "data/t025_prospective_raw.tar.gz"
RAW_PROVENANCE = TASK_DIR / "PROSPECTIVE_PACKET_PROVENANCE.json"
DEVELOPMENT_RESPONSE = TASK_DIR / "results/DEVELOPMENT_RESPONSE.json"
DEVELOPMENT_PROVENANCE = TASK_DIR / "results/DEVELOPMENT_RESPONSE_PROVENANCE.json"
STRUCTURAL = TASK_DIR / "results/HELDOUT_STRUCTURAL_PREDICTIONS.json"
STRUCTURAL_PROVENANCE = TASK_DIR / "results/HELDOUT_STRUCTURAL_PREDICTIONS_PROVENANCE.json"
RESULTS = TASK_DIR / "results/FINAL_RESPONSE.json"
RESULT_PROVENANCE = TASK_DIR / "results/FINAL_RESPONSE_PROVENANCE.json"
HORIZON = 256
STEPS = 1024
WALKERS = 64
BOOTSTRAPS = 2000
BOOTSTRAP_SEED = 20260904
OCCUPANCIES = ("p030", "p045")


def response_velocity_member_names():
    """Return the exact response-phase archive allowlist: velocity bytes only."""
    return tuple(
        f"prospective_raw/{mode}/{label}_run{run_id}/velocity.bin"
        for mode, run_ids in (("dynamic_heldout", range(307, 313)),
                              ("static_reference", range(401, 407)))
        for label in OCCUPANCIES
        for run_id in run_ids
    )


def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def dot(left, right):
    return left[0] * right[0] + left[1] * right[1]


def mean_return_budget(velocities, horizon):
    return statistics.fmean(
        2.0 * sum((horizon - lag) * dot(velocities[time][walker], velocities[time + lag][walker])
                  for lag in range(1, horizon))
        for time in range(len(velocities) - horizon + 1)
        for walker in range(len(velocities[0]))
    )


def direct_msd_at_horizon(velocities, horizon):
    displacements = []
    for time in range(len(velocities) - horizon + 1):
        for walker in range(len(velocities[0])):
            dx = sum(velocities[time + lag][walker][0] for lag in range(horizon))
            dy = sum(velocities[time + lag][walker][1] for lag in range(horizon))
            displacements.append(dx * dx + dy * dy)
    return statistics.fmean(displacements)


def velocity_correlation(velocities, horizon):
    return [
        statistics.fmean(
            dot(left, right)
            for time in range(len(velocities) - lag)
            for left, right in zip(velocities[time], velocities[time + lag])
        )
        for lag in range(horizon)
    ]


def green_kubo_msd(correlation, horizon):
    return horizon * correlation[0] + 2.0 * sum(
        (horizon - lag) * correlation[lag] for lag in range(1, horizon)
    )


def run_response_metrics(velocities, horizon=HORIZON):
    if horizon < 1 or horizon > len(velocities) or not velocities or not velocities[0]:
        raise ValueError("invalid frozen velocity horizon")
    walkers = len(velocities[0])
    if any(len(row) != walkers for row in velocities):
        raise ValueError("inconsistent velocity walker dimensions")
    correlation = velocity_correlation(velocities, horizon)
    direct = direct_msd_at_horizon(velocities, horizon)
    reconstructed = green_kubo_msd(correlation, horizon)
    return {
        "mean_return_budget": mean_return_budget(velocities, horizon),
        "direct_msd_horizon": direct,
        "c0": correlation[0],
        "green_kubo_msd_horizon": reconstructed,
        "green_kubo_identity_residual": direct - reconstructed,
    }


def outer_run_z(values):
    if len(values) < 2:
        raise ValueError("outer-run z requires at least two values")
    mean = statistics.fmean(values)
    standard_error = statistics.stdev(values) / math.sqrt(len(values))
    if standard_error == 0.0:
        return 0.0 if mean == 0.0 else math.inf
    return abs(mean) / standard_error


def bootstrap_condition(dynamic, static):
    """Fixed, independent outer-run bootstrap with frozen P values only."""
    if len(dynamic) != 6 or len(static) != 6:
        raise ValueError("T025 requires exactly six dynamic and six static runs")
    generator = random.Random(BOOTSTRAP_SEED)
    residual_b, residual_m = [], []
    for _ in range(BOOTSTRAPS):
        dynamic_sample = [dynamic[generator.randrange(6)] for _ in range(6)]
        static_sample = [static[generator.randrange(6)] for _ in range(6)]
        mean_prediction = statistics.fmean(run["prediction_P"] for run in dynamic_sample)
        delta_b = (statistics.fmean(run["mean_return_budget"] for run in dynamic_sample)
                   - statistics.fmean(run["mean_return_budget"] for run in static_sample))
        delta_m = (statistics.fmean(run["direct_msd_horizon"] for run in dynamic_sample)
                   - statistics.fmean(run["direct_msd_horizon"] for run in static_sample))
        residual_b.append(delta_b - mean_prediction)
        residual_m.append(delta_m - mean_prediction)
    def summary(values):
        mean = statistics.fmean(values)
        standard_deviation = statistics.stdev(values)
        if standard_deviation == 0.0:
            z = 0.0 if mean == 0.0 else math.inf
        else:
            z = abs(mean) / standard_deviation
        sign = 1 if mean > 0.0 else -1 if mean < 0.0 else 0
        same_signed_fraction = statistics.fmean(
            1.0 if (value > 0.0) == (mean > 0.0) and value != 0.0 and mean != 0.0 else 0.0
            for value in values
        )
        return {"mean": mean, "sd": standard_deviation, "z": z,
                "sign": sign, "same_signed_fraction": same_signed_fraction}
    return {"draws": BOOTSTRAPS, "seed": BOOTSTRAP_SEED, "valid_draws": BOOTSTRAPS,
            "residual_B": summary(residual_b), "residual_M": summary(residual_m)}


def _parse_velocities(payload):
    if len(payload) != STEPS * WALKERS * 2:
        raise ValueError("velocity payload has an unexpected byte length")
    signed = [byte if byte < 128 else byte - 256 for byte in payload]
    flat = [(signed[index], signed[index + 1]) for index in range(0, len(signed), 2)]
    return [flat[index * WALKERS:(index + 1) * WALKERS] for index in range(STEPS)]


def _verify_frozen_inputs():
    raw = json.loads(RAW_PROVENANCE.read_text())
    development_provenance = json.loads(DEVELOPMENT_PROVENANCE.read_text())
    structural_provenance = json.loads(STRUCTURAL_PROVENANCE.read_text())
    if sha256_file(ARCHIVE) != raw["archive"]["sha256"]:
        raise ValueError("raw archive hash disagrees with raw provenance")
    if sha256_file(DEVELOPMENT_RESPONSE) != development_provenance["development_response_sha256"]:
        raise ValueError("development response hash disagrees with provenance")
    if sha256_file(STRUCTURAL) != structural_provenance["heldout_structural_predictions_sha256"]:
        raise ValueError("held-out structural hash disagrees with provenance")
    if structural_provenance["frozen_development_response_sha256"] != sha256_file(DEVELOPMENT_RESPONSE):
        raise ValueError("structural artifact is not linked to the frozen development response")
    return raw, json.loads(STRUCTURAL.read_text())


def _load_authorized_velocities(raw_provenance):
    expected_hashes = {item["relative_path"]: item["sha256"] for item in raw_provenance["raw_file_hashes"]}
    records = {label: {"dynamic": [], "static": []} for label in OCCUPANCIES}
    with tarfile.open(ARCHIVE, "r:gz") as archive:
        for mode, target, run_ids in (("dynamic_heldout", "dynamic", range(307, 313)),
                                      ("static_reference", "static", range(401, 407))):
            for label in OCCUPANCIES:
                for run_id in run_ids:
                    member_name = f"prospective_raw/{mode}/{label}_run{run_id}/velocity.bin"
                    relative_name = member_name.removeprefix("prospective_raw/")
                    if relative_name not in expected_hashes:
                        raise ValueError(f"missing raw provenance hash for {relative_name}")
                    stream = archive.extractfile(archive.getmember(member_name))
                    if stream is None:
                        raise ValueError(f"cannot open authorised payload {member_name}")
                    payload = stream.read()
                    if sha256_bytes(payload) != expected_hashes[relative_name]:
                        raise ValueError(f"payload hash mismatch for {relative_name}")
                    records[label][target].append({"run_id": run_id, "velocities": _parse_velocities(payload),
                                                   "velocity_sha256": sha256_bytes(payload)})
    return records


def _failure_channel(conditions, quantity):
    details = [conditions[label]["bootstrap"][quantity] for label in OCCUPANCIES]
    return all(item["z"] >= 5.0 and item["same_signed_fraction"] >= 0.95 for item in details) and len({item["sign"] for item in details}) == 1


def _disposition(conditions):
    technical = all(condition["coverage_pass"] and condition["valid_schema"]
                    and condition["bootstrap"]["valid_draws"] >= 1600
                    and condition["dynamic_reconstruction_z"] <= 2.0
                    and condition["static_reconstruction_z"] <= 2.0
                    for condition in conditions.values())
    if technical and all(condition["bootstrap"]["residual_B"]["z"] <= 2.0
                          and condition["bootstrap"]["residual_M"]["z"] <= 2.0
                          for condition in conditions.values()):
        return "PASS"
    if technical and (_failure_channel(conditions, "residual_B")
                      or _failure_channel(conditions, "residual_M")):
        return "FAIL"
    return "INCONCLUSIVE"


def freeze_final_response():
    if RESULTS.exists() or RESULT_PROVENANCE.exists():
        raise FileExistsError("refusing to overwrite T025 final response artifact")
    raw_provenance, structural = _verify_frozen_inputs()
    velocities = _load_authorized_velocities(raw_provenance)
    conditions = {}
    for label in OCCUPANCIES:
        structural_runs = structural["conditions"][label]["runs"]
        if [run["run_id"] for run in structural_runs] != list(range(307, 313)):
            raise ValueError("structural held-out IDs disagree with frozen response protocol")
        prediction_by_id = {run["run_id"]: run["prediction_P"] for run in structural_runs}
        dynamic = [{"run_id": packet["run_id"], "prediction_P": prediction_by_id[packet["run_id"]],
                    "velocity_sha256": packet["velocity_sha256"],
                    **run_response_metrics(packet["velocities"])} for packet in velocities[label]["dynamic"]]
        static = [{"run_id": packet["run_id"], "velocity_sha256": packet["velocity_sha256"],
                   **run_response_metrics(packet["velocities"])} for packet in velocities[label]["static"]]
        delta_b = statistics.fmean(run["mean_return_budget"] for run in dynamic) - statistics.fmean(run["mean_return_budget"] for run in static)
        delta_m = statistics.fmean(run["direct_msd_horizon"] for run in dynamic) - statistics.fmean(run["direct_msd_horizon"] for run in static)
        delta_c0 = statistics.fmean(run["c0"] for run in dynamic) - statistics.fmean(run["c0"] for run in static)
        bootstrap = bootstrap_condition(dynamic, static)
        conditions[label] = {
            "heldout_dynamic_runs": dynamic, "static_reference_runs": static,
            "mean_prediction_P": statistics.fmean(run["prediction_P"] for run in dynamic),
            "DeltaB": delta_b, "DeltaM": delta_m, "DeltaC0": delta_c0,
            "green_kubo_identity_residual": delta_m - (HORIZON * delta_c0 + delta_b),
            "dynamic_reconstruction_z": outer_run_z([run["green_kubo_identity_residual"] for run in dynamic]),
            "static_reconstruction_z": outer_run_z([run["green_kubo_identity_residual"] for run in static]),
            "coverage_pass": all(run["q_event"] >= 0.80 for run in structural_runs),
            "valid_schema": True, "bootstrap": bootstrap,
        }
    artifact = {"task": "T025_event_rate_weighted_green_kubo_accounting", "phase": "final_response_only",
                "access_scope": "dynamic-held-out IDs 307--312 velocity.bin and static-reference IDs 401--406 velocity.bin only",
                "horizon": HORIZON, "bootstrap_draws": BOOTSTRAPS, "bootstrap_seed": BOOTSTRAP_SEED,
                "conditions": conditions, "disposition": _disposition(conditions)}
    RESULTS.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    provenance = {"task": artifact["task"], "phase": artifact["phase"], "access_scope": artifact["access_scope"],
                  "source_archive_sha256": sha256_file(ARCHIVE), "frozen_development_response_sha256": sha256_file(DEVELOPMENT_RESPONSE),
                  "frozen_structural_predictions_sha256": sha256_file(STRUCTURAL),
                  "authorised_velocity_members": response_velocity_member_names(), "final_response_sha256": sha256_file(RESULTS)}
    RESULT_PROVENANCE.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(AUTHORIZATION, action="store_true", dest="authorized")
    arguments = parser.parse_args()
    if not arguments.authorized:
        parser.error(f"refusing final response: pass {AUTHORIZATION}")
    print(json.dumps(freeze_final_response(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
