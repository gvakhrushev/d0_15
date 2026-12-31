"""Hostile controls for the lead and its immutable replay inputs."""
from unittest import TestCase, main
from unittest.mock import patch
import io
import urllib.error
from copy import deepcopy
import json
import gr_team as t


class Routes(TestCase):
    @classmethod
    def setUpClass(cls):
        # Exercise dispatch and failure propagation at the revision where
        # these helpers really did have an open constitutive obligation.
        source = t.gr.gr_firewall.GitTree(t.ROOT, "b301c37378e324cb1cb22a3755c82dfe35cd6f3a")
        cls.model = t.gr.load(t.ROOT, read=source)
        cls.open_plan = source(t.DEFAULT.relative_to(t.ROOT).as_posix())

    def setUp(self):
        self.plan = json.loads(self.open_plan)

    def test_accepted_owner_cannot_be_dispatched_again(self):
        # Replay the stop rule where this owner had recorded acceptance.
        source = t.gr.gr_firewall.GitTree(t.ROOT, t.gr.LEGACY_REVIEW_HEAD)
        closed = t.gr.load(t.ROOT, read=source)
        self.assertIn("constitutive", t.gr.evaluate(closed)["closed"])
        for name in ("source_replay", "joint_argument_replay", "clock_cut_replay"):
            plan = json.loads(source(t.DEFAULT.with_name(name + ".json").relative_to(t.ROOT).as_posix()))
            with self.subTest(plan=name):
                self.assertEqual(plan["owner"], "constitutive")
                with self.assertRaisesRegex(t.gr.AssemblyError, "open frontier"):
                    t.prepare(closed, plan)

    def prepare(self, *rows):
        return t.prepare(self.model, dict(self.plan, helpers=list(rows)))

    def test_check_alternative_spelling(self):
        first = self.plan["helpers"][0]
        for tag in ("/./", "//"):
            second = dict(first, id="Duplicate", key="other",
                          check=first["check"].replace("/followups/", "/followups"+tag))
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                self.prepare(first, second)

    def test_writer_case_alias(self):
        a,b = self.plan["helpers"][:2]
        rows = [dict(r, role="proof", owner="constitutive", paths=[p])
                for r,p in ((a,"Work/Proof"),(b,"work/proof/Child.md"))]
        self.assertLessEqual(len(t.assign(rows, ["x","y"])),1)

    def test_zero_cost(self):
        with self.assertRaises(ValueError):
            self.prepare(dict(self.plan['helpers'][0],cost=0))

    def test_aborted_replay(self):
        a,b,c = self.plan["helpers"][:3]
        team = self.prepare(a, dict(b, depends=[a["id"]]),c)
        snapshots=[]
        def replay(row, revision):
            if row['id']==a['id']:
                raise OSError('archive failed')
            return dict(ok=True)
        with patch.object(t,'replay',replay):
            res = t.execute(team, 2, True, {'head':'fake'}, snapshots.append)
        self.assertFalse(res['assigned'])
        self.assertFalse(res['results'][a['id']]['ok'])
        self.assertTrue(res['results'][c['id']]['ok'])
        self.assertIn(b['id'],res['blocked'])

    def test_one_failure_chain(self):
        a,b,c,d,e = self.plan["helpers"][:5]
        team = self.prepare(a,dict(b,depends=[a['id']]),dict(c,depends=[b['id']]),
                             dict(d,needs=['constitutive']),e)
        before=deepcopy(team)
        calls=[]
        def replay(row,revision):
            calls.append(row["id"])
            return dict(ok=row["id"]!=a["id"])
        with patch.object(t, 'replay', replay):
            res=t.execute(team, 2, True, {'head':'fake'}, lambda _:None)
        self.assertCountEqual(calls,[a['id'], e['id']])
        self.assertCountEqual(res['blocked'], [b['id'],c['id'],d['id']])
        self.assertEqual(team,before)
        self.assertFalse(res['assigned'])

    def test_owner_is_derived_from_the_open_assembly(self):
        team = t.prepare(self.model, self.plan)
        self.assertEqual([r["id"] for r in team["frontier"]], ["constitutive"])
        self.assertEqual(team["target"], "positive_gr")
        first = t.route(team, list("abcdef"))
        self.assertEqual(first["blocked"]["KU"]["helpers"], ["KT"])
        self.assertEqual(first["blocked"]["KX"]["helpers"], ["KV", "KW"])
        self.assertEqual(len(first["assigned"]), 6)
        for owner in ("probe_law", "positive_gr", "native_sector", "raw_response_terminal"):
            with self.subTest(owner=owner), self.assertRaises(ValueError):
                t.prepare(self.model, dict(self.plan, owner=owner))

    def test_reject_cycles_duplicates_and_unpaired_checks(self):
        a, b = self.plan["helpers"][:2]
        for overrides in (dict(key=b["key"]), dict(check=b["check"]), dict(need="x", needs=["wrong"]),
                          dict(depends=[a["id"]]), dict(depends=["bad"]), dict(check=b["argument"])):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.prepare(dict(a, **overrides), b)
        with self.assertRaises(ValueError):
            self.prepare(dict(a, depends=[b["id"]]), dict(b, depends=[a["id"]]))

    def test_success_and_dynamic_release(self):
        team = t.prepare(self.model, self.plan)
        snapshots = []
        with patch.object(t, "replay", return_value=dict(ok=True)):
            result = t.execute(team, 3, True, {"head":"test"}, snapshots.append)
        self.assertEqual(len(result["results"]), len(team["helpers"]))
        for snap in snapshots:
            for row in snap["assigned"]:
                for dependency in row["depends"]:
                    self.assertTrue(snap["results"][dependency]["ok"])
        self.assertFalse(result["blocked"])
        self.assertFalse(result["assigned"])

    def test_no_arbitrary_commands_or_writers(self):
        row = self.plan["helpers"][0]
        self.assertTrue(t.replayable(row))
        for patch_ in (dict(role="proof"), dict(check="data/check_x.py"), dict(paths=["out.lean"]),
                       dict(check=row["check"].replace(".py", ".lean"))):
            self.assertFalse(t.replayable(dict(row, **patch_)))


class PythonReplay(TestCase):
    day = t.CAPSULE / "2026-12-17"
    head = "a" * 40

    def test_scoped_archive_and_batch_inputs(self):
        sources = t.CAPSULE.parents[1]
        pilot = sources / "d0_two_agent_pilot_2026-11-13"
        full42 = sources / "d0_exact_full42_h4_2026-10-22"
        common = (
            *t.INPUTS, full42 / "mp_euler.py", full42 / "rational_root_center.json",
            pilot / "open/round49/SC6_ACTIVE_PORT_OWNER_CHECK.json",
            pilot / "direct/round12/compile_source_selectors.py",
            pilot / "direct/round12/SELECTOR_COMPILATION.json",
            pilot / "direct/round12/TEN_SIGN_REPORT_PALETTE.json",
        )
        bank = (*common, pilot / "direct/round11/source_operator_dag.py",
                pilot / "direct/round11/SOURCE_TENSOR_DAG.json")
        checks = {
            self.day / "check_blind_comparison.py": common,
            self.day / "check_blind_balance.py": common,
            self.day / "check_cyclic_minimum.py": common,
            self.day / "check_golden_pairs.py": common,
            self.day / "check_unlabelled_witness.py": common,
            self.day / "check_one_bank.py": bank,
            self.day / "check_field_scale.py": t.INPUTS,
            self.day / "check_return_saturation.py": t.INPUTS,
            self.day / "check_single_stencil.py": t.INPUTS,
            t.CAPSULE / "2026-12-16/check_one_bank.py": t.INPUTS,
        }
        for check, inputs in checks.items():
            with self.subTest(check=check), patch.object(t, "git", return_value=b"archive") as git, \
                    patch.object(t.subprocess, "run") as run:
                run.return_value = t.subprocess.CompletedProcess([], 0, b"ok")
                result = t.replay(dict(role="verification", paths=[], check=str(check)), self.head)
                self.assertTrue(result["ok"])
                git.assert_called_once_with("archive", self.head, "--", *map(str, inputs), raw=True)
        self.assertCountEqual(t.replay_inputs(map(str, checks)), map(str, bank))


class LeanReplay(TestCase):
    row = dict(role="verification", paths=[], check=str(t.CAPSULE / "2026-12-16/D0PaidReset.lean"))
    head = "a" * 40

    def test_iso_day_inside_capsule(self):
        for day, valid in (("2028-02-29", True), ("2026-02-29", False), ("20261216", False),
                           ("2026-2-09", False), ("x/2026-12-17", False)):
            path = str(t.CAPSULE / day / "D0Other.lean")
            self.assertEqual(t.replayable(dict(self.row, check=path)), valid)

    @staticmethod
    def message(n, text):
        return json.dumps(dict(severity="information", data=text, pos=dict(line=n))).encode()+b"\n"

    def test_complete_axiom_reports(self):
        source = b"import Std\nnamespace D0X\ntheorem a : True := by trivial\nlemma b : True := a\nend D0X"
        program, expected = t.lean_queries(source)
        self.assertEqual(program, source+b"\n#print axioms D0X.a\n#print axioms D0X.b\n")
        a = self.message(6, "'D0X.a' does not depend on any axioms")
        b = self.message(7, "'D0X.b' depends on axioms: [propext, Quot.sound]")
        self.assertEqual(t.lean_audit(b+a, expected), {"D0X.a": [], "D0X.b": ["Quot.sound", "propext"]})
        bad = self.message(3, "'D0X.a' depends on axioms: [Lean.trustCompiler]")
        native = self.message(6, "'D0X.a' depends on axioms: [D0X.a._native.native_decide.ax_1_1]")
        for report in (b"", a, native+b, b+a+a, b+b, a+b"{}\n", b+b"not JSON", b+b"\xff",
                       bad+self.message(4, "'D0X.a' does not depend on any axioms")*12+a+b):
            with self.subTest(report=report[:100]), self.assertRaises(ValueError):
                t.lean_audit(report, expected)

    def test_reject_before_reading_blobs(self):
        self.assertTrue(t.replayable(self.row))
        with patch.object(t, "git") as git:
            for arg in (dict(role="proof"), dict(paths=["out"]), dict(check="D0Other.lean"),
                        dict(check=self.row["check"].replace("/D0", "/../D0")),
                        dict(check=self.row["check"].replace("D0", "D0--"))):
                self.assertFalse(t.replay(dict(self.row, **arg), self.head)["ok"])
            self.assertFalse(t.replay(self.row, "--help")["ok"])
            git.assert_not_called()

    def test_reject_unsupported_sources(self):
        for source in (b"import D0.Foundation.ProspectiveExecution", b"import Std\nimport Lean",
                       b"import/-note-/ Lake", b"import Mathlib Bad", b"import Mathlib\n#eval 1",
                       b"theorem bad : False := by sorry", b"set_option warningAsError false",
                       b"example : False := by admit", b"axiom bad : False", b"import Std\n",
                       b"import Std\n/-\ntheorem trivial : True := by trivial\n-/",
                       b"import Std\nprivate theorem x : True := trivial", b"import Std\ntheorem \xff"):
            with self.subTest(source=source), patch.object(t, "git", return_value=source), \
                    patch.object(t.subprocess, "run") as run:
                self.assertFalse(t.replay(self.row, self.head)["ok"])
                run.assert_not_called()

    def test_local_heartbeat_limit_is_bounded_and_preserves_source(self):
        theorem = b"theorem good : True := by trivial\n"
        for option in (b"set_option maxHeartbeats 0 in", b"set_option maxHeartbeats 1500001 in",
                       b"set_option maxHeartbeats 900000", b"set_option maxHeartbeats 1 in\n#eval 1",
                       b"set_option maxHeartbeats 1 in\nset_option warningAsError false in",
                       b"set_option maxHeartbeats 1 in\nexample : True := by trivial"):
            with self.subTest(option=option), patch.object(t, "git", return_value=option+b"\n"+theorem), \
                    patch.object(t.subprocess, "run") as run:
                self.assertFalse(t.replay(self.row, self.head)["ok"])
                run.assert_not_called()
        source = b"import Std\nset_option maxHeartbeats 1500000 in\n"+theorem
        with patch.object(t, "git", side_effect=[source, "leanprover/lean4:v4.30.0"]), \
                patch.object(t.subprocess, "run") as run:
            msg = self.message(5, "'good' does not depend on any axioms")
            run.return_value = t.subprocess.CompletedProcess([], 0, msg)
            self.assertEqual(t.replay(self.row, self.head)["axioms"], {"good": []})
            self.assertEqual(run.call_args.kwargs["input"], source+b"\n#print axioms good\n")

    def test_pinned_blob_and_fixed_command(self):
        for header in (b"import Mathlib.Tactic.Ring", b"import Std", b"import Init.Data.Nat.Basic"):
            source = header + b"\ntheorem good : True := by trivial\n"
            with patch.object(t, "git", side_effect=[source, "leanprover/lean4:v4.30.0"]) as git, \
                    patch.object(t, "lean_paths", return_value="/trusted") as paths, \
                    patch.object(t.subprocess, "run") as run:
                msg = self.message(4, "'good' does not depend on any axioms")
                run.return_value = t.subprocess.CompletedProcess([], 0, msg)
                result = t.replay(dict(self.row, command="bad"), self.head)
                self.assertTrue(result["ok"])
                self.assertEqual(result["axioms"], {"good": []})
                git.assert_any_call("cat-file", "blob", self.head + ":" + self.row["check"], raw=True)
                cmd, kwargs = run.call_args.args[0], run.call_args.kwargs
                self.assertIn("-DwarningAsError=true", cmd)
                self.assertIn("-j1", cmd)
                self.assertNotIn("bad", cmd)
                self.assertEqual(cmd[-1], "--stdin")
                self.assertIn("--json", cmd)
                self.assertEqual(kwargs["input"], source+b"\n#print axioms good\n")
                self.assertEqual(paths.called, b"Mathlib" in header)
                self.assertEqual(kwargs["env"]["LEAN_PATH"], "/trusted" if paths.called else "")
                self.assertTrue(cmd[0].endswith(("sandbox-exec", "bwrap")))

    def test_missing_or_mismatched_cache(self):
        manifest = json.dumps(dict(packages=[dict(name="mathlib", rev=self.head)]))
        with patch.object(t, "git", side_effect=[manifest, "b" * 40]), \
                patch.object(t.Path, "is_dir", return_value=True), patch.object(t.Path, "exists", return_value=True):
            with self.assertRaisesRegex(ValueError, "cached revision"):
                t.lean_paths(self.head)


class Consultation(TestCase):
    url = "https://example.test/v1/chat/completions"
    row = dict(id="x", question="Prove or disprove.", role="proof",
               paths=[], depends=[], argument="private.md", check="proof.lean")

    def test_explicit_budget_and_endpoint(self):
        team = dict(helpers=[self.row])
        t.gr_consult.validate(team, self.url, "model", 1)
        for url in ("http://example.test/chat/completions", "https://u:p@example.test/chat/completions",
                    self.url + "?credential=test", "https://example.test"):
            with self.assertRaises(ValueError):
                t.gr_consult.validate(team, url, "model", 1)
        with self.assertRaises(ValueError):
            t.gr_consult.validate(team, self.url, "model", 0)
        for other in (dict(self.row, id="y"), dict(self.row, paths=["out"]),
                      dict(self.row, role="verification"), dict(self.row, depends=["x"])):
            with self.assertRaises(ValueError):
                t.gr_consult.validate(dict(helpers=[self.row, other]), self.url, "model", 2)

    def test_only_the_reviewed_plan_can_run(self):
        plan = dict(helpers=[self.row])
        digest = t.gr.digest(plan)
        changed = dict(helpers=[dict(self.row, question="Another question")])
        for previous in (None, "", t.gr.digest(changed)):
            with self.assertRaises(ValueError):
                t.gr_consult.provenance(self.url, previous, digest)
        a = t.gr_consult.provenance(self.url, digest, digest)
        b = t.gr_consult.provenance(self.url.replace("/v1/", "/v2/"), digest, digest)
        self.assertEqual(a["host"], "example.test")
        self.assertNotEqual(a["endpoint_sha256"], b["endpoint_sha256"])

    def test_minimal_outbound_and_untrusted_output(self):
        for model, reason, ok in (("model", "stop", True), ("model", "length", False),
                                  ("other", "stop", False), ("model", None, False)):
            with patch.object(t.gr_consult.urllib.request, "build_opener") as opener:
                message = dict(content="The answer is test-credential")
                body = dict(model=model, choices=[dict(message=message, finish_reason=reason)])
                opener.return_value.open.return_value = io.BytesIO(json.dumps(body).encode())
                result = t.gr_consult.ask(self.row, self.url, "model", "test-credential", 300)
                self.assertEqual(result["ok"], ok)
                self.assertEqual(result["reported_model"], model)
                self.assertEqual(result["finish_reason"], reason)
                self.assertNotIn("test-credential", str(result))
                request = opener.return_value.open.call_args.args[0]
                self.assertEqual(request.full_url, self.url)
                self.assertEqual(json.loads(request.data), dict(model="model", max_tokens=300,
                    messages=[dict(role="user", content=self.row["question"])]))
                self.assertIsNone(opener.call_args.args[0]().redirect_request(None, None, 302, "", {}, ""))

    def test_untrusted_metadata_is_bounded_and_redacted(self):
        with patch.object(t.gr_consult.urllib.request, "build_opener") as opener:
            body = dict(model="test-credential" + "x" * 400,
                        choices=[dict(message=dict(content="answer"), finish_reason="test-credential\n")])
            opener.return_value.open.return_value = io.BytesIO(json.dumps(body).encode())
            result = t.gr_consult.ask(self.row, self.url, "model", "test-credential", 300)
            self.assertFalse(result["ok"])
            self.assertNotIn("test-credential", str(result))
            self.assertEqual(len(result["reported_model"]), 128)
            self.assertEqual(result["finish_reason"], "[redacted]")

    def test_http_failure_discards_response_and_does_not_retry(self):
        with patch.object(t.gr_consult.urllib.request, "build_opener") as opener:
            error = urllib.error.HTTPError(self.url, 403, "sensitive", {}, io.BytesIO(b"sensitive"))
            opener.return_value.open.side_effect = error
            result = t.gr_consult.ask(self.row, self.url, "model", "test-credential", 300)
            self.assertEqual(result, dict(ok=False, reason="HTTP 403"))
            self.assertEqual(opener.return_value.open.call_count, 1)


if __name__ == "__main__":
    main()
