"""Synthetic contracts for the authorised Section J accounting gates."""

import importlib.util
import pathlib
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
REDUCER = TASK / "reduce_t026.py"


def load_reducer():
    spec = importlib.util.spec_from_file_location("t026_reducer", REDUCER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MODULE = load_reducer()


class T026PreproductionContracts(unittest.TestCase):
    def test_ordered_pairs_are_unique_and_normalized_per_budget_origin(self):
        events = [[{"changed": time in (0, 1, 2), "attempts": 1, "mask": 0}]
                  for time in range(5)]
        exposure = MODULE.ordered_pair_exposure(events, horizon=3, supported_strata={(0, 0)})
        self.assertEqual(exposure["origin_count"], 3)
        self.assertEqual(exposure["pair_count"], 3)
        self.assertEqual(exposure["tuples"], ((0, 0, 1), (0, 0, 2), (0, 1, 1)))
        self.assertEqual(exposure["rho_pair"], 1.0)

    def test_four_cell_difference_cancels_additive_single_event_terms(self):
        additive = {(1, 1): 11.0, (1, 0): 7.0, (0, 1): 6.0, (0, 0): 2.0}
        self.assertEqual(MODULE.four_cell_interaction(additive), 0.0)
        interacting = dict(additive)
        interacting[(1, 1)] += 3.5
        self.assertEqual(MODULE.four_cell_interaction(interacting), 3.5)

    def test_pair_prediction_keeps_immediate_term_exactly_once(self):
        self.assertEqual(MODULE.pair_prediction(p_immediate=10.0, rho_pair=0.25, interaction=8.0), 12.0)

    def test_four_cell_matching_uses_both_pre_masks_without_cross_stratum_blending(self):
        events = [
            [{"changed": True, "attempts": 1, "mask": 1}, {"changed": True, "attempts": 1, "mask": 1}, {"changed": False, "attempts": 1, "mask": 1}, {"changed": False, "attempts": 1, "mask": 1}],
            [{"changed": True, "attempts": 1, "mask": 2}, {"changed": False, "attempts": 1, "mask": 2}, {"changed": True, "attempts": 1, "mask": 2}, {"changed": False, "attempts": 1, "mask": 2}],
        ]
        budgets = [[10.0, 4.0, 3.0, 1.0], [0.0, 0.0, 0.0, 0.0]]
        cells = MODULE.four_cell_samples(events, budgets, horizon=2)
        self.assertEqual(cells[(1, 2)], {(1, 1): [10.0], (1, 0): [4.0], (0, 1): [3.0], (0, 0): [1.0]})
        self.assertEqual(MODULE.four_cell_interaction({key: value[0] for key, value in cells[(1, 2)].items()}), 4.0)

    def test_timestamp_permutation_preserves_event_totals_but_changes_pair_exposure(self):
        events = [[{"changed": time in (0, 1), "attempts": 1, "mask": 0}] for time in range(6)]
        control = MODULE.timestamp_permuted_changed_flags(events, {(0, 0): (0, 2, 1, 3, 4, 5)})
        before = MODULE.ordered_pair_exposure(events, horizon=2, supported_strata={(0, 0)})
        after = MODULE.ordered_pair_exposure(control, horizon=2, supported_strata={(0, 0)})
        self.assertEqual(sum(row[0]["changed"] for row in events), sum(row[0]["changed"] for row in control))
        self.assertEqual([row[0]["mask"] for row in events], [row[0]["mask"] for row in control])
        self.assertEqual(before["pair_count"], 1)
        self.assertEqual(after["pair_count"], 0)

    def test_bootstrap_has_three_independent_run_populations_and_explicit_outcomes(self):
        schedule = MODULE.bootstrap_schedule(17, (1, 2), (7, 8), (20, 21), draws=5, sample_size=2)
        self.assertEqual(set(schedule[0]), {"development", "confirmation_dynamic", "static_reference"})
        self.assertTrue(set(schedule[0]["development"]).issubset({1, 2}))
        self.assertTrue(set(schedule[0]["confirmation_dynamic"]).issubset({7, 8}))
        self.assertTrue(set(schedule[0]["static_reference"]).issubset({20, 21}))
        self.assertEqual(MODULE.classify_outcome({"technical": True, "valid_draws": 2000, "support": True,
                                                   "immediate_z": 5.1, "pair_z": 1.9,
                                                   "explained_lower": 0.51, "control_lower": 0.49,
                                                   "explained_upper": 0.8}), "PASS")
        self.assertEqual(MODULE.classify_outcome({"technical": True, "valid_draws": 2000, "support": True,
                                                   "immediate_z": 5.1, "pair_z": 5.1,
                                                   "explained_lower": -0.3, "control_lower": -0.2,
                                                   "explained_upper": -0.1}), "FAIL")
        self.assertEqual(MODULE.classify_outcome({"technical": False, "valid_draws": 2000, "support": True,
                                                   "immediate_z": 10.0, "pair_z": 0.0,
                                                   "explained_lower": 1.0, "control_lower": 0.0,
                                                   "explained_upper": 1.0}), "INCONCLUSIVE")

    def test_development_support_uses_the_registered_four_of_six_rule(self):
        values = [{"a": 1.0}, {"a": 3.0}, {"a": 5.0}, {"a": 7.0}, {}, {}]
        self.assertEqual(MODULE.supported_equal_run_mean(values, "a"), 4.0)
        self.assertIsNone(MODULE.supported_equal_run_mean(values[:3] + [{}, {}, {}], "a"))

    def test_each_bootstrap_draw_recomputes_development_prediction(self):
        runs = [{"immediate": {"0": 2.0}, "interaction": {"0:0": 4.0}}] * 4
        runs += [{"immediate": {"0": 10.0}, "interaction": {"0:0": 20.0}}] * 2
        confirmation = {"pi": {"0": 0.5}, "rho_pair": 0.25, "rho_control": 0.0}
        low = MODULE.draw_predictions(runs[:4], confirmation, ("0",), ("0:0",))
        high = MODULE.draw_predictions(runs[2:], confirmation, ("0",), ("0:0",))
        self.assertNotEqual(low["P_pair"], high["P_pair"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
