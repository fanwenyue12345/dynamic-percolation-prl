#!/usr/bin/env python3
"""Unit tests for the T002 stationary trajectory analysis."""

import importlib.util
import pathlib
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analyze_t002.py"
SPEC = importlib.util.spec_from_file_location("analyze_t002", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GreenKuboIdentityTests(unittest.TestCase):
    def test_alternating_one_dimensional_steps_give_direct_and_gk_msd(self):
        """The discrete Green--Kubo sum reproduces direct lag MSD exactly."""
        velocities = [[[1, 0]], [[-1, 0]], [[1, 0]], [[-1, 0]]]
        direct = MODULE.direct_stationary_msd(velocities, max_lag=2)
        corr = MODULE.stationary_velocity_correlation(velocities, max_lag=2)
        reconstructed = MODULE.green_kubo_msd(corr)
        self.assertEqual(direct, [0.0, 1.0, 0.0])
        self.assertEqual(corr, [1.0, -1.0, 1.0])
        self.assertEqual(reconstructed, [0.0, 1.0, 0.0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
