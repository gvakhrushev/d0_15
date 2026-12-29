"""Hostile tests for observed reads, the registry, the AF inclusions and the same-space operator."""
from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import bridge
import inputs as i
import probe
import tower as t
from exact import ONE, ZERO, compose, difference, golden, identity, times, transpose


class TestRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = i.read(i.ROOT, i.REG)
        cls.lean = i.read(i.ROOT, i.LEAN)

    def test_live_cohort(self):
        programs = i.inventory()
        self.assertEqual(set(programs[i.H]), set(i.THEOREMS))
        self.assertEqual(programs[i.Q], [i.METRIC])
        self.assertEqual(len(set(i.THEOREMS.values())), 3)
        for cid in [*i.THEOREMS, i.METRIC]:
            for change in (None, "duplicate", {"claim_id": "D0-OTHER-001"},
                           {"lean_module": "Unrelated"}, {"lean_theorem": "arbitrary"},
                           {"release_status": "CORE-FORMALIZED"}, {"lean_status": "OPEN"},
                           {"python_cert": "other.py"}, {"uses_bridge_assumptions": "True"}):
                with self.subTest(cid=cid, edit=change), self.assertRaisesRegex(ValueError, cid):
                    i.links(probe.changed(self.reg, cid, change))

    def test_metadata_control_and_erased_module(self):
        data = {i.H: i.read(i.ROOT, i.H), i.LEAN: self.lean, i.REG: self.reg}
        original = probe.execute(data, i.H)
        self.assertEqual(original["rc"], 0)
        self.assertEqual(original["reads"], [i.LEAN, i.REG, i.REG])
        without = self.lean.replace(b"s41567-026-03317-0", b"")
        self.assertEqual(probe.execute({**data, i.LEAN: without}, i.H)["rc"], 1)
        comment = dict(bridge.versions(self.lean))["comments"]
        self.assertTrue(all(line.startswith(b"-- ") for line in comment.splitlines()))
        self.assertEqual(probe.execute({**data, i.LEAN: comment}, i.H)["stdout"], original["stdout"])
        no_id = probe.changed(self.reg, i.BRIDGE, None)
        self.assertIn("INFO_NOT_YET_REGISTERED", probe.execute({**data, i.REG: no_id}, i.H)["stdout"])

    def test_only_the_metric_program_is_present(self):
        result = probe.execute({i.Q: i.read(i.ROOT, i.Q)}, i.Q)
        self.assertEqual((result["rc"], result["reads"]), (0, []))
        self.assertIn("PASS_INTERNAL_OBJECT", result["stdout"])
        self.assertIs(t.from_passport(), True)

    def test_exact_transcript(self):
        ref = probe.reference()
        self.assertEqual(len(ref["cases"]), 73)
        self.assertEqual(sum(r["rc"] for r in ref["cases"]), 10)
        self.assertEqual(len({r["stdout_sha256"] for r in ref["cases"] if r["program"] == i.Q}), 1)

    def test_missing_or_changed_owner_stops_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for f in i.TOWER:
                (root / f).parent.mkdir(parents=True, exist_ok=True)
                (root / f).write_bytes(i.read(i.ROOT, f))
            for f in i.TOWER:
                path = root/f
                data = path.read_bytes()
                path.unlink()
                with self.assertRaisesRegex(ValueError, "missing input " + f):
                    t.providers(root)
                path.write_bytes(b"raise AssertionError('do not execute unpinned code')\n")
                with self.assertRaisesRegex(ValueError, "changed input " + f):
                    t.providers(root)
                path.write_bytes(data)


class TestTower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = t.providers()
        cls.levels, cls.report = t.verify_finite(cls.modules)
        cls.end = cls.levels[-1]
        cls.maps, cls.projs, cls.line = t.filtration(cls.levels)
        cls.scales = t.eigenvalues(cls.modules, len(cls.levels))
        cls.obj = t.concrete(cls.levels, cls.projs, cls.line, cls.scales["phi"], "separate_unit")

    def test_sources_and_exact_states(self):
        self.assertEqual([s.size for s in self.levels], [2, 5, 13, 34, 89])
        self.assertEqual([s.a+s.b for s in self.levels], [2, 3, 5, 8, 13])
        self.assertEqual([r["entire_A0_p_squared"] for r in self.report], [ZERO]*5)
        self.assertEqual([r["separate_unit_p_squared"] for r in self.report], [(-3, 2)]*5)
        for row in self.report[1:]:
            self.assertEqual(row["separate_unit_phi_x_squared"], (2, 0))
            self.assertEqual(row["separate_unit_two_x_squared"], (16, -8))
        for initial in ("entire_A0", "separate_unit"):
            for seq in self.scales.values():
                t.check_dirac(self.levels, t.concrete(self.levels, self.projs, self.line, seq, initial))

    def test_wrong_trace_and_inclusion_even_with_files(self):
        m = t.providers()
        trace = m["vp_vnext_perron_gns_tower"]
        good = trace.trace
        trace.trace = lambda u, a, n: good(u, a, n+1)
        with self.assertRaisesRegex(ValueError, "Perron trace"):
            t.stages(m)
        trace.trace = good
        inc = m["vp_inductive_spectral_triple_tower"]
        old = inc.extend

        def bad(u, a):
            image = old(u, a)
            if a > 1:
                image[0][1] = 0  # diagonal tests on their own would miss this
            return image

        inc.extend = bad
        with self.assertRaisesRegex(ValueError, "inclusion on matrix unit"):
            t.stages(m)

    def test_unrelated_carrier_is_not_accepted(self):
        words = tuple(range(self.end.a + self.end.b))
        for bad, error in [
                (dict(basis=words), "basis"), (dict(basis=self.obj.basis[::-1]), "basis"),
                (dict(gram=identity(self.end.size)), "weights"),
                # On the declared GNS basis the padded word identity is a projection.
                (dict(operator=identity(len(words))), "unit must have eigenvalue zero"),
                (dict(operator={(self.end.size, 0): ONE}), "shape")]:
            with self.subTest(bad=error), self.assertRaisesRegex(ValueError, error):
                t.check_dirac(self.levels, replace(self.obj, **bad))

    def test_missing_and_changed_parameters(self):
        with self.assertRaisesRegex(t.MissingInput, "missing GNS operator"):
            t.check_dirac(self.levels, t.from_passport())
        for key in ("initial", "increments", "scales", "operator"):
            with self.subTest(key=key), self.assertRaises(t.MissingInput):
                t.check_dirac(self.levels, replace(self.obj, **{key: None}))
        for bad, reason in [
            (dict(increments=self.obj.increments[::-1]), "filtration increments"),
            (dict(scales=(ONE,)*5), "increasing"),
            (dict(scales=self.scales["two"]), "scale disagree"),
            (dict(scales=((1.0, 0),) + self.obj.scales[1:]), "integer pair"),
            (dict(operator=difference(self.obj.operator, self.line)), "eigenvalue zero"),
        ]:
            with self.subTest(case=reason), self.assertRaisesRegex(ValueError, reason):
                t.check_dirac(self.levels, replace(self.obj, **bad))

    def test_orthogonal_projection_and_normalized_inclusion(self):
        for old, new in zip(self.levels, self.levels[1:]):
            for (r, c), val in old.inclusion.items():
                self.assertEqual(val, ONE)
                a = int(old.units[c][0] >= old.a)
                b = int(new.units[r][0] >= new.a)
                # Squared positive weights of normalized columns in the existing GNS fixture.
                self.assertEqual(times(new.gram[r, r], old.inverse[c, c]), golden(-1-b+a))
            self.assertEqual(compose(transpose(old.inclusion), new.gram, old.inclusion), old.gram)
        broken = copy.deepcopy(self.levels)
        broken[1].inclusion.pop(next(iter(broken[1].inclusion)))
        with self.assertRaisesRegex(ValueError, "inclusion"):
            t.filtration(broken)


if __name__ == "__main__":
    unittest.main(verbosity=2)
