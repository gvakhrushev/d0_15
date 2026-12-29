"""Independent decimal geometry, certificate controls and adversarial subsets."""
from decimal import Decimal, localcontext
import math
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from check import empirical, pinned, source
from exact_grid import (HI, LO, PHI, SCALE, Point, Ratio, closest, envelope, grids,
                        minimum_deletions, point, priority)
from runtime import certify_stored, enclosure, table


class Coverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box, cls.full = grids()
        cls.owner = source()

    def test_all_boundaries_separately(self):
        # Independent coordinates: collect every power of 2 from kappa first.
        with localcontext() as ctx:
            ctx.prec = 85
            phi = (1 + Decimal(5).sqrt())/2
            for subset, target in ((self.box, phi**3/4), (self.full, 8/(3*phi**2))):
                codes = {}
                for group in subset.values():
                    for n, k, c in group:
                        i, odd = n, c
                        while odd % 2 == 0:
                            i += 1
                            odd //= 2
                        codes.setdefault((i, k, odd), set()).add((n, k, c))
                ordered = sorted((Decimal(2)**n * phi**k * c, s) for (n,k,c), s in codes.items())
                self.assertEqual(len(ordered), len(subset))
                for (x, s), (t, group) in zip(ordered, subset.items()):
                    self.assertEqual(s, set(group))
                    self.assertLess(abs(t.decimal()/x - 1), Decimal("1e-60"))
                radii = []
                for (a, _), (b, _) in zip(ordered, ordered[1:]):
                    mid = (a*b).sqrt()
                    if Decimal("0.5") <= mid <= 200000:
                        self.assertLess(abs(mid/a-b/mid), Decimal("1e-80"))
                        self.assertLess(max(1-a/mid, b/mid-1), Decimal("0.03"))
                        radii.append(b/a)
                for x in (Decimal("0.5"), Decimal(200000)):
                    radius = min(max(t/x, x/t) for t, _ in ordered)
                    self.assertLess(radius**2, target)
                worst, summary = envelope(subset)
                self.assertEqual(len(radii), summary["boundaries"])
                self.assertLess(abs(max(radii) - target), Decimal("1e-80"))
                lo, hi, d = worst.bracket()
                self.assertLess(Decimal(lo)/d, target.sqrt())
                self.assertLess(target.sqrt(), Decimal(hi)/d)

    def test_actual_search(self):
        stats = empirical(self.owner)
        self.assertEqual(stats["test_used"], [3])
        self.assertEqual(len(stats["errors"]), 12)
        self.assertLess(max(stats["errors"].values()), 0.009246)
        self.assertGreater(max(stats["errors"].values()), stats["median_relative_error"])

    def test_field(self):
        self.assertEqual(PHI*Point(-1, 1), Point(1))
        for k in range(-16, 17):
            self.assertEqual(point((0,k,1))*point((0,-k,1)), Point(SCALE**2))
            self.assertEqual(point((-3,k,8)), point((0,k,1)))
        for code in ((-17,1,1), (16,17,3), (1,1,4), (1,0,0)):
            with self.assertRaises(ValueError):
                point(code)

    def test_ties_and_aliases(self):
        self.assertEqual(closest([Point(1), Point(4)], Point(2)), (Point(1), Point(4)))
        for x in (LO, HI):
            chosen = closest(list(self.full), x)
            self.assertTrue(chosen)
            for t in chosen:
                self.assertTrue(t*100 < x*103 and x*100 < t*103)
        # 1.0 has distinct descriptions. Penalty precedes the remaining fields.
        aliases = self.full[Point(SCALE)]
        self.assertIn((-3, 0, 8), aliases)
        self.assertIn((-1, 0, 2), aliases)
        self.assertEqual(min(aliases, key=priority), (0, 0, 1))
        self.assertEqual(closest(sorted(self.full), Point(SCALE)), (Point(SCALE),))

    def test_strict_bound(self):
        exact = Ratio(Point(103**2), Point(100**2))
        self.assertFalse(exact.below(103, 100))
        self.assertTrue(exact.below(104, 100))
        with self.assertRaisesRegex(ValueError, "coverage failed"):
            envelope(self.full, (1009245, 1000000))
        with self.assertRaisesRegex(ValueError, "coverage failed"):
            envelope(self.box, (1029085, 1000000))
        with self.assertRaises(ValueError):
            envelope({})

    def test_single_box_hole(self):
        missing = point((-5, 6, 1))
        reduced = {t: s for t, s in self.box.items() if t != missing}
        with self.assertRaisesRegex(ValueError, "coverage failed"):
            envelope(reduced, (105, 100))
        target = Point(561*SCALE)  # thousandths of a MeV
        self.assertTrue(all(t*100000 < target*95 or t*100000 > target*105 for t in reduced))

    def test_minimum_deletions(self):
        for percent, mass, expected in ((3, 155855, (11,13)), (5, 149440, (21,25))):
            witness = minimum_deletions(self.full, percent, mass)
            self.assertEqual((witness["nodes"], witness["codes"]), expected)
            gone = set(witness["removed"])
            reduced = {t: s for t, s in self.full.items() if t not in gone}
            with self.assertRaisesRegex(ValueError, "coverage failed"):
                envelope(reduced, (100+percent, 100))
            target = Point(mass*SCALE)
            self.assertTrue(all(t*100 < target*(100-percent) or
                                t*100 > target*(100+percent) for t in reduced))
            t = min(gone)
            reduced[t] = self.full[t]
            envelope(reduced, (100+percent, 100))

    def test_bad_selector_table(self):
        worst, _ = envelope(self.full)
        basis = list(self.owner.BASIS)
        for broken in (basis[:-1], [basis[1], *basis[1:]]):
            with self.assertRaises(ValueError):
                certify_stored(SimpleNamespace(BASIS=broken), self.full, worst)
        n, k, c, log, cost = basis[0]
        basis[0] = n, k, c, log+0.01, cost
        with self.assertRaisesRegex(ValueError, "misplaced"):
            certify_stored(SimpleNamespace(BASIS=basis), self.full, worst)
        with self.assertRaises(ValueError):
            enclosure(math.nan)
        self.assertEqual(len(table()), 1000)

    def test_hash(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"changed"
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                pinned(path, "0"*64)


if __name__ == "__main__":
    unittest.main(verbosity=2)
