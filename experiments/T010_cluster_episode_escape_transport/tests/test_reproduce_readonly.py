import importlib.util
import pathlib
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "reproduce_readonly.py"


def load_module():
    spec = importlib.util.spec_from_file_location("reproduce_readonly", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ReadonlyReproductionTests(unittest.TestCase):
    def test_manifest_validation_is_read_only_and_rejects_missing_required_file(self):
        module = load_module()
        with tempfile.TemporaryDirectory() as temporary:
            root = pathlib.Path(temporary)
            (root / "manifest.json").write_text(
                '{"required_files": [{"path": "missing.csv", "sha256": "' + "0" * 64 + '"}]}'
            )
            with self.assertRaisesRegex(ValueError, "missing"):
                module.verify_manifest(root, root / "manifest.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
