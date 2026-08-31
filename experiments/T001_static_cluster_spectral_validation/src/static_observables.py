"""Independent exact MSD, correlation, and Green--Kubo calculations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Optional, Sequence

import numpy as np

from .cluster_graph import Cluster, Node
from .spectral_analysis import StaticModes, compute_static_modes


@dataclass
class ModeWeights:
    modes: StaticModes
    coordinates: np.ndarray
    center_pi: np.ndarray
    center_uniform: np.ndarray
    Rpi2: float
    Rg2: float
    B: np.ndarray
    nontrivial: np.ndarray
    min_B: float


def _coordinate_array(cluster: Cluster, coords: Optional[Mapping[Node, Sequence[int]]] = None) -> np.ndarray:
    source = coords if coords is not None else {node: node for node in cluster.nodes}
    array = np.asarray([source[node] for node in cluster.nodes], dtype=float)
    if array.shape != (len(cluster.nodes), 2):
        raise ValueError("coordinates must contain one two-component unwrapped position per node")
    return array


def _times(values: Sequence[int]) -> np.ndarray:
    array = np.asarray(values, dtype=int)
    if array.ndim != 1 or np.any(array < 0):
        raise ValueError("times/lags must be a one-dimensional non-negative integer sequence")
    return array


def compute_mode_weights(cluster: Cluster, coords: Optional[Mapping[Node, Sequence[int]]] = None) -> ModeWeights:
    """Compute degree-weighted geometry and non-negative spectral mode weights."""
    modes = compute_static_modes(cluster)
    coordinates = _coordinate_array(cluster, coords)
    center_pi = modes.pi @ coordinates
    center_uniform = coordinates.mean(axis=0)
    centered = coordinates - center_pi
    Rpi2 = float(np.sum(modes.pi * np.einsum("ij,ij->i", centered, centered)))
    uniform_centered = coordinates - center_uniform
    Rg2 = float(np.mean(np.einsum("ij,ij->i", uniform_centered, uniform_centered)))
    ax = modes.phi.T @ (modes.pi * centered[:, 0])
    ay = modes.phi.T @ (modes.pi * centered[:, 1])
    B = ax**2 + ay**2
    nontrivial = ~np.isclose(modes.nu, 1.0, atol=1e-12, rtol=0.0)
    return ModeWeights(
        modes=modes,
        coordinates=coordinates,
        center_pi=center_pi,
        center_uniform=center_uniform,
        Rpi2=Rpi2,
        Rg2=Rg2,
        B=B,
        nontrivial=nontrivial,
        min_B=float(np.min(B)),
    )


def compute_static_msd_direct(
    cluster: Cluster, times: Sequence[int], coords: Optional[Mapping[Node, Sequence[int]]] = None
) -> np.ndarray:
    """Evaluate the stationary-origin MSD from independent exact matrix powers."""
    modes = compute_static_modes(cluster)
    positions = _coordinate_array(cluster, coords)
    squared_displacement = np.sum((positions[None, :, :] - positions[:, None, :]) ** 2, axis=2)
    requested = _times(times)
    values = {0: float(np.sum(modes.pi[:, None] * np.eye(len(cluster.nodes)) * squared_displacement))}
    power = np.eye(len(cluster.nodes))
    for time in range(1, int(np.max(requested, initial=0)) + 1):
        power = power @ modes.transition
        values[time] = float(np.sum(modes.pi[:, None] * power * squared_displacement))
    return np.asarray([values[int(time)] for time in requested], dtype=float)


def compute_static_msd_spectrum(
    cluster: Cluster, times: Sequence[int], coords: Optional[Mapping[Node, Sequence[int]]] = None
) -> np.ndarray:
    """Evaluate ``2 sum B_n (1-nu_n^t)`` without a continuum approximation."""
    weights = compute_mode_weights(cluster, coords)
    nu = weights.modes.nu[weights.nontrivial]
    B = weights.B[weights.nontrivial]
    return np.asarray([2.0 * np.sum(B * (1.0 - nu**int(time))) for time in _times(times)], dtype=float)


def parity_averaged_msd_spectrum(
    cluster: Cluster, times: Sequence[int], coords: Optional[Mapping[Node, Sequence[int]]] = None
) -> np.ndarray:
    """Evaluate the adjacent-time average, removing the ``nu=-1`` oscillation."""
    weights = compute_mode_weights(cluster, coords)
    nu = weights.modes.nu[weights.nontrivial]
    B = weights.B[weights.nontrivial]
    return np.asarray(
        [2.0 * np.sum(B * (1.0 - 0.5 * (1.0 + nu) * nu**int(time))) for time in _times(times)], dtype=float
    )


def compute_step_correlation_spectrum(
    cluster: Cluster, lags: Sequence[int], coords: Optional[Mapping[Node, Sequence[int]]] = None
) -> np.ndarray:
    """Return exact stationary step correlations, including the zero lag."""
    weights = compute_mode_weights(cluster, coords)
    nu = weights.modes.nu[weights.nontrivial]
    B = weights.B[weights.nontrivial]
    output = []
    for lag in _times(lags):
        if lag == 0:
            output.append(2.0 * np.sum(B * (1.0 - nu)))
        else:
            output.append(-np.sum(B * (1.0 - nu) ** 2 * nu ** (int(lag) - 1)))
    return np.asarray(output, dtype=float)


def compute_step_correlation_from_msd(msd: Sequence[float]) -> np.ndarray:
    """Second-difference correlation for lags 1 through ``len(msd)-2``."""
    values = np.asarray(msd, dtype=float)
    if values.ndim != 1 or len(values) < 3:
        raise ValueError("MSD values must cover t=0 through at least t=2")
    return 0.5 * (values[2:] - 2.0 * values[1:-1] + values[:-2])


def reconstruct_msd_from_correlation(correlation: Sequence[float], times: Sequence[int]) -> np.ndarray:
    """Apply the exact discrete Green--Kubo reconstruction."""
    C = np.asarray(correlation, dtype=float)
    requested = _times(times)
    if len(C) == 0 or np.max(requested, initial=0) > len(C):
        raise ValueError("correlation must include lags 0 through max(times)-1")
    result = []
    for time in requested:
        if time == 0:
            result.append(0.0)
        else:
            lags = np.arange(1, int(time))
            result.append(float(time) * C[0] + 2.0 * np.sum((float(time) - lags) * C[lags]))
    return np.asarray(result, dtype=float)


def spectral_slope(
    cluster: Cluster, times: Sequence[int], coords: Optional[Mapping[Node, Sequence[int]]] = None
) -> np.ndarray:
    """Return ``m(n+1)-m(n)`` directly from the spectral weights."""
    weights = compute_mode_weights(cluster, coords)
    nu = weights.modes.nu[weights.nontrivial]
    B = weights.B[weights.nontrivial]
    return np.asarray([2.0 * np.sum(B * (1.0 - nu) * nu**int(time)) for time in _times(times)], dtype=float)


def abel_sum(cluster: Cluster, z: float, coords: Optional[Mapping[Node, Sequence[int]]] = None) -> float:
    """Closed-form Abel-regularized diffusion-slope sum ``S(z)``."""
    if not 0.0 < z < 1.0:
        raise ValueError("Abel regulator z must lie strictly between zero and one")
    weights = compute_mode_weights(cluster, coords)
    nu = weights.modes.nu[weights.nontrivial]
    B = weights.B[weights.nontrivial]
    C0 = 2.0 * np.sum(B * (1.0 - nu))
    return float(C0 - 2.0 * np.sum(B * (1.0 - nu) ** 2 * z / (1.0 - z * nu)))
