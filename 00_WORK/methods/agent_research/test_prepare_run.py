"""Contract tests for source provenance and non-destructive packet export."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from prepare_run import PreparationError, prepare


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        (self.repo / "proof.md").write_bytes(b"first\r\nsecond\r\nthird\n")
        self.git("add", "proof.md")
        self.git("commit", "-qm", "source")
        self.pin = self.git("rev-parse", "HEAD").strip()
        self.package = self.root / "package"
        self.package.mkdir()
        (self.package / "prompts").mkdir()
        (self.package / "prompts" / "lead.md").write_text("Lead instructions\n")
        (self.package / "README.md").write_text("Packet instructions\n")
        self.baseline = self.package / "baseline.json"
        self.config = {"repository_url": str(self.repo),
                       "refs": {"main": {"sha": self.pin, "remote_ref": "refs/heads/main"}},
                       "sources": [{"id": "proof", "ref": "main", "path": "proof.md",
                                    "start_line": 2, "end_line": 2}]}
        self.save()
        self.output = self.root / "packet"

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True)

    def save(self):
        self.baseline.write_text(json.dumps(self.config))

    def test_export_bound_to_committed_bytes_and_verified_remote(self):
        (self.repo / "proof.md").write_text("dirty replacement\n")
        result = prepare(self.repo, self.output, self.baseline, True)
        self.assertEqual((self.output / "sources/proof.txt").read_bytes(), b"second\r\n")
        source = result["sources"][0]
        self.assertEqual(source["full_blob_sha256"], hashlib.sha256(b"first\r\nsecond\r\nthird\n").hexdigest())
        self.assertEqual(source["export_sha256"], hashlib.sha256(b"second\r\n").hexdigest())
        self.assertEqual(source["blob"], self.git("rev-parse", f"{self.pin}:proof.md").strip())
        self.assertEqual(result["remote_verification"], "matched")
        self.assertTrue((self.output / "prompts/lead.md").is_file())
        self.assertTrue((self.output / "docs/README.md").is_file())
        self.assertEqual(json.loads((self.output / "receipt.json").read_text()), result)

    def test_wrong_worktree_root(self):
        nested = self.repo / "nested"
        nested.mkdir()
        with self.assertRaisesRegex(PreparationError, "Worktree root mismatch"):
            prepare(nested, self.output, self.baseline)
        self.assertFalse(self.output.exists())

    def test_changed_remote_is_rejected(self):
        (self.repo / "proof.md").write_text("later source\n")
        self.git("commit", "-qam", "later")
        with self.assertRaisesRegex(PreparationError, "Remote pin mismatch"):
            prepare(self.repo, self.output, self.baseline, True)
        self.assertFalse(self.output.exists())

    def test_missing_commit_or_source_is_rejected(self):
        for mutation in ("pin", "path"):
            with self.subTest(mutation=mutation):
                if mutation == "pin":
                    self.config["refs"]["main"]["sha"] = "0" * 40
                else:
                    self.config["refs"]["main"]["sha"] = self.pin
                    self.config["sources"][0]["path"] = "missing.md"
                self.save()
                with self.assertRaises(PreparationError):
                    prepare(self.repo, self.output, self.baseline)
                self.assertFalse(self.output.exists())

    def test_existing_output_and_dangling_symlink_are_rejected(self):
        self.output.mkdir()
        marker = self.output / "keep"
        marker.write_text("preserved")
        with self.assertRaises(PreparationError):
            prepare(self.repo, self.output, self.baseline)
        self.assertEqual(marker.read_text(), "preserved")
        link = self.root / "link"
        link.symlink_to(self.root / "absent")
        with self.assertRaises(PreparationError):
            prepare(self.repo, link, self.baseline)
        self.assertTrue(link.is_symlink())

    def test_invalid_ranges_and_source_identifiers_are_rejected(self):
        for field, value in (("end_line", 4), ("start_line", 0), ("id", "../escape")):
            with self.subTest(field=field):
                original = dict(self.config["sources"][0])
                self.config["sources"][0][field] = value
                self.save()
                with self.assertRaises(PreparationError):
                    prepare(self.repo, self.output, self.baseline)
                self.assertFalse(self.output.exists())
                self.config["sources"][0] = original

    def test_unverified_remote_is_explicit(self):
        result = prepare(self.repo, self.output, self.baseline)
        self.assertEqual(result["remote_verification"], "not_checked")
        self.assertEqual(result["remote_refs"], {})

    def test_git_metadata_output_is_rejected(self):
        with self.assertRaisesRegex(PreparationError, "outside Git metadata"):
            prepare(self.repo, self.repo / ".git/packet", self.baseline)
        self.assertFalse((self.repo / ".git/packet").exists())


if __name__ == "__main__":
    unittest.main()
