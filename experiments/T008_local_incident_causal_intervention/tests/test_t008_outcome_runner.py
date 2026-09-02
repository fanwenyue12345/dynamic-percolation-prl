"""Regression coverage for the reviewer-authorized T008 paired outcome runner."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SOURCE = TASK / "t008_local_intervention_runner.cpp"


class T008OutcomeRunnerTests(unittest.TestCase):
    def build(self, directory: Path) -> Path:
        binary = directory / "t008_outcome_runner"
        result = subprocess.run(
            ["g++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic", str(SOURCE), "-o", str(binary)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return binary

    def test_paired_rng_and_selected_bond_only_self_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([str(self.build(Path(tmp))), "--self-test-pairing"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("selected_edge_only=PASS", result.stdout)
            self.assertIn("pairing_self_test=PASS", result.stdout)

    def test_local_trial_persists_complete_paired_record(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "trial"
            result = subprocess.run([
                str(self.build(Path(tmp))), "--trial", "--event-class", "neutral", "--output", str(output),
                "--m", "12", "--p", "0.5", "--tau", "100", "--gamma", "1", "--run", "1",
                "--burn-in", "5", "--search-limit", "100", "--horizon", "4", "--n-walkers", "4",
            ], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads((output / "trial.json").read_text())
            self.assertEqual(record["event_class"], "neutral")
            self.assertEqual(record["counterfactual"], "selected_bond_noop")
            self.assertTrue(record["selected_bond_incident_to_target"])
            self.assertEqual(record["horizon_steps"], 4)
            self.assertIn("actual_displacement_sq", record)
            self.assertIn("noop_displacement_sq", record)
            self.assertIn("paired_delta", record)
            self.assertNotIn("component_size", record)


if __name__ == "__main__":
    unittest.main()
