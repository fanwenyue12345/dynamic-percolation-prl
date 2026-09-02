#!/usr/bin/env python3
"""Contract tests for T004's paired temporal-surrogate analysis."""

import importlib.util
import pathlib
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analyze_t004.py"
SPEC = importlib.util.spec_from_file_location("analyze_t004", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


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
        self.assertEqual(MODULE.strict_fraction(chronicological=chronological, surrogate=surrogate, fields=(1, 2)), 0.5)

    def test_censored_draw_never_counts_as_a_strict_decrease(self):
        self.assertEqual(MODULE.strict_fraction(chronicological=[(10, 30, 12)], surrogate=[(1, None, 8)], fields=(1, 2)), 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
