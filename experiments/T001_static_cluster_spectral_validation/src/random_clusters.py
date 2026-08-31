"""Deterministic PBC bond-percolation configurations and component extraction."""

from __future__ import annotations

from typing import Iterable, List, Sequence, Tuple

import numpy as np

from .cluster_graph import Cluster, Edge, Node


def generate_bond_configuration(M: int, p: float, rng: np.random.Generator) -> Tuple[Edge, ...]:
    """Sample each horizontal and vertical periodic bond independently with probability ``p``."""
    if M < 3:
        raise ValueError("random PBC bond configurations require M >= 3")
    if not 0.0 <= p <= 1.0:
        raise ValueError("p must lie in [0, 1]")
    candidate_edges: List[Edge] = []
    for x in range(M):
        for y in range(M):
            candidate_edges.append(((x, y), ((x + 1) % M, y)))
            candidate_edges.append(((x, y), (x, (y + 1) % M)))
    open_mask = rng.random(len(candidate_edges)) < p
    return tuple(edge for edge, is_open in zip(candidate_edges, open_mask) if is_open)


def components_from_bonds(M: int, bonds: Sequence[Edge]) -> List[Cluster]:
    """Return every lattice component, including isolated singleton sites."""
    nodes = tuple((x, y) for x in range(M) for y in range(M))
    neighbour_map = {node: [] for node in nodes}
    edge_map = {node: [] for node in nodes}
    valid = set(nodes)
    for edge in bonds:
        left, right = edge
        if left not in valid or right not in valid:
            raise ValueError("bond endpoint outside the PBC lattice")
        neighbour_map[left].append(right)
        neighbour_map[right].append(left)
        edge_map[left].append(edge)
        edge_map[right].append(edge)

    unseen = set(nodes)
    components: List[Cluster] = []
    while unseen:
        root = min(unseen)
        queue = [root]
        unseen.remove(root)
        members = []
        component_edges = set()
        while queue:
            current = queue.pop()
            members.append(current)
            component_edges.update(edge_map[current])
            for neighbour in neighbour_map[current]:
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    queue.append(neighbour)
        components.append(Cluster(nodes=tuple(sorted(members)), edges=tuple(sorted(component_edges))))
    return components
