#!/usr/bin/env python3
"""Integration tests for the D001 trajectory recorder."""

import json
import importlib.util
import hashlib
import pathlib
import shutil
import subprocess
import tempfile
import unittest
import struct


ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = ROOT / "simulation/dynamic_pbc/main_localmc_pbc_t002.cpp"
REFERENCE = ROOT / "simulation/dynamic_pbc/reference/main_localmc_pbc_original.cpp"
ORIGINAL = REFERENCE
AUDITED_LEGACY_SHA256 = "920f937cbb6aabfeae7262c3d2081ed7c505e49cd57829eaa6ad1d63861a526d"
READER = ROOT / "simulation/dynamic_pbc/scripts/read_velocity.py"


class DynamicPBCTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = pathlib.Path(tempfile.mkdtemp(prefix="dynamic-pbc-test-"))
        cls.binary = cls.work / "localmc_pbc_t002"
        cls.original = cls.work / "original"
        subprocess.run(
            ["g++", "-std=c++11", "-O2", "-Wall", "-Wextra", "-pedantic",
             str(SOURCE), "-o", str(cls.binary)],
            check=True,
        )
        subprocess.run(
            ["g++", "-std=c++11", "-O2", str(ORIGINAL), "-o", str(cls.original)],
            check=True,
        )

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work)

    def run_simulator(self, output, *extra, max_time=12, tau=100):
        cmd = [
            str(self.binary), "--m", "10", "--p", "0.38", "--tau", str(tau),
            "--gamma", "1", "--run", "1", "--max-time", str(max_time),
            "--n-particles", "8", "--runs-dir", str(output / "legacy"),
        ]
        subprocess.run(cmd + list(extra), check=True, capture_output=True, text=True)

    def run_original(self, output, max_time=12):
        cmd = [
            str(self.original), "--m", "10", "--p", "0.38", "--tau", "100",
            "--gamma", "1", "--run", "1", "--max-time", str(max_time),
            "--n-particles", "8", "--runs-dir", str(output),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)

    @staticmethod
    def files_under(directory):
        return {
            path.relative_to(directory): path.read_bytes()
            for path in directory.rglob("*") if path.is_file()
        }

    def test_repository_reference_is_the_audited_pristine_legacy_source(self):
        self.assertEqual(ORIGINAL, REFERENCE)
        self.assertTrue(REFERENCE.is_file())
        self.assertEqual(hashlib.sha256(REFERENCE.read_bytes()).hexdigest(), AUDITED_LEGACY_SHA256)

    def test_opt_in_recorder_writes_compact_unit_step_velocities(self):
        output = self.work / "recorded"
        trajectory = output / "trajectory"
        self.run_simulator(
            output,
            "--record-start", "2", "--record-length", "5",
            "--record-walkers", "3", "--record-stride", "1",
            "--trajectory-output", str(trajectory),
        )
        metadata = json.loads((trajectory / "metadata.json").read_text())
        raw = (trajectory / "velocity.bin").read_bytes()
        self.assertEqual(metadata["trajectory_array_shape"], [5, 3, 2])
        self.assertEqual(metadata["trajectory_dtype"], "int8")
        self.assertEqual(len(raw), 5 * 3 * 2)
        self.assertTrue(all(byte in (0, 1, 255) for byte in raw))

    def test_t023_event_recorder_writes_pre_renewal_kernel_records(self):
        output = self.work / "event-recorded"
        trajectory = output / "trajectory"
        self.run_simulator(
            output,
            "--record-start", "2", "--record-length", "5",
            "--record-walkers", "3", "--record-stride", "1",
            "--trajectory-output", str(trajectory), "--record-events",
        )
        metadata = json.loads((trajectory / "metadata.json").read_text())
        raw = (trajectory / "event_records.bin").read_bytes()
        self.assertEqual(metadata["event_schema_version"], "T023-event-v1")
        self.assertEqual(metadata["event_array_shape"], [5, 3])
        self.assertEqual(metadata["event_record_bytes"], 14)
        self.assertEqual(metadata["event_record_byte_order"], "little-endian")
        self.assertEqual(
            metadata["update_order"],
            "mask_before; bond_renewal; mask_after; walker_update; velocity_write",
        )
        self.assertEqual(len(raw), 5 * 3 * 14)
        records = [struct.unpack("<iiBiB", raw[index:index + 14]) for index in range(0, len(raw), 14)]
        self.assertTrue(all(0 <= x < 10 and 0 <= y < 10 for x, y, _, _, _ in records))
        self.assertTrue(all(mask_before <= 15 and mask_after <= 15 for _, _, mask_before, _, mask_after in records))
        self.assertTrue(all(attempts >= 0 for _, _, _, attempts, _ in records))

    def test_disabled_recording_matches_original_and_enabled_recording(self):
        original_output = self.work / "original-output"
        disabled_output = self.work / "disabled-output"
        enabled_output = self.work / "enabled-output"
        self.run_original(original_output)
        self.run_simulator(disabled_output)
        self.run_simulator(
            enabled_output, "--record-start", "1", "--record-length", "12",
            "--record-walkers", "4", "--record-stride", "1",
            "--trajectory-output", str(enabled_output / "trajectory"), "--record-events",
        )
        self.assertEqual(self.files_under(original_output), self.files_under(disabled_output / "legacy"))
        self.assertEqual(self.files_under(disabled_output / "legacy"), self.files_under(enabled_output / "legacy"))

    def test_t024_fixed_origin_recorder_preserves_legacy_bytes_and_writes_complete_lag_blocks(self):
        original_output = self.work / "t024-original"
        enabled_output = self.work / "t024-enabled"
        trajectory = enabled_output / "trajectory"
        self.run_original(original_output, max_time=256)
        self.run_simulator(
            enabled_output, "--record-start", "1", "--record-length", "256",
            "--record-walkers", "2", "--record-stride", "1",
            "--trajectory-output", str(trajectory), "--record-fixed-origin-masks",
            max_time=256,
        )
        self.assertEqual(self.files_under(original_output), self.files_under(enabled_output / "legacy"))
        metadata = json.loads((trajectory / "metadata.json").read_text())
        self.assertEqual(metadata["fixed_origin_schema_version"], "T024-fixed-origin-v1")
        self.assertEqual(metadata["fixed_origin_horizon"], 256)
        self.assertEqual(metadata["fixed_origin_array_shape"], [1, 2, 256])
        self.assertEqual(metadata["fixed_origin_record_bytes"], 268)
        raw = (trajectory / "fixed_origin_masks.bin").read_bytes()
        self.assertEqual(len(raw), 2 * 268)
        for offset in range(0, len(raw), 268):
            origin_time, x, y = struct.unpack_from("<iii", raw, offset)
            masks = raw[offset + 12:offset + 268]
            self.assertEqual(origin_time, 0)
            self.assertTrue(0 <= x < 10 and 0 <= y < 10)
            self.assertTrue(all(mask <= 15 for mask in masks))

    def test_t024_static_fixed_origin_lag_masks_are_constant(self):
        output = self.work / "t024-static"
        trajectory = output / "trajectory"
        self.run_simulator(
            output, "--static", "--record-start", "1", "--record-length", "256",
            "--record-walkers", "2", "--record-stride", "1",
            "--trajectory-output", str(trajectory), "--record-fixed-origin-masks",
            max_time=256,
        )
        raw = (trajectory / "fixed_origin_masks.bin").read_bytes()
        for offset in range(0, len(raw), 268):
            masks = raw[offset + 12:offset + 268]
            self.assertEqual(len(set(masks)), 1)

    def test_t024_lag_zero_is_post_renewal_and_pre_walker(self):
        output = self.work / "t024-dynamic-phase"
        trajectory = output / "trajectory"
        self.run_simulator(
            output, "--record-start", "1", "--record-length", "256",
            "--record-walkers", "8", "--record-stride", "1",
            "--trajectory-output", str(trajectory), "--record-events",
            "--record-fixed-origin-masks", max_time=256, tau=1,
        )
        event_raw = (trajectory / "event_records.bin").read_bytes()
        events = [struct.unpack_from("<iiBiB", event_raw, 14 * walker) for walker in range(8)]
        fixed_raw = (trajectory / "fixed_origin_masks.bin").read_bytes()
        velocities = (trajectory / "velocity.bin").read_bytes()
        changed = moved = 0
        for walker, (x_pre, y_pre, mask_before, _, mask_after) in enumerate(events):
            offset = walker * 268
            _, origin_x, origin_y = struct.unpack_from("<iii", fixed_raw, offset)
            lag_zero = fixed_raw[offset + 12]
            dx, dy = (byte if byte < 128 else byte - 256 for byte in velocities[2 * walker:2 * walker + 2])
            self.assertEqual((origin_x, origin_y), (x_pre, y_pre))
            self.assertEqual(lag_zero, mask_after)
            changed += int(mask_before != mask_after)
            if (dx, dy) != (0, 0):
                moved += 1
                self.assertNotEqual((origin_x, origin_y), ((x_pre + dx) % 10, (y_pre + dy) % 10))
        self.assertGreater(changed, 0)
        self.assertGreater(moved, 0)

    def test_reader_reconstructs_coordinates_and_static_has_no_bond_attempts(self):
        output = self.work / "static"
        trajectory = output / "trajectory"
        self.run_simulator(
            output, "--static", "--record-start", "1", "--record-length", "6",
            "--record-walkers", "2", "--record-stride", "1",
            "--trajectory-output", str(trajectory),
        )
        spec = importlib.util.spec_from_file_location("read_velocity", READER)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        metadata, velocities = module.load_trajectory(trajectory)
        positions = module.reconstruct_unwrapped(velocities)
        self.assertEqual(metadata["bond_update_attempts"], 0)
        self.assertTrue(metadata["static_mode"])
        self.assertEqual(metadata["trajectory_array_shape"], [6, 2, 2])
        self.assertEqual(len(positions), 6)
        for step, row in enumerate(velocities):
            for walker, (dx, dy) in enumerate(row):
                previous = (0, 0) if step == 0 else positions[step - 1][walker]
                self.assertEqual(positions[step][walker], (previous[0] + dx, previous[1] + dy))

    def test_t023_static_event_records_have_zero_attempts_and_no_mask_changes(self):
        output = self.work / "event-static"
        trajectory = output / "trajectory"
        self.run_simulator(
            output, "--static", "--record-start", "1", "--record-length", "6",
            "--record-walkers", "2", "--record-stride", "1",
            "--trajectory-output", str(trajectory), "--record-events",
        )
        raw = (trajectory / "event_records.bin").read_bytes()
        records = [struct.unpack("<iiBiB", raw[index:index + 14]) for index in range(0, len(raw), 14)]
        self.assertTrue(all(attempts == 0 for _, _, _, attempts, _ in records))
        self.assertTrue(all(mask_before == mask_after for _, _, mask_before, _, mask_after in records))

    def test_run_id_changes_the_recorded_seed(self):
        first = self.work / "run-one"
        second = self.work / "run-two"
        common = ["--record-start", "1", "--record-length", "2", "--record-walkers", "1", "--record-stride", "1"]
        self.run_simulator(first, *common, "--trajectory-output", str(first / "trajectory"))
        cmd = [
            str(self.binary), "--m", "10", "--p", "0.38", "--tau", "100", "--gamma", "1",
            "--run", "2", "--max-time", "12", "--n-particles", "8", "--runs-dir", str(second / "legacy"),
            *common, "--trajectory-output", str(second / "trajectory"),
        ]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        one = json.loads((first / "trajectory/metadata.json").read_text())
        two = json.loads((second / "trajectory/metadata.json").read_text())
        self.assertEqual((one["run_id"], two["run_id"]), (1, 2))
        self.assertNotEqual(one["seed"], two["seed"])

    def test_static_mode_matches_original_tau_zero_walker_rule(self):
        original_output = self.work / "tau-zero-original"
        static_output = self.work / "explicit-static"
        base = ["--m", "10", "--p", "0.38", "--tau", "0", "--gamma", "1",
                "--run", "1", "--max-time", "12", "--n-particles", "8"]
        subprocess.run(
            [str(self.original), *base, "--runs-dir", str(original_output)],
            check=True, capture_output=True, text=True,
        )
        subprocess.run(
            [str(self.binary), *base, "--runs-dir", str(static_output), "--static"],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(self.files_under(original_output), self.files_under(static_output))


if __name__ == "__main__":
    unittest.main(verbosity=2)
