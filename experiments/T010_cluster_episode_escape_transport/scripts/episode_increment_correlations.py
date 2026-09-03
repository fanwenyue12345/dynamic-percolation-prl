#!/usr/bin/env python3
"""Walker-local episode-increment pairing for the frozen T010 closure."""

from collections import defaultdict


def _walker_sequences(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(int(row["run_id"]), int(row["walker_id"]))].append(row)
    sequences = {}
    for key, sequence in grouped.items():
        sequence = sorted(sequence, key=lambda row: int(row["episode_index"]))
        indices = [int(row["episode_index"]) for row in sequence]
        if len(indices) != len(set(indices)):
            raise ValueError(f"duplicate episode_index in run/walker sequence {key}")
        sequences[key] = sequence
    return sequences


def within_walker_lag_dot_products(rows, max_lag):
    """Return dot-product samples at each lag without cross-walker/run pairs."""
    if max_lag < 1:
        raise ValueError("max_lag must be positive")
    products = {lag: [] for lag in range(1, max_lag + 1)}
    for sequence in _walker_sequences(rows).values():
        for lag in products:
            for index in range(len(sequence) - lag):
                first, second = sequence[index], sequence[index + lag]
                products[lag].append(
                    int(first["dx"]) * int(second["dx"])
                    + int(first["dy"]) * int(second["dy"])
                )
    return products


def walker_lag_dot_means(rows, max_lag):
    """Return separately estimated covariance inputs keyed by (run_id, walker_id)."""
    result = {}
    for key, sequence in _walker_sequences(rows).items():
        means = {}
        for lag in range(1, max_lag + 1):
            values = [
                int(sequence[index]["dx"]) * int(sequence[index + lag]["dx"])
                + int(sequence[index]["dy"]) * int(sequence[index + lag]["dy"])
                for index in range(len(sequence) - lag)
            ]
            means[lag] = None if not values else sum(values) / len(values)
        result[key] = means
    return result
