#!/usr/bin/env python3
"""One-shot, refusal-gated T024 held-out reduction under the frozen protocol."""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import shutil
import sys
import tarfile


TASK = pathlib.Path(__file__).resolve().parent
HORIZON = 256
EXPECTED_ARCHIVE_SHA256 = "10cdf7fc94feca7b696eb5f141193ac5d0bdadb243bdb76ac86740aae6911fbc"
EXPECTED_ARCHIVE_BYTES = 23712233
EXPECTED_PROVENANCE_SHA256 = "70c81b4296192b54e9fbcd0a8705221b3ee7c76b58ba326ab5ad5ac865764df5"
EXPECTED_PROVENANCE_BYTES = 31234
OCCUPANCIES = ("p030", "p045")


def _load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, TASK / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STRUCTURAL = _load_module("t024_structural", "reduce_t024_structural.py")
RESPONSE = _load_module("t024_response", "response_score_contracts.py")
T023 = _load_module("t023_velocity", "../T023_walker_centered_structural_renewal_return_memory/reduce_t023.py")
PRODUCTION = _load_module("t024_production", "validate_t024_production.py")


def _sha256(path):
    digest = hashlib.sha256()
    with pathlib.Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def authorized_record_names():
    """Return exactly the 24 permitted records, never T024 development IDs."""
    return [
        *(f"dynamic_{occupancy}_id{run_id}"
          for occupancy in OCCUPANCIES for run_id in range(107, 113)),
        *(f"frozen_{occupancy}_id{run_id}"
          for occupancy in OCCUPANCIES for run_id in range(201, 207)),
    ]


def _payload_names(record_name):
    names = ["metadata.json", "walker_ids.txt", "velocity.bin"]
    if record_name.startswith("dynamic_"):
        names.append("fixed_origin_masks.bin")
    return names


def require_fresh_outputs(results_path, provenance_path):
    if pathlib.Path(results_path).exists() or pathlib.Path(provenance_path).exists():
        raise ValueError("refusing a second T024 held-out reduction: results already exist")


def validate_frozen_provenance_document(provenance):
    """Check the fixed, raw-only production manifest without opening a payload."""
    expected_records = PRODUCTION.production_packet_layout()
    if provenance.get("task") != "T024":
        raise ValueError("production provenance task mismatch")
    if provenance.get("scope") != "immutable blinded raw production packet":
        raise ValueError("production provenance scope mismatch")
    if provenance.get("validation_scope") != "metadata, byte counts, and SHA-256 only":
        raise ValueError("production provenance validation scope mismatch")
    if provenance.get("record_count") != 36 or len(provenance.get("records", [])) != 36:
        raise ValueError("production provenance must contain exactly 36 records")
    archive = provenance.get("archive", {})
    if (archive.get("filename") != "t024_production_raw.tar.gz"
            or archive.get("bytes") != EXPECTED_ARCHIVE_BYTES
            or archive.get("sha256") != EXPECTED_ARCHIVE_SHA256):
        raise ValueError("production provenance archive identity mismatch")
    if [record.get("record") for record in provenance["records"]] != expected_records:
        raise ValueError("production provenance record layout mismatch")
    expected_paths = sum(len(_payload_names(record)) for record in expected_records)
    payloads = [payload for record in provenance["records"] for payload in record.get("payloads", [])]
    if len(payloads) != expected_paths:
        raise ValueError("production provenance must contain exactly 132 payload hashes")
    for record in provenance["records"]:
        expected_names = _payload_names(record["record"])
        if [payload.get("name") for payload in record["payloads"]] != expected_names:
            raise ValueError("production provenance payload layout mismatch")
        for payload in record["payloads"]:
            if not isinstance(payload.get("bytes"), int) or payload["bytes"] < 0:
                raise ValueError("production provenance payload bytes are invalid")
            if not isinstance(payload.get("sha256"), str) or len(payload["sha256"]) != 64:
                raise ValueError("production provenance payload SHA-256 is invalid")
    return provenance


def verify_immutable_inputs(archive_path, provenance_path):
    """Verify raw identities before extracting any permitted response payload."""
    archive, provenance_file = pathlib.Path(archive_path), pathlib.Path(provenance_path)
    if archive.stat().st_size != EXPECTED_ARCHIVE_BYTES or _sha256(archive) != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("immutable T024 raw archive hash or byte count mismatch")
    if (provenance_file.stat().st_size != EXPECTED_PROVENANCE_BYTES
            or _sha256(provenance_file) != EXPECTED_PROVENANCE_SHA256):
        raise ValueError("immutable T024 production provenance hash or byte count mismatch")
    return validate_frozen_provenance_document(json.loads(provenance_file.read_text()))


def extract_authorized_records(archive_path, extraction_root):
    """Write only allowlisted response-held-out and frozen-reference members."""
    extraction_root = pathlib.Path(extraction_root)
    if extraction_root.exists():
        raise ValueError("refusing an existing extraction directory")
    extraction_root.mkdir(parents=True)
    try:
        with tarfile.open(archive_path, mode="r:gz") as archive:
            for record_name in authorized_record_names():
                target = extraction_root / record_name
                target.mkdir()
                for payload_name in _payload_names(record_name):
                    member_name = f"{record_name}/{payload_name}"
                    try:
                        member = archive.getmember(member_name)
                    except KeyError as error:
                        raise ValueError(f"authorised archive member is missing: {member_name}") from error
                    if not member.isfile():
                        raise ValueError(f"authorised archive member is not a file: {member_name}")
                    source = archive.extractfile(member)
                    if source is None:
                        raise ValueError(f"authorised archive member cannot be read: {member_name}")
                    with source, (target / payload_name).open("wb") as destination:
                        shutil.copyfileobj(source, destination, length=1024 * 1024)
    except Exception:
        shutil.rmtree(extraction_root)
        raise
    return extraction_root


def _manifest_by_record(provenance):
    return {record["record"]: record for record in provenance["records"]}


def validate_authorized_payloads(extraction_root, provenance):
    """Hash-check only the extracted allowlist, then validate its frozen metadata."""
    root, expected = pathlib.Path(extraction_root), _manifest_by_record(provenance)
    if {path.name for path in root.iterdir()} != set(authorized_record_names()):
        raise ValueError("extraction contains a non-authorised record")
    for record_name in authorized_record_names():
        directory = root / record_name
        if {path.name for path in directory.iterdir()} != set(_payload_names(record_name)):
            raise ValueError(f"extracted payload layout mismatch for {record_name}")
        for payload in expected[record_name]["payloads"]:
            path = directory / payload["name"]
            if path.stat().st_size != payload["bytes"] or _sha256(path) != payload["sha256"]:
                raise ValueError(f"extracted payload provenance mismatch for {record_name}/{payload['name']}")
        PRODUCTION._validate_record(directory)


def _mean_curves(curves):
    if len(curves) != 6:
        raise ValueError("T024 requires exactly six run-level curves per condition")
    return [sum(values) / len(values) for values in zip(*curves)]


def reduce_authorized_records(extraction_root):
    """Compute only the reviewer-authorised run-level T024 quantities."""
    root = pathlib.Path(extraction_root)
    conditions = {}
    predicted, dynamic, frozen_reference = {}, {}, {}
    for occupancy in OCCUPANCIES:
        frozen_runs = []
        for run_id in range(201, 207):
            record = root / f"frozen_{occupancy}_id{run_id}"
            metadata = json.loads((record / "metadata.json").read_text())
            velocities = T023.load_velocities(record / "velocity.bin", metadata["record_length"], metadata["number_of_walkers_recorded"])
            frozen_runs.append({"run_id": run_id, "c_fr": T023.velocity_correlation(velocities, HORIZON)})
        frozen_mean = _mean_curves([run["c_fr"] for run in frozen_runs])
        heldout_runs = []
        for run_id in range(107, 113):
            record = root / f"dynamic_{occupancy}_id{run_id}"
            metadata = json.loads((record / "metadata.json").read_text())
            structural = STRUCTURAL.reduce_structural_run(record)
            velocities = T023.load_velocities(record / "velocity.bin", metadata["record_length"], metadata["number_of_walkers_recorded"])
            reconstruction = T023.run_reconstruction(velocities, HORIZON)
            predicted_correlation = RESPONSE.predict_dynamic_correlation(structural["q_tr"], frozen_mean)
            heldout_runs.append({
                "run_id": run_id,
                "q_tr": structural["q_tr"],
                "c_dyn": reconstruction["velocity_correlation"],
                "c_hat_dyn": predicted_correlation,
                "direct_msd_horizon": reconstruction["direct_msd_horizon"],
                "actual_green_kubo_msd_horizon": reconstruction["green_kubo_msd_horizon"],
                "predicted_green_kubo_msd_horizon": T023.green_kubo_msd(predicted_correlation, HORIZON),
            })
        predicted[occupancy] = [run["c_hat_dyn"] for run in heldout_runs]
        dynamic[occupancy] = [run["c_dyn"] for run in heldout_runs]
        frozen_reference[occupancy] = frozen_mean
        conditions[occupancy] = {
            "c_fr_by_run": frozen_runs,
            "mean_c_fr": frozen_mean,
            "heldout_runs": heldout_runs,
            "predicted_green_kubo_vs_direct_z": RESPONSE.paired_run_z(
                [run["predicted_green_kubo_msd_horizon"] for run in heldout_runs],
                [run["direct_msd_horizon"] for run in heldout_runs],
            ),
            "actual_green_kubo_vs_direct_reconstruction_z": RESPONSE.paired_run_z(
                [run["actual_green_kubo_msd_horizon"] for run in heldout_runs],
                [run["direct_msd_horizon"] for run in heldout_runs],
            ),
        }
    fraction = RESPONSE.joint_predictive_fraction(predicted, dynamic, frozen_reference)
    disposition = RESPONSE.classify_disposition(
        fraction,
        [conditions[occupancy]["predicted_green_kubo_vs_direct_z"] for occupancy in OCCUPANCIES],
        [conditions[occupancy]["actual_green_kubo_vs_direct_reconstruction_z"] for occupancy in OCCUPANCIES],
    )
    return {
        "task": "T024_lag_resolved_walker_centered_qtr",
        "scope": "one-shot held-out dynamic IDs 107--112 and frozen-reference IDs 201--206 only",
        "horizon": HORIZON,
        "lags": "1..255 for weighted score; 0..255 stored run-level curves",
        "bootstrap_draws": RESPONSE.BOOTSTRAPS,
        "bootstrap_seed": RESPONSE.BOOTSTRAP_SEED,
        "conditions": conditions,
        "joint_predictive_fraction": fraction,
        "disposition": disposition,
    }


def reduce_once(archive_path, production_provenance, results_path, result_provenance_path, work_root):
    require_fresh_outputs(results_path, result_provenance_path)
    provenance = verify_immutable_inputs(archive_path, production_provenance)
    extraction_root = pathlib.Path(work_root) / "t024_authorized_heldout_records"
    extracted = extract_authorized_records(archive_path, extraction_root)
    validate_authorized_payloads(extracted, provenance)
    results = reduce_authorized_records(extracted)
    pathlib.Path(results_path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(results_path).write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    result_provenance = {
        "task": results["task"],
        "raw_archive_sha256": EXPECTED_ARCHIVE_SHA256,
        "raw_archive_bytes": EXPECTED_ARCHIVE_BYTES,
        "production_provenance_sha256": EXPECTED_PROVENANCE_SHA256,
        "authorized_records": authorized_record_names(),
        "results_sha256": _sha256(results_path),
    }
    pathlib.Path(result_provenance_path).write_text(json.dumps(result_provenance, indent=2, sort_keys=True) + "\n")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-authorized-t024-heldout-reduction", action="store_true")
    parser.add_argument("--archive", type=pathlib.Path, default=TASK / "data/t024_production_raw.tar.gz")
    parser.add_argument("--production-provenance", type=pathlib.Path, default=TASK / "PRODUCTION_PROVENANCE.json")
    parser.add_argument("--results", type=pathlib.Path, default=TASK / "results/HELDOUT_REDUCTION.json")
    parser.add_argument("--result-provenance", type=pathlib.Path, default=TASK / "results/HELDOUT_REDUCTION_PROVENANCE.json")
    parser.add_argument("--work-root", type=pathlib.Path, default=TASK / "work")
    arguments = parser.parse_args()
    if not arguments.execute_authorized_t024_heldout_reduction:
        raise SystemExit("refusing reduction without --execute-authorized-t024-heldout-reduction")
    result = reduce_once(
        arguments.archive, arguments.production_provenance, arguments.results,
        arguments.result_provenance, arguments.work_root,
    )
    print(json.dumps({"joint_predictive_fraction": result["joint_predictive_fraction"],
                      "disposition": result["disposition"]}, sort_keys=True))


if __name__ == "__main__":
    main()
