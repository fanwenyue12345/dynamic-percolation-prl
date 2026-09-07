"""Small synthetic oracles for T025 correction specification tests only.

Nothing in this module loads the T025 archive or produces a corrected T025
result.  The functions make the finite-record weights and the three bootstrap
populations explicit on toy data.
"""

import random
import statistics


def dot(left, right):
    return left[0] * right[0] + left[1] * right[1]


def _validate(velocities, horizon):
    if not velocities or horizon < 1 or horizon > len(velocities):
        raise ValueError("horizon must fit a nonempty record")
    walkers = len(velocities[0])
    if walkers == 0 or any(len(row) != walkers for row in velocities):
        raise ValueError("velocity record must have a fixed positive walker count")
    return walkers


def direct_displacement_square(velocities, horizon):
    """Brute-force average of squared length-H displacements."""
    walkers = _validate(velocities, horizon)
    values = []
    for origin in range(len(velocities) - horizon + 1):
        for walker in range(walkers):
            dx = sum(velocities[origin + offset][walker][0] for offset in range(horizon))
            dy = sum(velocities[origin + offset][walker][1] for offset in range(horizon))
            values.append(dx * dx + dy * dy)
    return statistics.fmean(values)


def window_matched_correlation(velocities, horizon, lag):
    """Average only pairs that occur inside the same length-H displacement window."""
    walkers = _validate(velocities, horizon)
    if lag < 0 or lag >= horizon:
        raise ValueError("lag must satisfy 0 <= lag < horizon")
    values = []
    for origin in range(len(velocities) - horizon + 1):
        for offset in range(horizon - lag):
            for walker in range(walkers):
                values.append(dot(
                    velocities[origin + offset][walker],
                    velocities[origin + offset + lag][walker],
                ))
    return statistics.fmean(values)


def window_matched_reconstruction(velocities, horizon):
    """Exact finite-record reconstruction using the same windows as direct MSD."""
    c0 = window_matched_correlation(velocities, horizon, lag=0)
    return horizon * c0 + 2.0 * sum(
        (horizon - lag) * window_matched_correlation(velocities, horizon, lag)
        for lag in range(1, horizon)
    )


def record_wide_stationary_reconstruction(velocities, horizon):
    """The old-style record-wide lag average, kept only as a contrast diagnostic."""
    walkers = _validate(velocities, horizon)
    correlations = []
    for lag in range(horizon):
        correlations.append(statistics.fmean(
            dot(velocities[time][walker], velocities[time + lag][walker])
            for time in range(len(velocities) - lag)
            for walker in range(walkers)
        ))
    return horizon * correlations[0] + 2.0 * sum(
        (horizon - lag) * correlations[lag] for lag in range(1, horizon)
    )


def nested_draw_schedule(seed, development_ids, heldout_dynamic_ids, static_ids, draws, sample_size):
    """Return explicit independent index vectors for each required run population."""
    if draws < 1 or sample_size < 1:
        raise ValueError("draws and sample_size must be positive")
    if not development_ids or not heldout_dynamic_ids or not static_ids:
        raise ValueError("each bootstrap population must be nonempty")
    generator = random.Random(seed)
    def sample(ids):
        return tuple(ids[generator.randrange(len(ids))] for _ in range(sample_size))
    return tuple({
        "development": sample(development_ids),
        "heldout_dynamic": sample(heldout_dynamic_ids),
        "static": sample(static_ids),
    } for _ in range(draws))


def synthetic_nested_draw(development, heldout, static, development_sample, heldout_sample, static_sample):
    """Toy draw showing that development uncertainty propagates into P within a draw."""
    masks = sorted({mask for run_id in development_sample for mask in development[run_id]})
    delta_by_mask = {
        mask: statistics.fmean(development[run_id][mask] for run_id in development_sample)
        for mask in masks
    }
    predictions = [
        sum(weight * delta_by_mask[mask] for mask, weight in heldout[run_id].items())
        for run_id in heldout_sample
    ]
    return {
        "delta_by_mask": delta_by_mask,
        "mean_prediction": statistics.fmean(predictions),
        "static_mean": statistics.fmean(static[run_id] for run_id in static_sample),
    }
