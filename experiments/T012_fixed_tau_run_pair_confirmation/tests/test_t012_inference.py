#!/usr/bin/env python3
"""Contract tests for the sealed synthetic-only T012 inference engine."""

import math
import pathlib
import sys
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))

from scripts.t012_inference import (  # noqa: E402
    Pcg64,
    RunPacket,
    bootstrap_results,
    donor_baseline,
    evaluate_slots,
    first_persistent_crossing,
    eligible_donor_pairs,
    full_permutation_pvalue,
    full_permutations,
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
                donor_pair_components={},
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

    def test_single_id_draw_is_retained_as_insufficient_donors(self):
        result = evaluate_slots(self.packets(), [201, 201, 201], structural_span=2, return_span=2)
        self.assertEqual(len(result.estimates), 3)
        self.assertTrue(all(item.failure == "INSUFFICIENT_DISTINCT_DONORS" for item in result.estimates))
        self.assertIsNone(result.rho_even)
        self.assertEqual(result.failure, "INSUFFICIENT_DISTINCT_DONORS")

    def test_invalid_normalization_is_retained_undefined(self):
        packets = self.packets()
        packets[201] = RunPacket(
            run_id=201,
            same_run=(0.0, 0.0, 0.0, 0.0),
            donor_pair_components={},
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
                donor_pair_components={other_id: (level, level, level, level) for other_id in (201, 202, 203, 204) if other_id != run_id},
                return_even=(1.0, 0.2, 0.1, 0.05),
                return_odd=(1.0, 0.2, 0.1, 0.05),
            )
        packets[204] = packets[202].__class__(204, (1.0, 0.2, 0.1, 0.05), {201: (2.0,) * 4, 202: (2.0,) * 4, 203: (2.0,) * 4}, (1.0, 0.2, 0.1, 0.05), (1.0, 0.2, 0.1, 0.05))
        # Multiplicities (2, 1, 1) give donor weights (4, 3, 3) and
        # pair count 10, so the exact baseline is (0*4 + 1*3 + 2*3)/10.
        self.assertEqual(donor_baseline(packets, [201, 202, 202, 203, 204], 201), (0.9, 0.9, 0.9, 0.9))

    def test_asymmetric_ordered_pair_kernel_sets_baseline_q_and_structural_crossing(self):
        """K(202,203) and K(203,202) remain distinct under duplicate slots."""
        threshold = math.exp(-1)
        packets = {
            run_id: RunPacket(
                run_id=run_id,
                same_run=(10.0, 4.0, 3.0, 3.0),
                donor_pair_components={},
                return_even=(1.0, threshold, threshold, threshold),
                return_odd=(1.0, threshold, threshold, threshold),
            )
            for run_id in (201, 202, 203, 204)
        }
        # With slots [201, 202, 202, 203, 204], each of the first two ordered
        # kernels occurs twice.  The ten eligible pairs give
        # (2*K(202,203) + 2*K(203,202))/10 = 1.6; all other kernels are zero.
        packets[202] = RunPacket(202, (10.0, 4.0, 3.0, 3.0), {203: (2.0,) * 4}, (1.0, threshold, threshold, threshold), (1.0, threshold, threshold, threshold))
        packets[203] = RunPacket(203, (10.0, 4.0, 3.0, 3.0), {202: (6.0,) * 4}, (1.0, threshold, threshold, threshold), (1.0, threshold, threshold, threshold))
        expected_baseline = (1.6, 1.6, 1.6, 1.6)
        expected_q = (1.0, 2.4 / 8.4, 1.4 / 8.4, 1.4 / 8.4)
        self.assertEqual(donor_baseline(packets, [201, 202, 202, 203, 204], 201), expected_baseline)
        self.assertEqual(
            tuple((value - reference) / (packets[201].same_run[0] - expected_baseline[0])
                  for value, reference in zip(packets[201].same_run, expected_baseline)),
            expected_q,
        )
        result = evaluate_slots(packets, [201, 202, 202, 203, 204], structural_span=2, return_span=2)
        self.assertEqual(result.estimates[0].structural_crossing, 1)

    def test_censored_bootstrap_draws_are_retained_not_redrawn(self):
        packets = {
            run_id: RunPacket(
                run_id=run_id,
                same_run=(1.0, 0.2, 0.1, 0.05),
                donor_pair_components={},
                return_even=(1.0, 1.0, 1.0, 1.0),
                return_odd=(1.0, 1.0, 1.0, 1.0),
            )
            for run_id in (201, 202, 203)
        }
        draws = bootstrap_results(packets, draws=48, seed=12011, structural_span=2, return_span=2)
        self.assertEqual(len(draws), 48)
        self.assertTrue(any(draw.failure == "CENSORED_OR_UNDEFINED_CROSSING" for draw in draws))
        self.assertTrue(all(draw.rho_even is None for draw in draws if draw.failure))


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

    def test_pcg64_xsl_rr_reference_vector_and_full_permutation_validity(self):
        # PCG-XSL-RR 128/64, setseq initialization, stream increment
        # 0x5851f42d4c957f2d14057b7ef767814f, seed 12011.
        self.assertEqual(
            [Pcg64(12011).next_u64() for _ in range(1)],
            [2500452932719909002],
        )
        rng = Pcg64(12011)
        self.assertEqual(
            [rng.next_u64() for _ in range(8)],
            [
                2500452932719909002,
                13809481839347473044,
                7801819535714336724,
                4065269312968997494,
                520263307001575313,
                17125717101109527032,
                16182859986004480781,
                4313559073600411044,
            ],
        )
        permutations = list(full_permutations(50, 24, seed=12012))
        self.assertEqual(len(permutations), 50)
        self.assertTrue(all(sorted(permutation) == list(range(24)) for permutation in permutations))


if __name__ == "__main__":
    unittest.main(verbosity=2)
