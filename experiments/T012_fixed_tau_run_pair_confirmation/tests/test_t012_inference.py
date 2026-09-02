#!/usr/bin/env python3
"""Contract tests for the sealed synthetic-only T012 inference engine."""

import math
import pathlib
import sys
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts.t012_inference import (  # noqa: E402
    RunPacket,
    donor_baseline,
    evaluate_slots,
    first_persistent_crossing,
    eligible_donor_pairs,
    full_permutation_pvalue,
    midrank_spearman,
)


class CrossingAndRankTests(unittest.TestCase):
    def test_equality_crosses_and_interrupted_block_does_not(self):
        threshold = math.exp(-1)
        self.assertEqual(first_persistent_crossing([1.0, threshold, threshold], 2), 1)
        self.assertIsNone(first_persistent_crossing([1.0, threshold, 0.5, 0.7], 3))

    def test_tied_values_use_average_ranks(self):
        # Average ranks are (1.5, 1.5, 3, 4) and (2.5, 2.5, 4, 1).
        self.assertAlmostEqual(midrank_spearman([1, 1, 3, 4], [2, 2, 3, 1]), -1.0 / 3.0)


class DonorEligibilityTests(unittest.TestCase):
    def test_duplicate_target_and_same_id_donor_pairs_are_excluded(self):
        slot_ids = [201, 201, 202, 202, 203]
        self.assertEqual(
            eligible_donor_pairs(slot_ids, 201),
            [(2, 4), (3, 4), (4, 2), (4, 3)],
        )

    @staticmethod
    def packets():
        return {
            run_id: RunPacket(
                run_id=run_id,
                same_run=(1.0, math.exp(-1), math.exp(-1), math.exp(-1)),
                donor_component=(0.0, 0.0, 0.0, 0.0),
                return_even=(1.0, math.exp(-1), math.exp(-1), math.exp(-1)),
                return_odd=(1.0, math.exp(-1), math.exp(-1), math.exp(-1)),
            )
            for run_id in (201, 202, 203)
        }

    def test_too_few_distinct_donors_is_retained_undefined(self):
        result = evaluate_slots(self.packets(), [201, 202, 202], structural_span=2, return_span=2)
        self.assertTrue(all(item.failure == "INSUFFICIENT_DISTINCT_DONORS" for item in result.estimates))
        self.assertIsNone(result.rho_even)
        self.assertEqual(result.failure, "INSUFFICIENT_DISTINCT_DONORS")

    def test_invalid_normalization_is_retained_undefined(self):
        packets = self.packets()
        packets[201] = RunPacket(
            run_id=201,
            same_run=(0.0, 0.0, 0.0, 0.0),
            donor_component=(0.0, 0.0, 0.0, 0.0),
            return_even=(1.0, math.exp(-1), math.exp(-1), math.exp(-1)),
            return_odd=(1.0, math.exp(-1), math.exp(-1), math.exp(-1)),
        )
        result = evaluate_slots(packets, [201, 202, 203], structural_span=2, return_span=2)
        self.assertEqual(result.estimates[0].failure, "INVALID_NORMALIZATION")
        self.assertIsNone(result.rho_even)

    def test_duplicate_donor_slots_have_exact_all_distinct_pair_weight(self):
        packets = self.packets()
        for run_id, level in ((202, 0.0), (203, 1.0), (204, 2.0)):
            packets[run_id] = RunPacket(
                run_id=run_id,
                same_run=(1.0, 0.2, 0.1, 0.05),
                donor_component=(level, level, level, level),
                return_even=(1.0, 0.2, 0.1, 0.05),
                return_odd=(1.0, 0.2, 0.1, 0.05),
            )
        packets[204] = packets[202].__class__(204, (1.0, 0.2, 0.1, 0.05), (2.0, 2.0, 2.0, 2.0), (1.0, 0.2, 0.1, 0.05), (1.0, 0.2, 0.1, 0.05))
        # Multiplicities (2, 1, 1) give donor weights (4, 3, 3) and
        # pair count 10, so the exact baseline is (0*4 + 1*3 + 2*3)/10.
        self.assertEqual(donor_baseline(packets, [201, 202, 202, 203, 204], 201), (0.9, 0.9, 0.9, 0.9))


class PermutationTests(unittest.TestCase):
    def test_identity_and_fixed_point_permutation_are_scored(self):
        observed, pvalue, statistics = full_permutation_pvalue(
            [1, 2, 3], [1, 2, 3], [[0, 1, 2], [0, 2, 1]],
        )
        self.assertEqual(observed, 1.0)
        self.assertEqual(statistics[0], 1.0)
        self.assertEqual(pvalue, 2.0 / 3.0)

    def test_constant_rank_vector_is_undefined(self):
        self.assertIsNone(midrank_spearman([1, 1, 1], [1, 2, 3]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
