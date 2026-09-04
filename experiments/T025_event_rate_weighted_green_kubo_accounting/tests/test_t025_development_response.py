"""Contracts for the T025 development-only response phase."""

import pathlib
import importlib.util
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
REDUCER = TASK / "freeze_t025_development_response.py"
SPEC = importlib.util.spec_from_file_location("freeze_t025_development_response", REDUCER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T025DevelopmentResponseTests(unittest.TestCase):
    def test_development_only_reducer_is_present(self):
        self.assertTrue(
            REDUCER.is_file(),
            "T025 requires an access-gated reducer distinct from the all-packet collector",
        )

    def test_supported_mask_delta_is_an_equal_run_mean_without_event_count_weighting(self):
        events = [[(0, 0, 1, 1, 2)], [(0, 0, 1, 1, 1)], [(0, 0, 1, 0, 1)], [(0, 0, 1, 0, 1)]]
        velocities = [[(1, 0)], [(1, 0)], [(-1, 0)], [(1, 0)]]
        records = {
            label: [
                {"run_id": run_id, "events": events, "velocities": velocities}
                for run_id in range(301, 307)
            ]
            for label in ("p030", "p045")
        }
        frozen = MODULE.freeze_deltas(records, horizon=2)
        for label in ("p030", "p045"):
            self.assertEqual(frozen[label]["S_dev"], [1])
            self.assertEqual(frozen[label]["delta_m"], {"1": 4.0})
            self.assertEqual(len(frozen[label]["run_level_by_mask"]["1"]), 6)

    def test_archive_selection_names_only_development_payloads(self):
        names = MODULE.development_member_names()
        self.assertEqual(len(names), 48)
        self.assertTrue(all(name.startswith("prospective_raw/dynamic_development/") for name in names))
        self.assertTrue(all("dynamic_heldout" not in name and "static_reference" not in name for name in names))
        self.assertEqual(names[0], "prospective_raw/dynamic_development/p030_run301/metadata.json")
        self.assertEqual(names[-1], "prospective_raw/dynamic_development/p045_run306/walker_ids.txt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
