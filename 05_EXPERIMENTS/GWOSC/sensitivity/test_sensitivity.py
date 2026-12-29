"""Run with Python 3.9+ and no dependencies. Only LiveCatalog uses the external cache."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from fractions import Fraction as F
import hashlib
import io
from itertools import combinations, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from bounds import Bounds, PRIMARY, CONTROLS, UNIT, SQUARE
import bounds
import check

AUDIT = check.ROOT / "02_REGISTRY/audit_2026_12_29/inputs"
DATA = check.ROOT / json.loads(check.MANIFEST.read_bytes())["local_path"]
CLI = Path(check.__file__).resolve()


def fixture(index=1, **changes):
    name = f"GW{index:06d}"
    row = {
        "commonName": name, "version": 1, "catalog.shortName": "demo",
        "mass_1_source": 8, "mass_2_source": 3, "final_mass_source": 10,
        "total_mass_source": 12, "chi_eff": 0, "far": 0, "p_astro": None,
        "far_unit": "1/yr", "chi_eff_unit": "", "p_astro_unit": "",
        **{k + "_source_unit": "M_sun" for k in ("mass_1", "mass_2", "total_mass", "final_mass")},
    }
    return {name + "-v1": {**row, **changes}}


def invoke(*args):
    return subprocess.run([sys.executable, "-BOO", str(CLI), *args],
                          capture_output=True, text=True, check=False)


class InputTests(unittest.TestCase):
    def test_protocol_and_negative_losses(self):
        entries = {
            **fixture(1, total_mass_source=None, mass_2_source=2),
            **fixture(2, final_mass_source=None), **fixture(3, chi_eff=None),
            **fixture(4, far=None), **fixture(5, far=None, p_astro=0),
            **fixture(6, final_mass_source=12), **fixture(7, total_mass_source=9),
        }
        rows, excluded = check.select(entries)
        self.assertEqual(excluded, dict(missing_mass=1, missing_spin=1, missing_p_astro_and_far=1))
        self.assertEqual(len(rows), 4)
        _, scores = check.score(rows)
        self.assertEqual(set(scores), {"GW000005-v1", "GW000006-v1", "GW000007-v1"})
        self.assertEqual(rows[2].observations(), {"A": F(-1, 11), "B": F(0)})
        self.assertEqual(rows[3].observations(), {"A": F(1, 11), "B": F(-1, 9)})
        with self.assertRaises(ValueError):
            check.score(check.select(fixture(total_mass_source=None))[0])

    def test_bad_fields_even_without_digest_gate(self):
        for field, value in [
            ("version", 2), ("commonName", "GW099999"), ("mass_1_source", 0),
            ("mass_2_source", True), ("chi_eff", F(11, 10)), ("far", -1),
            ("p_astro", F(3, 2)), ("chi_eff_unit", "kg"), ("mass_1_source_unit", "kg"),
            ("total_mass_source_unit", "kg"), ("final_mass_source_unit", "kg"),
            ("total_mass_source", float("nan")), ("chi_eff", float("inf")),
        ]:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                check.select(fixture(**{field: value}))
        row = fixture()["GW000001-v1"]
        with self.assertRaises(ValueError):
            check.select({**fixture(), "GW000001-v2": dict(row, version=2)})
        for bad in ('{"a": 1, "a": 2}', 'NaN', 'Infinity', '-Infinity'):
            with self.assertRaises(ValueError):
                check.decode(bad)
        self.assertEqual(check.decode("1.20e-1"), F(3, 25))

    def test_false_identity_and_repeat_in_published_selection(self):
        row = "GW000001-v1,GW000001,demo,8,3,10,0\n"
        columns = "event_id,event_name,catalog,m1_source,m2_source,final_mass_source,chi_eff\n"
        selected, _ = check.select(fixture())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "selected.csv"
            path.write_text(columns + row)
            check.match_selected(selected, path)
            for data in (row + row, row.replace("-v1", "-v2"), row.replace("demo", "other")):
                path.write_text(columns + data)
                with self.assertRaises(ValueError):
                    check.match_selected(selected, path)

    def test_missing_and_changed_file_never_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "different.json"
            for code, token in [(2, "MISSING_DATA"), (3, "INPUT_MISMATCH")]:
                result = invoke("--check", "--catalog", str(path))
                self.assertEqual(result.returncode, code)
                self.assertIn(token, result.stderr)
                self.assertEqual(result.stdout, "")
                path.write_bytes(b'{"events": {}}')

    def test_bad_result_is_distinct_from_bad_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reference.json"
            actual = json.loads(check.REFERENCE.read_bytes())
            for replaced in (False, True):
                bad = json.loads(check.REFERENCE.read_bytes())
                if replaced:
                    bad["switches"]["2/3"]["replace_A"]["minimum"] = True  # True == 1 in Python
                else:
                    bad["switches"]["1/2"]["drop_B"]["minimum"] += 1
                path.write_text(json.dumps(bad))
                with patch.object(check, "REFERENCE", path), patch.object(check, "read_catalog"), \
                        patch.object(check, "compute", return_value=(actual, {})), \
                        redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                    self.assertEqual(check.main(["--check"]), 4)
                self.assertIn("RESULT_MISMATCH", err.getvalue())
                self.assertEqual(out.getvalue(), "")


class ArithmeticTests(unittest.TestCase):
    def test_domain_and_rounding(self):
        self.assertEqual(bounds.root(F(1, 4)), (UNIT // 2, UNIT // 2))
        lo, hi = bounds.root(F(5))
        self.assertLess(lo**2, 5 * SQUARE)
        self.assertGreater(hi**2, 5 * SQUARE)
        self.assertEqual(hi, lo + 1)
        predictions = bounds.predictions(30, 3, 0)
        self.assertIsNone(predictions[PRIMARY])
        self.assertIsNotNone(predictions["0"])
        self.assertEqual(len(set(bounds.predictions(3, 3, 0).values())), 1)
        self.assertEqual(bounds.squared_error(Bounds(-2, 3), F(0)), (0, 9))
        self.assertEqual(bounds.rmse([Bounds(SQUARE // 16, SQUARE // 16)]), "0.250000000000")
        with self.assertRaises(ArithmeticError):
            bounds.rmse([Bounds(0, SQUARE)])

    def test_all_subsets_without_sorting_or_gain_formula(self):
        # Enumerate the actual sums, including the empty set. Omit ties at a
        # smaller cardinality because the claim requires strict signs.
        counts = {1: 0, 2: 0, 3: 0}
        for a in product((-5, -2, 1, 4), repeat=4):
            if sum(a) <= 0:
                continue
            for b in ((0, 0, 0, 0), (-4, 1, -2, -1), (2, -5, 3, -3)):
                def after(chosen):
                    return sum(b[i] if i in chosen else a[i] for i in range(4))

                minima = [min(after(s) for s in combinations(range(4), m)) for m in range(5)]
                m = next((j for j, value in enumerate(minima) if value < 0), None)
                if m is None or min(minima[:m]) == 0:
                    continue
                start, end = ({i: Bounds(v, v) for i, v in enumerate(x)} for x in (a, b))
                ids, prior, crossed = bounds.minimum(start, end)
                self.assertEqual(len(set(ids)), m)
                self.assertEqual(prior, min(minima[:m]))
                self.assertEqual(-crossed, after(ids))
                self.assertLess(after(ids), 0)
                counts[m] += 1
        self.assertEqual(counts, {1: 193, 2: 52, 3: 6})

    def test_unresolved_or_tied_is_not_a_strict_reversal(self):
        zeros = {0: Bounds(0, 0), 1: Bounds(0, 0)}
        with self.assertRaises(ArithmeticError):
            bounds.sign(zeros)
        with self.assertRaises(ArithmeticError):
            bounds.minimum({0: Bounds(2, 2)}, {1: Bounds(-2, -2)})
        # A singleton could already change the sign. Picking both proves
        # existence only, so the algorithm must refuse a certificate of two.
        with self.assertRaises(ArithmeticError):
            bounds.minimum({0: Bounds(2, 2), 1: Bounds(2, 2)},
                           {0: Bounds(-3, -1), 1: Bounds(-1, -1)})
        with self.assertRaises(ArithmeticError):
            bounds.minimum({0: Bounds(1, 1), 1: Bounds(1, 1)}, zeros)


class ArchivedAudit(unittest.TestCase):
    def test_current_passport_to_its_published_precision(self):
        # Each full enclosure must fit the rounding cell, even at either end.
        with check.SELECTED.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 315)
        for r in rows:
            a, b, spin, final = (F(r[key]) for key in
                                 ("m1_source", "m2_source", "chi_eff", "final_mass_source"))
            y = 1 - final / (a + b)
            p = bounds.predictions(a, b, spin)
            for end in (0, 1):
                primary = F(p[PRIMARY][end], UNIT)
                values = {
                    "eta": a * b / (a + b)**2, "loss_frac_obs": y,
                    "loss_frac_d0": primary, "loss_frac_spin_only": F(p["0"][end], UNIT),
                    "residual": primary - y,
                }
                for field, value in values.items():
                    self.assertLess(abs(F(r[field]) - value), F(1, 2 * 10**12), (r["event_id"], field))

    def test_all_releases_against_frozen_audit(self):
        old = json.loads((AUDIT / "gw_sensitivity.json").read_bytes())
        ref = json.loads(check.REFERENCE.read_bytes())
        self.assertEqual(ref["sha256"], old["sha256"])
        for block, stem in (("common", "clean"), ("mass_cut", "mass_cut_only")):
            for label in ("A", "B"):
                key = stem if label == "A" else stem.removesuffix("_only") + "_catalog_total"
                counts = old[key]["releases"]
                self.assertEqual(ref[block]["by_release"], counts)
                for release in ["all", *counts]:
                    actual = []
                    for k in ("D0", "0/1", "1/2", "5/8", "2/3"):
                        v = old[key]["comparison"][k]
                        stats = v if release == "all" else v["per_release"][release]
                        actual.append(format(stats["rmse"], ".12f"))
                    self.assertEqual(ref[block][label][release], actual)

    def test_thresholds_and_witnesses_without_cache(self):
        old = json.loads((AUDIT / "gw-switch.json").read_bytes())
        table = AUDIT / "gw-switch-bounds.csv"
        self.assertEqual(hashlib.sha256(table.read_bytes()).hexdigest(), old["bounds_sha256"])
        ref = json.loads(check.REFERENCE.read_bytes())
        factor, rem = divmod(SQUARE, old["scale"])
        self.assertEqual(rem, 0)
        with table.open(newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1260)
        ids = {}
        for k in CONTROLS:
            def differences(label):
                return {r["event"]: Bounds(int(r[label + "_lo"]) * factor, int(r[label + "_hi"]) * factor)
                        for r in rows if r["k"] == k}

            a, b = differences("A"), differences("B")
            self.assertEqual(len(a), 315)
            result, ids[k] = bounds.switches(a, b, k)
            self.assertEqual(result, ref["switches"][k])
            for kind, names in ids[k].items():
                self.assertEqual(names, sorted(old["controls"][k][kind]["witness"]))
        self.assertEqual(check.digest(ids), ref["witness_sha256"])


@unittest.skipUnless(DATA.exists(), "GWTC-v25 cache absent. No source-data result.")
class LiveCatalog(unittest.TestCase):
    def test_real_replay_under_optimization(self):
        result = invoke("--catalog", str(DATA))
        self.assertEqual(result.returncode, 0, result.stderr)
        verified = json.loads(result.stdout)
        self.assertEqual(verified["status"], "PASS_GWOSC_SENSITIVITY")
        self.assertEqual(verified["report"], json.loads(check.REFERENCE.read_bytes()))
        self.assertEqual(verified["witnesses"]["2/3"]["replace_A"], ["GW230712_090405-v2"])
        with tempfile.TemporaryDirectory() as tmp:
            altered = Path(tmp) / "v25.json"
            altered.write_bytes(DATA.read_bytes() + b"\n")
            self.assertEqual(invoke("--catalog", str(altered)).returncode, 3)

    def test_all_2520_enclosures_inside_archived_bounds(self):
        events = check.read_catalog(DATA, check.decode(check.MANIFEST.read_bytes()))
        complete, _ = check.select(events)
        _, errors = check.score(complete)
        scale = json.loads((AUDIT / "gw-switch.json").read_bytes())["scale"]
        factor = SQUARE // scale
        checked = 0
        with (AUDIT / "gw-switch-bounds.csv").open(newline="") as f:
            for row in csv.DictReader(f):
                for side in ("A", "B"):
                    values = errors[row["event"]][side]
                    lo, hi = values[PRIMARY] - values[row["k"]]
                    self.assertLessEqual(int(row[side + "_lo"]) * factor, lo)
                    self.assertLessEqual(lo, hi)
                    self.assertLessEqual(hi, int(row[side + "_hi"]) * factor)
                    checked += 1
        self.assertEqual(checked, 2520)


if __name__ == "__main__":
    unittest.main()
