#!/usr/bin/env python3
"""Deterministic frozen T023 reduction; never use this on excluded preflights."""

import argparse
import json
import math
import pathlib
import random
import statistics
import struct


EVENT_RECORD = struct.Struct("<iiBiB")
HORIZON = 256
BOOTSTRAPS = 2000
BOOTSTRAP_SEED = 20260904


def dot(left, right):
    return left[0] * right[0] + left[1] * right[1]


def load_event_records(path, steps, walkers):
    raw = pathlib.Path(path).read_bytes()
    expected = steps * walkers * EVENT_RECORD.size
    if len(raw) != expected:
        raise ValueError("event_records.bin size disagrees with metadata")
    flat = [EVENT_RECORD.unpack_from(raw, offset) for offset in range(0, len(raw), EVENT_RECORD.size)]
    return [flat[index * walkers:(index + 1) * walkers] for index in range(steps)]


def load_velocities(path, steps, walkers):
    raw = pathlib.Path(path).read_bytes()
    expected = steps * walkers * 2
    if len(raw) != expected:
        raise ValueError("velocity.bin size disagrees with metadata")
    signed = [byte if byte < 128 else byte - 256 for byte in raw]
    flat = [(signed[index], signed[index + 1]) for index in range(0, len(signed), 2)]
    return [flat[index * walkers:(index + 1) * walkers] for index in range(steps)]


def matched_event_control_indices(records, horizon):
    """Classify only t+horizon-eligible records by the frozen pre-event mask."""
    if horizon < 1:
        raise ValueError("horizon must be positive")
    groups = {}
    for time, (mask_before, renewal_attempts, mask_after) in enumerate(records):
        if time + horizon > len(records):
            continue
        group = groups.setdefault(mask_before, {"events": [], "controls": []})
        if mask_before != mask_after:
            group["events"].append(time)
        elif renewal_attempts > 0:
            group["controls"].append(time)
    return {mask: group for mask, group in groups.items() if group["events"] and group["controls"]}


def return_budget(velocities, start, horizon):
    if start < 0 or start + horizon > len(velocities):
        raise ValueError("return-budget window exceeds the velocity record")
    origin = velocities[start]
    return 2.0 * sum((horizon - lag) * dot(origin, velocities[start + lag]) for lag in range(1, horizon))


def direct_response(velocities, start, horizon):
    if start < 0 or start + horizon > len(velocities):
        raise ValueError("direct-response window exceeds the velocity record")
    dx = sum(velocity[0] for velocity in velocities[start:start + horizon])
    dy = sum(velocity[1] for velocity in velocities[start:start + horizon])
    return float(dx * dx + dy * dy)


def _mean(values):
    if not values:
        raise ValueError("mean of empty values")
    return sum(values) / len(values)


def _validate_velocity_window(velocities, horizon):
    if horizon < 1 or horizon > len(velocities):
        raise ValueError("horizon exceeds the velocity record")
    walkers = len(velocities[0])
    if walkers == 0 or any(len(row) != walkers for row in velocities):
        raise ValueError("velocity walker dimensions differ")


def velocity_correlation(velocities, horizon):
    """Frozen C(k)=<v_t dot v_{t+k}> from one run's velocity records only."""
    _validate_velocity_window(velocities, horizon)
    return [
        statistics.fmean(
            dot(left, right)
            for time in range(len(velocities) - lag)
            for left, right in zip(velocities[time], velocities[time + lag])
        )
        for lag in range(horizon)
    ]


def direct_msd_at_horizon(velocities, horizon):
    """Frozen direct multiple-origin MSD at one finite horizon for one run."""
    _validate_velocity_window(velocities, horizon)
    terms = []
    for time in range(len(velocities) - horizon + 1):
        for walker in range(len(velocities[0])):
            dx = sum(velocities[time + lag][walker][0] for lag in range(horizon))
            dy = sum(velocities[time + lag][walker][1] for lag in range(horizon))
            terms.append(dx * dx + dy * dy)
    return statistics.fmean(terms)


def green_kubo_msd(correlation, horizon):
    """Frozen discrete finite Green--Kubo reconstruction of MSD(horizon)."""
    if len(correlation) < horizon:
        raise ValueError("correlation does not cover the requested horizon")
    return horizon * correlation[0] + 2.0 * sum(
        (horizon - lag) * correlation[lag] for lag in range(1, horizon)
    )


def _mean_sem(values):
    if len(values) < 2:
        raise ValueError("outer-run SEM needs at least two runs")
    return statistics.fmean(values), statistics.stdev(values) / math.sqrt(len(values))


def paired_reconstruction_z(reconstructed, direct):
    """Absolute outer-run paired z score for the frozen reconstruction check."""
    if len(reconstructed) != len(direct):
        raise ValueError("paired reconstruction arrays differ in length")
    average, sem = _mean_sem([left - right for left, right in zip(reconstructed, direct)])
    if sem == 0.0:
        return 0.0 if average == 0.0 else math.inf
    return abs(average) / sem


def run_reconstruction(velocities, horizon=HORIZON):
    """Compute frozen direct/GK reconstruction inputs for one run from velocities."""
    correlation = velocity_correlation(velocities, horizon)
    return {
        "velocity_correlation": correlation,
        "direct_msd_horizon": direct_msd_at_horizon(velocities, horizon),
        "green_kubo_msd_horizon": green_kubo_msd(correlation, horizon),
    }


def condition_reconstruction(run_velocities, horizon=HORIZON):
    """Summarize independent run-level frozen reconstructions for one occupancy."""
    runs = [run_reconstruction(velocities, horizon) for velocities in run_velocities]
    if len(runs) < 2:
        raise ValueError("condition reconstruction needs at least two independent runs")
    direct = [run["direct_msd_horizon"] for run in runs]
    reconstructed = [run["green_kubo_msd_horizon"] for run in runs]
    direct_mean, direct_sem = _mean_sem(direct)
    gk_mean, gk_sem = _mean_sem(reconstructed)
    return {
        "velocity_correlation_by_run": [run["velocity_correlation"] for run in runs],
        "direct_msd_horizon_by_run": direct,
        "green_kubo_msd_horizon_by_run": reconstructed,
        "direct_msd_horizon_mean_outer_run": direct_mean,
        "direct_msd_horizon_sem_outer_run": direct_sem,
        "green_kubo_msd_horizon_mean_outer_run": gk_mean,
        "green_kubo_msd_horizon_sem_outer_run": gk_sem,
        "paired_reconstruction_z": paired_reconstruction_z(reconstructed, direct),
    }


def run_contrasts(events_by_time, velocities_by_time, horizon=HORIZON):
    """Return frozen run-level B and direct-response contrasts for one run."""
    steps = len(events_by_time)
    if steps != len(velocities_by_time):
        raise ValueError("event and velocity time dimensions differ")
    if not steps:
        raise ValueError("empty record")
    walkers = len(events_by_time[0])
    if walkers == 0 or any(len(row) != walkers for row in events_by_time + velocities_by_time):
        raise ValueError("walker dimensions differ")
    event_b, control_b, event_r, control_r = [], [], [], []
    for walker in range(walkers):
        records = [(row[walker][2], row[walker][3], row[walker][4]) for row in events_by_time]
        velocity = [row[walker] for row in velocities_by_time]
        for group in matched_event_control_indices(records, horizon).values():
            event_times, control_times = group["events"], group["controls"]
            weight = len(event_times)
            event_b.extend(return_budget(velocity, time, horizon) for time in event_times)
            event_r.extend(direct_response(velocity, time, horizon) for time in event_times)
            control_b.extend([_mean([return_budget(velocity, time, horizon) for time in control_times])] * weight)
            control_r.extend([_mean([direct_response(velocity, time, horizon) for time in control_times])] * weight)
    if not event_b:
        return None
    return {"delta_b": _mean(event_b) - _mean(control_b), "delta_r": _mean(event_r) - _mean(control_r)}


def joint_positive_fraction(contrasts, draws=BOOTSTRAPS, seed=BOOTSTRAP_SEED):
    if set(contrasts) != {"p030", "p045"} or any(not values for values in contrasts.values()):
        raise ValueError("both occupancy contrast collections must be non-empty")
    generator = random.Random(seed)
    positive = 0
    for _ in range(draws):
        means = [_mean([values[generator.randrange(len(values))] for _ in values]) for values in contrasts.values()]
        positive += int(all(value > 0.0 for value in means))
    return positive / draws


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("production_root", type=pathlib.Path)
    arguments = parser.parse_args()
    if arguments.production_root.name != "production_raw":
        raise SystemExit("refusing non-production input; excluded preflights cannot be reduced")
    raise SystemExit("production reduction is frozen but not authorized in this task")


if __name__ == "__main__":
    main()
