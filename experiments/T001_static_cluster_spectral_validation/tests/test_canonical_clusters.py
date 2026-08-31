import numpy as np

from src.cluster_graph import Cluster
from src.spectral_analysis import compute_static_modes


def test_dimer_degree_normalized_spectrum_and_stationary_measure():
    cluster = Cluster(nodes=((0, 0), (1, 0)), edges=(((0, 0), (1, 0)),))
    modes = compute_static_modes(cluster)

    np.testing.assert_allclose(modes.transition, [[0.0, 1.0], [1.0, 0.0]], atol=1e-15)
    np.testing.assert_allclose(modes.pi, [0.5, 0.5], atol=1e-15)
    np.testing.assert_allclose(modes.nu, [-1.0, 1.0], atol=1e-15)
    assert modes.row_error < 1e-12
    assert modes.detailed_balance_error < 1e-12
    assert modes.pi_orthogonality_error < 1e-12


def test_three_site_line_has_degree_weighted_stationary_distribution():
    cluster = Cluster(
        nodes=((0, 0), (1, 0), (2, 0)),
        edges=(((0, 0), (1, 0)), ((1, 0), (2, 0))),
    )
    modes = compute_static_modes(cluster)

    np.testing.assert_allclose(modes.pi, [0.25, 0.5, 0.25], atol=1e-15)
    assert np.isclose(modes.nu[0], -1.0)
    assert np.isclose(modes.nu[-1], 1.0)


def test_four_cycle_preserves_degenerate_modes_and_minus_one():
    cluster = Cluster(
        nodes=((0, 0), (1, 0), (1, 1), (0, 1)),
        edges=(((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0))),
    )
    modes = compute_static_modes(cluster)

    np.testing.assert_allclose(modes.nu, [-1.0, 0.0, 0.0, 1.0], atol=1e-15)
