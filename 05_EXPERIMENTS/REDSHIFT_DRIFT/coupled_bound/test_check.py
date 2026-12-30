"""Hostile and independent checks on copies, with no input or repository writes."""

import json
import math
import subprocess
import sys
import unittest
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import direct as d
import frozen as f
import radial as r


class DirectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        m, cls.ref = f.inputs(f.RD, "d0_rd_01")
        cls.csv = f.checked(m["data_local_path"], m["data_sha256"]).decode()
        cls.gbt = d.source_text(m["sources"][0], "ms-emulapj.tex")
        cls.sb = d.source_text(m["sources"][1], "ESPRESSO_DRIFT_3.tex")
        cls.low, cls.high, cls.timing = d.reconcile(cls.csv, cls.gbt, cls.sb)
        cls.primary = cls.low + cls.high[:1]

    def test_bad_csv(self):
        for old, new in [("group,object", "object,object"), ("-8.3", "8.3"),
                         ("1.4e-7", "1.4e-8"), ("792.79463481", "792.79463464"),
                         ("correlated_control", "primary"), ("SB2_pixel", "SB2_likelihood"),
                         ("10.6e-8", "10.6000000000000001e-8")]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                d.reconcile(self.csv.replace(old, new), self.gbt, self.sb)

    def test_bad_source_even_before_comparison(self):
        for old, new in [("3J &", "3I &"), ("~\\msyr", "~\\cmsyr"), ("1.96 ~", "1.95 ~"),
                         ("-3.43", "3.43"), ("59881.31068001", "59881.31068018"),
                         ("0.87 ~", "0.88 ~")]:
            with self.subTest(old=old), self.assertRaises(ValueError):
                d.espresso(self.sb.replace(old, new), self.high[0].days)
        with self.assertRaisesRegex(ValueError, "units or sign"):
            d.darling(self.gbt.replace("30.9(23.4)", "3.1(23.4)"))

    def test_independence(self):
        for rows in (self.low + self.high, self.low + self.low[:1]):
            with self.assertRaisesRegex(ValueError, "dependent"):
                d.fit(rows)
        with self.assertRaisesRegex(ValueError, "A/B"):
            d.pair_control(self.primary, 1)

    def test_time_and_one_tick(self):
        t = self.timing
        self.assertEqual(t["days_1A_3J"], F("792.79463464"))
        self.assertEqual((t["utc_days"]-t["days_1A_3J"])*86400, F("381.567104"))
        self.assertEqual([round(v, 2) for v in t["utc_years"]], [F("0.87"), F("1.96")])
        self.assertNotEqual([round(v, 2) for v in t["printed_sn_years"]], t["quoted_years"])
        result = d.discrete(self.low, self.high, t, self.ref["leg_a_literal_discrete_tick"])
        self.assertEqual(result["binding"], "B0218+357")
        self.assertGreater(result["minimum"], 51023)
        with self.assertRaisesRegex(ValueError, "one tick"):
            d.one_jump(self.high[0], F(10**8))

    def test_step_response(self):
        # Independent least-squares slope, including the fitted intercept.
        times = (F(0), F(1, 2), F(1))
        weights = (F("1e-8"), F(1), F(1))
        mean = sum(w*t for w, t in zip(weights, times))/sum(weights)
        gain = sum(w*(t-mean)*v for w, t, v in zip(weights, times, (0, 1, 1)))
        gain /= sum(w*(t-mean)**2 for w, t in zip(weights, times))
        check = d.response_control(self.low, self.high, self.timing)
        self.assertEqual(check["three_epoch_response"], gain)
        self.assertLess(gain, F("0.00000006"))

    def test_signed_test_and_threshold(self):
        result = d.fit(self.primary)
        flipped = d.fit([replace(p, dv=-p.dv) for p in self.primary])
        self.assertEqual(flipped["p_positive"], result["p_exclude"])
        self.assertTrue(0.001 < result["p_exclude"] < 0.01)
        self.assertAlmostEqual(result["p_positive"] + result["p_exclude"], 1)
        self.assertAlmostEqual(result["lower_years_per_tick"]/1e6, 159.38364033)

    def test_covariance(self):
        tests = d.covariance_controls(self.low, self.high)
        pair = tests["hypothetical_pair"]
        for key in ("A", "sigma", "p_exclude"):
            for method in ("gls", "fixed"):
                self.assertAlmostEqual(pair["0"][method][key], d.fit(self.primary)[key])
        self.assertAlmostEqual(pair["0.5"]["gls"]["A"], -6.3724, places=4)
        self.assertAlmostEqual(tests["fixed_worst_case"]["sigma"], 3.3728251195)
        self.assertEqual(tests["minimax_gbt"], "0738+313_A")
        self.assertAlmostEqual(tests["exploratory_minimax"]["SB2_pixel"]["p_exclude"], 0.00053643035)
        self.assertIsNone(tests["exploratory_minimax"]["SB2_pixel"]["upper_ticks_per_year"])


class RadialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        m, cls.ref = f.inputs(f.RC, "d0_rdec_01")
        src = m["desi_dr2_radial_bao"]
        cls.mean, cls.cov = [f.checked(src[k+"_local_path"], src[k+"_sha256"]).decode()
                             for k in ("mean", "covariance")]
        cls.points = r.radial_points(cls.mean, cls.cov)
        cls.p, cls.q = cls.points[2], cls.points[-1]

    def test_swapped_observables(self):
        rows = self.mean.splitlines()
        rows[-2], rows[-1] = rows[-1], rows[-2]
        with self.assertRaisesRegex(ValueError, "row types"):
            r.radial_points("\n".join(rows), self.cov)
        # Even keeping the tags intact, swapping just the values breaks the input to Lean.
        for old, other, i in [("17.64149464", "21.57563956", 2), ("8.631545674846294", "38.988973961958784", 5)]:
            corrupted = self.mean.replace(old, "SWAP").replace(other, old).replace("SWAP", other)
            points = r.radial_points(corrupted, self.cov)
            self.assertNotEqual(points[i], self.points[i])
            with self.assertRaisesRegex(ValueError, "parameters"):
                r.lean_inputs(points[2], points[5])

    def test_covariance_checks(self):
        for edits in ({(3, 4): "0"}, {(3, 3): "0"}, {(5, 6): "99", (6, 5): "99"},
                      {(6, 11): "1e-20", (11, 6): "1e-20"}):
            matrix = [line.split() for line in self.cov.splitlines()]
            for (i, j), value in edits.items():
                matrix[i][j] = value
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                r.radial_points(self.mean, "\n".join(" ".join(row) for row in matrix))
        with self.assertRaisesRegex(ValueError, "dimension"):
            r.radial_points(self.mean, self.cov.strip().rsplit("\n", 1)[0])

    def test_marginal_not_conditional(self):
        c = [list(map(F, line.split())) for line in self.cov.splitlines()]
        conditional = c[6][6] - c[5][6]**2/c[5][5]
        changed = replace(self.p, var=(1+self.p.z)**2*conditional)
        self.assertLess(changed.var, self.p.var)
        with self.assertRaisesRegex(ValueError, "parameters"):
            r.lean_inputs(changed, self.q)

    def test_same_gls_in_untransformed_units(self):
        h = [1/(1+p.z) for p in self.points]
        y = [p.mean*k for p, k in zip(self.points, h)]
        w = [1/(p.var*k*k) for p, k in zip(self.points, h)]
        c = sum(t*k*v for t, k, v in zip(w, h, y))/sum(t*k*k for t, k in zip(w, h))
        q = sum(t*(v-c*k)**2 for t, k, v in zip(w, h, y))
        fit = r.compare_fits(self.points, self.ref)
        self.assertEqual(float(q), fit["joint"]["chi2"])
        self.assertEqual(fit["joint"]["dof"], 5)
        self.assertEqual(r.coverage()["df"], 6)
        self.assertAlmostEqual(r.coverage()["tail"], 0.00034145459689)

    def test_loosened_region(self):
        controls = r.adverse(self.p, self.q)
        self.assertEqual(controls[1]["gap"], F(1, 405))
        u, v = F("-2.1"), F("1.42")
        q = u**2/self.p.var + v**2/self.q.var
        x, y = self.p.mean + u, self.q.mean + v
        self.assertTrue(46 < q < 49)
        self.assertTrue(x < r.SLOPE*y and 1/y-1/x < r.GAP)

    def test_active_set_for_constant(self):
        y = self.q
        def half_derivative(s, k):
            return sum(min(s-p.mean, 0)/p.var for p in self.points[:-1]) + (s-y.mean*k)/(y.var*k*k)
        lo, hi = F("32.84"), F("32.85")
        least, most = F("1.09504471475"), F("1.09504471476")
        # Derivative decreases with k in this box because y.mean*k < s.
        self.assertLess(y.mean*most, lo)
        self.assertLess(half_derivative(lo, least), 0)
        self.assertGreater(half_derivative(hi, most), 0)
        self.assertTrue(hi/least < self.points[4].mean < lo)
        self.assertLess(hi, min(p.mean for p in self.points[:4]))

    def test_critical_radius_and_rulers(self):
        sharp = r.sharp_limits(self.points)
        # Exact tangent, all other coordinates at their centres.
        t = (self.p.mean-r.SLOPE*self.q.mean)/(self.p.var+r.SLOPE**2*self.q.var)
        u, v = -t*self.p.var, t*r.SLOPE*self.q.var
        self.assertEqual(self.p.mean+u, r.SLOPE*(self.q.mean+v))
        self.assertEqual(u*u/self.p.var + v*v/self.q.var, sharp["critical_Q_ratio"])
        self.assertGreater(sharp["critical_Q_ratio"], 25)
        witness = sharp["all_six"]["scale_for_constant"]["witness"]
        rulers = [1/x for x in witness]
        self.assertEqual({x*scale for x, scale in zip(witness, rulers)}, {1})
        self.assertGreater(max(rulers)/min(rulers), F("1.095"))
        pair = sharp["pair"]["scale_for_constant"]["witness"]
        self.assertLess(max(pair)/min(pair), F("1.094"))
        with self.assertRaisesRegex(ValueError, "straddling"):
            r.thresholds([self.p], self.q, {"gap": ("0.0025", "0.0028")})


class ExecutionTests(unittest.TestCase):
    def test_pins_duplicate_keys_and_tails(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            f.checked(f.LEAN, "0"*64)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            json.loads('{"alpha":1,"alpha":0.001}', object_pairs_hook=f.unique)
        self.assertEqual(f.chi_tail(2, 2), math.exp(-1))
        self.assertEqual(f.chi_tail(2, 1), math.erfc(1))

    def test_optimized_interpreters(self):
        for mode in ("-O", "-OO"):
            proc = subprocess.run([sys.executable, "-I", "-B", mode, str(HERE/"check.py"), "--json"],
                                  capture_output=True, text=True, timeout=20)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("without -O", proc.stderr)
            self.assertEqual(proc.stdout, "")


if __name__ == "__main__":
    unittest.main()
