#!/usr/bin/env python3
"""Regression checks for the single refresh command on an isolated copy."""
import csv
from pathlib import Path
import shutil
import tempfile
import unittest

import registry_views


ROOT = Path(__file__).resolve().parents[1]


class RegistryViewsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = root = Path(temporary.name)
        for name in ("README.md", "00_WORK/manifest.json", "02_REGISTRY/claims.csv",
                     "02_REGISTRY/aliases.csv", "02_REGISTRY/assumptions.csv",
                     "02_REGISTRY/formal_support.csv"):
            (root / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / name, root / name)
        shutil.copytree(ROOT / "01_BOOKS", root / "01_BOOKS")

    def test_read_only_then_refresh_then_check(self):
        views = registry_views.render(self.root)
        self.assertEqual(len(views), 7)
        # The view collection must exactly reproduce the generators in the repository.
        for path, content in views.items():
            self.assertEqual(content, (ROOT / path.relative_to(self.root)).read_text(encoding="utf-8"))
        missing = {p.relative_to(self.root) for p in views if not p.exists()}
        self.assertTrue(missing)
        self.assertEqual(set(registry_views.synchronize(self.root, refresh=False)), missing)
        self.assertTrue(all(not (self.root / p).exists() for p in missing))
        self.assertEqual(set(registry_views.synchronize(self.root, refresh=True)), missing)
        self.assertFalse(registry_views.synchronize(self.root, refresh=False))
        self.assertFalse(registry_views.synchronize(self.root, refresh=True))

    def test_authored_text_and_alias_decisions_survive(self):
        readme = self.root / "README.md"
        original = "A handwritten paragraph.\n\n" + readme.read_text(encoding="utf-8")
        readme.write_text(original.replace("D0-WORK-STATUS:BEGIN -->",
                                          "D0-WORK-STATUS:BEGIN -->\nstale"), encoding="utf-8")
        aliases = self.root / "02_REGISTRY/aliases.csv"
        with aliases.open(encoding="utf-8", newline="") as stream:
            rows = list(csv.DictReader(stream))
        rows[0]["note"] = "Explanation, with punctuation"
        position = rows[0]["first_reference"]
        rows[0]["first_reference"] = "incorrect:1"
        with aliases.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        registry_views.synchronize(self.root, refresh=True)
        self.assertEqual(readme.read_text(encoding="utf-8"), original)
        rows[0]["first_reference"] = position
        with aliases.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(list(csv.DictReader(stream)), rows)

    def test_invalid_input_prevents_partial_refresh(self):
        path = self.root / "02_REGISTRY/assumptions.csv"
        with path.open("a", encoding="utf-8") as stream:
            stream.write("malformed\n")
        with self.assertRaises(ValueError):
            registry_views.synchronize(self.root, refresh=True)
        self.assertFalse((self.root / "02_REGISTRY/book_claim_coverage.csv").exists())
        self.assertFalse((self.root / "00_WORK/STATUS.md").exists())


if __name__ == "__main__":
    unittest.main()
