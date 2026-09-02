"""Frozen two-timescale and common-clock predictions for T006."""

from __future__ import annotations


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
