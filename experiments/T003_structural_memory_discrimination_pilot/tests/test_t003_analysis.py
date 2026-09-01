#!/usr/bin/env python3
"""Contract tests for the preregistered T003 analysis definitions."""

import importlib.util
import pathlib
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analyze_t003.py"
SPEC = importlib.util.spec_from_file_location("analyze_t003", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class FixedProbeKernelTests(unittest.TestCase):
    def test_isolated_probe_uses_the_hold_kernel(self):
        self.assertEqual(MODULE.kernel_from_mask(0), (0.0, 0.0, 0.0, 0.0, 1.0))

    def test_two_open_directions_are_degree_normalized(self):
        self.assertEqual(MODULE.kernel_from_mask(0b0101), (0.5, 0.0, 0.5, 0.0, 0.0))

    def test_same_and_independent_probe_series_have_expected_normalized_overlap(self):
        runs = [
            [[0b0001], [0b0001], [0b0001]],
            [[0b0100], [0b0100], [0b0100]],
        ]
        q = MODULE.structural_q(runs, max_lag=1)
        self.assertEqual(q, [1.0, 1.0])


class ReturnMemoryDefinitionTests(unittest.TestCase):
    def test_parity_envelopes_do_not_mix_bipartite_signs(self):
        correlation = [1.0, -0.8, 0.6, -0.4, 0.2, -0.1]
        even, odd = MODULE.parity_envelopes(correlation)
        self.assertEqual(even, [(2, 0.4)])
        self.assertEqual(len(odd), 2)
        self.assertAlmostEqual(odd[0][1], 0.6)
        self.assertEqual(odd[1], (3, 0.25))

    def test_persistent_crossing_requires_the_prescribed_following_lags(self):
        self.assertEqual(MODULE.first_persistent_crossing([1.0, 0.2, 0.5, 0.2, 0.2], 0.3, 1), 3)
        self.assertIsNone(MODULE.first_persistent_crossing([1.0, 0.5, 0.2], 0.3, 2))

    def test_uncrossed_return_envelope_is_censored_not_extrapolated(self):
        envelope = [(1, 1.0), (3, 0.8), (5, 0.5)]
        self.assertIsNone(MODULE.return_decay_time(envelope, persistence=1))


if __name__ == "__main__":
    unittest.main(verbosity=2)
