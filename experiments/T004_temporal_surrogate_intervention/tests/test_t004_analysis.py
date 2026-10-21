#!/usr/bin/env python3
"""Contract tests for T004's paired temporal-surrogate analysis."""

import importlib.util
import pathlib
import tempfile
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analyze_t004.py"
SPEC = importlib.util.spec_from_file_location("analyze_t004", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
AGGREGATE = pathlib.Path(__file__).resolve().parents[1] / "aggregate_t004.py"


def load_aggregate():
    spec = importlib.util.spec_from_file_location("aggregate_t004", AGGREGATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TemporalSurrogateTests(unittest.TestCase):
    def test_seeded_permutation_is_a_reproducible_derangement(self):
        first = MODULE.seeded_derangement(24, 7123)
        second = MODULE.seeded_derangement(24, 7123)
        self.assertEqual(first, second)
        self.assertEqual(sorted(first), list(range(24)))
        self.assertTrue(all(source != target for source, target in enumerate(first)))

    def test_structural_null_is_recomputed_under_bootstrap_weights(self):
        structural = [
            [[3.0, 2.0], [1.0, 1.0]],
            [[1.0, 1.0], [5.0, 4.0]],
        ]
        self.assertEqual(MODULE.weighted_q(structural, [1, 1]), [1.0, 2.0 / 3.0])
        self.assertEqual(MODULE.weighted_q(structural, [2, 1]), [1.0, 0.625])

    def test_joint_return_fraction_requires_both_parities_to_decrease(self):
        chronological = [(10, 30, 12), (10, 30, 12)]
        surrogate = [(1, 20, 8), (1, 20, 14)]
        self.assertEqual(MODULE.strict_fraction(chronological=chronological, surrogate=surrogate, fields=(1, 2)), 0.5)

    def test_censored_draw_never_counts_as_a_strict_decrease(self):
        self.assertEqual(MODULE.strict_fraction(chronological=[(10, 30, 12)], surrogate=[(1, None, 8)], fields=(1, 2)), 0.0)

    def test_paired_bootstrap_draws_are_deterministic_and_preserve_run_multiplicity(self):
        first = MODULE.paired_bootstrap_draws(n_runs=8, n_draws=5, seed=20260902)
        second = MODULE.paired_bootstrap_draws(n_runs=8, n_draws=5, seed=20260902)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 5)
        self.assertTrue(all(sum(weights) == 8 and sum(weight > 0 for weight in weights) > 1 for weights in first))

    def test_paired_bootstrap_replaces_excluded_singleton_draws(self):
        draws = MODULE.paired_bootstrap_draws(n_runs=2, n_draws=5, seed=0)
        self.assertEqual(len(draws), 5)
        self.assertTrue(all(sum(weight > 0 for weight in weights) > 1 for weights in draws))

    def test_temporal_necessity_signature_requires_all_preregistered_clauses(self):
        chronological = (82, 38, 15)
        surrogate = (1, 7, 3)
        self.assertTrue(MODULE.temporal_necessity_signature(chronological, surrogate, 0.8, 0.8, 0.8))
        self.assertFalse(MODULE.temporal_necessity_signature(chronological, (2, 7, 3), 1.0, 1.0, 0.8))
        self.assertFalse(MODULE.temporal_necessity_signature((None, 38, 15), surrogate, 1.0, 1.0, 0.8))

    def test_reduced_reader_keeps_chronological_and_surrogate_arms_separate(self):
        rows = ["arm,kind,source_run,target_run,lag,value"]
        for arm, offset in (("chronological", 0.0), ("surrogate", 100.0)):
            for source in (1, 2):
                for target in (1, 2):
                    for lag in (0, 1):
                        rows.append(f"{arm},struct,{source},{target},{lag},{offset + 10 * source + target + lag}")
            for source in (1, 2):
                for lag in (0, 1):
                    rows.append(f"{arm},velocity,{source},0,{lag},{offset + source + lag}")
        with tempfile.TemporaryDirectory() as temporary:
            reduced = pathlib.Path(temporary) / "reduced.csv"
            reduced.write_text("\n".join(rows) + "\n")
            aggregate = load_aggregate()
            structural, velocity = aggregate.read_reduced(reduced, n_runs=2, max_lag=1)
        self.assertEqual(structural["chronological"][0][1], [12.0, 13.0])
        self.assertEqual(structural["surrogate"][1][0], [121.0, 122.0])
        self.assertEqual(velocity["chronological"][1], [2.0, 3.0])
        self.assertEqual(velocity["surrogate"][0], [101.0, 102.0])

    def test_frozen_protocol_identity_pins_recorder_and_config(self):
        aggregate = load_aggregate()
        identity = aggregate.frozen_protocol_identity(pathlib.Path(__file__).resolve().parents[1])
        self.assertEqual(identity["recorder_commit"], "8359f1770264e5719bd5b17a6c3a5e3e3e3a08e5")
        self.assertEqual(identity["config_commit"], "f5bebb307f88cac71daf53c1e7d1808c7e9ea7c3")
        self.assertEqual(len(identity["recorder_source_sha256"]), 64)
        self.assertEqual(len(identity["config_sha256"]), 64)


if __name__ == "__main__":
    unittest.main(verbosity=2)
