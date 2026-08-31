"""One-cluster, tolerance-preserving acceptance checks for T001."""

from __future__ import annotations

from typing import Mapping, Optional, Sequence

import numpy as np

from .cluster_graph import Cluster, Node
from .static_observables import (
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

EXACT_TOL = 1.0e-10
STOCHASTIC_TOL = 1.0e-12
ABEL_LIMIT_TOL = 1.0e-6
ABEL_Z_VALUES = (0.9, 0.95, 0.98, 0.99, 0.995, 0.999)


def _max_abs(values: Sequence[float]) -> float:
    array = np.asarray(values, dtype=float)
    return float(np.max(np.abs(array))) if array.size else 0.0


def validate_cluster(
    cluster: Cluster,
    cluster_id: str,
    M: Optional[int],
    p: Optional[float],
    coords: Optional[Mapping[Node, Sequence[int]]] = None,
    max_time: int = 50,
) -> dict:
    """Calculate every required finite-cluster identity without altering data or tolerances."""
    weights = compute_mode_weights(cluster, coords)
    modes = weights.modes
    times = np.arange(max_time + 1)
    direct_extended = compute_static_msd_direct(cluster, np.arange(max_time + 2), coords)
    direct = direct_extended[:-1]
    spectral = compute_static_msd_spectrum(cluster, times, coords)
    correlations = compute_step_correlation_spectrum(cluster, np.arange(max_time + 1), coords)
    correlation_from_msd = compute_step_correlation_from_msd(direct_extended)
    gk = reconstruct_msd_from_correlation(correlations, times)
    cumulative = np.asarray(
        [correlations[0] + 2.0 * correlations[1 : time + 1].sum() for time in range(max_time)], dtype=float
    )
    slope_direct = direct[1:] - direct[:-1]
    slope_spectral = spectral_slope(cluster, np.arange(max_time), coords)
    parity_direct = 0.5 * (direct_extended[:-1] + direct_extended[1:])
    parity_spectral = parity_averaged_msd_spectrum(cluster, times, coords)
    eligible_rho = np.abs(modes.nu[(np.abs(modes.nu - 1.0) > 1e-12) & (np.abs(modes.nu + 1.0) > 1e-12)])
    rho = float(np.max(eligible_rho)) if eligible_rho.size else 0.0
    adaptive_time = 1 if rho == 0.0 else max(max_time, int(np.ceil(np.log(1.0e-12) / np.log(rho))))
    plateau_error = abs(float(parity_averaged_msd_spectrum(cluster, [adaptive_time], coords)[0]) - 2.0 * weights.Rpi2)
    abel_values = {str(z): abel_sum(cluster, z, coords) for z in ABEL_Z_VALUES}
    abel_limit_residual = abs(abel_sum(cluster, 1.0 - 1.0e-10, coords))
    eigen_range_error = max(0.0, float(-1.0 - np.min(modes.nu)), float(np.max(modes.nu) - 1.0))
    parseval_error = abs(float(weights.B[weights.nontrivial].sum() - weights.Rpi2))
    msd_error = _max_abs(direct - spectral)
    rel_error = _max_abs((direct - spectral) / np.maximum(np.abs(direct), 1.0e-12))
    corr_error = _max_abs(correlation_from_msd - correlations[1:])
    gk_error = _max_abs(gk - direct)
    c0_error = max(abs(float(correlations[0]) - 1.0), abs(float(direct[1]) - 1.0))
    slope_error = max(_max_abs(slope_direct - cumulative), _max_abs(slope_direct - slope_spectral))
    parity_error = _max_abs(parity_direct - parity_spectral)
    nu_slow_candidates = modes.nu[modes.nu < 1.0 - 1.0e-12]
    nu_slow = float(np.max(nu_slow_candidates)) if nu_slow_candidates.size else float("nan")
    checks = {
        "row": modes.row_error < STOCHASTIC_TOL,
        "detailed_balance": modes.detailed_balance_error < STOCHASTIC_TOL,
        "symmetric": _max_abs(modes.symmetric_transition - modes.symmetric_transition.T) < STOCHASTIC_TOL,
        "eigen_range": eigen_range_error < STOCHASTIC_TOL,
        "orthonormality": modes.pi_orthogonality_error < EXACT_TOL,
        "parseval": parseval_error < EXACT_TOL,
        "msd": msd_error < EXACT_TOL and rel_error < 1.0e-9,
        "correlation": corr_error < EXACT_TOL,
        "c0": c0_error < EXACT_TOL,
        "green_kubo": gk_error < EXACT_TOL,
        "slope": slope_error < EXACT_TOL,
        "parity": parity_error < EXACT_TOL and plateau_error < EXACT_TOL,
        "abel": abel_limit_residual < ABEL_LIMIT_TOL,
        "nonnegative_weights": weights.min_B >= -EXACT_TOL,
    }
    return {
        "cluster_id": cluster_id,
        "M": M,
        "p": p,
        "size": len(cluster.nodes),
        "num_edges": len(cluster.edges),
        "Rpi2": weights.Rpi2,
        "Rg2": weights.Rg2,
        "nu_min": float(np.min(modes.nu)),
        "nu_slow": nu_slow,
        "nu_second_largest": nu_slow,
        "number_of_negative_modes": int(np.count_nonzero(modes.nu < -1e-12)),
        "has_minus_one": bool(np.any(np.isclose(modes.nu, -1.0, atol=1e-12))),
        "min_B": weights.min_B,
        "row_error": modes.row_error,
        "db_error": modes.detailed_balance_error,
        "symmetric_error": _max_abs(modes.symmetric_transition - modes.symmetric_transition.T),
        "eigen_range_error": eigen_range_error,
        "orth_error": modes.pi_orthogonality_error,
        "parseval_error": parseval_error,
        "msd_error": msd_error,
        "max_rel_msd_error": rel_error,
        "corr_error": corr_error,
        "gk_error": gk_error,
        "c0_error": c0_error,
        "slope_error": slope_error,
        "parity_error": parity_error,
        "parity_limit_error": plateau_error,
        "adaptive_plateau_time": adaptive_time,
        "rho": rho,
        "abel_residual_z0999": abs(abel_values["0.999"]),
        "abel_limit_residual": abel_limit_residual,
        "abel_values": abel_values,
        "checks": checks,
        "PASS": bool(all(checks.values())),
        "direct_msd": direct,
        "spectral_msd": spectral,
        "gk_msd": gk,
        "correlation": correlations,
        "correlation_from_msd": correlation_from_msd,
        "parity_direct": parity_direct,
        "parity_spectral": parity_spectral,
        "slope_direct": slope_direct,
        "slope_cumulative": cumulative,
        "slope_spectral": slope_spectral,
        "mode_weights": weights,
    }
