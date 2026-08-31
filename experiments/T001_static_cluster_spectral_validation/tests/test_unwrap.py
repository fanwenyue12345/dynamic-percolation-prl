import numpy as np

from src.cluster_graph import Cluster, unwrap_cluster


def test_nonwrapping_pbc_crossing_has_unit_unwrapped_bonds():
    cluster = Cluster(nodes=((7, 2), (0, 2), (1, 2)), edges=(((7, 2), (0, 2)), ((0, 2), (1, 2))))
    unwrapped = unwrap_cluster(cluster, M=8)

    assert not unwrapped.is_wrapping
    assert unwrapped.winding_info == []
    assert np.sum((np.asarray((7, 2)) - np.asarray((0, 2))) ** 2) == 49  # incorrect raw PBC geometry
    for left, right in cluster.edges:
        displacement = unwrapped.coords[right] - unwrapped.coords[left]
        assert np.sum(displacement**2) == 1


def test_closed_path_around_periodic_direction_is_wrapping():
    nodes = tuple((x, 0) for x in range(4))
    edges = tuple(((x, 0), ((x + 1) % 4, 0)) for x in range(4))
    unwrapped = unwrap_cluster(Cluster(nodes=nodes, edges=edges), M=4)

    assert unwrapped.is_wrapping
    assert unwrapped.winding_info
