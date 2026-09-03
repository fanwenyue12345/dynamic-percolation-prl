import csv
import subprocess
import sys
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SCRIPT = TASK / "scripts" / "analyze_candidates.py"
OUTPUT = TASK / "production" / "analysis" / "candidate_comparison.csv"


class FrozenCandidatePacketTests(unittest.TestCase):
    def test_analysis_retains_unresolved_diffusion_as_na_and_evaluates_three_candidates(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(TASK)],
            cwd=TASK.parents[1],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        with OUTPUT.open(newline="") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual({row["candidate_id"] for row in rows}, {"C1_static_exploration", "C2_bond_renewal", "C3_serial_exploration_plus_renewal"})
        unresolved = [row for row in rows if row["correlation_status"].startswith("unresolved")]
        self.assertTrue(unresolved)
        self.assertTrue(all(row["D_episode_H"] == row["D_candidate"] == "" for row in unresolved))
        resolved = [row for row in rows if row["correlation_status"] == "resolved"]
        self.assertTrue(resolved)
        self.assertTrue(all(float(row["D_episode_H"]) > 0 and float(row["D_candidate"]) > 0 for row in resolved))


if __name__ == "__main__":
    unittest.main()
