"""Focused contracts for the frozen T023 event classification and reducer."""

import importlib.util
import pathlib
import unittest


REDUCER = pathlib.Path(__file__).resolve().parents[1] / "reduce_t023.py"
SPEC = importlib.util.spec_from_file_location("reduce_t023", REDUCER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T023ReducerTests(unittest.TestCase):
    def test_event_and_control_matching_uses_only_the_pre_event_mask(self):
        records = [
            (1, 1, 2),  # changed mask 1: event
            (1, 1, 1),  # unchanged mask 1 after renewal: matched control
            (2, 1, 3),  # outside the H=2 eligible response window
            (2, 1, 2),
        ]
        matched = MODULE.matched_event_control_indices(records, horizon=2)
        self.assertEqual(matched, {1: {"events": [0], "controls": [1]}})

    def test_return_budget_uses_only_the_frozen_future_velocity_window(self):
        velocities = [(1, 0), (-1, 0), (1, 0), (-1, 0)]
        self.assertEqual(MODULE.return_budget(velocities, start=0, horizon=3), -2.0)

    def test_joint_bootstrap_requires_strictly_positive_means_at_both_occupancies(self):
        fraction = MODULE.joint_positive_fraction(
            {"p030": [1.0] * 6, "p045": [2.0] * 6}, draws=10, seed=20260904
        )
        self.assertEqual(fraction, 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
