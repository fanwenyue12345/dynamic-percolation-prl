#!/usr/bin/env python3
"""Manifest-driven outcome-blind T012 recorder-reader-estimator runner."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
from typing import Any, Optional

from scripts.t012_inference import (
    BOOTSTRAP_SEED, PERMUTATION_SEED, bootstrap_results, evaluate_slots,
    full_permutation_pvalue, full_permutations,
)
from scripts.t012_physical_adapter import (
    ContractError, REQUIRED_IDS, RETURN_SPAN, SEALED_INFERENCE_SHA256, STRUCTURAL_SPAN,
    load_run_packets, validate_manifest,
)


PACKAGE = pathlib.Path(__file__).resolve().parents[1]
INFERENCE = PACKAGE / "scripts" / "t012_inference.py"
ADAPTER = PACKAGE / "scripts" / "t012_physical_adapter.py"
RUNNER = pathlib.Path(__file__).resolve()


def _sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _runtime_inference_sha256() -> str:
    """Return the bytes actually about to be imported by this runner."""
    return _sha256(INFERENCE)


def _assert_sealed_runtime_inference() -> None:
    actual = _runtime_inference_sha256()
    if actual != SEALED_INFERENCE_SHA256:
        raise ContractError(
            "runtime sealed estimator sha256 mismatch: "
            f"expected {SEALED_INFERENCE_SHA256}, got {actual}"
        )


def classify_physical_result(data_class: str, statistical_gates_pass: bool) -> str:
    """Map frozen gates to an unambiguous physical-result classification."""
    if data_class == "synthetic_raw_shaped_fixture":
        return "SYNTHETIC_FIXTURE_ONLY"
    return "PASS" if statistical_gates_pass else "FAIL_INCONCLUSIVE"


def _write_json(path: pathlib.Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _source_hashes(validated: dict[str, Any]) -> dict[str, Any]:
    return {
        "sealed_estimator_sha256": SEALED_INFERENCE_SHA256,
        "manifest_sha256": validated["manifest_sha256"],
        "raw_artifacts": validated["raw_artifact_hashes"],
        "runner_sources": [
            {"path": str(path.relative_to(PACKAGE)), "sha256": _sha256(path)}
            for path in (INFERENCE, ADAPTER, RUNNER)
        ],
    }


def _decision_payload(
    observed: Any, data_class: str, statistical_gates_pass: bool,
    failure: Optional[str] = None,
) -> dict[str, Any]:
    physical_result = classify_physical_result(data_class, statistical_gates_pass)
    return {
        "decision_schema": "t012-decision-v1",
        "decision": physical_result,
        "physical_result": physical_result,
        "input_data_class": data_class,
        "observed_rho_even": observed.rho_even,
        "observed_rho_odd": observed.rho_odd,
        "observed_failure": failure or observed.failure,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "permutation_seed": PERMUTATION_SEED,
        "bootstrap_draws": 10_000,
        "full_permutations": 20_000,
        "statistical_gates_pass": statistical_gates_pass,
        "structural_persistence_span": STRUCTURAL_SPAN,
        "return_persistence_span": RETURN_SPAN,
    }


def run_manifest(manifest_path: pathlib.Path, output: pathlib.Path) -> dict[str, Any]:
    """Validate one manifest, invoke the unchanged estimator, and write audit data."""
    _assert_sealed_runtime_inference()
    validated = validate_manifest(manifest_path)
    packets = load_run_packets(validated)
    output = output.resolve()
    if output.exists() and any(output.iterdir()):
        raise ValueError("output directory must be absent or empty")
    output.mkdir(parents=True, exist_ok=True)
    (output / "manifest.json").write_bytes(validated["manifest_path"].read_bytes())
    _write_json(output / "source_hashes.json", _source_hashes(validated))
    _write_json(output / "seeds.json", {"bootstrap_seed": BOOTSTRAP_SEED, "permutation_seed": PERMUTATION_SEED, "bootstrap_draws": 10_000, "full_permutations": 20_000})
    observed = evaluate_slots(packets, REQUIRED_IDS, STRUCTURAL_SPAN, RETURN_SPAN)
    _write_json(output / "estimator_table.json", {"estimates": [item.__dict__ for item in observed.estimates]})
    if observed.failure:
        decision = _decision_payload(
            observed, validated["manifest"]["data_class"], False, observed.failure,
        )
        _write_json(output / "decision.json", decision)
        return decision

    bootstrap = bootstrap_results(packets, structural_span=STRUCTURAL_SPAN, return_span=RETURN_SPAN)
    with (output / "bootstrap_draws.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["draw", "slot_ids", "rho_even", "rho_odd", "failure"])
        for index, draw in enumerate(bootstrap, 1):
            writer.writerow([index, ";".join(map(str, draw.slot_ids)), "UNDEFINED" if draw.rho_even is None else format(draw.rho_even, ".17g"), "UNDEFINED" if draw.rho_odd is None else format(draw.rho_odd, ".17g"), draw.failure or ""])
    permutations = list(full_permutations(20_000, len(REQUIRED_IDS)))
    structural = [item.structural_crossing for item in observed.estimates]
    even = [item.even_crossing for item in observed.estimates]
    odd = [item.odd_crossing for item in observed.estimates]
    _, p_even, even_statistics = full_permutation_pvalue(structural, even, permutations)
    _, p_odd, odd_statistics = full_permutation_pvalue(structural, odd, permutations)
    with (output / "permutation_draws.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["draw", "permutation", "rho_even", "rho_odd"])
        for index, (permutation, value_even, value_odd) in enumerate(zip(permutations, even_statistics, odd_statistics), 1):
            writer.writerow([index, ";".join(map(str, permutation)), format(value_even, ".17g"), format(value_odd, ".17g")])
    failures = [draw.failure for draw in bootstrap if draw.failure]
    lower_even = None if failures else sorted(draw.rho_even for draw in bootstrap if draw.rho_even is not None)[249]
    lower_odd = None if failures else sorted(draw.rho_odd for draw in bootstrap if draw.rho_odd is not None)[249]
    statistical_pass = not failures and observed.rho_even is not None and observed.rho_odd is not None and observed.rho_even >= .40 and observed.rho_odd >= .40 and lower_even is not None and lower_odd is not None and lower_even > 0.0 and lower_odd > 0.0 and p_even <= .025 and p_odd <= .025
    decision = _decision_payload(
        observed, validated["manifest"]["data_class"], statistical_pass,
    )
    decision.update({
        "bootstrap_lower_95_even": lower_even,
        "bootstrap_lower_95_odd": lower_odd,
        "bootstrap_undefined_draws": len(failures),
        "full_permutation_p_even": p_even,
        "full_permutation_p_odd": p_odd,
    })
    _write_json(output / "decision.json", decision)
    return decision


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=pathlib.Path, required=True)
    parser.add_argument("--output", type=pathlib.Path, required=True)
    arguments = parser.parse_args()
    try:
        decision = run_manifest(arguments.manifest, arguments.output)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(decision, sort_keys=True))
    return 0 if decision["decision"] in {"SYNTHETIC_FIXTURE_ONLY", "PASS"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
