#!/usr/bin/env python3
"""Test-first contract coverage for the T012 simulator-side raw producer."""

import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts import t012_physical_adapter as adapter  # noqa: E402
from scripts import t012_raw_producer as producer  # noqa: E402
from scripts.run_physical_t012 import run_manifest  # noqa: E402


class RawProducerTests(unittest.TestCase):
    def test_direct_cli_prints_fixed_configuration_without_execution(self):
        completed = subprocess.run(
            [sys.executable, str(PACKAGE / "scripts/run_t012_raw_producer.py"), "--print-production-configuration"],
            check=True, capture_output=True, text=True,
        )
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["tau_bond"], 50)
        self.assertTrue(payload["requires_explicit_execute_physical"])

    def test_toy_recorder_samples_only_after_renewal_then_walker_step(self):
        events = []
        record = producer.record_toy_pbc_run(run_id=1, horizon=3, event_log=events)
        self.assertEqual(
            events,
            ["initial_sample"] + ["renew_bonds", "walker_step", "post_walker_sample"] * 3,
        )
        self.assertEqual(record.time_grid, (0, 1, 2, 3))
        self.assertEqual(len(record.same_run), 4)
        self.assertEqual(len(record.return_even), 4)
        self.assertEqual(len(record.return_odd), 4)

    def test_synthetic_producer_writes_exact_contract_and_72_hash_manifest(self):
        with tempfile.TemporaryDirectory(prefix="t012-producer-") as temporary:
            root = pathlib.Path(temporary)
            manifest = producer.write_synthetic_raw_fixture(root)
            payload = json.loads(manifest.read_text())
            self.assertEqual(payload["run_ids"], list(range(201, 225)))
            self.assertEqual(len(payload["runs"]), 24)
            self.assertTrue(all(len(run["artifacts"]) == 3 for run in payload["runs"]))
            validated = adapter.validate_manifest(manifest)
            self.assertEqual(len(validated["raw_artifact_hashes"]), 72)
            self.assertEqual(
                {entry["role"] for entry in payload["runs"][0]["artifacts"]},
                {"metadata", "structural", "returns"},
            )

    def test_producer_manifest_is_consumable_unchanged_by_reader_and_runner(self):
        with tempfile.TemporaryDirectory(prefix="t012-producer-") as temporary:
            root = pathlib.Path(temporary)
            manifest = producer.write_synthetic_raw_fixture(root / "raw")
            packets = adapter.load_run_packets(adapter.validate_manifest(manifest))
            self.assertEqual(len(packets), 24)
            decision = run_manifest(manifest, root / "analysis")
            self.assertEqual(decision["decision"], "SYNTHETIC_FIXTURE_ONLY")
            self.assertEqual(decision["physical_result"], "SYNTHETIC_FIXTURE_ONLY")

    def test_production_configuration_is_fixed_and_nonexecuting(self):
        configuration = producer.production_configuration()
        self.assertEqual(configuration["M"], 200)
        self.assertEqual(configuration["p"], 0.38)
        self.assertEqual(configuration["gamma"], 1)
        self.assertEqual(configuration["tau_bond"], 50)
        self.assertEqual(configuration["run_ids"], list(range(201, 225)))
        self.assertTrue(configuration["requires_explicit_execute_physical"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
