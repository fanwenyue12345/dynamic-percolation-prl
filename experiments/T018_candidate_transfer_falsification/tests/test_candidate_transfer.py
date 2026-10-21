"""Tests for the frozen T018 single-rate candidate, written before its code."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path



SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from analyze_candidate_transfer import cumulative_sum, fit_lambda, predict_correlation  # noqa: E402


class CandidateTransferTests(unittest.TestCase):
    def test_predict_preserves_observed_lag_zero_and_damps_positive_lags(self) -> None:
        frozen = [0.4, -0.2, 0.1]
        predicted = predict_correlation(
            frozen=frozen,
            observed_dynamic_c0=0.7,
            lambda_rate=0.5,
            tau_bond=10,
        )
        expected = [0.7, -0.2 * __import__("math").exp(-0.05), 0.1 * __import__("math").exp(-0.10)]
        for got, want in zip(predicted, expected):
            self.assertAlmostEqual(got, want, places=14)

    def test_cumulative_sum_obeys_discrete_green_kubo_increment(self) -> None:
        correlation = [0.5, -0.1, 0.03, -0.02]
        cumulative = cumulative_sum(correlation)
        for earlier, later, value in zip(cumulative, cumulative[1:], correlation[1:]):
            self.assertAlmostEqual(later - earlier, 2.0 * value, places=14)

    def test_fit_lambda_recovers_noiseless_calibration_rate(self) -> None:
        math = __import__("math")
        lags = list(range(257))
        frozen = [math.cos(k / 7.0) * math.exp(-k / 40.0) for k in lags]
        dynamic = list(frozen)
        dynamic[1:] = [math.exp(-0.5 * k / 100.0) * frozen[k] for k in lags[1:]]
        self.assertAlmostEqual(fit_lambda(frozen, dynamic), 0.5, places=7)


if __name__ == "__main__":
    unittest.main()
