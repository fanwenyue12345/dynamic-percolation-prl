import importlib.util
from pathlib import Path
import tempfile
import unittest


TASK_DIR = Path(__file__).resolve().parents[1]
SCRIPT = TASK_DIR / "build_existing_data_overview.py"


def load_module():
    spec = importlib.util.spec_from_file_location("existing_data_overview", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExistingDataOverviewTests(unittest.TestCase):
    def test_overview_builder_exists(self):
        self.assertTrue(SCRIPT.is_file())

    def test_loader_retains_known_tau_100000_msd_row(self):
        module = load_module()
        loader = getattr(module, "load_msd_table", None)
        self.assertTrue(callable(loader))
        rows = loader(
            Path("data/dynamic_pilot/tau_1e5")
            / "EMSD_localmc_pbc_M200_p0.380_modetau100000_tau100000_gamma1.txt"
        )
        self.assertEqual(rows[0], (0.0, 0.0, 0.0, 20))
        self.assertEqual(rows[-1][0], 100000000.0)

    def test_summary_reports_tau_100000_crossover_landmarks(self):
        module = load_module()
        summarizer = getattr(module, "summarize_alpha_crossover", None)
        self.assertTrue(callable(summarizer))
        rows = [
            (1.0, 0.90),
            (10.0, 0.40),
            (100.0, 0.20),
            (1000.0, 0.85),
        ]
        summary = summarizer(rows, recovery_threshold=0.8)
        self.assertEqual(summary, (0.20, 100.0, 1000.0))

    def test_builder_writes_tau_100000_landmarks_and_figure(self):
        module = load_module()
        builder = getattr(module, "build_overview", None)
        self.assertTrue(callable(builder))
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory)
            summary = builder(Path.cwd(), output_directory)
            target = next(row for row in summary if row["tau_bond"] == 100000)
            self.assertAlmostEqual(target["alpha_min"], 0.1148, places=4)
            self.assertEqual(target["alpha_min_time"], 1533)
            self.assertEqual(target["alpha_recovery_0p8_time"], 92137)
            self.assertTrue((output_directory / "p038_existing_data_overview.png").is_file())
            csv_path = output_directory / "p038_crossover_landmarks.csv"
            self.assertTrue(csv_path.is_file())
            self.assertNotIn(b"\r\n", csv_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
