import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "aggregate_alpha.py"


def load_module():
    spec = importlib.util.spec_from_file_location("aggregate_alpha", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def complete_run_curves():
    return {
        run_id: {0: 0.0, 1: 1.0, 2: 2.0, 3: 3.0}
        for run_id in range(101, 133)
    }


class AlphaAggregationTests(unittest.TestCase):
    def test_fixed_seed_draws_only_complete_run_level_curves(self):
        module = load_module()
        first = module.bootstrap_draws(module.RUN_IDS, n_resamples=3)
        second = module.bootstrap_draws(module.RUN_IDS, n_resamples=3)
        self.assertEqual(first, second)
        self.assertEqual(len(first), 3)
        self.assertTrue(all(len(draw) == 32 for draw in first))
        self.assertTrue(all(set(draw).issubset(set(module.RUN_IDS)) for draw in first))

    def test_missing_or_extra_run_is_rejected_before_bootstrap(self):
        module = load_module()
        missing = complete_run_curves()
        missing.pop(132)
        with self.assertRaisesRegex(ValueError, "run IDs"):
            module.validate_run_curves(missing)
        extra = complete_run_curves()
        extra[133] = extra[132]
        with self.assertRaisesRegex(ValueError, "run IDs"):
            module.validate_run_curves(extra)

    def test_mismatched_grids_and_nonpositive_positive_time_msd_are_rejected(self):
        module = load_module()
        mismatched = complete_run_curves()
        mismatched[132] = {0: 0.0, 1: 1.0, 2: 2.0, 4: 4.0}
        with self.assertRaisesRegex(ValueError, "common sample-time grid"):
            module.validate_run_curves(mismatched)
        nonpositive = complete_run_curves()
        nonpositive[132] = {0: 0.0, 1: 1.0, 2: 0.0, 3: 3.0}
        with self.assertRaisesRegex(ValueError, "positive-time MSD"):
            module.validate_run_curves(nonpositive)

    def test_all_16_contrast_max_t_bound_is_stricter_than_pointwise_bounds(self):
        module = load_module()
        observed = {key: 0.20 for key in module.CONTRAST_KEYS}
        bootstrap = []
        for affected in module.CONTRAST_KEYS:
            row = dict(observed)
            row[affected] = 0.0
            bootstrap.append(row)
        bootstrap.extend([dict(observed) for _ in range(84)])
        simultaneous = module.simultaneous_lower_bounds(observed, bootstrap)
        pointwise = module.pointwise_lower_bounds(observed, bootstrap)
        self.assertAlmostEqual(simultaneous["q"], 0.20)
        self.assertTrue(all(value == 0.0 for value in simultaneous["lower"].values()))
        self.assertTrue(all(value == 0.20 for value in pointwise.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
