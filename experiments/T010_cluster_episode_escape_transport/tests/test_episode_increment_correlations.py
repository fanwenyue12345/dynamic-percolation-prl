import importlib.util
import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "episode_increment_correlations.py"


class EpisodeIncrementCorrelationTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("episode_increment_correlations", SCRIPT)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_lag_pairs_are_limited_to_each_walker_sequence_within_a_run(self):
        rows = [
            {"run_id": 1, "walker_id": 0, "episode_index": 0, "dx": 1, "dy": 0},
            {"run_id": 1, "walker_id": 1, "episode_index": 0, "dx": 100, "dy": 0},
            {"run_id": 2, "walker_id": 0, "episode_index": 0, "dx": 1000, "dy": 0},
            {"run_id": 1, "walker_id": 0, "episode_index": 1, "dx": 2, "dy": 0},
        ]
        products = self.module.within_walker_lag_dot_products(rows, max_lag=2)
        self.assertEqual(products[1], [2])
        self.assertEqual(products[2], [])

    def test_duplicate_episode_indices_in_one_walker_sequence_are_rejected(self):
        rows = [
            {"run_id": 1, "walker_id": 0, "episode_index": 0, "dx": 1, "dy": 0},
            {"run_id": 1, "walker_id": 0, "episode_index": 0, "dx": 2, "dy": 0},
        ]
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.module.within_walker_lag_dot_products(rows, max_lag=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
