"""Exact endpoint tests, two scale witnesses, and perturbations of the assumptions."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import tempfile
import unittest

import check as c
import variants as v


class TestScale(unittest.TestCase):
    def test_denominator(self):
        for bad in [(F(0), F(1)), (F(-1), F(1)), (F(3), F(1))]:
            with self.assertRaises(ValueError):
                c.ratios(bad, (1, 2), (3, 4))
        with self.assertRaises(ValueError):
            c.interval("electron mass", 10**11)

    def test_bounds_and_removing_one(self):
        mu, tau = c.scales(F(230), F(3100))
        self.assertLess(mu, 60**4)
        self.assertLess(60**4, 300**3)
        self.assertLess(300**3, tau)
        # Keeping only the first bound, A=1 works. Keeping only the
        # second, A=5^12 works. Neither meets the dropped requirement.
        for root, m_ok, t_ok in ((1, True, False), (5, False, True)):
            m, t = c.CM*root**3, c.CT*root**4
            self.assertEqual((m <= 230, t >= 3100), (m_ok, t_ok))
            self.assertEqual(c.scales(m, t), (root**12, root**12))

    def test_shared_denominator(self):
        for width in (1, 10):
            e, m, t = c.verify(width)["raw_masses_1e_minus_31_kg"]
            rm, rt = c.ratios(e, m, t)
            self.assertLessEqual(rm[1], 230)
            self.assertGreaterEqual(rt[0], 3100)
            self.assertNotEqual(m[1]/rm[1], t[0]/rt[0])  # loose rectangle
            for a, b, d in product(e, m, t):
                self.assertTrue(rm[0] <= b/a <= rm[1])
                self.assertTrue(rt[0] <= d/a <= rt[1])
                for unit in (F(1,10**31), F(1), F(10**9)):
                    self.assertEqual(c.scales(b*unit/(a*unit), d*unit/(a*unit)), c.scales(b/a, d/a))

    def test_separate_scales_and_hidden_factor(self):
        record = c.verify()
        for pair in ("divided", "tabulated"):
            for m, t in product(*record[pair]):
                a, b = c.scales(m, t)
                self.assertGreater(a, 0)
                self.assertLess(a, b)
                self.assertEqual(c.CM**4*a, m**4)
                self.assertEqual(c.CT**3*b, t**3)
                mod = c.heavy_rescaling(m, t)
                self.assertNotEqual(mod["C"], 1)
                self.assertEqual(a, mod["A"]*mod["C"]**4)
                self.assertEqual(b, mod["A"]*mod["C"]**3)

    def test_minimax_and_feasible_scale(self):
        # Independent feasibility check via rational powered inequalities.
        e, m, t = c.verify()["raw_masses_1e_minus_31_kg"]
        for mu, tau, floor in ((F(230), F(3100), F("0.113")),
                               (m[1]/e[0], t[0]/e[0], F("0.22247")),
                               (F("206.7682827"), F("3477.23"), F("0.22250"))):
            lo, hi = c.error_bracket(mu, tau)
            self.assertLess(floor, lo)
            self.assertEqual(hi-lo, F(1, 10**10))
            self.assertGreater((tau*(1-lo))**3*c.CM**4, (mu*(1+lo))**4*c.CT**3)
            witness = (mu*(1+hi)/c.CM)**4
            for obs, coef, n in ((mu, c.CM, 4), (tau, c.CT, 3)):
                self.assertTrue((obs*(1-hi))**n <= coef**n*witness <= (obs*(1+hi))**n)

    def test_distinct_readings_of_the_depth(self):
        report = v.compare()
        self.assertNotEqual(report["direct"], report["book_variant"])
        self.assertNotEqual(report["book_variant"], report["archive_literals"])
        depth, bm, bt = v.parameters()
        self.assertLess(depth[1], v.DEPTH_LITERAL)
        self.assertNotEqual(c.CT, v.TAU_LITERAL)
        self.assertFalse(v.contains(c.interval("muon-electron mass ratio"),
                                    report["book_variant"][0]))
        for missing, i in (((v.ONE, bt), 0), ((bm, v.ONE), 1)):
            # Changing only one of the factors leaves the other mismatch.
            unchanged = v.predict(depth, *missing)[i]
            self.assertEqual(unchanged, report["direct"][i])
            varied = v.predict((F(v.WITNESS),)*2, *missing)[i]
            ref = c.interval(("muon" if i == 0 else "tau")+"-electron mass ratio")
            self.assertFalse(v.contains(ref, varied))

    def test_rejects_changed_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"test.txt"
            path.write_text("2022 CODATA adjustment\n")
            with self.assertRaisesRegex(ValueError, "revision"):
                c.original(path)
            with self.assertRaisesRegex(ValueError, "archived bytes"):
                v.archived(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
