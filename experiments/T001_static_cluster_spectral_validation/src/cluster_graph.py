"""Finite square-lattice cluster topology and PBC-safe geometry."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

Node = Tuple[int, int]
Edge = Tuple[Node, Node]


@dataclass(frozen=True)
class Cluster:
    """Undirected connected graph whose nodes are coordinates modulo a PBC box."""

    nodes: Tuple[Node, ...]
    edges: Tuple[Edge, ...]


@dataclass
class UnwrappedCluster:
    coords: Dict[Node, np.ndarray]
    is_wrapping: bool
    winding_info: List[Tuple[Node, Node, Tuple[int, int]]]


def _pbc_step(start: Node, end: Node, M: int) -> np.ndarray:
    """Return the unique nearest-neighbour displacement from ``start`` to ``end``."""
    raw = np.asarray(end, dtype=int) - np.asarray(start, dtype=int)
    step = raw.copy()
    for axis in (0, 1):
        if raw[axis] == M - 1:
            step[axis] = -1
        elif raw[axis] == -(M - 1):
            step[axis] = 1
    if int(np.abs(step).sum()) != 1:
        raise ValueError(f"edge {start!r}--{end!r} is not a PBC nearest-neighbour bond")
    return step


def unwrap_cluster(cluster: Cluster, M: int) -> UnwrappedCluster:
    """BFS-unroll a PBC cluster and detect non-zero lattice windings.

    The returned coordinates have arbitrary origin but every open bond has a
    unit Euclidean length if and only if the cluster is non-wrapping.
    """
    if M < 2:
        raise ValueError("M must be at least two")
    if not cluster.nodes:
        raise ValueError("cluster must contain a root node")
    node_set = set(cluster.nodes)
    if len(node_set) != len(cluster.nodes):
        raise ValueError("cluster nodes must be unique")
    neighbours: Dict[Node, List[Node]] = {node: [] for node in cluster.nodes}
    for left, right in cluster.edges:
        if left not in node_set or right not in node_set:
            raise ValueError("edge endpoint absent from nodes")
        neighbours[left].append(right)
        neighbours[right].append(left)

    root = cluster.nodes[0]
    coords: Dict[Node, np.ndarray] = {root: np.zeros(2, dtype=int)}
    queue = [root]
    winding_info: List[Tuple[Node, Node, Tuple[int, int]]] = []
    while queue:
        current = queue.pop(0)
        for neighbour in neighbours[current]:
            proposed = coords[current] + _pbc_step(current, neighbour, M)
            if neighbour not in coords:
                coords[neighbour] = proposed
                queue.append(neighbour)
                continue
            mismatch = proposed - coords[neighbour]
            if np.any(mismatch):
                if np.any(mismatch % M):
                    raise RuntimeError("inconsistent PBC geometry not equal to a box winding")
                item = (current, neighbour, tuple(int(value) for value in mismatch))
                if item not in winding_info:
                    winding_info.append(item)
    if len(coords) != len(cluster.nodes):
        raise ValueError("cluster must be connected")
    return UnwrappedCluster(coords=coords, is_wrapping=bool(winding_info), winding_info=winding_info)


def adjacency_matrix(cluster: Cluster) -> np.ndarray:
    """Return the symmetric adjacency matrix in the declared node order."""
    index = {node: offset for offset, node in enumerate(cluster.nodes)}
    adjacency = np.zeros((len(cluster.nodes), len(cluster.nodes)), dtype=float)
    for left, right in cluster.edges:
        i, j = index[left], index[right]
        if i == j:
            raise ValueError("self loops are prohibited in this non-lazy walk")
        adjacency[i, j] = adjacency[j, i] = 1.0
    return adjacency
