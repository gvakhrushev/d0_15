"""Fast regression controls for the December script runner and its table cache."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import lattice_spectrum as spectrum
from run import HERE, NUM, same


class ReplayTest(unittest.TestCase):
    def test_comparison_and_original_reports(self):
        reports = sorted((HERE / "expected").glob("*.txt"))
        self.assertTrue(reports)
        for report in reports:
            data = report.read_text(encoding="utf-8")
            self.assertIsNone(same(data, data), report)
        self.assertIsNone(same("x=1.0000005 5e-10", "x=1 0"))
        for changed in ("x=1.000002 0", "x=1 2e-9", "x=1", "y=1 0"):
            self.assertIsNotNone(same(changed, "x=1 0"))
        for x, y in ((".01", ".1"), ("-.05", "-.5"), ("x=.01e1", "x=.1e1")):
            self.assertIsNotNone(same(x, y))
        self.assertIsNotNone(same("x=1.", "x=1"))
        self.assertEqual(NUM.findall("§03.27.5"), ["03.27", "5"])

    def test_nonfinite_values_in_either_input(self):
        for token in ("1e999", "-1e999", "1.e999", "-.1e999", "NaN", "inf", "-Infinity"):
            x = "x=" + token
            for left, right in ((x, "x=1"), ("x=1", x), (x, x)):
                with self.subTest(left=left, right=right):
                    self.assertIsNotNone(same(left, right))

    def test_direct_checks_stop_before_loading_their_inputs(self):
        for script in ("lattice_modes", "length_test", "order_names", "order_question",
                       "repaired_star", "repo_crosscheck", "retained_letters", "skew",
                       "staggered", "weak_limit"):
            for mode in ("-O", "-OO"):
                with self.subTest(script=script, mode=mode), TemporaryDirectory() as temp:
                    shutil.copyfile(HERE / (script + ".py"), Path(temp) / "check.py")
                    result = subprocess.run([sys.executable, "-I", "-B", mode, "check.py"],
                                            cwd=temp, text=True, capture_output=True, timeout=15)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("PYTHONOPTIMIZE", result.stderr)
                    self.assertFalse(result.stdout)

    def test_runner_refuses_disabled_checks_and_ambiguous_options(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "a/b/c/d/e/scripts"
            (folder / "expected").mkdir(parents=True)
            shutil.copyfile(HERE / "run.py", folder / "run.py")
            report = folder / "expected/core_checks.txt"
            report.write_text("same output\n", encoding="utf-8")
            (folder / "core_checks.py").write_text(
                'from pathlib import Path\nPath("started").touch()\n'
                'assert 1 == 0, "failed premise"\nprint("same output")\n', encoding="utf-8")

            def invoke(*args, level="0", flags=()):
                return subprocess.run([sys.executable, "-B", *flags, "run.py", *args],
                                      cwd=folder, capture_output=True, text=True, timeout=15,
                                      env={**os.environ, "PYTHONOPTIMIZE": level})

            for level in ("1", "2"):
                result = invoke("core_checks", level=level)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("PYTHONOPTIMIZE", result.stderr)
            for args in (("--al", "--write"), ("--all", "core_checks"), ("--unknown", "core_checks")):
                result = invoke(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(args[0], result.stderr)
            self.assertFalse((folder / "started").exists())
            for flags, level in (((), "0"), (("-E",), "2")):
                result = invoke("core_checks", flags=flags, level=level)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("failed premise", result.stdout)
            self.assertTrue((folder / "started").exists())
            self.assertEqual(report.read_bytes(), b"same output\n")

    @staticmethod
    def job(key):
        # A constant coefficient on one plane has exactly one Fourier mode.
        return key, np.array([[1.0]])

    def test_imported_cold_start_and_cached_read(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "new" / "H_table.npz"
            with patch.object(spectrum, "PAIRS", [(0, 1)]), \
                    patch.object(spectrum, "_job", self.job), \
                    patch("concurrent.futures.ProcessPoolExecutor", side_effect=AssertionError):
                d, c = spectrum.table(path)
            np.testing.assert_array_equal(d, np.zeros((1, 4)))
            np.testing.assert_array_equal(c, np.ones((1, 1, 1)))
            with patch.object(spectrum, "_job", side_effect=AssertionError):
                saved_d, saved_c = spectrum.table(path)
            np.testing.assert_array_equal(saved_d, d)
            np.testing.assert_array_equal(saved_c, c)

    def test_interrupted_write_does_not_publish_a_partial_table(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "H_table.npz"

            def fail(target, **_):
                Path(target).write_bytes(b"unfinished")
                self.assertFalse(path.exists())
                raise OSError("interrupted")

            with patch.object(spectrum, "PAIRS", [(0, 1)]), \
                    patch.object(spectrum, "_job", self.job), \
                    patch.object(spectrum.np, "savez_compressed", fail):
                with self.assertRaisesRegex(OSError, "interrupted"):
                    spectrum.table(path)
            self.assertEqual(list(Path(folder).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
