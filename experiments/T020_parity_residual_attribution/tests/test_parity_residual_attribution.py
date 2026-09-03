import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_parity_residual_attribution import green_kubo, parity_residuals

class ParityIdentityTests(unittest.TestCase):
    def test_green_kubo_stationary_convention(self):
        self.assertEqual(green_kubo([1.0, -1.0, 1.0]), [0.0, 1.0, 0.0])
    def test_odd_even_partition_reconstructs_observed_candidate_residual(self):
        observed, predicted = [1.0, -0.2, 0.1, -0.05], [1.0, -0.1, 0.2, -0.03]
        total, odd, even = parity_residuals(observed, predicted)
        for a, b, c in zip(total, odd, even): self.assertAlmostEqual(a, b+c, places=14)

if __name__ == "__main__": unittest.main(verbosity=2)
