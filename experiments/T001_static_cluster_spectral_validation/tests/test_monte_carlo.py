import numpy as np

from src.cluster_graph import Cluster
from src.monte_carlo import stationary_msd_monte_carlo


def test_stationary_monte_carlo_returns_mean_standard_error_exact_and_zscore():
    cluster = Cluster(nodes=((0, 0), (1, 0)), edges=(((0, 0), (1, 0)),))
    result = stationary_msd_monte_carlo(cluster, times=np.arange(4), n_trajectories=2000, seed=42)

    assert result.dtype.names == ("time", "MC_mean", "MC_SE", "exact_value", "z_score")
    np.testing.assert_allclose(result["exact_value"], [0.0, 1.0, 0.0, 1.0], atol=1e-14)
    np.testing.assert_allclose(result["MC_mean"], result["exact_value"], atol=1e-14)
    np.testing.assert_allclose(result["MC_SE"], 0.0, atol=1e-14)
