#!/usr/bin/env python3
"""Unit tests for the T002 stationary trajectory analysis."""

import importlib.util
import pathlib
import shutil
import tempfile
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analyze_t002.py"
SPEC = importlib.util.spec_from_file_location("analyze_t002", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

AGGREGATE = pathlib.Path(__file__).resolve().parents[1] / "aggregate_t002.py"
AGGREGATE_SPEC = importlib.util.spec_from_file_location("aggregate_t002", AGGREGATE)
AGGREGATE_MODULE = importlib.util.module_from_spec(AGGREGATE_SPEC)
AGGREGATE_SPEC.loader.exec_module(AGGREGATE_MODULE)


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


class FiniteTimeReportingTests(unittest.TestCase):
    def test_fejer_endpoint_pairing_is_the_common_finite_time_comparison(self):
        """The T002 summary pairs D_F(T) with the matching MSD endpoint per run."""
        comparison = AGGREGATE_MODULE.finite_time_comparison(
            correlations=[[1.0, 0.0], [2.0, 0.0]],
            msds=[[0.0, 1.0], [0.0, 2.0]],
            horizon=1,
        )
        self.assertEqual(comparison["D_F_1"], [0.25, 0.5])
        self.assertEqual(comparison["endpoint_MSD_over_4T_1"], [0.25, 0.5])
        self.assertEqual(comparison["paired_difference"], [0.0, 0.0])

    def test_report_only_aggregation_uses_archived_processed_curves_without_raw_trajectories(self):
        """A table correction does not need to create or overwrite raw trajectories."""
        with tempfile.TemporaryDirectory() as temporary:
            task_dir = pathlib.Path(temporary) / "T002"
            shutil.copytree(AGGREGATE.parent / "data/processed", task_dir / "data/processed")
            AGGREGATE_MODULE.main(task_dir, verify_raw=False)
            with (task_dir / "tables/diffusion_summary.csv").open() as handle:
                header = handle.readline().strip().split(",")
            self.assertIn("D_F_256_mean", header)
            self.assertIn("paired_D_F_minus_endpoint_z", header)
            self.assertNotIn(b"\r\n", (task_dir / "tables/diffusion_summary.csv").read_bytes())
            self.assertFalse((task_dir / "tables/stationary_curves.csv").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
