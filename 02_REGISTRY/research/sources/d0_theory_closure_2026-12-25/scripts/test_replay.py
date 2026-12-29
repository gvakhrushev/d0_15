"""Fast regression controls for the December script runner and its table cache."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import lattice_spectrum as spectrum
from run import HERE, same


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

    def test_nonfinite_values_in_either_input(self):
        for token in ("1e999", "-1e999", "NaN", "inf", "-Infinity"):
            x = "x=" + token
            for left, right in ((x, "x=1"), ("x=1", x), (x, x)):
                with self.subTest(left=left, right=right):
                    self.assertIsNotNone(same(left, right))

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
