import json
import struct
import tempfile
import unittest
from pathlib import Path

from scripts.trajectory_reader import load_trajectory, reconstruct_unwrapped


class TrajectoryReaderTests(unittest.TestCase):
    def test_interleaved_int8_velocity_reconstructs_unwrapped_coordinates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            binary = root / "velocity.bin"
            metadata = root / "velocity.bin.json"
            # shape: time=3, walkers=2, components=(dx,dy)
            values = [1, 0, 0, 1, -1, 0, 0, 0, 0, -1, 1, 0]
            binary.write_bytes(struct.pack("%db" % len(values), *values))
            metadata.write_text(json.dumps({
                "trajectory_shape": [3, 2, 2],
                "trajectory_dtype": "int8_le_interleaved_xy",
                "record_start": 5,
                "record_length": 3,
                "record_stride": 1,
            }))
            trajectory = load_trajectory(binary)
            x, y = reconstruct_unwrapped(trajectory)

            self.assertEqual(trajectory.shape, (3, 2, 2))
            self.assertEqual(x, [[1, 0], [0, 0], [0, 1]])
            self.assertEqual(y, [[0, 1], [0, 1], [-1, 1]])


if __name__ == "__main__":
    unittest.main()
