"""Failure cases for the two historical diagnostics."""

from fractions import Fraction
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import axis_certificate as exact
import frame_bounds as frame
import numpy as np
from flint import ctx


class AxisChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a, cls.b = exact.matrix()
        cls.x, cls.w = exact.vectors()

    def test_strict_bounds(self):
        exact.certify(self.a, self.b, self.x, self.w)
        with patch.object(exact, "LOW", Fraction("4.586e-16")):
            with self.assertRaisesRegex(ValueError, "lower bound"):
                exact.certify(self.a, self.b, self.x, self.w)
        with patch.object(exact, "HIGH", Fraction("4.585e-16")):
            with self.assertRaisesRegex(ValueError, "upper bound"):
                exact.certify(self.a, self.b, self.x, self.w)

    def test_witnesses(self):
        with self.assertRaisesRegex(ValueError, "primal feasibility"):
            exact.certify(self.a, self.b, [(exact.CAP + 1, 0)] + self.x[1:], self.w)
        with self.assertRaisesRegex(ValueError, "upper bound"):
            exact.certify(self.a, self.b, [(0, 0)] * 44, self.w)
        with self.assertRaisesRegex(ValueError, "lower bound"):
            exact.certify(self.a, self.b, self.x, [(0, 0)] * 45)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            exact.certify(self.a, self.b[:-1], self.x, self.w)
        with self.assertRaisesRegex(ValueError, "ragged"):
            exact.certify(self.a[:-1] + [self.a[-1][:-1]], self.b, self.x, self.w)

    def test_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            for name, reader in [("axis-h.xz", exact.matrix), ("axis-xw.tsv", exact.vectors)]:
                original = (exact.ROOT / name).read_bytes()
                (Path(temp) / name).write_bytes(original[:-1])
                with self.subTest(name=name), patch.object(exact, "ROOT", Path(temp)):
                    with self.assertRaisesRegex(ValueError, "bytes"):
                        reader()


class FrameChecks(unittest.TestCase):
    def test_rounding_cell(self):
        # A known positive minimum singular value, independent of the optimizer.
        with ctx.workprec(192):
            a = np.eye(45, 28) * 0.29
            frame.enclose(frame.ball_matrix(a), a, 290)
            with self.assertRaisesRegex(ValueError, "upper edge"):
                frame.enclose(frame.ball_matrix(a), a, 289)
            # An optimistic floating-point proposal cannot certify a false lower edge.
            with self.assertRaisesRegex(ValueError, "lower edge"):
                frame.enclose(frame.ball_matrix(a), a * 2, 291)

    def test_changed_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            d = Path(temp)
            for name in frame.PINS:
                (d / name).parent.mkdir(parents=True, exist_ok=True)
                (d / name).write_bytes(frame.source(name) + b"\n")
                with self.subTest(name=name), patch.object(frame, "SOURCES", d):
                    with self.assertRaisesRegex(ValueError, "Changed source"):
                        frame.source(name)
            (d / "frame-points.tsv").write_bytes(
                (frame.HERE / "frame-points.tsv").read_bytes()[:-1]
            )
            with patch.object(frame, "HERE", d), ctx.workprec(192):
                with self.assertRaisesRegex(ValueError, "archived points"):
                    frame.main()


if __name__ == "__main__":
    unittest.main()
