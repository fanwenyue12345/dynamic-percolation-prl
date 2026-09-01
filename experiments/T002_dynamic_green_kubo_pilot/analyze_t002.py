#!/usr/bin/env python3
"""Reference definitions for the T002 discrete stationary Green--Kubo test."""


def stationary_velocity_correlation(velocities, max_lag):
    """Return C(s)=<v(t).v(t+s)> for a [time][walker][xy] trajectory."""
    result = []
    for lag in range(max_lag + 1):
        terms = [
            vx * ux + vy * uy
            for time in range(len(velocities) - lag)
            for (vx, vy), (ux, uy) in zip(velocities[time], velocities[time + lag])
        ]
        result.append(sum(terms) / len(terms))
    return result


def direct_stationary_msd(velocities, max_lag):
    """Return direct multi-origin <|r(t+s)-r(t)|^2> for each lag s."""
    walkers = len(velocities[0])
    positions = [[(0, 0) for _ in range(walkers)]]
    for row in velocities:
        previous = positions[-1]
        positions.append([
            (x + dx, y + dy)
            for (x, y), (dx, dy) in zip(previous, row)
        ])
    result = []
    for lag in range(max_lag + 1):
        terms = [
            (x1 - x0) ** 2 + (y1 - y0) ** 2
            for time in range(len(positions) - lag)
            for (x0, y0), (x1, y1) in zip(positions[time], positions[time + lag])
        ]
        result.append(sum(terms) / len(terms))
    return result


def green_kubo_msd(correlation):
    """Discrete 2D MSD(s)=s*C(0)+2 sum_{u=1}^{s-1}(s-u)C(u)."""
    return [
        lag * correlation[0] + 2.0 * sum(
            (lag - separation) * correlation[separation]
            for separation in range(1, lag)
        )
        for lag in range(len(correlation))
    ]
