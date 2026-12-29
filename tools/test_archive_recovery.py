"""Check both D0 recovery formats. No archived program is executed."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "90_ARCHIVE/d0_branch_recovery_2026_12_04"
NEW = ROOT / "90_ARCHIVE/d0_consolidation_2026_12_23"


class RecoveryTests(unittest.TestCase):
    def test_checkout_cannot_change_a_snapshot(self):
        restore = runpy.run_path(str(OLD / "assemble_archive.py"))
        read, blob = restore["read_snapshot"], restore["git_blob"]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.ps1"
            crlf, lf = b"a\r\nb\r\n", b"a\nb\n"
            path.write_bytes(crlf)
            self.assertEqual(read(path, blob(crlf)), crlf)
            self.assertEqual(read(path, blob(lf)), lf)
            with self.assertRaises(ValueError):
                read(path, blob(b"a\nc\n"))
            self.assertEqual(path.read_bytes(), crlf)

        index = json.loads((OLD / "local_branch_blob_index.json").read_text(encoding="utf-8"))
        originals = {oid: row["branch_archive_path"] for oid, row in index.items()
                     if "branch_archive_path" in row}
        self.assertTrue(any(p.endswith(".ps1") for p in originals.values()))
        for oid, name in originals.items():
            self.assertEqual(blob(read(ROOT / restore["safe_path"](name), oid)), oid)

    def test_all_tagged_chunks_match_the_manifest(self):
        restore = runpy.run_path(str(OLD / "assemble_archive.py"))
        for name in ("local_recovery", "local_branches", "loose_d0"):
            with self.subTest(name=name):
                self.assertTrue(restore["read_archive"](name))

    def test_recover_a_published_bundle_without_overwriting(self):
        archive = runpy.run_path(str(NEW / "verify.py"))
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            _, programs = archive["verify"]()
            name = "M1-INDUCTION"
            target = Path(folder) / "sources"
            expected = {row["file"]: row["blob"] for row in programs if row["bundle"] == name}
            self.assertTrue(expected)
            archive["extract"](programs, name, target)
            actual = {p.relative_to(target).as_posix(): subprocess.check_output(
                ["git", "hash-object", "--no-filters", str(p)], text=True).strip()
                for p in target.rglob("*") if p.is_file()}
            self.assertEqual(actual, expected)
            for path in (target, ROOT / "generated-checkout"):
                with self.assertRaises(SystemExit):
                    archive["new_directory"](path)


if __name__ == "__main__":
    unittest.main()
