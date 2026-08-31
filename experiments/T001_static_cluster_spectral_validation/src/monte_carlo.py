"""Trajectory-based independent check of exact static-cluster MSDs."""

from __future__ import annotations

from typing import Mapping, Optional, Sequence

import numpy as np

from .cluster_graph import Cluster, Node, adjacency_matrix
from .spectral_analysis import compute_static_modes
from .static_observables import _coordinate_array, _times, compute_static_msd_direct


def stationary_msd_monte_carlo(
    cluster: Cluster,
    times: Sequence[int],
    n_trajectories: int,
    seed: int,
    coords: Optional[Mapping[Node, Sequence[int]]] = None,
) -> np.ndarray:
    """Sample independent stationary-start trajectories without matrix powers."""
    requested = _times(times)
    if n_trajectories < 2:
        raise ValueError("at least two independent trajectories are required for a standard error")
    modes = compute_static_modes(cluster)
    positions = _coordinate_array(cluster, coords)
    neighbours = [np.flatnonzero(row).astype(int) for row in adjacency_matrix(cluster)]
    rng = np.random.default_rng(seed)
    current = rng.choice(len(cluster.nodes), size=n_trajectories, p=modes.pi)
    start = current.copy()
    max_time = int(np.max(requested, initial=0))
    values_by_time = {}
    requested_set = set(int(time) for time in requested)
    for time in range(max_time + 1):
        if time in requested_set:
            displacement = positions[current] - positions[start]
            values_by_time[time] = np.einsum("ij,ij->i", displacement, displacement)
        if time == max_time:
            break
        next_state = np.empty_like(current)
        for state, options in enumerate(neighbours):
            mask = current == state
            if np.any(mask):
                next_state[mask] = rng.choice(options, size=int(mask.sum()))
        current = next_state

    dtype = [("time", "i8"), ("MC_mean", "f8"), ("MC_SE", "f8"), ("exact_value", "f8"), ("z_score", "f8")]
    result = np.zeros(len(requested), dtype=dtype)
    exact = compute_static_msd_direct(cluster, requested, coords)
    for index, (time, exact_value) in enumerate(zip(requested, exact)):
        samples = values_by_time[int(time)]
        mean = float(np.mean(samples))
        standard_error = float(np.std(samples, ddof=1) / np.sqrt(n_trajectories))
        difference = abs(mean - exact_value)
        z_score = 0.0 if standard_error <= np.finfo(float).eps and difference <= 1.0e-14 else difference / standard_error
        result[index] = (int(time), mean, standard_error, exact_value, z_score)
    return result
