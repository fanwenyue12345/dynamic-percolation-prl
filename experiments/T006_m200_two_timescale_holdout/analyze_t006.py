"""Frozen two-timescale and common-clock predictions for T006."""

from __future__ import annotations


def training_density_key(p: float) -> str:
    """Map numeric densities to the two-decimal frozen configuration keys."""
    return f"{p:.2f}"


def fast_condition_outcome(structural, velocity, weights):
    """Compute T005-compatible curves from reduced arrays without raw re-reading.

    This algebraically reuses a run-weighted same-run term and all-distinct-run
    null.  It is intentionally separate from the predictive formula.
    """
    total = sum(weights)
    pair_weight = total * total - sum(weight * weight for weight in weights)
    if total <= 0 or pair_weight <= 0:
        raise ValueError("bootstrap has fewer than two source run IDs")
    n_lag = len(velocity[0])
    same, null, correlation = [], [], []
    for lag in range(n_lag):
        same.append(sum(weights[run] * structural[run][run][lag] for run in range(len(weights))) / total)
        null.append(sum(weights[left] * weights[right] * structural[left][right][lag]
                        for left in range(len(weights)) for right in range(len(weights)) if left != right) / pair_weight)
        correlation.append(sum(weights[run] * velocity[run][lag] for run in range(len(weights))) / total)
    normalizer = same[0] - null[0]
    if normalizer <= 0:
        raise ValueError("non-positive structural normalization")
    q = [(value - baseline) / normalizer for value, baseline in zip(same, null)]
    if correlation[0] <= 0:
        raise ValueError("non-positive zero-lag velocity correlation")
    even, odd = [], []
    for lag in range(1, n_lag - 2):
        value = (correlation[lag] + correlation[lag + 2]) / (2.0 * correlation[0])
        (even if lag % 2 == 0 else odd).append((lag, value if lag % 2 == 0 else -value))
    return q, even, odd


def two_timescale_prediction(
    static_time: float,
    structural_time_train: float,
    return_time_train: float,
    structural_time_holdout: float,
) -> tuple[float, float]:
    """Predict a held-out return time from additive exploration/renewal rates.

    The dimensionless renewal coupling is calibrated on the training condition:
    1/t_return = 1/t_static + a/t_structural.  It is then held fixed.
    """
    if min(static_time, structural_time_train, return_time_train, structural_time_holdout) <= 0:
        raise ValueError("all decay times must be positive and uncensored")
    coupling = structural_time_train * (1.0 / return_time_train - 1.0 / static_time)
    if coupling <= 0.0:
        raise ValueError("two-timescale coupling is nonpositive")
    return 1.0 / (1.0 / static_time + coupling / structural_time_holdout), coupling


def common_clock_prediction(
    return_time_train: float,
    structural_time_train: float,
    structural_time_holdout: float,
) -> float:
    """Equal-parameter null in which return time follows only the renewal clock."""
    if min(return_time_train, structural_time_train, structural_time_holdout) <= 0:
        raise ValueError("all decay times must be positive and uncensored")
    return return_time_train * structural_time_holdout / structural_time_train
