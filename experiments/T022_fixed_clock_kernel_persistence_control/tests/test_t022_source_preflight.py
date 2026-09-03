"""Focused source/provenance tests for the excluded T022 preflight runner."""

import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
ROOT = TASK.parents[1]
RUNNER = TASK / "t022_probe_runner.cpp"
REDUCER = TASK / "t022_raw_reducer.cpp"
SOURCE_RECORD = TASK / "SOURCE_PROVENANCE.json"
HISTORICAL_RUNNER_SHA256 = "21be79825261c95df0a5b7c3c4004ecff0503751fb8ccfbe2f96e3d82f5d1829"
HISTORICAL_REDUCER_SHA256 = "1b7407b7700072dd42cad992e10e868f6126486591b8dcf9594d16d71a0ba80f"


class T022SourcePreflightTests(unittest.TestCase):
    def test_historical_sources_are_frozen_by_sha256(self):
        manifest = json.loads(SOURCE_RECORD.read_text())
        self.assertEqual(manifest["historical_commit"], "d5de2c5")
        self.assertEqual(manifest["runner_sha256"], HISTORICAL_RUNNER_SHA256)
        self.assertEqual(manifest["reducer_sha256"], HISTORICAL_REDUCER_SHA256)
        self.assertEqual(hashlib.sha256(RUNNER.read_bytes()).hexdigest(), manifest["t022_runner_sha256"])
        self.assertEqual(hashlib.sha256(REDUCER.read_bytes()).hexdigest(), manifest["t022_reducer_sha256"])

    def test_dynamic_and_static_preflights_have_identical_raw_schema_and_explicit_modes(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            binary = temporary / "t022_probe_runner"
            subprocess.run(
                ["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic", "-DT003_SOURCE_COMMIT=\"d5de2c5\"", str(RUNNER), "-o", str(binary)],
                check=True,
            )
            outputs = {}
            for static in (False, True):
                output = temporary / ("static" if static else "dynamic")
                command = [str(binary), "--output", str(output), "--m", "100", "--p", "0.30", "--tau", "50", "--gamma", "1", "--run", "0", "--burn-in", "512", "--record-length", "1024", "--n-walkers", "64", "--probe-spacing", "10", "--seed-base", "7"]
                if static:
                    command.append("--static")
                subprocess.run(command, check=True)
                metadata = json.loads((output / "metadata.json").read_text())
                self.assertEqual((output / "probe_masks.bin").stat().st_size, 1024 * 100)
                self.assertEqual((output / "velocities.bin").stat().st_size, 1024 * 64 * 2)
                self.assertEqual(metadata["source_commit"], "d5de2c5")
                self.assertEqual(metadata["run_id"], 0)
                outputs[static] = metadata
            self.assertEqual(outputs[False]["mode"], "dynamic")
            self.assertEqual(outputs[True]["mode"], "static")
            self.assertEqual(outputs[False]["update_order"], "renew_then_probe_then_walker")
            self.assertEqual(outputs[True]["update_order"], "probe_then_walker")
            self.assertGreater(outputs[False]["bond_update_attempts"], 0)
            self.assertEqual(outputs[True]["bond_update_attempts"], 0)

    def test_dynamic_raw_output_matches_the_historical_runner(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary = Path(temporary)
            historical_source = temporary / "historical_t003_probe_runner.cpp"
            historical_source.write_bytes(subprocess.run(
                ["git", "-C", str(ROOT), "show", "d5de2c5:experiments/T003_structural_memory_discrimination_pilot/t003_probe_runner.cpp"],
                check=True, capture_output=True,
            ).stdout)
            historical_binary, t022_binary = temporary / "historical", temporary / "t022"
            for source, binary in ((historical_source, historical_binary), (RUNNER, t022_binary)):
                subprocess.run(["g++", "-std=c++11", "-O2", "-DT003_SOURCE_COMMIT=\"d5de2c5\"", str(source), "-o", str(binary)], check=True)
            arguments = ["--m", "100", "--p", "0.30", "--tau", "50", "--gamma", "1", "--run", "0", "--burn-in", "512", "--record-length", "1024", "--n-walkers", "64", "--probe-spacing", "10", "--seed-base", "7"]
            historical_output, t022_output = temporary / "historical_output", temporary / "t022_output"
            subprocess.run([str(historical_binary), "--output", str(historical_output), *arguments], check=True)
            subprocess.run([str(t022_binary), "--output", str(t022_output), *arguments], check=True)
            self.assertEqual((historical_output / "probe_masks.bin").read_bytes(), (t022_output / "probe_masks.bin").read_bytes())
            self.assertEqual((historical_output / "velocities.bin").read_bytes(), (t022_output / "velocities.bin").read_bytes())
            historical_metadata = json.loads((historical_output / "metadata.json").read_text())
            t022_metadata = json.loads((t022_output / "metadata.json").read_text())
            self.assertEqual(historical_metadata, {key: value for key, value in t022_metadata.items() if key != "mode"})


if __name__ == "__main__":
    unittest.main()
