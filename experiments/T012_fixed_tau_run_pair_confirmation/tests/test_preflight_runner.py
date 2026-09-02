#!/usr/bin/env python3
"""End-to-end contract for synthetic-only preflight artifacts."""

import json
import pathlib
import sys
import tempfile
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts.run_synthetic_preflight import run_preflight  # noqa: E402


class SyntheticPreflightTests(unittest.TestCase):
    def test_runner_produces_byte_identical_complete_synthetic_runs(self):
        with tempfile.TemporaryDirectory(prefix="t012-preflight-test-") as temporary:
            output = pathlib.Path(temporary)
            decision = run_preflight(output)
            self.assertEqual(decision["decision"], "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW")
            evidence = json.loads((output / "rerun_evidence.json").read_text())
            self.assertTrue(evidence["byte_identical"])
            self.assertEqual(evidence["artifact_count"], len(evidence["first_hashes"]))
            self.assertEqual(len(json.loads((output / "source_hashes.json").read_text())["files"]), 3)
            self.assertEqual(sum(1 for _ in (output / "run_one" / "synthetic_raw").rglob("*") if _.is_file()), 72)
            self.assertEqual(len((output / "run_one" / "bootstrap_draws.csv").read_text().splitlines()), 10_001)
            self.assertEqual(len((output / "run_one" / "permutation_draws.csv").read_text().splitlines()), 20_001)
            self.assertTrue(json.loads((output / "compile_check.json").read_text())["command"].startswith("g++ "))


if __name__ == "__main__":
    unittest.main(verbosity=2)
