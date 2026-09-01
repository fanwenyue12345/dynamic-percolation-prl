import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.trajectory_reader import load_trajectory, reconstruct_unwrapped, stationary_msd, velocity_correlations

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "main_localmc_pbc_t002.cpp"


class SimulatorInstrumentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binary = Path(tempfile.mkdtemp()) / "dynamic_pbc_t002_test"
        subprocess.run([
            "g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic",
            str(SOURCE), "-o", str(cls.binary),
        ], check=True)

    def run_simulator(self, output, run=1, tau=10, record=False, seed_override=None):
        command = [
            str(self.binary), "--m", "8", "--p", "0.38", "--tau", str(tau),
            "--gamma", "1", "--run", str(run), "--max-time", "12",
            "--n-particles", "8", "--no-emsd", "--runs-dir", str(output / "science"),
        ]
        if record:
            command += [
                "--record-start", "2", "--record-length", "6", "--record-walkers", "0,3",
                "--record-stride", "1", "--trajectory-output", str(output / "velocity.bin"),
            ]
        if seed_override is not None:
            command += ["--seed-override", str(seed_override)]
        return subprocess.run(command, text=True, capture_output=True, check=True)

    def test_recorder_writes_allowed_steps_and_complete_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            completed = self.run_simulator(output, record=True)
            binary = output / "velocity.bin"
            metadata_path = output / "velocity.bin.json"
            self.assertTrue(binary.exists(), completed.stderr)
            metadata = json.loads(metadata_path.read_text())
            self.assertEqual(metadata["trajectory_shape"], [6, 2, 2])
            self.assertEqual(metadata["number_of_walkers_total"], 8)
            self.assertEqual(metadata["number_of_walkers_recorded"], 2)
            self.assertEqual(binary.stat().st_size, 6 * 2 * 2)
            allowed = {(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)}
            raw = binary.read_bytes()
            self.assertTrue(all((int.from_bytes(raw[i:i+1], "little", signed=True),
                                 int.from_bytes(raw[i+1:i+2], "little", signed=True)) in allowed
                                for i in range(0, len(raw), 2)))
            trajectory = load_trajectory(binary)
            self.assertEqual(trajectory.shape, tuple(metadata["trajectory_shape"]))
            x, y = reconstruct_unwrapped(trajectory)
            self.assertEqual(len(x), 6)
            self.assertEqual(len(y[0]), 2)
            self.assertEqual(len(velocity_correlations(trajectory, max_lag=2)), 3)
            self.assertEqual(len(stationary_msd(trajectory, max_lag=2)), 3)

    def test_disabled_recording_is_identical_to_original_scientific_output(self):
        original = Path("/Users/fanwenyue/Desktop/localmc_pbc_cpp no_analysis/main_localmc_pbc.cpp")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original_binary = root / "original"
            subprocess.run(["g++", "-std=c++17", "-O2", str(original), "-o", str(original_binary)], check=True)
            common = ["--m", "8", "--p", "0.38", "--tau", "10", "--gamma", "1", "--run", "1",
                      "--max-time", "32", "--n-particles", "16"]
            old_dir, new_dir = root / "old", root / "new"
            subprocess.run([str(original_binary), *common, "--runs-dir", str(old_dir)], check=True,
                           text=True, capture_output=True)
            subprocess.run([str(self.binary), *common, "--runs-dir", str(new_dir)], check=True,
                           text=True, capture_output=True)
            old_files = sorted(p.relative_to(old_dir) for p in old_dir.rglob("*") if p.is_file())
            new_files = sorted(p.relative_to(new_dir) for p in new_dir.rglob("*") if p.is_file())
            self.assertEqual(old_files, new_files)
            for relative in old_files:
                self.assertEqual(hashlib.sha256((old_dir / relative).read_bytes()).hexdigest(),
                                 hashlib.sha256((new_dir / relative).read_bytes()).hexdigest())

    def test_static_tau_skips_renewal_but_still_records_walker_steps(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            completed = self.run_simulator(output, tau=0, record=True)
            metadata = json.loads((output / "velocity.bin.json").read_text())
            self.assertEqual(metadata["tau_bond"], 0)
            self.assertIn("exact_static_no_renewal", metadata["update_order"])
            self.assertEqual(metadata["bond_update_calls"], 0)
            self.assertEqual((output / "velocity.bin").stat().st_size, 24)

    def test_all_nonpositive_tau_values_follow_the_same_exact_static_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_simulator(root / "zero", tau=0, record=True, seed_override=12345)
            self.run_simulator(root / "negative", tau=-7, record=True, seed_override=12345)
            zero = root / "zero" / "velocity.bin"
            negative = root / "negative" / "velocity.bin"
            self.assertEqual(zero.read_bytes(), negative.read_bytes())
            for metadata_path in [root / "zero" / "velocity.bin.json", root / "negative" / "velocity.bin.json"]:
                metadata = json.loads(metadata_path.read_text())
                self.assertEqual(metadata["bond_update_calls"], 0)

    def test_independent_run_ids_and_seeds_are_recorded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_simulator(root / "one", run=1, record=True)
            self.run_simulator(root / "two", run=2, record=True)
            one = json.loads((root / "one" / "velocity.bin.json").read_text())
            two = json.loads((root / "two" / "velocity.bin.json").read_text())
            self.assertNotEqual(one["run_id"], two["run_id"])
            self.assertNotEqual(one["seed"], two["seed"])


if __name__ == "__main__":
    unittest.main()
