import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "analyze_cluster_resolved.py"


def module():
    spec = importlib.util.spec_from_file_location("t015", SCRIPT)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


class CensoredClusterStatisticsTests(unittest.TestCase):
    def test_censoring_reduces_later_risk_without_a_survival_drop(self):
        analysis = module()
        result = analysis.kaplan_meier([{"duration": 2, "right_censored": 0}, {"duration": 1, "right_censored": 1}], 3)
        self.assertEqual(result["events"][0]["survival"], 1.0)
        self.assertEqual(result["events"][1]["at_risk"], 1)
        self.assertEqual(result["events"][1]["hazard"], 1.0)

    def test_static_lookup_does_not_extrapolate_unsupported_bin(self):
        analysis = module()
        self.assertIsNone(analysis.static_clock({"[2,3]": [10, 20]}, "[64,127]"))

    def test_unresolved_lag32_correlation_keeps_walker_local_displacement(self):
        analysis = module()
        rows = [
            {
                "right_censored": 0,
                "walker_id": 4,
                "episode_index": 0,
                "initial_cluster_size": 2,
                "squared_displacement": 9,
                "dx": 3,
                "dy": 0,
            }
        ]
        self.assertEqual(analysis.m2_component(rows, "[2,3]"), 9.0)
        self.assertIsNone(analysis.corr_components(rows, "[2,3]", 32))


if __name__ == "__main__":
    unittest.main()
