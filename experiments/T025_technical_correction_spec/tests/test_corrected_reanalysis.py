"""Unit contracts for the separately versioned T025 corrected reanalysis."""

import importlib.util
import pathlib
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
REDUCER = TASK / "reduce_t025_corrected_reanalysis.py"


def load_reducer():
    if not REDUCER.is_file():
        return None
    spec = importlib.util.spec_from_file_location("t025_corrected_reanalysis", REDUCER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MODULE = load_reducer()


class CorrectedReanalysisContracts(unittest.TestCase):
    def test_refusal_gated_reducer_is_present(self):
        self.assertIsNotNone(
            MODULE,
            "the approved correction requires a separate refusal-gated reducer",
        )

    def test_matched_window_reconstruction_equals_direct_displacement_square(self):
        velocities = [[(2, 0)], [(-1, 0)], [(0, 1)], [(1, 1)], [(0, -2)]]
        metrics = MODULE.matched_window_metrics(velocities, horizon=3)
        self.assertAlmostEqual(metrics["direct_msd_horizon"], 7.0 / 3.0)
        self.assertAlmostEqual(metrics["matched_green_kubo_msd_horizon"], 7.0 / 3.0)
        self.assertAlmostEqual(metrics["identity_residual"], 0.0)

    def test_development_draw_requires_four_supporting_contrasts_per_frozen_mask(self):
        contrasts = {
            301: {0: 1.0}, 302: {0: 3.0}, 303: {0: 5.0},
            304: {0: 7.0}, 305: {}, 306: {},
        }
        self.assertEqual(
            MODULE.draw_development_deltas(contrasts, (301, 302, 303, 304, 305, 306), (0,)),
            {0: 4.0},
        )
        self.assertIsNone(
            MODULE.draw_development_deltas(contrasts, (301, 302, 303, 305, 305, 306), (0,)),
        )

    def test_three_population_schedule_is_seeded_and_separate(self):
        first = MODULE.bootstrap_schedule(
            seed=20260904,
            development_ids=(301, 302),
            heldout_ids=(307, 308),
            static_ids=(401, 402),
            draws=4,
            sample_size=2,
        )
        second = MODULE.bootstrap_schedule(
            seed=20260904,
            development_ids=(301, 302),
            heldout_ids=(307, 308),
            static_ids=(401, 402),
            draws=4,
            sample_size=2,
        )
        self.assertEqual(first, second)
        self.assertEqual(set(first[0]), {"development", "heldout_dynamic", "static"})
        self.assertTrue(set(first[0]["development"]).issubset({301, 302}))
        self.assertTrue(set(first[0]["heldout_dynamic"]).issubset({307, 308}))
        self.assertTrue(set(first[0]["static"]).issubset({401, 402}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
