"""Unit tests for tools/repo_health_audit.py."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "tools" / "repo_health_audit.py"


class RepoHealthAuditTest(unittest.TestCase):
    def test_text_output_succeeds(self) -> None:
        res = subprocess.run(
            [sys.executable, "-B", str(SCRIPT)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("Tier-1 Spine (D0.Spine):", res.stdout)
        self.assertIn("Full Lean Corpus (D0/*):", res.stdout)
        self.assertIn("External data cache:", res.stdout)

    def test_json_output_schema_and_invariants(self) -> None:
        res = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--json"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        payload = json.loads(res.stdout)
        for key in ("spine", "lean_corpus", "flat_directories", "external_data_cache"):
            self.assertIn(key, payload)
        self.assertGreaterEqual(payload["spine"]["modules"], 20)
        self.assertGreater(payload["spine"]["theorems_lemmas"], 100)
        self.assertGreater(payload["lean_corpus"]["total_files"], 1000)
        self.assertTrue(payload["external_data_cache"]["gitignored"])


if __name__ == "__main__":
    unittest.main()
