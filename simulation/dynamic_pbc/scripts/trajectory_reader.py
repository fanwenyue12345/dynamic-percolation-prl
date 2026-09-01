#!/usr/bin/env python3
"""Read D001 int8 walker velocities without third-party dependencies.

The binary layout is time-major, walker-major, and component-major `(dx, dy)`.
All correlation helpers require `record_stride == 1`, because a stride above
one deliberately decimates individual one-step velocities.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Sequence, Tuple, Union


PathLike = Union[str, Path]


@dataclass(frozen=True)
class VelocityTrajectory:
    """Contiguous integer walker velocities with shape `(time, walker, 2)`."""

    values: List[List[Tuple[int, int]]]
    metadata: dict

    @property
    def shape(self) -> Tuple[int, int, int]:
        walkers = len(self.values[0]) if self.values else 0
        return (len(self.values), walkers, 2)


def load_trajectory(binary_path: PathLike) -> VelocityTrajectory:
    """Load and validate a binary velocity file plus its `PATH.json` metadata."""
    binary = Path(binary_path)
    metadata = json.loads(Path(str(binary) + ".json").read_text())
    shape = metadata["trajectory_shape"]
    if len(shape) != 3 or shape[2] != 2:
        raise ValueError("trajectory_shape must be [time, walkers, 2]")
    if metadata["trajectory_dtype"] != "int8_le_interleaved_xy":
        raise ValueError("unsupported trajectory_dtype")
    expected = shape[0] * shape[1] * shape[2]
    raw = binary.read_bytes()
    if len(raw) != expected:
        raise ValueError(f"binary size {len(raw)} disagrees with metadata size {expected}")
    signed = [byte if byte < 128 else byte - 256 for byte in raw]
    values = []
    cursor = 0
    for _ in range(shape[0]):
        row = []
        for _ in range(shape[1]):
            pair = (signed[cursor], signed[cursor + 1])
            if pair not in {(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)}:
                raise ValueError(f"invalid lattice velocity {pair}")
            row.append(pair)
            cursor += 2
        values.append(row)
    return VelocityTrajectory(values=values, metadata=metadata)


def reconstruct_unwrapped(trajectory: VelocityTrajectory) -> Tuple[List[List[int]], List[List[int]]]:
    """Return cumulative x/y displacement after each recorded velocity step."""
    _, walkers, _ = trajectory.shape
    x = [[0 for _ in range(walkers)] for _ in trajectory.values]
    y = [[0 for _ in range(walkers)] for _ in trajectory.values]
    for time, row in enumerate(trajectory.values):
        for walker, (dx, dy) in enumerate(row):
            x[time][walker] = dx + (x[time - 1][walker] if time else 0)
            y[time][walker] = dy + (y[time - 1][walker] if time else 0)
    return x, y


def _require_contiguous(trajectory: VelocityTrajectory) -> None:
    if trajectory.metadata.get("record_stride") != 1:
        raise ValueError("one-step correlation analysis requires record_stride == 1")


def velocity_correlations(trajectory: VelocityTrajectory, max_lag: int = None) -> List[dict]:
    """Compute Cx, Cy, <v(0).v(lag)> over all walker/time origins."""
    _require_contiguous(trajectory)
    times, walkers, _ = trajectory.shape
    if max_lag is None:
        max_lag = times - 1
    if not 0 <= max_lag < times:
        raise ValueError("max_lag must be in [0, number_of_times-1]")
    output = []
    for lag in range(max_lag + 1):
        sx = sy = sd = count = 0
        for origin in range(times - lag):
            for walker in range(walkers):
                vx0, vy0 = trajectory.values[origin][walker]
                vx1, vy1 = trajectory.values[origin + lag][walker]
                sx += vx0 * vx1
                sy += vy0 * vy1
                sd += vx0 * vx1 + vy0 * vy1
                count += 1
        output.append({"lag": lag, "C_x": sx / count, "C_y": sy / count,
                       "v_dot_v": sd / count, "n_origins": count})
    return output


def stationary_msd(trajectory: VelocityTrajectory, max_lag: int = None) -> List[dict]:
    """Compute multiple-origin MSD from the recorded unwrapped displacement."""
    _require_contiguous(trajectory)
    x, y = reconstruct_unwrapped(trajectory)
    times, walkers, _ = trajectory.shape
    if max_lag is None:
        max_lag = times - 1
    output = [{"lag": 0, "msd": 0.0, "n_origins": times * walkers}]
    for lag in range(1, max_lag + 1):
        total = count = 0
        for origin in range(times - lag):
            for walker in range(walkers):
                dx = x[origin + lag][walker] - x[origin][walker]
                dy = y[origin + lag][walker] - y[origin][walker]
                total += dx * dx + dy * dy
                count += 1
        output.append({"lag": lag, "msd": total / count, "n_origins": count})
    return output
