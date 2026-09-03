#!/usr/bin/env python3
"""Regression checks for the bounded T017 processed-curve packet."""

import csv
import pathlib
import subprocess
import sys
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = TASK / "scripts" / "analyze_return_memory.py"


class ReturnMemoryPacketTests(unittest.TestCase):
    def test_packet_has_complete_lags_and_exact_discrete_sum(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=TASK.parents[1], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, msg=result.stderr)

        with (TASK / "tables" / "condition_summary.csv").open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 3 * 257)
        for condition in ("static", "dynamic_tau100", "fast_tau10"):
            values = [row for row in rows if row["condition"] == condition]
            self.assertEqual([int(row["lag"]) for row in values], list(range(257)))
            self.assertAlmostEqual(float(values[0]["S_mean"]), float(values[0]["C_mean"]), places=14)
            for previous, current in zip(values, values[1:]):
                increment = float(current["S_mean"]) - float(previous["S_mean"])
                self.assertAlmostEqual(increment, 2.0 * float(current["C_mean"]), places=13)

    def test_all_frozen_input_hashes_and_schema_are_reported(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=TASK.parents[1], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        with (TASK / "tables" / "input_validation.csv").open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 24)
        self.assertTrue(all(row["sha256_matches_frozen"] == "true" for row in rows))
        self.assertTrue(all(row["schema_matches_frozen"] == "true" for row in rows))
        self.assertTrue(all(row["lag_complete_0_256"] == "true" for row in rows))


if __name__ == "__main__":
    unittest.main(verbosity=2)
