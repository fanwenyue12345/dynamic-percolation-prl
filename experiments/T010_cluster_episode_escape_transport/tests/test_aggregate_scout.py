import csv
import importlib.util
import pathlib
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "aggregate_scout.py"


class ScoutAggregationTests(unittest.TestCase):
    def test_blind_summary_has_only_permitted_fields(self):
        spec = importlib.util.spec_from_file_location("aggregate_scout", SCRIPT)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            for tau in (1000, 10000):
                folder = root / f"tau_{tau}" / "run01"
                folder.mkdir(parents=True)
                (folder / "episode_scout_run01.csv").write_text(
                    "run_id,walker_count,completed_episode_count,censored_episode_count,"
                    "censoring_fraction,duration_q10,duration_q50,duration_q90,wall_seconds\n"
                    "1,8,40,8,0.1666667,2,5,9,0.2\n"
                )
            output = root / "summary.csv"
            module.aggregate(root, output)
            with output.open(newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 2)
            self.assertEqual(
                set(rows[0]),
                {"tau_bond", "run_count", "completed_episode_count_mean",
                 "censoring_fraction_mean", "duration_q10_median", "duration_q50_median",
                 "duration_q90_median", "wall_seconds_median"},
            )
            self.assertNotIn("diffusion", output.read_text().lower())
            self.assertNotIn("alpha", output.read_text().lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
