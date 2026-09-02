#!/usr/bin/env python3
"""Frozen estimator definitions for T004's paired temporal surrogate."""

from __future__ import annotations

import math
import random
import statistics


def seeded_derangement(length: int, seed: int) -> list[int]:
    """Return a reproducible no-fixed-point permutation of frame indices."""
    if length < 2:
        raise ValueError("a derangement requires at least two frames")
    generator = random.Random(seed)
    order = list(range(length))
    while True:
        generator.shuffle(order)
        if all(source != target for source, target in enumerate(order)):
            return order


def mean_curves(curves: list[list[float]], weights: list[int]) -> list[float]:
    if len(curves) != len(weights) or not curves or sum(weights) <= 0:
        raise ValueError("invalid curve/weight inputs")
    return [sum(weight * curve[lag] for weight, curve in zip(weights, curves)) / sum(weights)
            for lag in range(len(curves[0]))]


def weighted_q(structural: list[list[list[float]]], weights: list[int]) -> list[float]:
    """Recompute the all-distinct-run structural null under draw multiplicities."""
    if len(structural) != len(weights) or any(len(row) != len(weights) for row in structural):
        raise ValueError("structural matrix must match run weights")
    pair_weight = sum(weights) ** 2 - sum(weight * weight for weight in weights)
    if pair_weight <= 0:
        raise ValueError("bootstrap draw has fewer than two source run IDs")
    same = mean_curves([structural[index][index] for index in range(len(weights))], weights)
    null = [sum(weights[left] * weights[right] * structural[left][right][lag]
                for left in range(len(weights)) for right in range(len(weights)) if left != right) / pair_weight
            for lag in range(len(same))]
    normalization = same[0] - null[0]
    if normalization <= 0:
        raise ValueError("non-positive same-minus-null normalization")
    return [(same_value - null_value) / normalization for same_value, null_value in zip(same, null)]


def parity_envelopes(correlation: list[float]) -> tuple[list[tuple[int, float]], list[tuple[int, float]]]:
    if not correlation or correlation[0] <= 0:
        raise ValueError("C(0) must be positive")
    even, odd = [], []
    for lag in range(1, len(correlation) - 2):
        value = statistics.fmean((correlation[lag], correlation[lag + 2])) / correlation[0]
        (even if lag % 2 == 0 else odd).append((lag, value if lag % 2 == 0 else -value))
    return even, odd


def first_persistent_crossing(values: list[float], threshold: float, persistence: int) -> int | None:
    for index, value in enumerate(values):
        stop = index + persistence + 1
        if stop <= len(values) and value <= threshold and all(item <= threshold for item in values[index:stop]):
            return index
    return None


def structural_decay_time(q: list[float]) -> int | None:
    return first_persistent_crossing(q, math.exp(-1.0), 16)


def return_decay_time(envelope: list[tuple[int, float]]) -> int | None:
    if not envelope:
        return None
    index = first_persistent_crossing([value for _, value in envelope], envelope[0][1] * math.exp(-1.0), 8)
    return None if index is None else envelope[index][0]


def condition_outcome(structural: list[list[list[float]]], velocity: list[list[float]], weights: list[int]) -> tuple[list[float], list[float], int | None, int | None, int | None]:
    q = weighted_q(structural, weights)
    correlation = mean_curves(velocity, weights)
    even, odd = parity_envelopes(correlation)
    return q, correlation, structural_decay_time(q), return_decay_time(even), return_decay_time(odd)


def strict_fraction(chronological: list[tuple[int | None, int | None, int | None]],
                    surrogate: list[tuple[int | None, int | None, int | None]],
                    fields: tuple[int, ...]) -> float:
    """Fraction of paired draws where every requested surrogate time is lower."""
    if len(chronological) != len(surrogate):
        raise ValueError("paired draw sequences must have the same length")
    if not chronological:
        return 0.0
    return sum(all(chronological[index][field] is not None and surrogate[index][field] is not None and
                   surrogate[index][field] < chronological[index][field] for field in fields)
               for index in range(len(chronological))) / len(chronological)


def paired_bootstrap_draws(n_runs: int, n_draws: int, seed: int) -> list[list[int]]:
    """Return accepted run-ID multiplicities shared by both experimental arms."""
    if n_runs < 2 or n_draws < 0:
        raise ValueError("invalid paired bootstrap dimensions")
    generator = random.Random(seed)
    draws: list[list[int]] = []
    while len(draws) < n_draws:
        weights = [0] * n_runs
        for _ in range(n_runs):
            weights[generator.randrange(n_runs)] += 1
        if sum(weight > 0 for weight in weights) > 1:
            draws.append(weights)
    return draws


def temporal_necessity_signature(chronological: tuple[int | None, int | None, int | None],
                                 surrogate: tuple[int | None, int | None, int | None],
                                 structural_fraction: float, return_fraction: float,
                                 threshold: float) -> bool:
    """Implement exactly the frozen T004 temporal-necessity acceptance rule."""
    return (chronological[0] is not None and surrogate[0] == 1 and
            structural_fraction >= threshold and return_fraction >= threshold)
