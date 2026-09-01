#!/usr/bin/env python3
"""Tests for parity-aware static Green--Kubo estimators."""

import importlib.util
import pathlib
import unittest


MODULE_PATH = pathlib.Path(__file__).resolve().parents[1] / "static_gk_regularization.py"
SPEC = importlib.util.spec_from_file_location("static_gk_regularization", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class StaticRegularizationTests(unittest.TestCase):
    def test_two_step_blocks_cancel_an_exactly_alternating_velocity(self):
        correlation = [1.0, -1.0, 1.0, -1.0, 1.0, -1.0]
        self.assertEqual(MODULE.two_step_correlation(correlation, 2), [0.0, 0.0])
        self.assertEqual(MODULE.two_step_zero_frequency_diffusion(correlation, 2), 0.0)

    def test_fejer_sum_matches_its_finite_time_msd_normalization(self):
        correlation = [1.0, 0.0]
        self.assertEqual(MODULE.fejer_diffusion(correlation, 2), 0.25)
        self.assertEqual(MODULE.direct_endpoint_diffusion([0.0, 1.0, 2.0], 2), 0.25)

    def test_two_step_fejer_sum_cancels_an_exactly_alternating_velocity(self):
        correlation = [1.0, -1.0, 1.0, -1.0, 1.0, -1.0]
        self.assertEqual(MODULE.two_step_fejer_diffusion(correlation, 2), 0.0)

    def test_outer_run_mean_and_sem_use_only_independent_runs(self):
        mean, sem = MODULE.mean_sem([1.0, 3.0])
        self.assertEqual(mean, 2.0)
        self.assertEqual(sem, 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
