"""Focused contracts for the frozen T022 production reduction."""

import importlib.util
import math
import pathlib
import unittest


ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "reduce_t022.py"
SPEC = importlib.util.spec_from_file_location("reduce_t022", ANALYSIS)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T022ProductionAnalysisTests(unittest.TestCase):
    def test_direct_msd_and_green_kubo_reconstruction_agree_for_alternating_steps(self):
        velocities = [[(1, 0)], [(-1, 0)], [(1, 0)], [(-1, 0)]]
        correlation = MODULE.velocity_correlation(velocities, horizon=2)
        self.assertEqual(correlation, [1.0, -1.0])
        self.assertEqual(MODULE.direct_msd_at_horizon(velocities, horizon=2), 0.0)
        self.assertEqual(MODULE.green_kubo_msd(correlation, horizon=2), 0.0)

    def test_weighted_structural_q_recomputes_the_distinct_run_null(self):
        structural = [
            [[1.0, 0.9], [0.2, 0.2]],
            [[0.3, 0.3], [1.0, 0.8]],
        ]
        self.assertEqual(MODULE.weighted_structural_q(structural, [1, 1]), [1.0, 0.8000000000000002])
        self.assertEqual(MODULE.structural_decay_time([1.0, math.exp(-1), 0.1], persistence=1), 1)

    def test_joint_anti_ordering_fraction_uses_the_preregistered_strict_sign(self):
        draws = [
            ((10, 3.0, 2.0), (20, 1.0, 1.0)),
            ((10, 0.5, 0.5), (20, 1.0, 1.0)),
            ((30, 2.0, 2.0), (20, 1.0, 1.0)),
        ]
        outcome = MODULE.joint_anti_ordering_fractions(draws)
        self.assertAlmostEqual(outcome["delta_m"], 1.0 / 3.0)
        self.assertAlmostEqual(outcome["w"], 1.0 / 3.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
