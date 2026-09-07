"""Focused contracts for the frozen T023 event classification and reducer."""

import importlib.util
import json
import pathlib
import struct
import tempfile
import unittest


REDUCER = pathlib.Path(__file__).resolve().parents[1] / "reduce_t023.py"
SPEC = importlib.util.spec_from_file_location("reduce_t023", REDUCER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

VALIDATOR = pathlib.Path(__file__).resolve().parents[1] / "validate_t023_preflight.py"
VALIDATOR_SPEC = importlib.util.spec_from_file_location("validate_t023_preflight", VALIDATOR)
VALIDATOR_MODULE = importlib.util.module_from_spec(VALIDATOR_SPEC)
VALIDATOR_SPEC.loader.exec_module(VALIDATOR_MODULE)


class T023ReducerTests(unittest.TestCase):
    def test_production_packet_layout_and_loader_are_exact_and_deterministic(self):
        self.assertEqual(
            MODULE.production_packet_layout(),
            tuple(f"p{label}_run{run_id}" for label in ("030", "045") for run_id in range(1, 9)),
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary) / "production_raw"
            for name in MODULE.production_packet_layout():
                label, run = name.split("_run")
                directory = root / name
                directory.mkdir(parents=True)
                occupancy = 0.30 if label == "p030" else 0.45
                (directory / "metadata.json").write_text(json.dumps({
                    "run_id": int(run), "M": 100, "p": occupancy, "tau_bond": 50,
                    "gamma": 1, "record_start": 513, "record_length": 2,
                    "number_of_walkers_recorded": 1, "event_schema_version": "T023-event-v1",
                    "event_record_bytes": 14,
                }))
                events = b"".join((
                    struct.pack("<iiBiB", 0, 0, 1, 1, 2),
                    struct.pack("<iiBiB", 0, 0, 1, 1, 1),
                ))
                (directory / "event_records.bin").write_bytes(events)
                (directory / "velocity.bin").write_bytes(bytes((1, 0, 255, 0)))
                (directory / "walker_ids.txt").write_text("0\n")
            loaded = MODULE.load_production_records(root, steps=2, walkers=1)
        self.assertEqual([packet["run_id"] for packet in loaded["p030"]], list(range(1, 9)))
        self.assertEqual(loaded["p030"][0]["events"][0][0][2:], (1, 1, 2))
        self.assertEqual(loaded["p045"][7]["velocities"][1][0], (-1, 0))

    def test_event_and_control_matching_uses_only_the_pre_event_mask(self):
        records = [
            (1, 1, 2),  # changed mask 1: event
            (1, 1, 1),  # unchanged mask 1 after renewal: matched control
            (2, 1, 3),  # outside the H=2 eligible response window
            (2, 1, 2),
        ]
        matched = MODULE.matched_event_control_indices(records, horizon=2)
        self.assertEqual(matched, {1: {"events": [0], "controls": [1]}})

    def test_return_budget_uses_only_the_frozen_future_velocity_window(self):
        velocities = [(1, 0), (-1, 0), (1, 0), (-1, 0)]
        self.assertEqual(MODULE.return_budget(velocities, start=0, horizon=3), -2.0)

    def test_joint_bootstrap_requires_strictly_positive_means_at_both_occupancies(self):
        fraction = MODULE.joint_positive_fraction(
            {"p030": [1.0] * 6, "p045": [2.0] * 6}, draws=10, seed=20260904
        )
        self.assertEqual(fraction, 1.0)

    def test_velocity_only_reconstruction_matches_direct_multiple_origin_msd(self):
        self.assertIn("run_reconstruction", vars(MODULE))
        velocities = [[(1, 0)], [(-1, 0)], [(1, 0)], [(-1, 0)]]
        reconstruction = MODULE.run_reconstruction(velocities, horizon=2)
        self.assertEqual(reconstruction["velocity_correlation"], [1.0, -1.0])
        self.assertEqual(reconstruction["direct_msd_horizon"], 0.0)
        self.assertEqual(reconstruction["green_kubo_msd_horizon"], 0.0)

    def test_condition_reconstruction_pairs_outer_run_direct_and_green_kubo_values(self):
        self.assertIn("condition_reconstruction", vars(MODULE))
        runs = [
            [[(1, 0)], [(-1, 0)], [(1, 0)], [(-1, 0)]],
            [[(0, 1)], [(0, -1)], [(0, 1)], [(0, -1)]],
        ]
        condition = MODULE.condition_reconstruction(runs, horizon=2)
        self.assertEqual(condition["direct_msd_horizon_by_run"], [0.0, 0.0])
        self.assertEqual(condition["green_kubo_msd_horizon_by_run"], [0.0, 0.0])
        self.assertEqual(condition["paired_reconstruction_z"], 0.0)

    def test_preflight_validation_uses_the_tracked_archive_and_reported_hashes(self):
        self.assertIn("validate_preflight_archive", vars(VALIDATOR_MODULE))
        task = pathlib.Path(__file__).resolve().parents[1]
        report = VALIDATOR_MODULE.validate_preflight_archive(task)
        self.assertEqual(report["p030"]["event_records"], 65536)
        self.assertEqual(report["p045"]["event_records"], 65536)


if __name__ == "__main__":
    unittest.main(verbosity=2)
