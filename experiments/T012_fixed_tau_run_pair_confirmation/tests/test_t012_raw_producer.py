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

    def test_small_lattice_protocol_allows_repeated_and_absent_edge_selection(self):
        with tempfile.TemporaryDirectory(prefix="t012-localmc-build-") as temporary:
            binary = pathlib.Path(temporary) / "recorder"
            producer._compile_canonical_recorder(binary)
            completed = subprocess.run([str(binary), "--toy-protocol"], check=True,
                                       capture_output=True, text=True)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["canonical_update"], "Poisson_then_with_replacement")
        self.assertEqual(payload["selection_count"], 2)
        self.assertEqual(payload["repeated_edge"], 1)
        self.assertEqual(payload["unselected_edge"], 0)
        self.assertEqual(payload["final_edges"], [0, 1])
        self.assertEqual(payload["all_edge_sweep_would_touch"], 2)

    def test_canonical_source_extension_uses_source_update_seed_and_walker_protocol(self):
        source = producer.CANONICAL_RECORDER.read_text(encoding="utf-8")
        self.assertIn('main_localmc_pbc_t002.cpp', source)
        self.assertIn('build_run_seed(combo, run_index)', source)
        self.assertIn('local_mc_update(state.edges, 2 * kM * kM', source)
        self.assertIn('walkers_step(state.pi, state.pj, state.wdx, state.wdy', source)
        self.assertIn('sample(state); // post-renewal, post-walker sample', source)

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
        self.assertEqual(configuration["time_horizon"], 4096)
        self.assertEqual(configuration["renewal_protocol"]["attempt_count"], "Poisson(2*M*M/tau_bond) per positive tick")
        self.assertEqual(configuration["cost_budget"]["expected_local_mc_attempts"], 157286400)
        self.assertTrue(configuration["requires_explicit_execute_physical"])

    def test_pair_kernel_cost_is_derived_from_the_immutable_grid_and_geometry(self):
        configuration = producer.production_configuration()
        budget = configuration["cost_budget"]
        run_count = len(configuration["run_ids"])
        grid_points = configuration["time_horizon"] + 1
        unordered_pairs = run_count * (run_count - 1) // 2
        edge_terms = 2 * configuration["M"] * configuration["M"]
        centered_correlations = grid_points * unordered_pairs

        self.assertEqual(budget["pair_kernel_grid_points"], grid_points)
        self.assertEqual(budget["unordered_run_pairs_per_grid_point"], unordered_pairs)
        self.assertEqual(budget["edge_state_terms_per_centered_correlation"], edge_terms)
        self.assertEqual(budget["pair_kernel_centered_correlations"], centered_correlations)
        self.assertEqual(budget["pair_kernel_edge_state_terms"], centered_correlations * edge_terms)
        self.assertEqual(budget["pair_kernel_edge_state_terms"], 90461760000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
