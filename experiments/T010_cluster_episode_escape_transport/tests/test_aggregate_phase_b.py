import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "aggregate_phase_b.py"


def load_module():
    spec = importlib.util.spec_from_file_location("aggregate_phase_b", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PhaseBAggregationTests(unittest.TestCase):
    def test_decomposition_reconstructs_escape_internal_and_cross_terms(self):
        module = load_module()
        completed = [
            {"walker_id": 0, "episode_index": 0, "dx": 2, "dy": 0},
        ]
        ages = [
            {"walker_id": 0, "episode_index": 0, "time": 0, "dx": 0, "dy": 0},
            {"walker_id": 0, "episode_index": 0, "time": 1, "dx": 1, "dy": 0},
            {"walker_id": 0, "episode_index": 1, "time": 2, "dx": 0, "dy": 0},
        ]
        rows = module.decomposition_at_samples(completed, ages, {0, 1, 2})
        self.assertEqual(rows[0]["direct"], 0.0)
        self.assertEqual(rows[1]["internal"], 1.0)
        self.assertEqual(rows[1]["escape"], 0.0)
        self.assertEqual(rows[2]["direct"], 4.0)
        self.assertEqual(rows[2]["escape"], 4.0)
        self.assertEqual(rows[2]["internal"], 0.0)
        self.assertEqual(rows[2]["cross"], 0.0)

    def test_bartlett_terms_weight_walkers_equally_without_cross_pairs(self):
        module = load_module()
        rows = [
            {"walker_id": 0, "episode_index": 0, "dx": 1, "dy": 0},
            {"walker_id": 0, "episode_index": 1, "dx": 2, "dy": 0},
            {"walker_id": 1, "episode_index": 0, "dx": 3, "dy": 0},
        ]
        terms = module.bartlett_run_terms(rows, max_lag=1)
        self.assertAlmostEqual(terms["second_moment"], 5.75)
        self.assertAlmostEqual(terms["lag_terms"][1], 2.0)
        self.assertAlmostEqual(terms["sigma"], 7.75)

    def test_restricted_km_keeps_censoring_in_risk_set(self):
        module = load_module()
        records = [
            {"duration": 2, "right_censored": 0},
            {"duration": 1, "right_censored": 1},
        ]
        km = module.restricted_km(records, horizon=3)
        self.assertEqual(km["hazard"][1], 0.0)
        self.assertEqual(km["hazard"][2], 1.0)
        self.assertEqual(km["restricted_mean"], 2.0)
        self.assertEqual(km["terminal_censoring_fraction"], 0.5)

    def test_direct_slope_is_unweighted_ols_with_intercept(self):
        module = load_module()
        self.assertAlmostEqual(module.unweighted_ols_slope([(1, 3), (2, 5), (3, 7)]), 2.0)

    def test_repository_root_accepts_a_relative_task_directory(self):
        module = load_module()
        relative_task = ROOT.relative_to(pathlib.Path.cwd())
        self.assertEqual(module.repository_root(relative_task), ROOT.parents[1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
