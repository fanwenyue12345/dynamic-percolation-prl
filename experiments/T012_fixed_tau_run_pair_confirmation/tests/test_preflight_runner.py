#!/usr/bin/env python3
"""End-to-end contract for synthetic-only preflight artifacts."""

import json
import pathlib
import sys
import tempfile
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts import run_synthetic_preflight as runner  # noqa: E402
from scripts.run_synthetic_preflight import run_preflight  # noqa: E402


class SyntheticPreflightTests(unittest.TestCase):
    def test_anti_paired_statistics_fail_the_decisive_gate(self):
        decision = runner.passes_statistical_gates(
            rho_even=-1.0,
            rho_odd=-1.0,
            lower_even=-1.0,
            lower_odd=-1.0,
            even_pvalue=1.0,
            odd_pvalue=1.0,
            undefined_draws=0,
        )
        self.assertFalse(decision)

    def test_runner_produces_byte_identical_complete_synthetic_runs(self):
        with tempfile.TemporaryDirectory(prefix="t012-preflight-test-") as temporary:
            output = pathlib.Path(temporary)
            decision = run_preflight(output)
            self.assertEqual(decision["decision"], "ELIGIBLE_FOR_INDEPENDENT_PRODUCTION_REVIEW")
            evidence = json.loads((output / "rerun_evidence.json").read_text())
            self.assertTrue(evidence["byte_identical"])
            self.assertEqual(evidence["artifact_count"], len(evidence["first_hashes"]))
            self.assertEqual(len(json.loads((output / "source_hashes.json").read_text())["files"]), 4)
            self.assertEqual(sum(1 for _ in (output / "run_one" / "synthetic_raw").rglob("*") if _.is_file()), 72)
            self.assertEqual(len((output / "run_one" / "bootstrap_draws.csv").read_text().splitlines()), 10_001)
            self.assertEqual(len((output / "run_one" / "permutation_draws.csv").read_text().splitlines()), 20_001)
            self.assertFalse((output / "compile_check.json").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
