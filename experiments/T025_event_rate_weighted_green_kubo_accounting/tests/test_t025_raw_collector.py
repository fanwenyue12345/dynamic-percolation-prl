"""Contracts for the T025 raw-only prospective packet collector."""

import pathlib
import importlib.util
import tempfile
import unittest


TASK = pathlib.Path(__file__).resolve().parents[1]
COLLECTOR = TASK / "collect_t025_raw_packet.py"
SPEC = importlib.util.spec_from_file_location("collect_t025_raw_packet", COLLECTOR)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class T025RawCollectorContractTests(unittest.TestCase):
    def test_raw_only_collector_is_present(self):
        self.assertTrue(
            COLLECTOR.is_file(),
            "T025 requires a dedicated raw-only collector; the T023 reducer runner is prohibited",
        )

    def test_frozen_layout_has_only_the_preregistered_ids(self):
        layout = MODULE.frozen_packet_layout()
        self.assertEqual(len(layout), 36)
        self.assertEqual(
            [item["relative_path"] for item in layout[:6]],
            [f"dynamic_development/p030_run{run_id}" for run_id in range(301, 307)],
        )
        self.assertEqual(
            [item["relative_path"] for item in layout[6:12]],
            [f"dynamic_heldout/p030_run{run_id}" for run_id in range(307, 313)],
        )
        self.assertEqual(
            [item["relative_path"] for item in layout[-6:]],
            [f"static_reference/p045_run{run_id}" for run_id in range(401, 407)],
        )
        self.assertEqual({item["p"] for item in layout}, {0.30, 0.45})
        self.assertEqual(
            {item["mode"] for item in layout},
            {"dynamic_development", "dynamic_heldout", "static_reference"},
        )

    def test_recorder_commands_preserve_the_passive_schema_and_static_velocity_only(self):
        root = pathlib.Path("prospective_raw")
        dynamic = MODULE.frozen_packet_layout()[0]
        static = MODULE.frozen_packet_layout()[-1]
        dynamic_command = MODULE.simulator_command(pathlib.Path("simulator"), root, dynamic)
        static_command = MODULE.simulator_command(pathlib.Path("simulator"), root, static)

        for command in (dynamic_command, static_command):
            self.assertIn("--m", command)
            self.assertEqual(command[command.index("--m") + 1], "100")
            self.assertEqual(command[command.index("--tau") + 1], "50")
            self.assertEqual(command[command.index("--gamma") + 1], "1")
            self.assertEqual(command[command.index("--max-time") + 1], "1536")
            self.assertEqual(command[command.index("--record-start") + 1], "513")
            self.assertEqual(command[command.index("--record-length") + 1], "1024")
            self.assertEqual(command[command.index("--record-walkers") + 1], "64")
            self.assertIn("--no-emsd", command)
        self.assertIn("--record-events", dynamic_command)
        self.assertNotIn("--static", dynamic_command)
        self.assertIn("--static", static_command)
        self.assertNotIn("--record-events", static_command)

    def test_hash_manifest_uses_raw_bytes_without_parsing_trajectory_payloads(self):
        with tempfile.TemporaryDirectory() as temporary:
            raw_root = pathlib.Path(temporary) / "prospective_raw"
            payload = raw_root / "dynamic_development" / "p030_run301" / "velocity.bin"
            payload.parent.mkdir(parents=True)
            payload.write_bytes(b"\x01\xff\x00\x7f")
            manifest = MODULE.hash_packet_files(raw_root)
        self.assertEqual(manifest, [{
            "relative_path": "dynamic_development/p030_run301/velocity.bin",
            "bytes": 4,
            "sha256": "3d1d40b543fd023fa5cdec07b2a80ac01deb26d924c35ac558c8c0846c9cddd6",
        }])

    def test_existing_collection_target_is_refused_before_any_new_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            task_root = pathlib.Path(temporary)
            raw_root = task_root / "data" / "prospective_raw"
            raw_root.mkdir(parents=True)
            with self.assertRaises(FileExistsError):
                MODULE.require_new_targets(task_root)

    def test_required_literal_authorization_token_is_accepted_as_a_flag(self):
        self.assertTrue(MODULE.parse_authorization([MODULE.EXECUTION_TOKEN]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
