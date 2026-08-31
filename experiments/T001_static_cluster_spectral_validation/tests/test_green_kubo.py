import numpy as np

from src.cluster_graph import Cluster
from src.static_observables import (
    abel_sum,
    compute_mode_weights,
    compute_static_msd_direct,
    compute_static_msd_spectrum,
    compute_step_correlation_from_msd,
    compute_step_correlation_spectrum,
    parity_averaged_msd_spectrum,
    reconstruct_msd_from_correlation,
    spectral_slope,
)


def _dimer():
    return Cluster(nodes=((0, 0), (1, 0)), edges=(((0, 0), (1, 0)),))


def _t_cluster():
    return Cluster(
        nodes=((0, 0), (1, 0), (2, 0), (1, 1)),
        edges=(((0, 0), (1, 0)), ((1, 0), (2, 0)), ((1, 0), (1, 1))),
    )


def test_dimer_exact_msd_and_parity_platform():
    weights = compute_mode_weights(_dimer())
    times = np.arange(12)
    direct = compute_static_msd_direct(_dimer(), times)
    spectral = compute_static_msd_spectrum(_dimer(), times)

    np.testing.assert_allclose(direct, times % 2, atol=1e-14)
    np.testing.assert_allclose(direct, spectral, atol=1e-14)
    np.testing.assert_allclose(parity_averaged_msd_spectrum(_dimer(), times), 0.5, atol=1e-14)
    assert np.isclose(weights.Rpi2, 0.25)
    assert np.isclose(2 * weights.Rpi2, 0.5)


def test_irregular_cluster_parseval_msd_correlation_green_kubo_and_slopes_agree():
    cluster = _t_cluster()
    times = np.arange(51)
    lags = np.arange(50)
    weights = compute_mode_weights(cluster)
    direct = compute_static_msd_direct(cluster, times)
    spectral = compute_static_msd_spectrum(cluster, times)
    correlation_msd = compute_step_correlation_from_msd(direct)
    correlation_spec = compute_step_correlation_spectrum(cluster, lags)
    reconstructed = reconstruct_msd_from_correlation(correlation_spec, times)

    assert abs(weights.B[weights.nontrivial].sum() - weights.Rpi2) < 1e-10
    assert weights.min_B >= -1e-14
    np.testing.assert_allclose(direct, spectral, atol=1e-10)
    np.testing.assert_allclose(correlation_msd, correlation_spec[1:], atol=1e-10)
    assert abs(correlation_spec[0] - 1.0) < 1e-10
    np.testing.assert_allclose(reconstructed, direct, atol=1e-10)
    np.testing.assert_allclose(
        direct[1:] - direct[:-1],
        [correlation_spec[0] + 2 * correlation_spec[1 : n + 1].sum() for n in times[:-1]],
        atol=1e-10,
    )
    np.testing.assert_allclose(direct[1:] - direct[:-1], spectral_slope(cluster, times[:-1]), atol=1e-10)


def test_abel_cancellation_handles_dimer_minus_one_mode():
    cluster = _dimer()
    assert abs(abel_sum(cluster, 0.999)) < 2.0e-3
    assert abs(abel_sum(cluster, 0.9999)) < 2.0e-4


def test_t_cluster_degree_weighted_geometry_differs_from_uniform_geometry():
    weights = compute_mode_weights(_t_cluster())
    assert not np.isclose(weights.Rpi2, weights.Rg2)
