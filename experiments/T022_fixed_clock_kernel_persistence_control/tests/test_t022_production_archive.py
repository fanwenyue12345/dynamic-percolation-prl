"""Focused integrity contracts for the immutable T022 production archive."""

import importlib.util
import pathlib
import unittest


TASK_DIR = pathlib.Path(__file__).resolve().parents[1]
VERIFIER = TASK_DIR / "verify_t022_production_archive.py"
ARCHIVE = TASK_DIR / "data" / "t022_production_raw.tar.gz"
MANIFEST = TASK_DIR / "data" / "processed" / "provenance.json"

SPEC = importlib.util.spec_from_file_location("verify_t022_production_archive", VERIFIER)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T022ProductionArchiveTests(unittest.TestCase):
    def test_committed_archive_has_only_the_32_preregistered_records_with_manifest_hashes(self):
        summary = MODULE.verify_archive(ARCHIVE, MANIFEST)
        self.assertEqual(summary["record_count"], 32)
        self.assertEqual(summary["file_count"], 96)
        self.assertEqual(
            summary["conditions"],
            ["p030_dynamic", "p030_static", "p045_dynamic", "p045_static"],
        )
        self.assertEqual(summary["run_ids"], list(range(1, 9)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
