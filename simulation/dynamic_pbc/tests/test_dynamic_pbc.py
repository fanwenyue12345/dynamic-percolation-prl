#!/usr/bin/env python3
"""Integration tests for the D001 trajectory recorder."""

import json
import importlib.util
import hashlib
import pathlib
import shutil
import subprocess
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
REFERENCE = ROOT / "simulation/dynamic_pbc/reference/main_localmc_pbc_original.cpp"
ORIGINAL = REFERENCE
AUDITED_LEGACY_SHA256 = "920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d"
READER = ROOT / "simulation/dynamic_pbc/scripts/read_velocity.py"


class DynamicPBCTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = pathlib.Path(tempfile.mkdtemp(prefix="dynamic-pbc-test-"))
        cls.binary = cls.work / "localmc_pbc_t002"
        cls.original = cls.work / "original"
        subprocess.run(
            ["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic",
             str(SOURCE), "-o", str(cls.binary)],
            check=True,
        )
        subprocess.run(
            ["g++", "-std=c++11", "-O2", str(ORIGINAL), "-o", str(cls.original)],
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work)

    def run_simulator(self, output, *extra):
        cmd = [
            str(self.binary), "--m", "10", "--p", "0.38", "--tau", "100",
            "--gamma", "1", "--run", "1", "--max-time", "12",
            "--n-particles", "8", "--runs-dir", str(output / "legacy"),
        ]
        subprocess.run(cmd + list(extra), check=True, capture_output=True, text=True)

    def run_original(self, output):
        cmd = [
            str(self.original), "--m", "10", "--p", "0.38", "--tau", "100",
            "--gamma", "1", "--run", "1", "--max-time", "12",
            "--n-particles", "8", "--runs-dir", str(output),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)

    @staticmethod
    def files_under(directory):
        return {
            path.relative_to(directory): path.read_bytes()
            for path in directory.rglob("*") if path.is_file()
        }

    def test_repository_reference_is_the_audited_pristine_legacy_source(self):
        self.assertEqual(ORIGINAL, REFERENCE)
        self.assertTrue(REFERENCE.is_file())
        self.assertEqual(hashlib.sha256(REFERENCE.read_bytes()).hexdigest(), AUDITED_LEGACY_SHA256)

    def test_opt_in_recorder_writes_compact_unit_step_velocities(self):
        output = self.work / "recorded"
        trajectory = output / "trajectory"
        self.run_simulator(
            output,
            "--record-start", "2", "--record-length", "5",
            "--record-walkers", "3", "--record-stride", "1",
            "--trajectory-output", str(trajectory),
        )
        metadata = json.loads((trajectory / "metadata.json").read_text())
        raw = (trajectory / "velocity.bin").read_bytes()
        self.assertEqual(metadata["trajectory_array_shape"], [5, 3, 2])
        self.assertEqual(metadata["trajectory_dtype"], "int8")
        self.assertEqual(len(raw), 5 * 3 * 2)
        self.assertTrue(all(byte in (0, 1, 255) for byte in raw))

    def test_disabled_recording_matches_original_and_enabled_recording(self):
        original_output = self.work / "original-output"
        disabled_output = self.work / "disabled-output"
        enabled_output = self.work / "enabled-output"
        self.run_original(original_output)
        self.run_simulator(disabled_output)
        self.run_simulator(
            enabled_output, "--record-start", "1", "--record-length", "12",
            "--record-walkers", "4", "--record-stride", "1",
            "--trajectory-output", str(enabled_output / "trajectory"),
        )
        self.assertEqual(self.files_under(original_output), self.files_under(disabled_output / "legacy"))
        self.assertEqual(self.files_under(disabled_output / "legacy"), self.files_under(enabled_output / "legacy"))

    def test_reader_reconstructs_coordinates_and_static_has_no_bond_attempts(self):
        output = self.work / "static"
        trajectory = output / "trajectory"
        self.run_simulator(
            output, "--static", "--record-start", "1", "--record-length", "6",
            "--record-walkers", "2", "--record-stride", "1",
            "--trajectory-output", str(trajectory),
        )
        spec = importlib.util.spec_from_file_location("read_velocity", READER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        metadata, velocities = module.load_trajectory(trajectory)
        positions = module.reconstruct_unwrapped(velocities)
        self.assertEqual(metadata["bond_update_attempts"], 0)
        self.assertTrue(metadata["static_mode"])
        self.assertEqual(metadata["trajectory_array_shape"], [6, 2, 2])
        self.assertEqual(len(positions), 6)
        for step, row in enumerate(velocities):
            for walker, (dx, dy) in enumerate(row):
                previous = (0, 0) if step == 0 else positions[step - 1][walker]
                self.assertEqual(positions[step][walker], (previous[0] + dx, previous[1] + dy))

    def test_run_id_changes_the_recorded_seed(self):
        first = self.work / "run-one"
        second = self.work / "run-two"
        common = ["--record-start", "1", "--record-length", "2", "--record-walkers", "1", "--record-stride", "1"]
        self.run_simulator(first, *common, "--trajectory-output", str(first / "trajectory"))
        cmd = [
            str(self.binary), "--m", "10", "--p", "0.38", "--tau", "100", "--gamma", "1",
            "--run", "2", "--max-time", "12", "--n-particles", "8", "--runs-dir", str(second / "legacy"),
            *common, "--trajectory-output", str(second / "trajectory"),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        one = json.loads((first / "trajectory/metadata.json").read_text())
        two = json.loads((second / "trajectory/metadata.json").read_text())
        self.assertEqual((one["run_id"], two["run_id"]), (1, 2))
        self.assertNotEqual(one["seed"], two["seed"])

    def test_static_mode_matches_original_tau_zero_walker_rule(self):
        original_output = self.work / "tau-zero-original"
        static_output = self.work / "explicit-static"
        base = ["--m", "10", "--p", "0.38", "--tau", "0", "--gamma", "1",
                "--run", "1", "--max-time", "12", "--n-particles", "8"]
        subprocess.run(
            [str(self.original), *base, "--runs-dir", str(original_output)],
            check=True, capture_output=True, text=True,
        )
        subprocess.run(
            [str(self.binary), *base, "--runs-dir", str(static_output), "--static"],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(self.files_under(original_output), self.files_under(static_output))

    def test_episode_clock_periodic_toy_lattices(self):
        source = ROOT / "simulation/dynamic_pbc/tests/test_episode_clock.cpp"
        binary = self.work / "episode-clock-toy-tests"
        subprocess.run(
            ["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic",
             str(source), "-o", str(binary)],
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run([str(binary)], check=True, capture_output=True, text=True)

    def test_episode_scout_writes_only_permitted_blind_summary_fields(self):
        output = self.work / "episode-scout"
        self.run_simulator(
            output, "--no-emsd", "--episode-walkers", "8",
            "--episode-scout-output", str(output / "scout"),
        )
        summary = output / "scout" / "episode_scout_run01.csv"
        clusters = output / "scout" / "initial_cluster_size_histogram_run01.csv"
        self.assertTrue(summary.is_file())
        self.assertTrue(clusters.is_file())
        header, row = summary.read_text().strip().splitlines()
        self.assertEqual(
            header.split(","),
            ["run_id", "walker_count", "completed_episode_count", "censored_episode_count",
             "censoring_fraction", "duration_q10", "duration_q50", "duration_q90",
             "wall_seconds"],
        )
        fields = row.split(",")
        self.assertEqual(fields[0], "1")
        self.assertEqual(int(fields[1]), 8)
        self.assertGreaterEqual(int(fields[2]), 0)
        self.assertEqual(int(fields[3]), 8)
        self.assertGreaterEqual(float(fields[4]), 0.0)
        self.assertLessEqual(float(fields[4]), 1.0)
        self.assertFalse((output / "scout" / "episodes_run01.csv").exists())

    def test_episode_production_format_includes_censoring_next_cluster_and_age_records(self):
        output = self.work / "episode-production-format"
        self.run_simulator(
            output, "--no-emsd", "--episode-walkers", "8",
            "--episode-output", str(output / "episodes"),
        )
        episodes = output / "episodes" / "episodes_run01.csv"
        ages = output / "episodes" / "episode_age_run01.csv"
        self.assertTrue(episodes.is_file())
        self.assertTrue(ages.is_file())
        header = episodes.read_text().splitlines()[0].split(",")
        self.assertEqual(
            header,
            ["run_id", "walker_id", "episode_index", "start_time", "end_time",
             "initial_cluster_size", "initial_radius_gyration", "duration", "dx", "dy",
             "squared_displacement", "next_initial_cluster_size", "right_censored"],
        )
        self.assertEqual(
            ages.read_text().splitlines()[0].split(","),
            ["run_id", "walker_id", "episode_index", "time", "age", "dx", "dy",
             "squared_displacement"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
