#!/usr/bin/env python3
"""Read D001 int8 velocity trajectories and reconstruct unwrapped paths."""

import argparse
import json
from pathlib import Path


def load_trajectory(directory):
    """Return (metadata, velocities[step][walker] == (dx, dy))."""
    directory = Path(directory)
    metadata = json.loads((directory / "metadata.json").read_text())
    shape = metadata["trajectory_array_shape"]
    if len(shape) != 3 or shape[2] != 2 or metadata["trajectory_dtype"] != "int8":
        raise ValueError("expected an int8 [steps, walkers, 2] trajectory")
    raw = (directory / "velocity.bin").read_bytes()
    expected = shape[0] * shape[1] * shape[2]
    if len(raw) != expected:
        raise ValueError("velocity.bin size disagrees with metadata shape")
    signed = [byte if byte < 128 else byte - 256 for byte in raw]
    velocities = []
    index = 0
    for _ in range(shape[0]):
        row = []
        for _ in range(shape[1]):
            row.append((signed[index], signed[index + 1]))
            index += 2
        velocities.append(row)
    return metadata, velocities


def reconstruct_unwrapped(velocities):
    """Cumulatively sum dx,dy from an origin of (0,0) for each walker."""
    if not velocities:
        return []
    current = [(0, 0) for _ in velocities[0]]
    positions = []
    for row in velocities:
        if len(row) != len(current):
            raise ValueError("walker count changes within the trajectory")
        current = [(x + dx, y + dy) for (x, y), (dx, dy) in zip(current, row)]
        positions.append(list(current))
    return positions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trajectory_dir", type=Path)
    args = parser.parse_args()
    metadata, velocities = load_trajectory(args.trajectory_dir)
    positions = reconstruct_unwrapped(velocities)
    print("shape={}".format(metadata["trajectory_array_shape"]))
    print("walkers={}".format(metadata["number_of_walkers_recorded"]))
    print("final_positions={}".format(positions[-1] if positions else []))


if __name__ == "__main__":
    main()
