"""Contracts for T025's final frozen velocity-response phase."""

import importlib.util
import pathlib
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
REDUCER = TASK / "freeze_t025_final_response.py"


class T025FinalResponseTests(unittest.TestCase):
    def test_refusal_gated_final_response_reducer_is_present(self):
        self.assertTrue(
            REDUCER.is_file(),
            "T025 requires a separately gated final response reducer",
        )

    def test_velocity_allowlist_is_exactly_heldout_and_static_velocity_payloads(self):
        spec = importlib.util.spec_from_file_location("t025_final_response", REDUCER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        names = module.response_velocity_member_names()
        self.assertEqual(len(names), 24)
        self.assertTrue(all(name.endswith("/velocity.bin") for name in names))
        self.assertTrue(all("dynamic_heldout" in name or "static_reference" in name for name in names))
        self.assertTrue(all("metadata" not in name and "event_records" not in name for name in names))
        self.assertEqual(names[0], "prospective_raw/dynamic_heldout/p030_run307/velocity.bin")
        self.assertEqual(names[-1], "prospective_raw/static_reference/p045_run406/velocity.bin")

    def test_run_metrics_obey_frozen_finite_horizon_green_kubo_identity(self):
        spec = importlib.util.spec_from_file_location("t025_final_response", REDUCER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        velocities = [[(1, 0)], [(1, 0)], [(1, 0)]]
        metrics = module.run_response_metrics(velocities, horizon=2)
        self.assertEqual(metrics["mean_return_budget"], 2.0)
        self.assertEqual(metrics["direct_msd_horizon"], 4.0)
        self.assertEqual(metrics["green_kubo_msd_horizon"], 4.0)
        self.assertEqual(metrics["green_kubo_identity_residual"], 0.0)

    def test_outer_run_bootstrap_is_fixed_to_the_preregistered_draws_and_seed(self):
        spec = importlib.util.spec_from_file_location("t025_final_response", REDUCER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        dynamic = [
            {"prediction_P": 1.0 + index, "mean_return_budget": 10.0 + index,
             "direct_msd_horizon": 20.0 + index, "c0": 1.0}
            for index in range(6)
        ]
        static = [
            {"mean_return_budget": 2.0 + index, "direct_msd_horizon": 4.0 + index,
             "c0": 1.0}
            for index in range(6)
        ]
        first = module.bootstrap_condition(dynamic, static)
        second = module.bootstrap_condition(dynamic, static)
        self.assertEqual(first, second)
        self.assertEqual(first["draws"], 2000)
        self.assertEqual(first["seed"], 20260904)
        self.assertEqual(first["valid_draws"], 2000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
