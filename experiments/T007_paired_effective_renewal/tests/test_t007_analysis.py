"""Frozen-decision-rule tests for T007 Stage A analysis."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("t007_analysis", TASK / "analyze_stage_a.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


class T007AnalysisTests(unittest.TestCase):
    def test_frozen_pass_rule_accepts_strict_aligned_signal_with_neutral_equivalence(self) -> None:
        records = []
        for tau in (100, 200):
            for run_id in range(1, 17):
                records.extend([
                    {"tau_bond": tau, "run_id": run_id, "event_class": "gain", "paired_delta": 4.0},
                    {"tau_bond": tau, "run_id": run_id, "event_class": "loss", "paired_delta": -4.0},
                    {"tau_bond": tau, "run_id": run_id, "event_class": "neutral", "paired_delta": 0.0},
                ])
        summary = MODULE.evaluate(records, bootstrap_resamples=500, seed=4, shuffle_resamples=500, margin=1.0)
        self.assertEqual(summary["stage_a_decision"], "PASS")

    def test_frozen_pass_rule_rejects_non_equivalent_neutral_control(self) -> None:
        records = []
        for tau in (100, 200):
            for run_id in range(1, 17):
                records.extend([
                    {"tau_bond": tau, "run_id": run_id, "event_class": "gain", "paired_delta": 4.0},
                    {"tau_bond": tau, "run_id": run_id, "event_class": "loss", "paired_delta": -4.0},
                    {"tau_bond": tau, "run_id": run_id, "event_class": "neutral", "paired_delta": 2.0},
                ])
        summary = MODULE.evaluate(records, bootstrap_resamples=500, seed=4, shuffle_resamples=500, margin=1.0)
        self.assertEqual(summary["stage_a_decision"], "FAIL")


if __name__ == "__main__":
    unittest.main()
