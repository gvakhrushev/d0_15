"""Boundary cases and rejection controls, with explicit exceptions even under -OO."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import check


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = check.evaluate()

    def test_units_and_inverse(self):
        for key, column, wrong in (("G", "unit", "cm^3 g^-1 s^-2"), ("me", "unit", "g"),
                                   ("me", "value", "9.1093837139e-28"), ("G", "value", "6.67430"),
                                   ("alpha", "value", "137.035999177"),
                                   ("inverse_alpha", "value", "7.2973525643e-3"),
                                   ("G", "standard_uncertainty", "0"), ("h", "standard_uncertainty", "1e-40")):
            rows = check.table("codata.csv")
            next(r for r in rows if r["quantity"] == key and r["edition"] == "2022")[column] = wrong
            with self.subTest(key=key, column=column), self.assertRaises(ValueError):
                check.codata(rows)

    def test_edition_change(self):
        d = self.report["CODATA"]
        a, b = d["2018"], d["2022"]
        self.assertEqual(a["G"]["reference"], b["G"]["reference"])
        self.assertNotEqual(a["G"]["value"], b["G"]["value"])
        # G varies exactly as me⁻². The electron-only sensitivity is far too small.
        with localcontext() as ctx:
            ctx.prec = 60
            self.assertLess(abs(a["G"]["value"]/b["G"]["value"] -
                                (D("9.1093837139")/D("9.1093837015"))**2), D("1e-57"))
        self.assertEqual(a["inverse_alpha"]["value"], b["inverse_alpha"]["value"])
        for ed, goal in zip((a, b), ("3.19", "-1.24")):
            self.assertEqual(round(ed["inverse_alpha"]["reference_units"], 2), D(goal))
            self.assertLess(ed["inverse_alpha"]["relative"]*ed["alpha"]["relative"], 0)
            self.assertLess(ed["G"]["electron_only_range"][1],
                            ed["G"]["reference"] - 28*ed["G"]["standard_uncertainty"])
        rows = check.table("codata.csv")
        rows[0]["edition"] = "2022"
        with self.assertRaises(ValueError):
            check.codata(rows)
        with self.assertRaises(ValueError):
            check.codata(check.table("codata.csv")[:-1])

    def test_bracket_is_the_intersection(self):
        a, b = D("137.035999084"), D("137.035999177")
        for i in range(-100, 201):
            x = a + D(i)*(b-a)/100
            both = check.reaches(x, a) and check.reaches(x, b)
            self.assertEqual(both, a < x < b)
        q = F(137035999084, 10**9) + F(93, 10**9)*F(1, 7)
        self.assertTrue(all(abs(F(c)-q) < F(check.REACH) for c in (a, b)))

    def test_future_strict_decimal_edges(self):
        with localcontext() as ctx:
            ctx.prec = 95
            for sign in (-1, 1):
                bound = check.CENTRE + sign*check.REACH
                for move in (-1, 0, 1):
                    x = bound + sign*move*D("1e-75")
                    self.assertEqual(check.future(str(x)), move < 0)
        # The rounded, published centre matters at the high edge.
        self.assertTrue(check.future("137.03599924399"))
        full = self.report["CODATA"]["2022"]["inverse_alpha"]["value"]
        self.assertFalse(check.reaches(D("137.03599924399"), full))
        self.assertIsNone(self.report["band"]["next_edition"])

    def test_cli_and_invalid_values(self):
        for value in ("0.00729735", "NaN", "Infinity", "-Infinity", "-1", "not-a-number"):
            with self.assertRaises(ValueError):
                check.future(value)
        for value, code in (("137.035999058", 1), ("137.035999059", 0),
                            ("137.035999244", 1), ("NaN", 2), ("0.00729735", 2)):
            result = subprocess.run([sys.executable, "-B", str(check.HERE/"check.py"),
                                     "--future-inverse-alpha", value], capture_output=True)
            self.assertEqual(result.returncode, code, result.stdout+result.stderr)

    def test_ordering_is_not_exchangeable(self):
        nf = self.report["NuFIT"]
        self.assertEqual(len(nf), 8)
        for name, t in nf.items():
            self.assertTrue(all(v["inside_three"] for v in t.values()))
            self.assertEqual(sum(v["inside_one"] for v in t.values()), 2 if name.endswith("NO") else 3)
        a = nf["6.0 IC19 without SK NO"]["s13"]
        self.assertEqual(a["one_sigma"], [D("0.02137"), D("0.02249")])
        self.assertGreater(a["signed_side_widths"], 1)
        self.assertLess((a["value"]-a["center"])/D("0.0007"), 1)  # old project tolerance
        b = nf["6.1 IC24 with SK NO"]["s23"]
        self.assertGreater(b["signed_side_widths"], 5)
        self.assertTrue(b["inside_three"])  # no Gaussian extrapolation across octants
        self.assertIsNone(self.report["joint_significance"])

    def test_invalid_fit_inputs(self):
        for key, value in (("cut", "2026-09"), ("ordering", "IO"), ("atmosphere", "IC23_without_SK"),
                           ("observable", "theta12"), ("best", "33.68"), ("minus", "-0.01"),
                           ("plus", "0"), ("high_3sigma", "0.305"), ("low_3sigma", "NaN")):
            rows = check.table("nufit.csv")
            rows[0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                check.nufit(rows, self.report["predicted"])
        with self.assertRaises(ValueError):
            check.nufit(check.table("nufit.csv")[:-1], self.report["predicted"])

    def test_signed_marginal_and_juno(self):
        rows = check.table("juno.csv")
        x = self.report["predicted"]["s12"]
        results = self.report["JUNO"]
        for r, goal in zip(rows, ("-0.43", "0.29")):
            rec = results[r["preprint"]]
            self.assertEqual(round(rec["signed_side_widths"], 2), D(goal))
            for endpoint in rec["one_sigma"]:
                self.assertTrue(check.marginal(endpoint, r)["inside_one"])
        rows[0]["ordering"] = "IO"
        with self.assertRaises(ValueError):
            check.juno(rows, dict(s12=x))

    def test_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"nufit.csv"
            source = check.HERE/p.name
            p.write_bytes(source.read_bytes().replace(b"0.02195", b"0.02196"))
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                check.pinned(p, check.SOURCE_HASHES[source])


if __name__ == "__main__":
    unittest.main(verbosity=2)
