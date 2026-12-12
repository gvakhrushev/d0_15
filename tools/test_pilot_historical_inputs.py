"""Controls for scoped, pinned and reversible pilot input overlays."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

import pilot_historical_inputs as binding


class PilotHistoricalInputsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        source = Path(__file__).resolve().parents[1]
        self.manifest = json.loads((source / binding.MANIFEST).read_text())
        self.entry = next(iter(self.manifest["entrypoints"]))
        spec = self.manifest["entrypoints"][self.entry]
        paths = [binding.MANIFEST, binding.MODULE, self.entry]
        for item in spec["inputs"]:
            paths.extend((item["target"], item["snapshot"]))
        for name in paths:
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / name, dest)
        self.item = spec["inputs"][0]
        (self.root / self.item["target"]).write_text("maintained current input")

    def test_scoped_overlay_restores_current_input_and_detects_mutation(self):
        self.assertIsNone(binding.apply(self.root, "unrelated.py"))
        overlay = binding.apply(self.root, self.entry)
        target = self.root / self.item["target"]
        self.assertEqual(binding.digest(target.read_bytes()), self.item["sha256"])
        self.assertFalse(overlay.restore())
        self.assertEqual(target.read_text(), "maintained current input")
        overlay = binding.apply(self.root, self.entry)
        target.write_text("unexpected mutation")
        self.assertTrue(overlay.restore())

    def test_rejects_tampered_snapshot_checker_and_manifest(self):
        snapshot = self.root / self.item["snapshot"]
        snapshot.write_text("tampered")
        with self.assertRaisesRegex(ValueError, "snapshot hash mismatch"):
            binding.apply(self.root, self.entry)
        (self.root / self.entry).write_text("tampered")
        with self.assertRaisesRegex(ValueError, "checker hash mismatch"):
            binding.apply(self.root, self.entry)
        (self.root / binding.MANIFEST).write_text("tampered")
        with self.assertRaisesRegex(ValueError, "manifest hash mismatch"):
            binding.apply(self.root, self.entry)

    def test_rejects_symlink_target(self):
        target = self.root / self.item["target"]
        target.unlink()
        target.symlink_to(self.root / self.item["snapshot"])
        with self.assertRaisesRegex(ValueError, "escapes isolated tree"):
            binding.apply(self.root, self.entry)


if __name__ == "__main__":
    unittest.main()
