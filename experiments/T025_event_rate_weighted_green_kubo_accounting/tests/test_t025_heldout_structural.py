"""Contracts for the T025 held-out structural-only phase."""

import pathlib
import importlib.util
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
REDUCER = TASK / "freeze_t025_heldout_structural.py"
SPEC = importlib.util.spec_from_file_location("freeze_t025_heldout_structural", REDUCER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T025HeldoutStructuralTests(unittest.TestCase):
    def test_refusal_gated_structural_reducer_is_present(self):
        self.assertTrue(
            REDUCER.is_file(),
            "T025 requires a separate held-out event-only reducer before prediction access",
        )

    def test_reducer_exposes_event_only_member_selection_and_structural_prediction(self):
        self.assertTrue(hasattr(MODULE, "heldout_event_member_names"))
        self.assertTrue(hasattr(MODULE, "classify_eligible_events"))

    def test_archive_selection_is_strictly_heldout_event_only(self):
        names = MODULE.heldout_event_member_names()
        self.assertEqual(len(names), 24)
        self.assertTrue(all(name.startswith("prospective_raw/dynamic_heldout/") for name in names))
        self.assertTrue(all(name.endswith(("metadata.json", "event_records.bin")) for name in names))
        self.assertTrue(all("velocity" not in name and "static_reference" not in name for name in names))
        self.assertEqual(names[0], "prospective_raw/dynamic_heldout/p030_run307/metadata.json")
        self.assertEqual(names[-1], "prospective_raw/dynamic_heldout/p045_run312/event_records.bin")

    def test_partition_pi_and_prediction_use_event_records_only(self):
        events = [
            [(0, 0, 3, 1, 4)],  # changed, exact-pre-mask control exists below
            [(0, 0, 3, 1, 3)],  # attempted unchanged control
            [(0, 0, 5, 0, 5)],  # no-attempt residual
            [(0, 0, 6, 1, 7)],  # unmatched changed event
        ]
        result = MODULE.classify_eligible_events(events, horizon=1, supported_deltas={3: 10.0})
        self.assertEqual(result["origin_count"], 4)
        self.assertEqual(
            result["class_counts"],
            {"E_m": 1, "U_m": 1, "N": 1, "E_unmatched": 1, "X": 0},
        )
        self.assertEqual(result["event_counts_by_mask"], {"3": 1})
        self.assertEqual(result["pi"], {"3": 0.25})
        self.assertEqual(result["prediction_P"], 2.5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
