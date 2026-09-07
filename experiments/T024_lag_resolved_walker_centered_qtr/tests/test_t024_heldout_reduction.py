"""Contracts for the one-shot T024 held-out reduction wrapper."""

import importlib.util
import json
import pathlib
import tempfile
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
WRAPPER = TASK / "reduce_t024_heldout.py"
SPEC = importlib.util.spec_from_file_location("reduce_t024_heldout", WRAPPER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T024HeldoutReductionContracts(unittest.TestCase):
    def test_authorized_layout_contains_only_heldout_dynamic_and_frozen_reference_ids(self):
        names = MODULE.authorized_record_names()
        self.assertEqual(len(names), 24)
        self.assertEqual(
            names,
            [
                *(f"dynamic_{occupancy}_id{run_id}"
                  for occupancy in ("p030", "p045") for run_id in range(107, 113)),
                *(f"frozen_{occupancy}_id{run_id}"
                  for occupancy in ("p030", "p045") for run_id in range(201, 207)),
            ],
        )
        self.assertFalse(any("id101" in name or "id106" in name for name in names))

    def test_provenance_document_requires_the_immutable_archive_and_all_36_hash_records(self):
        records = []
        for name in MODULE.PRODUCTION.production_packet_layout():
            records.append({
                "record": name,
                "payloads": [
                    {"name": payload, "bytes": 1, "sha256": "a" * 64}
                    for payload in MODULE._payload_names(name)
                ],
            })
        provenance = {
            "task": "T024",
            "scope": "immutable blinded raw production packet",
            "validation_scope": "metadata, byte counts, and SHA-256 only",
            "record_count": 36,
            "records": records,
            "archive": {
                "filename": "t024_production_raw.tar.gz",
                "bytes": MODULE.EXPECTED_ARCHIVE_BYTES,
                "sha256": MODULE.EXPECTED_ARCHIVE_SHA256,
            },
        }
        MODULE.validate_frozen_provenance_document(provenance)
        provenance["records"] = provenance["records"][:-1]
        with self.assertRaisesRegex(ValueError, "36"):
            MODULE.validate_frozen_provenance_document(provenance)

    def test_results_refusal_prevents_a_second_reduction(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = pathlib.Path(temporary) / "heldout_reduction.json"
            MODULE.require_fresh_outputs(output, pathlib.Path(temporary) / "provenance.json")
            output.write_text(json.dumps({"already": "reduced"}))
            with self.assertRaisesRegex(ValueError, "refusing"):
                MODULE.require_fresh_outputs(output, pathlib.Path(temporary) / "provenance.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
