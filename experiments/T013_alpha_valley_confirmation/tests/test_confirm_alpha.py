import importlib.util
import json
import pathlib
import tempfile
import unittest
import warnings


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "confirm_alpha_valley.py"


def load_module():
    spec = importlib.util.spec_from_file_location("confirm_alpha_valley", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AlphaValleyConfirmationTests(unittest.TestCase):
    def test_run_id_bootstrap_matrix_is_reproducible_and_complete(self):
        module = load_module()
        first = module.bootstrap_run_ids(n_resamples=3)
        second = module.bootstrap_run_ids(n_resamples=3)
        self.assertEqual(first, second)
        self.assertEqual((len(first), len(first[0])), (3, 32))
        self.assertTrue(set(run_id for draw in first for run_id in draw).issubset(set(module.RUN_IDS)))

    def test_synthetic_two_step_decrease_and_recovery_passes_simultaneously(self):
        module = load_module()
        slopes = [1.20, 1.00, 0.80, 1.00, 1.20, 1.20, 1.20, 1.20]
        bootstrap = [slopes] * 20
        outcome = module.evaluate_block_decision(slopes, bootstrap)
        self.assertEqual(outcome["passing_valleys"], (3,))
        self.assertEqual(outcome["decision"], "PASS")

    def test_no_recovery_cannot_pass(self):
        module = load_module()
        slopes = [1.20, 1.00, 0.80, 0.85, 0.90, 0.95, 1.00, 1.05]
        outcome = module.evaluate_block_decision(slopes, [slopes] * 20)
        self.assertEqual(outcome["passing_valleys"], ())
        self.assertEqual(outcome["decision"], "NO-GO")

    def test_decision_result_is_json_serializable_without_tuple_keys(self):
        module = load_module()
        slopes = [1.20, 1.00, 0.80, 1.00, 1.20, 1.20, 1.20, 1.20]
        outcome = module.evaluate_block_decision(slopes, [slopes] * 2)
        encoded = module.json_ready_decision(outcome)
        self.assertIn("contrasts", encoded)
        json.dumps(encoded, sort_keys=True)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "requires NumPy")
    def test_block_slope_never_logs_the_zero_time_sample(self):
        import numpy as np
        module = load_module()
        means = np.asarray([[0.0, 1.0, 4.0, 9.0]])
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            slopes = module._slopes_for_means(np, means, (0, 1, 2, 3), [[1, 2, 3]])
        self.assertEqual(slopes.shape, (1, 1))

    def test_manifest_guard_rejects_wrong_or_missing_run_before_curve_loading(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            manifest = root / "raw_sha256.txt"
            manifest.write_text("0" * 64 + "  production/raw/tau_1000/run101/x.txt\n")
            with self.assertRaisesRegex(ValueError, "frozen|64"):
                module.verify_raw_manifest(root, manifest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
