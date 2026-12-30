"""Negative and independent checks for the CORE13 sensitivity result."""

import copy
from fractions import Fraction as F
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from flint import arb, arb_mat, ctx

import passport as p
from cells import Cells, bounds, multiplicities, real, rho_interval, sensitivity, switches
from check import check_witness, unique
from circles import Atlas, circle, inside, joint, trial_bounds


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = ctx.workprec(192)
        cls.context.__enter__()
        cls.addClassCleanup(cls.context.__exit__, None, None, None)
        cls.owner, cls.grid, cls.table = p.inputs()
        cls.cells = Cells(cls.grid, cls.owner, cls.table)
        cls.atlas = Atlas(cls.cells)
        cls.edges, cls.switches = switches(cls.cells)
        cls.cases, cls.answers = p.trials(cls.owner, cls.table)
        cls.precise = [trial_bounds(cls.atlas, ch, ans) for ch, ans in zip(cls.cases, cls.answers)]

    def test_reading_units_duplicates_labels_and_eligibility(self):
        stream = p.pinned(p.DATA).decode()
        row, = [s for s in stream.splitlines() if s[:8].strip() == "5"]
        self.assertEqual(self.table, p.mass_table("\n".join(reversed(stream.splitlines()))))
        for malformed in [stream+"\n"+row, stream.replace(row, ""), stream.replace(row, row[:61]+"+7.0E-03"+row[69:])]:
            with self.assertRaises(ValueError):
                p.mass_table(malformed)
        for change in [{1: "4.629999"}, {5: "4190.01"}, {12: "0.1"}]:
            with self.assertRaises((ValueError, KeyError)):
                p.PerturbedTable(self.table, change, False)
        with patch.dict(p.PINS, {p.OWNER: "0"*64}), self.assertRaisesRegex(ValueError, "SHA-256"):
            p.inputs()

    def test_no_silent_rejection(self):
        with patch.object(self.owner, "parse_mcd", return_value=[]), self.assertRaises(AssertionError):
            p.replay(self.owner, self.table)

    def test_witness_tampering(self):
        good = json.loads((HERE/"witness.json").read_text(), object_pairs_hook=unique)
        check_witness(good, self.cases, self.answers, self.precise)
        for key, val in (("d", "4.70"), ("pair", [16, 2]), ("radii", ["7", "2", "5"]),
                         ("u", "1.10"), ("v", "0.5"), ("passed", True)):
            bad = copy.deepcopy(good)
            bad["cases"][3][key] = val
            with self.subTest(key=key), self.assertRaises(ValueError):
                check_witness(bad, self.cases, self.answers, self.precise)
        with self.assertRaises(ValueError):
            json.loads('{"d":4.70, "d":4.65}', object_pairs_hook=unique)

    def test_independent_matrix_solve(self):
        for change, (radii, u, v) in zip(self.cases, self.precise):
            nodes = self.atlas.points(change)
            for i, ids in enumerate(p.GROUPS.values()):
                points = [nodes[k] for k in ids]
                a = arb_mat([[2*x, 2*y, 1] for x, y in points])
                t = arb_mat([[x*x+y*y] for x, y in points])
                b = a.transpose()
                h = (b*a).solve(b*t)
                self.assertTrue((h[0, 0]**2+h[1, 0]**2+h[2, 0]).sqrt().overlaps(radii[i]))
                self.assertTrue((b*a).det().overlaps(circle(points)[1]))
                self.assertTrue(circle(list(reversed(points)))[0].overlaps(radii[i]))

    def test_rank_and_strict_decisions(self):
        with self.assertRaisesRegex(ValueError, "constant"):
            circle([(2, arb(i)) for i in range(4)])
        self.assertIsNone(circle([(i, arb(3*i+2)) for i in range(4)]))
        for x in ("0.5", "1.5", "0.4999", "1.5001"):
            self.assertFalse(inside(real(x)))
        self.assertTrue(inside(real("0.500000000000001")))
        self.assertFalse(inside(real("0.49").union(real("0.51"))))

    def test_grid_complete(self):
        repeated = multiplicities(self.cells)
        self.assertEqual(sum(map(len, repeated.values())), 6)
        self.assertEqual(self.cells.choose([4353]), (4, -4, 2))
        for terms in itertools.chain.from_iterable(repeated.values()):
            self.assertEqual(len(set(map(self.grid.point, terms))), 1)
        with patch.object(self.owner, "BASIS", self.owner.BASIS[:-1]):
            with self.assertRaisesRegex(ValueError, "complexity"):
                Cells(self.grid, self.owner, self.table)

    def test_switches_and_ties(self):
        for index, (lo, hi), tie, lr in zip((5, 5, 1, 1), self.switches["masses"],
                                            self.switches["ties"], [(0, 16), (16, 0), (11, 7), (7, 9)]):
            m, err = self.table[index]
            self.assertTrue(m-err < F(lo) < F(hi) < m+err)
            actual = [abs(self.cells.choose(self.cells.indices(F(s)))[0]) for s in (lo, hi)]
            self.assertEqual(tuple(actual), lr)
            self.assertEqual(abs(tie["winner"][0]), 0 if index == 5 else 7)
            self.assertEqual(min(tie["left"]+tie["right"], key=self.grid.priority), tie["winner"])

    def test_observable_serialization(self):
        collisions = p.serialization(self.owner, self.table, self.cells)
        for row in collisions:
            m, n = map(F, row["b_mev"])
            self.assertLess(m, n)
            self.assertEqual(float(m/1000).hex(), float(n/1000).hex())
            self.assertEqual(set(row["exact_b"]), {0, 16})
            self.assertEqual(row["passed"], row["actual_b"] == 0)
        info = p.machine_controls(self.owner)
        for a, b in info["gev_transitions"]:
            self.assertEqual(math.nextafter(a, math.inf), b)
            self.assertNotEqual(abs(p.selector(self.owner, a)[0]), abs(p.selector(self.owner, b)[0]))

    def test_outer_bounds_and_mixed_cell(self):
        report = joint(self.atlas)
        self.assertEqual(len(report["singles"]), 12)
        self.assertEqual(len(report["v"]), 12)
        self.assertTrue(float(report["mixed"]["two_varying"][1]) < .5
                        < float(report["mixed"]["shifted_at_4184"][0]))
        self.assertEqual(len(self.atlas.boxes()[11]), 9)
        for pid, (m, e) in self.table.items():
            for sample in (m-e, m, m+e):
                x, y = self.atlas.node(pid, sample)
                self.assertTrue(self.atlas.boxes()[p.IDS.index(pid)+1][x].overlaps(y))

    def test_distance_and_correlation(self):
        ans = sensitivity(self.edges)
        self.assertLess(F(ans["linf"][1]), F("0.686201790"))
        self.assertGreater(F(ans["linf"][0]), F("0.686201789"))
        a, h, t, w = self.edges
        self.assertTrue(h < t < w)  # Equal signed or opposite standardized shifts cannot enter a losing cell.
        for x, y in ((h, -t), (a, -t), (a, w), (h, w)):
            for rho in rho_interval(x, y):
                self.assertTrue((x*x-2*rho*x*y+y*y).overlaps(1-rho*rho))
        # A single unit-disk witness cannot establish the whole reachable band.
        rho = F("-0.9")
        def energy(x, y):
            return (x*x-2*rho*x*y+y*y)/(1-rho*rho)
        self.assertGreater(energy(F(1, 7), F(-5, 7)), 1)
        x, y = F("0.35"), F("-0.69")
        self.assertTrue(a < real(x) < h and real(y) < -t and energy(x, y) < 1)

    def test_outward_rounding_and_optimisation(self):
        for x in [real(0), real("-0.57"), arb(2).sqrt(), real("3.5").union(real("5.8"))]:
            lo, hi = bounds(x)
            self.assertTrue(real(lo) < x < real(hi))
        for mode in ("-O", "-OO"):
            trial = subprocess.run([sys.executable, "-I", "-B", mode, str(HERE/"check.py")],
                                   capture_output=True, text=True, timeout=20)
            self.assertNotEqual(trial.returncode, 0)
            self.assertIn("without -O", trial.stderr)
            self.assertEqual(trial.stdout, "")


if __name__ == "__main__":
    unittest.main()
