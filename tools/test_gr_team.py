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
        cls.model = t.gr.load(t.ROOT)

    def setUp(self):
        self.plan = json.loads(t.DEFAULT.read_text())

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
