"""Regression tests for the frozen T014 historical-estimator adapter."""

import importlib.util
import unittest
from pathlib import Path

import numpy as np


TASK_DIR = Path(__file__).resolve().parents[1]
SCRIPT_PATH = TASK_DIR / "scripts" / "confirm_original_alpha.py"
LEGACY_PATH = (
    TASK_DIR.parents[1]
    / "reference_material/legacy_analysis/pbc_mc_bundle/scripts/alfa_localmc_pbc_cpp.py"
)


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HistoricalEstimatorEquivalenceTests(unittest.TestCase):
    def test_confirmation_estimator_is_bitwise_identical_on_fixed_synthetic_msd(self):
        confirmation = load_module(SCRIPT_PATH, "t014_confirmation")
        historical = load_module(LEGACY_PATH, "historical_alpha")
        time = np.unique(np.r_[np.arange(1, 80), np.geomspace(80, 1.0e5, 240).round()]).astype(float)
        msd = 0.7 * time ** 0.61 * (1.0 + 0.08 * np.sin(np.log(time)))

        expected_time, expected_alpha = historical.local_log_slope(time, msd)
        actual_time, actual_alpha = confirmation.estimate_alpha(time, msd, TASK_DIR)

        np.testing.assert_array_equal(actual_time, expected_time)
        np.testing.assert_array_equal(actual_alpha, expected_alpha)

    def test_t011_loader_resolves_the_sealed_sibling_task_directory(self):
        confirmation = load_module(SCRIPT_PATH, "t014_confirmation_loader")
        time, curves = confirmation.load_t011_curves(TASK_DIR, 1000, list(range(101, 133)))

        self.assertGreater(time.size, 10)
        self.assertEqual(curves.shape, (32, time.size))


if __name__ == "__main__":
    unittest.main()
