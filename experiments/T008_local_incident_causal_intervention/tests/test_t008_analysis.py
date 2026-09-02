"""Frozen T008 run-ID bootstrap and null-control decision tests."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


TASK = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("t008_analysis", TASK / "analyze_t008.py")
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(MODULE)


def aligned_records(neutral: float = 0.0) -> list[dict[str, float | int | str]]:
    rows: list[dict[str, float | int | str]] = []
    for tau in (100, 200):
        for run_id in range(1, 17):
            rows.extend([
                {"tau_bond": tau, "run_id": run_id, "event_class": "gain", "paired_delta": 4.0, "search_selected_update_ordinal": run_id},
                {"tau_bond": tau, "run_id": run_id, "event_class": "loss", "paired_delta": -4.0, "search_selected_update_ordinal": run_id + 20},
                {"tau_bond": tau, "run_id": run_id, "event_class": "neutral", "paired_delta": neutral, "search_selected_update_ordinal": run_id + 40},
            ])
    return rows


class T008AnalysisTests(unittest.TestCase):
    def test_two_tau_pass_requires_gain_loss_and_neutral_controls(self) -> None:
        result = MODULE.evaluate(aligned_records(), bootstrap_resamples=500, seed=4, shuffle_resamples=500, margin=1.0)
        self.assertEqual(result["decision"], "PASS")
        self.assertTrue(result["conditions"]["100"]["pass"])
        self.assertTrue(result["conditions"]["200"]["pass"])

    def test_neutral_control_failure_terminates_the_frozen_route(self) -> None:
        result = MODULE.evaluate(aligned_records(neutral=2.0), bootstrap_resamples=500, seed=4, shuffle_resamples=500, margin=1.0)
        self.assertEqual(result["decision"], "FAIL")
        self.assertFalse(result["mechanism_route_continues"])

    def test_tau_raw_update_null_has_no_event_class_field(self) -> None:
        result = MODULE.evaluate(aligned_records(), bootstrap_resamples=100, seed=4, shuffle_resamples=100, margin=1.0)
        self.assertEqual(set(result["tau_raw_update_null"][0]), {"tau_bond", "run_id", "search_selected_update_ordinal", "paired_delta"})


if __name__ == "__main__":
    unittest.main()
