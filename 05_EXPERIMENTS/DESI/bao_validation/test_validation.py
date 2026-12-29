"""Run directly with the two cached GCcomb tables. No downloads or source writes."""
import json
import math
from pathlib import Path
import tempfile
import unittest

import numpy as np

from bao_fit import Basis, HIGH, LOW, MODELS, OMEGA, REST, RUNS, Training, compute, evaluate
from bao_inputs import HERE, MANIFEST, ORDER, REDSHIFT, ROOT, Z, indexed, load, pinned
from check import compare_reference, report
from range_check import check_range


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        cls.result = report(cls.data)

    def test_evidence(self):
        self.assertEqual(self.result["range_checks"]["profiles"], 30)
        self.assertLess(self.result["max_reference_difference"], 2e-8)
        self.assertEqual(self.result["step_H"]["decision"], "REJECT_DIRECT_PHYSICAL_STEP_H")
        for name, wins in (("fixed", 6), ("free", 6), ("fixed_omit", 5), ("free_omit", 3)):
            case = self.result["runs"][name]
            self.assertEqual(case["wins"], wins)
            self.assertAlmostEqual(case["delta_held"], math.fsum(case["by_block"].values()), places=11)
            self.assertEqual(set(case["by_block"]), set(map(str, RUNS[name][0])))
        for mode in ("fixed", "free"):
            for model in MODELS:
                full = self.result["runs"][mode][model]
                reduced = self.result["runs"][mode + "_omit"][model]
                for key in ("omega_m", "scale", "training_score"):
                    self.assertEqual(reduced[key], full["folds"]["0.706"][key])
                self.assertEqual(full["folds"]["2.33"]["rows"], ["DH_over_rs", "DM_over_rs"])
        influence = self.result["influence"]["free"]
        self.assertAlmostEqual(influence["subtract_only"], -2.05590507, places=7)
        self.assertAlmostEqual(influence["refitted"], -0.46776652, places=7)

    def test_precision(self):
        other = report(self.data, order=128)
        for mode in RUNS:
            for model in MODELS:
                a = self.result["runs"][mode][model]
                b = other["runs"][mode][model]
                for key in ("omega_m", "scale", "training_score", "total"):
                    self.assertAlmostEqual(a[key], b[key], delta=1e-9)
                for z, f in a["folds"].items():
                    g = b["folds"][z]
                    for key in ("omega_m", "scale", "training_score", "held_score"):
                        self.assertAlmostEqual(f[key], g[key], delta=1e-9)
                    np.testing.assert_allclose(f["residuals"], g["residuals"], rtol=0, atol=1e-10)
        with self.assertRaises(ValueError):
            report(self.data, order=4)

        for mode, checks in self.result["deletion_checks"].items():
            repeated = other["deletion_checks"][mode]
            for n, layer in checks["evaluated"].items():
                for a, b in zip(layer, repeated["evaluated"][n]):
                    self.assertEqual(a["omitted"], b["omitted"])
                    self.assertAlmostEqual(a["delta"], b["delta"], delta=1e-9)

    def test_minimum_deletions(self):
        expected = {
            "free": {(0.706, 0.934): 3.819769057, (0.706, 1.321): 0.109412018,
                     (0.706, 2.33): 0.133574480},
            "fixed": {(0.706, 0.934, 2.33): 0.503159470},
        }
        for mode, cases in expected.items():
            result = self.result["deletion_checks"][mode]
            self.assertEqual(result["minimum"], len(next(iter(cases))))
            self.assertEqual({tuple(x["omitted"]) for x in result["reversals"]}, set(cases))
            for n, layer in result["evaluated"].items():
                self.assertEqual(len(layer), math.comb(len(Z), int(n)))
                self.assertEqual(len({tuple(row["omitted"]) for row in layer}), len(layer))
                for row in layer:
                    key = tuple(row["omitted"])
                    if key in cases:
                        self.assertAlmostEqual(row["delta"], cases[key], delta=1e-8)
                    else:
                        self.assertLess(row["delta"], 0)
                    if key == (0.706,):
                        self.assertAlmostEqual(row["delta"], self.result["influence"][mode]["refitted"])

    def test_tampered_source(self):
        manifest = json.loads(pinned(MANIFEST))
        with tempfile.TemporaryDirectory() as d:
            for key in ("mean", "covariance"):
                path = ROOT / manifest[key + "_local_path"]
                target = Path(d) / path.name
                target.write_bytes(path.read_bytes() + b"\n")
                with self.assertRaisesRegex(ValueError, "SHA-256"):
                    load(d)
                target.write_bytes(path.read_bytes())
            np.testing.assert_array_equal(load(d).y, self.data.y)
            target.unlink()
            with self.assertRaises(FileNotFoundError):
                load(d)

    def test_reference_failures(self):
        raw = pinned(HERE / "reference.csv")
        for changed in (raw.replace("29.933960725178", "nan"), raw.replace("29.933960725178", "28"),
                        raw + raw.splitlines()[1] + "\n", "\n".join(raw.splitlines()[:-1])):
            with self.assertRaises(ValueError):
                compare_reference(self.result["runs"], changed)

    def test_order(self):
        # A general shuffle of all coordinates and a within-block exchange.
        for perm in (np.random.default_rng(706).permutation(13), np.array([*range(11), 12, 11])):
            labels = tuple(ORDER[i] for i in perm)
            aligned = indexed(labels, self.data.y[perm], self.data.cov[np.ix_(perm, perm)],
                              reference=self.data)
            self.assertEqual(compute(aligned, 96), self.result["runs"])
            with self.assertRaisesRegex(ValueError, "covariance"):
                indexed(labels, self.data.y[perm], self.data.cov, reference=self.data)
        with self.assertRaisesRegex(ValueError, "labels"):
            indexed(ORDER[:-1] + ORDER[:1], self.data.y, self.data.cov)

    def test_covariance(self):
        for i, j, x, reason in [(0, 1, 1e-20, "cross-block"), (0, 0, 0, "positive definite"),
                                (0, 0, -1.0, "positive definite"), (0, 0, np.inf, "invalid")]:
            c = self.data.cov.copy()
            c[i, j] = c[j, i] = x
            with self.assertRaisesRegex(ValueError, reason):
                indexed(ORDER, self.data.y, c)
        c = self.data.cov.copy()
        c[2, 1] *= 0.999
        with self.assertRaisesRegex(ValueError, "invalid"):
            indexed(ORDER, self.data.y, c)
        y = self.data.y.copy()
        y[0] = np.nan
        with self.assertRaisesRegex(ValueError, "answer"):
            indexed(ORDER, y, self.data.cov)

    def test_no_leakage(self):
        for z in Z:
            y = self.data.y.copy()
            y[REDSHIFT == z] += 1e9
            changed = indexed(ORDER, y, self.data.cov, reference=self.data)
            for model in MODELS:
                basis = Basis(model, 96)
                for free in (False, True):
                    before = evaluate(self.data, basis, Z, free, z)
                    after = evaluate(changed, basis, Z, free, z)
                    for key in ("omega_m", "scale", "training_score", "predictions"):
                        self.assertEqual(before[key], after[key])
                    self.assertGreater(after["held_score"], before["held_score"] + 1e15)
                    if z == 0.706:
                        for other in REST:
                            self.assertEqual(evaluate(self.data, basis, REST, free, other),
                                             evaluate(changed, basis, REST, free, other))

    def test_fixed_deletion_identity(self):
        # Independent one-parameter deletion formula using the raw covariance.
        for model in MODELS:
            v = Basis(model, 96)(OMEGA)[0]
            precision_v = np.linalg.solve(self.data.cov, v)
            alpha = v @ precision_v
            full = self.result["runs"]["fixed"][model]
            for z in Z:
                ids, y, c = self.data.select((z,))
                r = y - full["scale"] * v[ids]
                correction = (r @ precision_v[ids]) / (alpha - v[ids] @ precision_v[ids])
                held = r + v[ids] * correction
                loss = held @ np.linalg.solve(c, held)
                self.assertAlmostEqual(loss, full["folds"][str(z)]["held_score"], delta=2e-10)

    def test_boundary_and_missed_minimum(self):
        basis = Basis("windows", 96)
        for omega in (LOW, HIGH):
            synthetic = indexed(ORDER, 29 * basis(omega)[0], self.data.cov)
            fitted = Training(synthetic.select(Z), basis).solve(True)
            self.assertAlmostEqual(fitted.omega_m, omega, places=11)
            self.assertAlmostEqual(fitted.scale, 29, places=10)
        train = Training(self.data.select(REST), basis)
        wrong = train.profile(0.12)[0]
        with self.assertRaisesRegex(ValueError, "improves"):
            check_range(train, wrong)


if __name__ == "__main__":
    unittest.main(verbosity=2)
