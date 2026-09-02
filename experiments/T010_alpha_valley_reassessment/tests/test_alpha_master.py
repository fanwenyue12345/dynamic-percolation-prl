"""Tests for frozen-inventory alpha-valley calculations."""

from pathlib import Path
import sys
import tempfile
import unittest


TASK_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TASK_DIR))

from analyze_t010 import (  # noqa: E402
    block_parity_resolved_msd,
    integrate_midpoint_slopes,
    normalized_master_curve,
    reconstruct_alpha_from_k,
    write_csv,
)


class AlphaMasterTests(unittest.TestCase):
    def test_two_step_block_uses_the_exact_physical_time_slope(self):
        """For M(t)=a t, the blocked physical slope and alpha remain exact."""
        lag = list(range(9))
        msd = [3.0 * value for value in lag]

        time, k, blocked_msd = block_parity_resolved_msd(lag, msd)

        self.assertEqual(time, [1.0, 3.0, 5.0, 7.0])
        self.assertEqual(k, [3.0, 3.0, 3.0, 3.0])
        self.assertEqual(reconstruct_alpha_from_k(time, k, blocked_msd), [1.0] * 4)

    def test_normalized_master_curve_has_fixed_endpoints(self):
        k = [5.0, 3.0, 1.0]
        normalized = normalized_master_curve(k, k0=5.0, k_infinity=1.0)

        self.assertEqual(normalized, [1.0, 0.5, 0.0])

    def test_integrated_slopes_reconstruct_linear_msd(self):
        time = [1.0, 3.0, 5.0]
        k = [2.0, 2.0, 2.0]
        self.assertEqual(integrate_midpoint_slopes(time, k), [2.0, 6.0, 10.0])

    def test_csv_outputs_use_lf_line_endings(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "output.csv"
            write_csv(path, ["x"], [{"x": 1}])
            self.assertNotIn(b"\r\n", path.read_bytes())
