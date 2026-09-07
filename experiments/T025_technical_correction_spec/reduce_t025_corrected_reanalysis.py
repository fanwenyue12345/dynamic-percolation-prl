#!/usr/bin/env python3
"""Refusal-gated corrected reanalysis of the immutable T025 packet.

This reducer writes only correction-specific outputs.  It preserves the
original T025 artifacts and its INCONCLUSIVE classification.
"""

import argparse
import hashlib
import importlib.util
import json
import math
import pathlib
import random
import statistics


AUTHORIZATION = "--execute-authorized-t025-corrected-reanalysis"
CORRECTION_DIR = pathlib.Path(__file__).resolve().parent
ORIGINAL_DIR = CORRECTION_DIR.parent / "T025_event_rate_weighted_green_kubo_accounting"
RESULTS_DIR = CORRECTION_DIR / "results"
RESULTS = RESULTS_DIR / "CORRECTED_REANALYSIS.json"
PROVENANCE = RESULTS_DIR / "CORRECTED_REANALYSIS_PROVENANCE.json"
ARCHIVE = ORIGINAL_DIR / "data" / "t025_prospective_raw.tar.gz"
RAW_PROVENANCE = ORIGINAL_DIR / "PROSPECTIVE_PACKET_PROVENANCE.json"
DEVELOPMENT = ORIGINAL_DIR / "results" / "DEVELOPMENT_RESPONSE.json"
DEVELOPMENT_PROVENANCE = ORIGINAL_DIR / "results" / "DEVELOPMENT_RESPONSE_PROVENANCE.json"
STRUCTURAL = ORIGINAL_DIR / "results" / "HELDOUT_STRUCTURAL_PREDICTIONS.json"
STRUCTURAL_PROVENANCE = ORIGINAL_DIR / "results" / "HELDOUT_STRUCTURAL_PREDICTIONS_PROVENANCE.json"
FINAL = ORIGINAL_DIR / "results" / "FINAL_RESPONSE.json"
FINAL_PROVENANCE = ORIGINAL_DIR / "results" / "FINAL_RESPONSE_PROVENANCE.json"
SPECIFICATION = CORRECTION_DIR / "CORRECTION_SPEC.md"
HORIZON = 256
BOOTSTRAPS = 2000
BOOTSTRAP_SEED = 20260904
MIN_VALID_DRAWS = 1600
OCCUPANCIES = ("p030", "p045")
EXPECTED_SHA256 = {
    "raw_archive": "0f8912f22e727710b2988b55c662d11de963e32cc7a31608d0ee27d50f517017",
    "development_response": "a87773269953a092384035ea285f0cf96f7d6a96658f4fb9916c5616bfed9983",
    "heldout_structural_predictions": "e055708e3a1b9b627de6cd6c717033ee2215fc2111d0c5a9dde6852b576c7566",
    "final_response": "2c61a9e6fc3d92d895d2cd3d08d110d59188edc89e0c519de0e3ba1daeab1fc2",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _original_modules():
    return (
        _load_module("t025_original_final", ORIGINAL_DIR / "freeze_t025_final_response.py"),
    )


def verify_original_artifacts():
    """Validate the raw-to-final frozen source chain before opening velocities."""
    locations = {
        "raw_archive": ARCHIVE,
        "development_response": DEVELOPMENT,
        "heldout_structural_predictions": STRUCTURAL,
        "final_response": FINAL,
    }
    hashes = {name: sha256_file(path) for name, path in locations.items()}
    for name, expected in EXPECTED_SHA256.items():
        if hashes[name] != expected:
            raise ValueError(f"original {name} SHA-256 disagrees with the frozen T025 record")

    raw = json.loads(RAW_PROVENANCE.read_text())
    development_provenance = json.loads(DEVELOPMENT_PROVENANCE.read_text())
    structural_provenance = json.loads(STRUCTURAL_PROVENANCE.read_text())
    final_provenance = json.loads(FINAL_PROVENANCE.read_text())
    if raw.get("archive", {}).get("sha256") != hashes["raw_archive"]:
        raise ValueError("raw packet provenance does not match the original archive")
    if development_provenance.get("development_response_sha256") != hashes["development_response"]:
        raise ValueError("development provenance does not match its original artifact")
    if structural_provenance.get("heldout_structural_predictions_sha256") != hashes["heldout_structural_predictions"]:
        raise ValueError("held-out provenance does not match its original artifact")
    if final_provenance.get("final_response_sha256") != hashes["final_response"]:
        raise ValueError("final provenance does not match its original artifact")
    if structural_provenance.get("frozen_development_response_sha256") != hashes["development_response"]:
        raise ValueError("structural artifact is not linked to the original development response")
    if final_provenance.get("source_archive_sha256") != hashes["raw_archive"]:
        raise ValueError("final artifact is not linked to the original raw archive")
    if final_provenance.get("frozen_development_response_sha256") != hashes["development_response"]:
        raise ValueError("final artifact is not linked to the original development response")
    if final_provenance.get("frozen_structural_predictions_sha256") != hashes["heldout_structural_predictions"]:
        raise ValueError("final artifact is not linked to the original held-out prediction")
    return raw, hashes


def _validate_velocities(velocities, horizon):
    if not velocities or horizon < 1 or horizon > len(velocities):
        raise ValueError("horizon must fit a non-empty velocity record")
    walkers = len(velocities[0])
    if walkers == 0 or any(len(row) != walkers for row in velocities):
        raise ValueError("velocity record must have a fixed positive walker count")
    return walkers


def matched_window_metrics(velocities, horizon=HORIZON):
    """Direct and exact matched-window finite-record transport quantities.

    The direct path uses cumulative displacements.  The reconstruction path
    independently rolls each length-H window, separating its diagonal velocity
    norm from its full signed off-diagonal pair contribution.
    """
    walkers = _validate_velocities(velocities, horizon)
    origins = len(velocities) - horizon + 1
    direct_total = 0.0
    diagonal_total = 0.0
    pair_total = 0.0
    for walker in range(walkers):
        prefix_x, prefix_y = [0], [0]
        for row in velocities:
            dx, dy = row[walker]
            prefix_x.append(prefix_x[-1] + dx)
            prefix_y.append(prefix_y[-1] + dy)
        for origin in range(origins):
            dx = prefix_x[origin + horizon] - prefix_x[origin]
            dy = prefix_y[origin + horizon] - prefix_y[origin]
            direct_total += dx * dx + dy * dy

        sum_x = sum(velocities[offset][walker][0] for offset in range(horizon))
        sum_y = sum(velocities[offset][walker][1] for offset in range(horizon))
        diagonal = sum(
            velocities[offset][walker][0] ** 2 + velocities[offset][walker][1] ** 2
            for offset in range(horizon)
        )
        for origin in range(origins):
            square = sum_x * sum_x + sum_y * sum_y
            diagonal_total += diagonal
            pair_total += square - diagonal
            if origin + horizon < len(velocities):
                left = velocities[origin][walker]
                right = velocities[origin + horizon][walker]
                sum_x += right[0] - left[0]
                sum_y += right[1] - left[1]
                diagonal += right[0] ** 2 + right[1] ** 2 - left[0] ** 2 - left[1] ** 2

    normalization = origins * walkers
    direct = direct_total / normalization
    c0_window = diagonal_total / (normalization * horizon)
    signed_return = pair_total / normalization
    reconstructed = horizon * c0_window + signed_return
    return {
        "direct_msd_horizon": direct,
        "C_window_0": c0_window,
        "instantaneous_contribution": horizon * c0_window,
        "signed_return_contribution": signed_return,
        "matched_green_kubo_msd_horizon": reconstructed,
        "identity_residual": direct - reconstructed,
        "origins": origins,
        "walkers": walkers,
    }


def draw_development_deltas(run_contrasts, development_sample, required_masks):
    """Recompute every required delta[m] from one sampled development multiset."""
    deltas = {}
    for mask in required_masks:
        values = [run_contrasts[run_id][mask] for run_id in development_sample
                  if mask in run_contrasts[run_id]]
        if len(values) < 4:
            return None
        deltas[mask] = statistics.fmean(values)
    return deltas


def bootstrap_schedule(seed, development_ids, heldout_ids, static_ids, draws, sample_size):
    generator = random.Random(seed)
    def sample(ids):
        return tuple(ids[generator.randrange(len(ids))] for _ in range(sample_size))
    return tuple({
        "development": sample(development_ids),
        "heldout_dynamic": sample(heldout_ids),
        "static": sample(static_ids),
    } for _ in range(draws))


def _summary(values):
    if not values:
        return None
    mean = statistics.fmean(values)
    standard_deviation = statistics.stdev(values) if len(values) > 1 else 0.0
    z = 0.0 if standard_deviation == 0.0 and mean == 0.0 else (
        math.inf if standard_deviation == 0.0 else abs(mean) / standard_deviation
    )
    sign = 1 if mean > 0.0 else -1 if mean < 0.0 else 0
    same_signed_fraction = statistics.fmean(
        1.0 if value != 0.0 and (value > 0.0) == (mean > 0.0) else 0.0
        for value in values
    ) if mean != 0.0 else 0.0
    return {"mean": mean, "sd": standard_deviation, "z": z,
            "sign": sign, "same_signed_fraction": same_signed_fraction}


def _mean_metrics(sample, metrics):
    keys = ("instantaneous_contribution", "signed_return_contribution", "direct_msd_horizon",
            "matched_green_kubo_msd_horizon", "identity_residual")
    return {key: statistics.fmean(metrics[run_id][key] for run_id in sample) for key in keys}


def _condition_inputs(label, development, structural, velocity_records):
    dev_condition = development["conditions"][label]
    structural_condition = structural["conditions"][label]
    required_masks = tuple(dev_condition["S_dev"])
    if required_masks != tuple(structural_condition["S_dev"]):
        raise ValueError(f"{label} frozen development and structural masks disagree")
    run_contrasts = {run_id: {} for run_id in range(301, 307)}
    for mask_text, records in dev_condition["run_level_by_mask"].items():
        mask = int(mask_text)
        for record in records:
            run_contrasts[record["run_id"]][mask] = record["delta"]
    pi_by_run = {
        record["run_id"]: {int(mask): value for mask, value in record["pi"].items()}
        for record in structural_condition["runs"]
    }
    dynamic_metrics = {packet["run_id"]: matched_window_metrics(packet["velocities"])
                       for packet in velocity_records[label]["dynamic"]}
    static_metrics = {packet["run_id"]: matched_window_metrics(packet["velocities"])
                      for packet in velocity_records[label]["static"]}
    if sorted(pi_by_run) != list(range(307, 313)):
        raise ValueError(f"{label} held-out IDs disagree with the frozen protocol")
    if sorted(dynamic_metrics) != list(range(307, 313)) or sorted(static_metrics) != list(range(401, 407)):
        raise ValueError(f"{label} velocity IDs disagree with the frozen protocol")
    return required_masks, run_contrasts, pi_by_run, dynamic_metrics, static_metrics


def bootstrap_condition(required_masks, run_contrasts, pi_by_run, dynamic_metrics, static_metrics):
    schedule = bootstrap_schedule(
        BOOTSTRAP_SEED, tuple(range(301, 307)), tuple(range(307, 313)), tuple(range(401, 407)),
        BOOTSTRAPS, 6,
    )
    values = {"P": [], "instantaneous": [], "signed_return": [], "DeltaM": [],
              "return_residual": [], "direct_residual": [], "auxiliary_residual": []}
    invalid_draws = 0
    for draw in schedule:
        deltas = draw_development_deltas(run_contrasts, draw["development"], required_masks)
        if deltas is None:
            invalid_draws += 1
            continue
        predictions = [sum(pi_by_run[run_id][mask] * deltas[mask] for mask in required_masks)
                       for run_id in draw["heldout_dynamic"]]
        dynamic = _mean_metrics(draw["heldout_dynamic"], dynamic_metrics)
        static = _mean_metrics(draw["static"], static_metrics)
        p_value = statistics.fmean(predictions)
        instantaneous = dynamic["instantaneous_contribution"] - static["instantaneous_contribution"]
        signed_return = dynamic["signed_return_contribution"] - static["signed_return_contribution"]
        delta_m = dynamic["direct_msd_horizon"] - static["direct_msd_horizon"]
        values["P"].append(p_value)
        values["instantaneous"].append(instantaneous)
        values["signed_return"].append(signed_return)
        values["DeltaM"].append(delta_m)
        values["return_residual"].append(signed_return - p_value)
        values["direct_residual"].append(delta_m - p_value)
        values["auxiliary_residual"].append(delta_m - (instantaneous + p_value))
    valid_draws = BOOTSTRAPS - invalid_draws
    return {
        "draws": BOOTSTRAPS, "seed": BOOTSTRAP_SEED, "valid_draws": valid_draws,
        "invalid_draws": invalid_draws,
        "eligibility": "INCONCLUSIVE" if valid_draws < MIN_VALID_DRAWS else "VALID",
        "P": _summary(values["P"]),
        "instantaneous": _summary(values["instantaneous"]),
        "signed_return": _summary(values["signed_return"]),
        "DeltaM": _summary(values["DeltaM"]),
        "return_residual_DeltaB_minus_P": _summary(values["return_residual"]),
        "direct_residual_DeltaM_minus_P": _summary(values["direct_residual"]),
        "auxiliary_residual_DeltaM_minus_instantaneous_plus_P": _summary(values["auxiliary_residual"]),
    }


def reduce_corrected_reanalysis():
    if RESULTS.exists() or PROVENANCE.exists():
        raise FileExistsError("refusing to overwrite corrected T025 reanalysis outputs")
    raw_provenance, original_hashes = verify_original_artifacts()
    final_module, = _original_modules()
    development = json.loads(DEVELOPMENT.read_text())
    structural = json.loads(STRUCTURAL.read_text())
    velocity_records = final_module._load_authorized_velocities(raw_provenance)
    conditions = {}
    for label in OCCUPANCIES:
        inputs = _condition_inputs(label, development, structural, velocity_records)
        required_masks, run_contrasts, pi_by_run, dynamic_metrics, static_metrics = inputs
        bootstrap = bootstrap_condition(*inputs)
        identity_residuals = [metric["identity_residual"] for metric in dynamic_metrics.values()] + [
            metric["identity_residual"] for metric in static_metrics.values()
        ]
        if max(abs(value) for value in identity_residuals) > 1.0e-12:
            raise ValueError(f"{label} matched-window identity failed numerical tolerance")
        conditions[label] = {
            "required_supported_masks": list(required_masks),
            "dynamic_run_metrics": dynamic_metrics,
            "static_run_metrics": static_metrics,
            "max_abs_identity_residual": max(abs(value) for value in identity_residuals),
            "bootstrap": bootstrap,
        }
    artifact = {
        "task": "T025_technical_correction_spec",
        "phase": "corrected_reanalysis_of_already_inspected_data",
        "original_t025_disposition": "INCONCLUSIVE",
        "corrected_reanalysis_reclassifies_original": False,
        "horizon": HORIZON,
        "bootstrap_draws": BOOTSTRAPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "minimum_valid_draws": MIN_VALID_DRAWS,
        "conditions": conditions,
        "accounting_note": "The auxiliary residual adds measured instantaneous motion to P and is not the original event-only prediction.",
    }
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n")
    provenance = {
        "task": artifact["task"], "phase": artifact["phase"],
        "original_artifact_sha256": original_hashes,
        "correction_specification_sha256": sha256_file(SPECIFICATION),
        "correction_reducer_sha256": sha256_file(__file__),
        "corrected_reanalysis_sha256": sha256_file(RESULTS),
        "authorised_velocity_members": final_module.response_velocity_member_names(),
        "original_artifacts_modified": False,
    }
    PROVENANCE.write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(AUTHORIZATION, action="store_true", dest="authorized")
    arguments = parser.parse_args()
    if not arguments.authorized:
        parser.error(f"refusing corrected reanalysis: pass {AUTHORIZATION}")
    print(json.dumps(reduce_corrected_reanalysis(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
