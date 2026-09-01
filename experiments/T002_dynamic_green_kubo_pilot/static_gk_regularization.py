#!/usr/bin/env python3
"""Parity-aware finite-time Green--Kubo estimators for the static control."""

import math
import statistics


def two_step_correlation(correlation, blocks):
    """Return Cov(v_0+v_1, v_(2m)+v_(2m+1)) for m=0,...,blocks-1."""
    if len(correlation) < 2 * blocks:
        raise ValueError("correlation does not contain enough lags")
    values = [2.0 * (correlation[0] + correlation[1])]
    values.extend(
        2.0 * correlation[2 * block]
        + correlation[2 * block - 1]
        + correlation[2 * block + 1]
        for block in range(1, blocks)
    )
    return values


def two_step_zero_frequency_diffusion(correlation, blocks):
    """Two-step zero-frequency cutoff, in original-time 2D diffusion units."""
    block_correlation = two_step_correlation(correlation, blocks)
    return (block_correlation[0] + 2.0 * sum(block_correlation[1:])) / 8.0


def two_step_fejer_diffusion(correlation, blocks):
    """Two-step Fejer sum matched to a physical horizon of 2*blocks steps."""
    block_correlation = two_step_correlation(correlation, blocks)
    return (
        block_correlation[0]
        + 2.0 * sum(
            (1.0 - block / blocks) * block_correlation[block]
            for block in range(1, blocks)
        )
    ) / 8.0


def fejer_diffusion(correlation, horizon):
    """Fejer/Cesaro Green--Kubo sum, equal to MSD(horizon)/(4*horizon)."""
    if horizon < 1 or len(correlation) < horizon:
        raise ValueError("correlation does not contain the requested horizon")
    return (
        correlation[0]
        + 2.0 * sum((1.0 - lag / horizon) * correlation[lag] for lag in range(1, horizon))
    ) / 4.0


def direct_endpoint_diffusion(msd, horizon):
    """Direct finite-time MSD coefficient in two-dimensional diffusion units."""
    if horizon < 1 or len(msd) <= horizon:
        raise ValueError("MSD does not contain the requested horizon")
    return msd[horizon] / (4.0 * horizon)


def mean_sem(values):
    """Mean and standard error across independent outer runs."""
    if len(values) < 2:
        raise ValueError("at least two independent runs are required")
    return statistics.fmean(values), statistics.stdev(values) / math.sqrt(len(values))
