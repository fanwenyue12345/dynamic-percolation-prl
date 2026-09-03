"""Numerical tests for the frozen T019 finite Green--Kubo map."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from analyze_finite_time_msd_transfer import _bootstrap, _write_csv, green_kubo_msd, predict_tau10_correlation  # noqa: E402


class FiniteTimeMsdTransferTests(unittest.TestCase):
    def test_green_kubo_msd_uses_only_prior_positive_lags(self) -> None:
        correlation = [0.5, -0.1, 0.2]
        self.assertEqual(green_kubo_msd(correlation), [0.0, 0.5, 0.8])

    def test_green_kubo_msd_matches_stationary_direct_identity_example(self) -> None:
        correlation = [1.0, -1.0, 1.0]
        self.assertEqual(green_kubo_msd(correlation), [0.0, 1.0, 0.0])

    def test_frozen_prediction_preserves_only_observed_lag_zero(self) -> None:
        frozen = [0.4, -0.2, 0.1]
        predicted = predict_tau10_correlation(frozen, observed_dynamic_c0=0.7)
        math = __import__("math")
        expected = [0.7, -0.2 * math.exp(-2.4446017457753584 / 10.0), 0.1 * math.exp(-2.0 * 2.4446017457753584 / 10.0)]
        for got, want in zip(predicted, expected):
            self.assertAlmostEqual(got, want, places=14)

    def test_bootstrap_initializes_metrics_without_a_degenerate_dummy_curve(self) -> None:
        correlation = [1.0, 0.0, 0.0]
        direct = [0.0, 1.0, 2.0]
        correlations = {"static": [correlation] * 8, "fast_tau10": [correlation] * 8}
        direct_msds = {"fast_tau10": [direct] * 8}
        result = _bootstrap(correlations, direct_msds, replicates=1, seed=1)
        self.assertEqual(len(result["full_curve_r2"]), 1)

    def test_csv_outputs_use_lf_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "table.csv"
            _write_csv(output, [{"metric": "value"}])
            self.assertNotIn(b"\r\n", output.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
