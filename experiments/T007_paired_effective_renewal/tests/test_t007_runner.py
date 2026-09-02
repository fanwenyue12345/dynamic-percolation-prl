"""Regression entry points for the T007 C++ event-classification runner."""

from __future__ import annotations

import subprocess
import tempfile
import unittest
import json
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SOURCE = TASK / "t007_intervention_runner.cpp"


class T007RunnerTests(unittest.TestCase):
    def test_periodic_component_classifier_self_test(self) -> None:
        """A gain, loss, and neutral toy update must be classified exactly."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t007_runner"
            compile_result = subprocess.run(
                ["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", str(SOURCE), "-o", str(binary)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
            result = subprocess.run([str(binary), "--self-test-classifier"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("classifier_self_test=PASS", result.stdout)

    def test_scout_output_is_effect_blind_and_declares_classifier_subsampling(self) -> None:
        """The count scout must not emit a paired dynamical outcome."""
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t007_runner"
            compile_result = subprocess.run(
                ["g++", "-std=c++17", "-O2", str(SOURCE), "-o", str(binary)], capture_output=True, text=True
            )
            self.assertEqual(compile_result.returncode, 0, compile_result.stderr)
            output = Path(tmp) / "scout"
            result = subprocess.run(
                [str(binary), "--scout", "--output", str(output), "--m", "12", "--p", "0.38", "--tau", "100",
                 "--gamma", "1", "--run", "1", "--burn-in", "2", "--steps", "4", "--n-walkers", "4"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((output / "event_counts.json").read_text())
            self.assertEqual(record["mode"], "effect_blind_event_count_scout")
            self.assertIn("classified_successful_flips", record)
            self.assertNotIn("paired_displacement", record)
            self.assertNotIn("escape_probability", record)


if __name__ == "__main__":
    unittest.main()
