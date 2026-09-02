#!/usr/bin/env python3
"""Red/green contract tests for the outcome-blind T012 raw-artifact adapter."""

import hashlib
import json
import math
import pathlib
import sys
import tempfile
import unittest
from typing import Optional
from unittest import mock

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts import t012_physical_adapter as adapter  # noqa: E402
from scripts import run_physical_t012 as runner  # noqa: E402
from scripts.run_physical_t012 import run_manifest  # noqa: E402


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: pathlib.Path, value: object) -> None:
    path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")


def fixture_manifest(root: pathlib.Path, censored_run: Optional[int] = None) -> pathlib.Path:
    """Make raw-shaped synthetic data; it contains no simulator or physical output."""
    raw = root / "raw"
    grid = list(range(64))
    runs = []
    for offset, run_id in enumerate(range(201, 225)):
        directory = raw / f"run{run_id}"
        directory.mkdir(parents=True)
        t_s, t_e, t_o = 3 + offset, 4 + offset, 5 + offset
        status = "right_censored" if run_id == censored_run else "observed"
        crossing = {
            "T_S": {"status": "observed", "time": t_s},
            "T_E": {"status": status, "time": None if status != "observed" else t_e},
            "T_O": {"status": "observed", "time": t_o},
        }
        metadata = {
            "schema_version": adapter.RAW_SCHEMA_VERSION,
            "data_class": "synthetic_raw_shaped_fixture",
            "run_id": run_id,
            "time_grid": grid,
            "parameters": {
                "M": 200, "p": 0.38, "tau_bond": 50, "gamma": 1,
                "walker_rule": "uniform_connected_neighbor_or_stay_if_isolated",
                "run_seed": 50000 + run_id,
            },
            "provenance": {
                "simulator_source_sha256": "a" * 64,
                "recorder_source_sha256": "b" * 64,
                "recorder_protocol": "T012 raw contract v1",
            },
            "crossing_conventions": {
                "threshold": "exp(-1)", "structural_persistence_span": 16,
                "return_persistence_span": 8, "censoring": crossing,
            },
        }
        write_json(directory / "run_metadata.json", metadata)
        write_json(directory / "structural_curves.json", {
            "same_run": [math.exp(-time / t_s) for time in grid],
            "donor_pair_components": {},
        })
        write_json(directory / "return_curves.json", {
            "return_even": [math.exp(-time / t_e) if status == "observed" else 1.0 for time in grid],
            "return_odd": [math.exp(-time / t_o) for time in grid],
        })
        artifacts = []
        for role, name in (("metadata", "run_metadata.json"), ("structural", "structural_curves.json"), ("returns", "return_curves.json")):
            path = directory / name
            artifacts.append({"role": role, "relative_path": str(path.relative_to(root)), "sha256": sha256(path)})
        runs.append({"run_id": run_id, "artifacts": artifacts})
    manifest = root / "t012_manifest.json"
    write_json(manifest, {
        "schema_version": adapter.MANIFEST_SCHEMA_VERSION,
        "data_class": "synthetic_raw_shaped_fixture",
        "immutable": True,
        "sealed_estimator_sha256": adapter.SEALED_INFERENCE_SHA256,
        "run_ids": list(range(201, 225)),
        "runs": runs,
    })
    return manifest


class PhysicalAdapterTests(unittest.TestCase):
    def test_runtime_estimator_hash_mismatch_stops_before_manifest_loading(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            root = pathlib.Path(temporary)
            with mock.patch.object(runner, "_runtime_inference_sha256", return_value="0" * 64, create=True):
                with self.assertRaisesRegex(adapter.ContractError, "runtime sealed estimator sha256 mismatch"):
                    runner.run_manifest(root / "not-a-manifest.json", root / "out")
            self.assertFalse((root / "out").exists())

    def test_physical_result_mapping_is_explicit_without_raw_input(self):
        self.assertEqual(runner.classify_physical_result("physical", True), "PASS")
        self.assertEqual(runner.classify_physical_result("physical", False), "FAIL_INCONCLUSIVE")
        self.assertEqual(runner.classify_physical_result("synthetic_raw_shaped_fixture", True), "SYNTHETIC_FIXTURE_ONLY")
    def test_valid_exact_manifest_builds_24_deterministic_run_packets(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            manifest = fixture_manifest(pathlib.Path(temporary))
            validated = adapter.validate_manifest(manifest)
            packets = adapter.load_run_packets(validated)
            self.assertEqual(tuple(sorted(packets)), tuple(range(201, 225)))
            self.assertEqual(len(validated["raw_artifact_hashes"]), 72)
            self.assertEqual(packets[201].same_run[3], math.exp(-1))

    def test_malformed_manifest_rejects_nonexact_id_universe(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            manifest = fixture_manifest(pathlib.Path(temporary))
            payload = json.loads(manifest.read_text())
            payload["run_ids"][-1] = 225
            write_json(manifest, payload)
            with self.assertRaisesRegex(adapter.ContractError, "run_ids"):
                adapter.validate_manifest(manifest)

    def test_missing_and_hash_mismatched_artifacts_fail_before_loading(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            root = pathlib.Path(temporary)
            manifest = fixture_manifest(root)
            (root / "raw/run201/return_curves.json").unlink()
            with self.assertRaisesRegex(adapter.ContractError, "missing"):
                adapter.validate_manifest(manifest)
            manifest = fixture_manifest(root / "second")
            (root / "second/raw/run201/return_curves.json").write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(adapter.ContractError, "sha256"):
                adapter.validate_manifest(manifest)

    def test_declared_censoring_fails_closed_in_runner_decision(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            root = pathlib.Path(temporary)
            decision = run_manifest(fixture_manifest(root, censored_run=201), root / "out")
            self.assertEqual(decision["decision"], "SYNTHETIC_FIXTURE_ONLY")
            self.assertEqual(decision["physical_result"], "SYNTHETIC_FIXTURE_ONLY")
            self.assertFalse(decision["statistical_gates_pass"])
            self.assertEqual(decision["observed_failure"], "CENSORED_OR_UNDEFINED_CROSSING")

    def test_runner_emits_preregistered_audit_schema_for_raw_shaped_fixture(self):
        with tempfile.TemporaryDirectory(prefix="t012-raw-fixture-") as temporary:
            root = pathlib.Path(temporary)
            decision = run_manifest(fixture_manifest(root), root / "out")
            self.assertEqual(decision["decision"], "SYNTHETIC_FIXTURE_ONLY")
            self.assertEqual(decision["physical_result"], "SYNTHETIC_FIXTURE_ONLY")
            self.assertEqual(decision["bootstrap_seed"], 12011)
            self.assertEqual(decision["permutation_seed"], 12012)
            for name in ("manifest.json", "estimator_table.json", "bootstrap_draws.csv", "permutation_draws.csv", "source_hashes.json", "decision.json"):
                self.assertTrue((root / "out" / name).is_file(), name)
            self.assertEqual(len((root / "out" / "bootstrap_draws.csv").read_text().splitlines()), 10_001)
            self.assertEqual(len((root / "out" / "permutation_draws.csv").read_text().splitlines()), 20_001)


if __name__ == "__main__":
    unittest.main(verbosity=2)
