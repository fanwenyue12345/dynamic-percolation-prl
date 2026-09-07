"""Synthetic pre-execution contracts for the separately versioned T025 correction.

These tests deliberately contain no T025 archive paths, hashes, payload readers,
or result reducers.  They validate only the frozen algebra and nested-draw
topology on independent toy inputs.
"""

import importlib.util
import pathlib
import re
import unittest


TEST_DIR = pathlib.Path(__file__).resolve().parent
ORACLE = TEST_DIR / "t025_preexecution_oracles.py"
SPECIFICATION = TEST_DIR.parent / "CORRECTION_SPEC.md"


def load_oracle():
    if not ORACLE.is_file():
        return None
    spec = importlib.util.spec_from_file_location("t025_preexecution_oracles", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MODULE = load_oracle()


class FiniteRecordIdentityTests(unittest.TestCase):
    def test_preexecution_oracle_is_present(self):
        self.assertIsNotNone(
            MODULE,
            "synthetic finite-record checks require an isolated oracle, not a T025 packet reducer",
        )

    def test_alternating_steps_have_zero_horizon_two_displacement_square(self):
        velocities = [[(1, 0)], [(-1, 0)], [(1, 0)], [(-1, 0)]]
        direct = MODULE.direct_displacement_square(velocities, horizon=2)
        reconstructed = MODULE.window_matched_reconstruction(velocities, horizon=2)
        self.assertEqual(direct, 0.0)
        self.assertEqual(reconstructed, 0.0)

    def test_asymmetric_record_matches_exact_window_pair_identity(self):
        velocities = [[(2, 0)], [(-1, 0)], [(0, 1)], [(1, 1)], [(0, -2)]]
        direct = MODULE.direct_displacement_square(velocities, horizon=3)
        reconstructed = MODULE.window_matched_reconstruction(velocities, horizon=3)
        self.assertAlmostEqual(direct, 7.0 / 3.0)
        self.assertAlmostEqual(reconstructed, 7.0 / 3.0)

    def test_record_wide_stationary_lag_average_is_not_the_finite_record_identity(self):
        velocities = [[(2, 0)], [(-1, 0)], [(0, 1)], [(1, 1)], [(0, -2)]]
        direct = MODULE.direct_displacement_square(velocities, horizon=3)
        stationary = MODULE.record_wide_stationary_reconstruction(velocities, horizon=3)
        self.assertNotAlmostEqual(stationary, direct)

    def test_two_walker_windows_preserve_vector_dot_product_weights(self):
        velocities = [
            [(1, 0), (0, 1)],
            [(1, 0), (0, -1)],
            [(-1, 0), (1, 0)],
        ]
        direct = MODULE.direct_displacement_square(velocities, horizon=2)
        reconstructed = MODULE.window_matched_reconstruction(velocities, horizon=2)
        self.assertAlmostEqual(direct, 1.5)
        self.assertAlmostEqual(reconstructed, 1.5)


class NestedBootstrapTopologyTests(unittest.TestCase):
    def test_frozen_protocol_marks_mask_incomplete_draws_invalid_and_low_coverage_inconclusive(self):
        text = SPECIFICATION.read_text().lower()
        self.assertRegex(text, r"invalid\s+draw")
        self.assertIn("required supported mask", text)
        self.assertRegex(text, r"<1600\s+valid draws")
        self.assertIn("inconclusive", text)

    def test_every_draw_has_separate_development_heldout_and_static_samples(self):
        draws = MODULE.nested_draw_schedule(
            seed=20260904,
            development_ids=(301, 302, 303),
            heldout_dynamic_ids=(307, 308, 309),
            static_ids=(401, 402, 403),
            draws=5,
            sample_size=3,
        )
        self.assertEqual(len(draws), 5)
        for draw in draws:
            self.assertEqual(set(draw), {"development", "heldout_dynamic", "static"})
            self.assertEqual(len(draw["development"]), 3)
            self.assertTrue(set(draw["development"]).issubset({301, 302, 303}))
            self.assertTrue(set(draw["heldout_dynamic"]).issubset({307, 308, 309}))
            self.assertTrue(set(draw["static"]).issubset({401, 402, 403}))

    def test_development_draw_changes_prediction_but_static_draw_does_not(self):
        development = {301: {0: 1.0}, 302: {0: 3.0}}
        heldout = {307: {0: 2.0}, 308: {0: 4.0}}
        static = {401: 10.0, 402: 20.0}
        low_development = MODULE.synthetic_nested_draw(
            development, heldout, static,
            development_sample=(301, 301),
            heldout_sample=(307, 308),
            static_sample=(401, 402),
        )
        high_development = MODULE.synthetic_nested_draw(
            development, heldout, static,
            development_sample=(302, 302),
            heldout_sample=(307, 308),
            static_sample=(401, 402),
        )
        changed_static = MODULE.synthetic_nested_draw(
            development, heldout, static,
            development_sample=(301, 301),
            heldout_sample=(307, 308),
            static_sample=(402, 402),
        )
        self.assertEqual(low_development["delta_by_mask"], {0: 1.0})
        self.assertEqual(high_development["delta_by_mask"], {0: 3.0})
        self.assertEqual(low_development["mean_prediction"], 3.0)
        self.assertEqual(high_development["mean_prediction"], 9.0)
        self.assertEqual(changed_static["mean_prediction"], low_development["mean_prediction"])
        self.assertNotEqual(changed_static["static_mean"], low_development["static_mean"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
