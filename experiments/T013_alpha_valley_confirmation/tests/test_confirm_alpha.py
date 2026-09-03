import importlib.util
import pathlib
import tempfile
import unittest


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
