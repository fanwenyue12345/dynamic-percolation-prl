import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from analyze_t006 import common_clock_prediction, two_timescale_prediction


class T006PredictionTests(unittest.TestCase):
    def test_two_timescale_prediction_adds_static_and_renewal_rates(self):
        prediction, coupling = two_timescale_prediction(
            static_time=100.0,
            structural_time_train=80.0,
            return_time_train=40.0,
            structural_time_holdout=160.0,
        )
        self.assertAlmostEqual(coupling, 1.2)
        self.assertAlmostEqual(prediction, 57.142857142857146)

    def test_common_clock_null_scales_with_structural_time(self):
        self.assertEqual(common_clock_prediction(40.0, 80.0, 160.0), 80.0)

    def test_two_timescale_rejects_nonpositive_calibrated_coupling(self):
        with self.assertRaises(ValueError):
            two_timescale_prediction(
                static_time=20.0,
                structural_time_train=80.0,
                return_time_train=40.0,
                structural_time_holdout=160.0,
            )


if __name__ == "__main__":
    unittest.main()
