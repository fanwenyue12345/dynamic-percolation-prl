"""Focused synthetic contracts for the frozen T024 structural and score code."""

import importlib.util
import json
import pathlib
import struct
import tempfile
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]


def load_module(name, filename):
    spec = importlib.util.spec_from_file_location(name, TASK / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STRUCTURAL = load_module("reduce_t024_structural", "reduce_t024_structural.py")
SCORING = load_module("t024_response_score_contracts", "response_score_contracts.py")
PRODUCTION = load_module("validate_t024_production", "validate_t024_production.py")


class T024ContractTests(unittest.TestCase):
    def test_fixed_origin_reducer_uses_only_structural_payload(self):
        with tempfile.TemporaryDirectory() as temporary:
            record = pathlib.Path(temporary) / "dynamic_p030_run107"
            record.mkdir()
            (record / "metadata.json").write_text(json.dumps({
                "run_id": 107, "M": 10, "p": 0.30, "tau_bond": 50, "gamma": 1,
                "record_length": 258, "number_of_walkers_recorded": 1,
                "fixed_origin_schema_version": "T024-fixed-origin-v1",
                "fixed_origin_file": "fixed_origin_masks.bin",
                "fixed_origin_horizon": 256,
                "fixed_origin_record_bytes": 268,
                "fixed_origin_array_shape": [3, 1, 256],
                "fixed_origin_phase": "bond_renewal; fixed_origin_mask_observation; walker_update; velocity_write",
            }))
            payload = b"".join([
                struct.pack("<iii", 0, 1, 2) + bytes([3, 1] + [3] * 254),
                struct.pack("<iii", 1, 3, 4) + bytes([0] * 256),
                struct.pack("<iii", 2, 5, 6) + bytes([1, 3] + [1] * 254),
            ])
            (record / "fixed_origin_masks.bin").write_bytes(payload)
            (record / "velocity.bin").write_text("this response payload must never be opened")
            reduced = STRUCTURAL.reduce_structural_run(record)
        self.assertEqual(reduced["run_id"], 107)
        self.assertEqual(reduced["q_tr"][:2], [1.0, 5.0 / 6.0])

    def test_degree_normalized_overlap_handles_the_isolated_stay_state(self):
        self.assertEqual(STRUCTURAL.degree_normalized_overlap(0, 0), 1.0)
        self.assertEqual(STRUCTURAL.degree_normalized_overlap(0, 1), 0.0)
        self.assertEqual(STRUCTURAL.degree_normalized_overlap(3, 1), 1.0)

    def test_frozen_predictor_and_weighted_relative_error_are_exact(self):
        q_tr = [1.0, 0.5] + [0.0] * 254
        frozen = [2.0, -4.0] + [0.0] * 254
        predicted = SCORING.predict_dynamic_correlation(q_tr, frozen)
        self.assertEqual(predicted[:2], [2.0, -2.0])
        actual = [1.0, -1.0] + [0.0] * 254
        baseline = [3.0, -3.0] + [0.0] * 254
        self.assertEqual(SCORING.weighted_relative_error(predicted, actual, baseline), 0.25)

    def test_zero_baseline_denominator_is_a_hard_error(self):
        with self.assertRaisesRegex(ValueError, "denominator"):
            SCORING.weighted_relative_error([1.0] * 256, [1.0] * 256, [1.0] * 256)

    def test_scoring_disposition_obeys_the_frozen_thresholds(self):
        self.assertEqual(SCORING.classify_disposition(0.80, [1.0, 2.0], [1.0, 2.0]), "PASS")
        self.assertEqual(SCORING.classify_disposition(0.20, [1.0, 2.0], [1.0, 2.0]), "FAIL")
        self.assertEqual(SCORING.classify_disposition(0.50, [1.0, 2.0], [1.0, 2.0]), "INCONCLUSIVE")
        self.assertEqual(SCORING.classify_disposition(0.95, [2.1, 1.0], [1.0, 2.0]), "INCONCLUSIVE")

    def test_production_packet_layout_is_exact_and_refusal_gated(self):
        expected = []
        for label in ("p030", "p045"):
            expected.extend(f"dynamic_{label}_id{run_id}" for run_id in range(101, 113))
            expected.extend(f"frozen_{label}_id{run_id}" for run_id in range(201, 207))
        self.assertEqual(PRODUCTION.refusal_token(), "--execute-authorized-t024-production")
        self.assertEqual(PRODUCTION.production_packet_layout(), expected)
        self.assertEqual(len(PRODUCTION.production_packet_layout()), 36)

    def test_production_manifest_is_metadata_and_hash_only(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary) / "production_raw"
            root.mkdir()
            for label, occupancy in (("p030", 0.30), ("p045", 0.45)):
                for run_id in range(101, 113):
                    directory = root / f"dynamic_{label}_id{run_id}"
                    directory.mkdir()
                    (directory / "metadata.json").write_text(json.dumps({
                        "run_id": run_id, "M": 100, "p": occupancy, "tau_bond": 50,
                        "gamma": 1, "record_start": 513, "record_length": 1024,
                        "number_of_walkers_recorded": 64, "static_mode": False,
                        "trajectory_array_shape": [1024, 64, 2],
                        "velocity_file_bytes": 131072,
                        "fixed_origin_schema_version": "T024-fixed-origin-v1",
                        "fixed_origin_file": "fixed_origin_masks.bin",
                        "fixed_origin_horizon": 256,
                        "fixed_origin_record_bytes": 268,
                        "fixed_origin_file_bytes": 13189888,
                        "fixed_origin_array_shape": [769, 64, 256],
                        "fixed_origin_phase": "bond_renewal; fixed_origin_mask_observation; walker_update; velocity_write",
                        "source_code_commit_or_hash": "test-source",
                    }))
                    (directory / "walker_ids.txt").write_text("0\n")
                    (directory / "velocity.bin").write_bytes(b"v" * 131072)
                    with (directory / "fixed_origin_masks.bin").open("wb") as handle:
                        handle.truncate(13189888)
                for run_id in range(201, 207):
                    directory = root / f"frozen_{label}_id{run_id}"
                    directory.mkdir()
                    (directory / "metadata.json").write_text(json.dumps({
                        "run_id": run_id, "M": 100, "p": occupancy, "tau_bond": 50,
                        "gamma": 1, "record_start": 513, "record_length": 1024,
                        "number_of_walkers_recorded": 64, "static_mode": True,
                        "trajectory_array_shape": [1024, 64, 2],
                        "velocity_file_bytes": 131072,
                        "source_code_commit_or_hash": "test-source",
                    }))
                    (directory / "walker_ids.txt").write_text("0\n")
                    (directory / "velocity.bin").write_bytes(b"v" * 131072)
            manifest = PRODUCTION.validate_production_packet(root)
        self.assertEqual(manifest["record_count"], 36)
        self.assertEqual(manifest["validation_scope"], "metadata, byte counts, and SHA-256 only")
        self.assertNotIn("velocity.bin", PRODUCTION.__doc__ or "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
