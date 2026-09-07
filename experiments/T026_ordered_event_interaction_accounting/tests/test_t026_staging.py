"""Staged-access contracts for the fixed 18-record T026 packet."""

import importlib.util
import pathlib
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]


def load(name):
    path = TASK / name
    spec = importlib.util.spec_from_file_location(name.removesuffix(".py"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COLLECTOR = load("collect_t026_raw_packet.py")
DEVELOPMENT = load("freeze_t026_development_interaction.py")
STRUCTURAL = load("freeze_t026_confirmation_structural.py")
FINAL = load("freeze_t026_final_response.py")


class T026StagingContracts(unittest.TestCase):
    def test_packet_is_exactly_the_authorized_eighteen_disjoint_records(self):
        layout = COLLECTOR.packet_layout()
        self.assertEqual(len(layout), 18)
        self.assertEqual({item["p"] for item in layout}, {0.45})
        self.assertEqual(
            [(item["mode"], item["run_id"]) for item in layout[:6]],
            [("dynamic_development", run_id) for run_id in range(501, 507)],
        )
        self.assertEqual(
            [(item["mode"], item["run_id"]) for item in layout[6:12]],
            [("dynamic_confirmation", run_id) for run_id in range(507, 513)],
        )
        self.assertEqual(
            [(item["mode"], item["run_id"]) for item in layout[12:]],
            [("static_reference", run_id) for run_id in range(601, 607)],
        )

    def test_development_phase_cannot_name_confirmation_or_static_payloads(self):
        names = DEVELOPMENT.development_member_names()
        self.assertEqual(len(names), 24)
        self.assertTrue(all(name.startswith("t026_raw/dynamic_development/") for name in names))
        self.assertTrue(all("confirmation" not in name and "static_reference" not in name for name in names))

    def test_confirmation_phase_is_event_only_and_locks_pair_prediction_before_velocity_access(self):
        names = STRUCTURAL.confirmation_event_member_names()
        self.assertEqual(len(names), 12)
        self.assertTrue(all(name.startswith("t026_raw/dynamic_confirmation/") for name in names))
        self.assertTrue(all(name.endswith(("metadata.json", "event_records.bin")) for name in names))
        self.assertTrue(all("velocity" not in name for name in names))
        self.assertTrue(hasattr(STRUCTURAL, "freeze_confirmation_pair_prediction"))

    def test_final_phase_is_limited_to_confirmation_and_static_velocity_payloads(self):
        names = FINAL.response_velocity_member_names()
        self.assertEqual(len(names), 12)
        self.assertTrue(all(name.endswith("velocity.bin") for name in names))
        self.assertTrue(all("dynamic_development" not in name for name in names))
        self.assertTrue(any("dynamic_confirmation" in name for name in names))
        self.assertTrue(any("static_reference" in name for name in names))


if __name__ == "__main__":
    unittest.main(verbosity=2)
