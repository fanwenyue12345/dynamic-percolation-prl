import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analyze_t005 import (agreement_from_draws, first_persistent_crossing,
                          percentile_interval)
from aggregate_t005 import read_reduced


class T005ScaleRuleTests(unittest.TestCase):
    def test_percentile_interval_preserves_right_censoring_count(self):
        self.assertEqual(percentile_interval([5, None, 7, 6]), (5, 7, 1))

    def test_persistent_crossing_requires_full_preregistered_tail(self):
        self.assertIsNone(first_persistent_crossing([0.4, 0.3], 0.5, 2))
        self.assertEqual(first_persistent_crossing([0.8, 0.4, 0.3, 0.2], 0.5, 2), 1)

    def test_agreement_requires_curve_overlap_and_zero_threshold_difference(self):
        overlapping = [(-0.1, 0.2), (-0.2, 0.3), (-0.3, 0.4), (-0.4, 0.5)]
        separated = [(0.1, 0.2), (0.8, 0.9), (-0.3, 0.4), (-0.4, 0.5)]
        self.assertTrue(agreement_from_draws(overlapping, [0, 1, -1, 0], 0.75, 2))
        self.assertFalse(agreement_from_draws(separated, [1, 2, 1, 2], 0.75, 2))

    def test_reader_accepts_zero_velocity_target_from_reducer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reduced.csv"
            path.write_text("kind,source_run,target_run,lag,value\nstruct,1,1,0,1.0\nvelocity,1,0,0,0.5\n")
            structural, velocity = read_reduced(path, 1, 0)
            self.assertEqual(structural[0][0][0], 1.0)
            self.assertEqual(velocity[0][0], 0.5)


if __name__ == "__main__":
    unittest.main()
