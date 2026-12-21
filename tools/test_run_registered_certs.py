#!/usr/bin/env python3
"""Exercise observed skip, open and failure modes without the mathematical suite."""
import contextlib
import csv
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import run_registered_certs as runner


class RunnerTests(unittest.TestCase):
    def test_markers_do_not_override_errors(self):
        claims = {"D0-X": "CERT-CLOSED"}
        self.assertEqual("PASS", runner.classify(0, "PASS_SKIP_CONTROL\nmentions SKIP_X", claims))
        self.assertEqual("SKIP", runner.classify(0, "PASS_FORM\nSKIP_DATA\nPASS_RECORD", claims))
        self.assertEqual("SKIP", runner.classify(0, "SKIP: external input", claims))
        self.assertEqual("FAIL", runner.classify(1, "SKIP_DATA", claims))
        self.assertEqual("FAIL", runner.classify(2, "RESULT: HONEST-OPEN rc=2", claims))
        claims["D0-X"] = "PROOF-TARGET"
        self.assertEqual("OPEN", runner.classify(2, "RESULT: HONEST-OPEN rc=2", claims))
        for code in (-9, 0, 1):
            self.assertEqual("FAIL", runner.classify(code, "RESULT: HONEST-OPEN rc=2", claims))

    @patch.dict(os.environ, PYTHONOPTIMIZE="1")
    def test_real_subprocess_results_and_shared_ownership(self):
        scripts = {
            "a": "print('SKIP_A')",
            "b": "print('SKIP_B')\nassert False, 'MISSING EXTERNAL'",
            "c": "print('RESULT: HONEST-OPEN rc=2')\nraise SystemExit(2)",
            "d": "print('PASS_CLOSED_CHECK')",
        }
        with TemporaryDirectory() as temp, contextlib.redirect_stdout(io.StringIO()):
            root = Path(temp)
            reg, certs = root / "02_REGISTRY", root / "04_CERTIFICATES"
            reg.mkdir()
            certs.mkdir()
            for name, text in scripts.items():
                (certs / f"{name}.py").write_text(text)
            (reg / "claims.csv").write_text(
                "claim_id,python_cert,release_status\nX,a.py;b.py,PROOF-TARGET\n"
                "Y,c.py,PROOF-TARGET\nZ,d.py;a.py,CERT-CLOSED\n")
            self.assertEqual(1, runner.main([], root))
            with (root / ".build/cert_results.csv").open(newline="") as stream:
                results = list(csv.DictReader(stream))
            self.assertEqual(["SKIP", "FAIL", "OPEN", "PASS"], [r["status"] for r in results])
            self.assertIn("AssertionError", results[1]["tail"])
            self.assertEqual("X;Z", results[0]["claims"])
            self.assertEqual(0, runner.main(["--exclude", "b.py"], root))
            (certs / "c.py").unlink()
            with self.assertRaisesRegex(ValueError, "MISSING_OR_AMBIGUOUS"):
                runner.registered(root)


if __name__ == "__main__":
    unittest.main()
