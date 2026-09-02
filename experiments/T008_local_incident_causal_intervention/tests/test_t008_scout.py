"""Regression tests for the outcome-blind T008 local-event scout."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SOURCE = TASK / "t008_local_scout.cpp"


class T008ScoutTests(unittest.TestCase):
    def build(self, directory: Path) -> Path:
        binary = directory / "t008_scout"
        result = subprocess.run(["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", str(SOURCE), "-o", str(binary)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return binary

    def test_incident_kernel_classifier_self_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([str(self.build(Path(tmp))), "--self-test-local-classifier"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("local_classifier_self_test=PASS", result.stdout)

    def test_scout_records_only_local_event_counts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "scout"
            result = subprocess.run([
                str(self.build(Path(tmp))), "--scout", "--output", str(output), "--m", "12", "--p", "0.5", "--tau", "100", "--gamma", "1", "--run", "1", "--burn-in", "4", "--steps", "10", "--n-walkers", "4"
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((output / "local_event_counts.json").read_text())
            self.assertEqual(record["mode"], "outcome_blind_local_event_scout")
            self.assertIn("local_gain_events", record)
            self.assertIn("local_loss_events", record)
            self.assertIn("local_neutral_events", record)
            self.assertNotIn("displacement", record)
            self.assertNotIn("actual_arm", record)
            self.assertNotIn("noop_arm", record)

    def test_launcher_is_availability_only(self) -> None:
        launcher = (TASK / "run_effect_blind_scout.py").read_text()
        self.assertIn('"--scout"', launcher)
        self.assertNotIn('"--trial"', launcher)
        self.assertNotIn("displacement", launcher)


if __name__ == "__main__":
    unittest.main()
