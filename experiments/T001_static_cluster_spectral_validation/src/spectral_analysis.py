"""Degree-normalized transition matrices and normalized-Laplacian modes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .cluster_graph import Cluster, adjacency_matrix


@dataclass
class StaticModes:
    adjacency: np.ndarray
    degrees: np.ndarray
    transition: np.ndarray
    pi: np.ndarray
    symmetric_transition: np.ndarray
    laplacian: np.ndarray
    nu: np.ndarray
    phi: np.ndarray
    row_error: float
    detailed_balance_error: float
    pi_orthogonality_error: float


def compute_static_modes(cluster: Cluster) -> StaticModes:
    """Compute all modes with a symmetric eigensolver; never discard ``nu=-1``."""
    adjacency = adjacency_matrix(cluster)
    degrees = adjacency.sum(axis=1)
    if len(cluster.nodes) < 2 or np.any(degrees == 0):
        raise ValueError("singleton/isolated clusters are excluded from spectral validation")
    transition = adjacency / degrees[:, None]
    Z = float(degrees.sum())
    pi = degrees / Z
    inverse_sqrt_degree = np.diag(1.0 / np.sqrt(degrees))
    symmetric_transition = inverse_sqrt_degree @ adjacency @ inverse_sqrt_degree
    laplacian = np.eye(len(degrees)) - symmetric_transition
    nu, u = np.linalg.eigh(symmetric_transition)
    phi = u / np.sqrt(pi)[:, None]
    weighted_inner_product = phi.T @ np.diag(pi) @ phi
    return StaticModes(
        adjacency=adjacency,
        degrees=degrees,
        transition=transition,
        pi=pi,
        symmetric_transition=symmetric_transition,
        laplacian=laplacian,
        nu=nu,
        phi=phi,
        row_error=float(np.max(np.abs(transition.sum(axis=1) - 1.0))),
        detailed_balance_error=float(np.max(np.abs(pi[:, None] * transition - pi[None, :] * transition.T))),
        pi_orthogonality_error=float(np.max(np.abs(weighted_inner_product - np.eye(len(degrees))))),
    )
