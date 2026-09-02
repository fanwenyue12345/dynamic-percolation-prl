"""Exact discrete-time and availability-gate tests for frozen T009."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("t009_analysis", TASK / "analyze_t009.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class T009TheoryTests(unittest.TestCase):
    def test_zero_amplitude_recovers_the_frozen_mode_correlation(self) -> None:
        modes = [{"lambda": 0.5, "weight": 2.0}, {"lambda": -0.25, "weight": 1.0}]
        observed = MODULE.mode_correlation(modes, amplitude=0.0, tau=100, exponent=0.260597637247, max_lag=3)
        self.assertEqual(observed, [3.0, 0.75, 0.5625, 0.234375])

    def test_green_kubo_reconstruction_matches_the_finite_discrete_sum(self) -> None:
        result = MODULE.green_kubo_reconstruct([1.0, 0.5, 0.25])
        self.assertEqual(result["msd"], [0.0, 1.0, 3.0])
        self.assertEqual(result["K"], [1.0, 2.0, 2.5])
        self.assertEqual(result["D_fejer"], [None, 0.25, 0.375])
        self.assertEqual(result["alpha"], [None, 2.0, 5.0 / 3.0])

    def test_scalar_null_uses_the_same_amplitude_without_an_added_tail(self) -> None:
        frozen = [2.0, 1.0, 0.5]
        null = MODULE.scalar_null(frozen, amplitude=2.0, tau=4)
        self.assertAlmostEqual(null[0], 2.0)
        self.assertAlmostEqual(null[1], 1.0 * MODULE.math.exp(-0.5))
        self.assertAlmostEqual(null[2], 0.5 * MODULE.math.exp(-1.0))

    def test_current_repository_fails_the_frozen_input_availability_gate(self) -> None:
        result = MODULE.preflight(TASK)
        self.assertEqual(result["classification"], "INELIGIBLE")
        self.assertFalse(result["can_compare_holdout"])
        self.assertIn("data/input/p050_static_spectrum.csv", result["missing_inputs"])


if __name__ == "__main__":
    unittest.main()
