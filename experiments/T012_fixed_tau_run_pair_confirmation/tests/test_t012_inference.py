#!/usr/bin/env python3
"""Contract tests for the sealed synthetic-only T012 inference engine."""

import math
import pathlib
import sys
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts.t012_inference import (  # noqa: E402
    first_persistent_crossing,
    eligible_donor_pairs,
    midrank_spearman,
)


class CrossingAndRankTests(unittest.TestCase):
    def test_equality_crosses_and_interrupted_block_does_not(self):
        threshold = math.exp(-1)
        self.assertEqual(first_persistent_crossing([1.0, threshold, threshold], 2), 1)
        self.assertIsNone(first_persistent_crossing([1.0, threshold, 0.5, 0.7], 3))

    def test_tied_values_use_average_ranks(self):
        self.assertAlmostEqual(midrank_spearman([1, 1, 3, 4], [2, 2, 3, 1]), 0.0)


class DonorEligibilityTests(unittest.TestCase):
    def test_duplicate_target_and_same_id_donor_pairs_are_excluded(self):
        slot_ids = [201, 201, 202, 202, 203]
        self.assertEqual(
            eligible_donor_pairs(slot_ids, 201),
            [(2, 4), (3, 4), (4, 2), (4, 3)],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
