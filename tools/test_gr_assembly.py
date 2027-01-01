#!/usr/bin/env python3
"""Contract, mutation and workflow controls for gravity composition.

All scientific results here are synthetic fixtures, not claims about D0.
GitHub is mocked. Acceptance decisions use real immutable fixture Git commits.
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import gr_assembly as gr
import task_dispatch
import task_lifecycle
import validate_pr_contract

# Keep the existing fast CI entrypoint; navigation adds no new workflow gate.
from test_gr_synthesis import SynthesisTests

TASK = "WRK-A4D-ONE"
OTHER = "WRK-A4D-TWO"


class AssemblyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.directory = self.root / gr.DIRECTORY
        (self.directory / "sources").mkdir(parents=True)
        (self.root / "00_WORK/tasks").mkdir(parents=True)
        old = {"nodes": [{"id": "old", "scope": "A finite scoped obstruction.",
                          "status": "PROVED_SCOPED", "terminal_class": "NO-GO", "depends_on": [],
                          "hypotheses": ["A fixed finite carrier."], "owners": ["proof.md"]}]}
        legacy = self.snapshot("legacy.json", json.dumps(old).encode())
        legacy["node_count"] = 1
        route = self.snapshot("route.md", b"Existing parent route.\n")
        (self.root / "route.md").write_text("# Parent step\nExisting parent route.\n")
        self.proof = self.snapshot("proof.md", b"Synthetic exact evidence.\n")
        self.contract = {"schema": "d0-gr-assembly/1", "route": "route.md",
                         "legacy_import": legacy, "route_input": route,
                         "interfaces": {k: {f: f"{k} {f}" for f in gr.INTERFACE_FIELDS} for k in ["native", "other"]},
                         "goals": [{"id": "GR", "requires": ["D"], "outcome": "positive"}],
                         "obligations": [self.obligation(n, deps) for n, deps in
                                         [("A", []), ("B", ["A"]), ("C", ["A"]), ("D", ["B", "C"])]],
                         "carrier_distinctions": [],
                         "registry_budget": {"max_active_results": 10},
                         "task_bindings": {TASK: self.binding("A", "question-a"), OTHER: self.binding("B", "question-b")}}
        self.intake = {"schema": "d0-gr-applications/1", "results": [], "applications": [], "attempts": [],
                       "migration": {"old": {"result": "legacy:old", "obligation": None}}}
        self.queue = {"limits": {"WORKER": 3, "EXPENSIVE": 3, "CONTROL": 2}, "tasks": []}
        for tid in [TASK, OTHER]:
            brief = f"00_WORK/tasks/{tid}.md"
            self.queue["tasks"].append({"id": tid, "class": "WORKER", "state": "PLANNED", "brief": brief})
            (self.root / brief).write_text(f"# {tid}\nBase: `main`\nBranch: `wrk/{tid.lower()}`\n"
                                         f"Primary artifact: `proof.md`\nAssembly: `{tid}`\n"
                                         f"Assembly-Slot: `{self.binding('A' if tid == TASK else 'B', '')['slot']}`\n"
                                         f"Assembly-Carrier: `native`\n")
        self.save()

    def snapshot(self, name, data):
        path = f"{gr.DIRECTORY}/sources/{name}"
        (self.root / path).write_bytes(data)
        return {"ref": "a" * 40, "path": name, "snapshot": path, "sha256": hashlib.sha256(data).hexdigest()}

    def obligation(self, name, deps=()):
        return {"id": name, "statement": "Synthetic conclusion " + name, "interface": "native",
                "scope_level": "family", "outcome": "positive", "group": "fixture", "consumer": "D",
                "methods": [{"id": "direct", "requires": list(deps)}]}

    def binding(self, ob, key):
        return {"obligations": [ob], "slot": ob, "carrier": "native", "distinct_from": [],
                "interface": "native", "work_key": key, "statement": "Prove " + ob,
                "consumer": "D", "mode": "proof", "assumes": [], "write_paths": ["proof.md"],
                "start_requires": [], "completion_requires": [ob]}

    def save(self):
        for name, data in [("contract.json", self.contract), ("applications.json", self.intake)]:
            (self.directory / name).write_text(json.dumps(data))
        (self.root / "00_WORK/manifest.json").write_text(json.dumps(self.queue))

    def model(self):
        self.save()
        return gr.load(self.root)

    def add_result(self, name="r", outcome="positive", interface="native", hypotheses=None,
                   kind="analytic", scope="family"):
        self.intake["results"].append({"id": name, "owner": "author", "statement": "Synthetic result " + name,
                                       "outcome": outcome, "interface": interface, "hypotheses": hypotheses or {},
                                       "kind": kind, "scope_level": scope, "evidence": [self.proof]})
        return name

    def add_app(self, name="app", result="r", target="A", bindings=None):
        app = {"id": name, "result": result, "obligation": target, "method": "direct",
               "consumer_location": "route.md#parent-step", "hypothesis_map": bindings or {},
               "review": {"state": "proposed"}}
        self.intake["applications"].append(app)
        return app

    def sign(self, app):
        model = self.model()
        value = gr.application_digest(model, model["applications"][app["id"]])
        return self.sign_record(app, value)

    def sign_record(self, app, value, *, reviewer="independent reviewer"):
        decision = self.root / "decisions.md"
        previous = decision.read_text(encoding="utf-8") if decision.exists() else ""
        with open(decision, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(previous + f"External-Reviewer: {reviewer}\nAssembly-Acceptance: {app['id']} {value}\n")
        if not (self.root / ".git").exists():
            self.git("init", "-q")
        self.git("add", "decisions.md")
        self.git("-c", "user.name=Fixture reviewer", "-c", "user.email=fixture@example.invalid",
                 "commit", "-q", "-m", "Fixture independent decision")
        ref = self.git("rev-parse", "HEAD").strip()
        app["review"] = {"state": "accepted", "external": True, "by": reviewer, "digest": value,
                         "decision": {"ref": ref, "path": "decisions.md",
                                      "sha256": hashlib.sha256(decision.read_bytes()).hexdigest()}}
        return app

    def sign_attempt(self, attempt):
        model = self.model()
        return self.sign_record(attempt, gr.attempt_digest(model, model["attempts"][attempt["id"]]))

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, stderr=subprocess.PIPE, text=True)

    def pr(self, task=TASK, number=12, draft=True, lifecycle="IN_PROGRESS", *, mergeable_state="clean",
           branch=None, base_branch="main", head_sha="a" * 40, base_sha="b" * 40,
           head_repo="gvakhrushev/d0_15", base_repo="gvakhrushev/d0_15"):
        branch = branch or "wrk/" + task.lower()
        return {"number": number, "state": "open", "draft": draft, "mergeable_state": mergeable_state,
                "html_url": f"https://github.com/gvakhrushev/d0_15/pull/{number}",
                "head": {"ref": branch, "sha": head_sha, "repo": {"full_name": head_repo}},
                "base": {"ref": base_branch, "sha": base_sha, "repo": {"full_name": base_repo}},
                "body": f"Task: `{task}`\nClass: `WORKER`\nLifecycle: `{lifecycle}`\n"}

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = gr.main(["--repo-root", str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def test_import_preserves_every_id_without_promoting_any_result(self):
        model = self.model()
        self.assertEqual(set(model["results"]), {"legacy:old"})
        self.assertEqual(gr.evaluate(model)["closed"], set())
        self.assertFalse(gr.evaluate(model)["goals"]["GR"])

    def test_reuse_check_follows_every_route_without_changing_acceptance(self):
        self.contract["obligations"][3]["methods"][0]["requires"].append("A")
        model = self.model()
        before = copy.deepcopy(model["obligations"])
        rows = [{"target": "D", "method": "direct", "input": "A", "also_required_by": ["B", "C"]}]
        self.assertEqual(gr.why(model, "D")["repeated_inputs"], rows)
        self.assertEqual(self.focus()["repeated_inputs"], rows)
        self.assertIn("A is also required by B, C", gr.context(model, TASK))
        code, output, err = self.cli("check")
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(json.loads(output)["repeated_inputs"], rows)
        self.assertEqual(before, model["obligations"])
        self.assertEqual(gr.evaluate(model)["closed"], set())

    def test_optional_route_is_not_a_guaranteed_input(self):
        self.contract["obligations"][3]["methods"][0]["requires"].append("A")
        for idx in [1, 2]:
            self.contract["obligations"][idx]["methods"].append({"id": "alternative", "requires": []})
        self.assertEqual(gr.repeated_inputs(self.model()), [])
        self.contract["obligations"][1]["methods"][1]["requires"] = ["A"]
        self.assertEqual(gr.repeated_inputs(self.model())[0]["also_required_by"], ["B"])

    def test_utf8_contract_digests_and_render_ignore_system_encoding(self):
        self.contract["interfaces"]["native"]["normalization"] = "The owner\u2019s fixed norm."
        self.contract["obligations"][0]["statement"] = "Preserve the owner\u2019s conclusion."
        self.add_result()
        application = self.sign(self.add_app())
        self.add_result(name="negative", outcome="negative")
        question = gr.work_digest(self.model(), self.contract["task_bindings"][TASK])
        attempt = {
            "id": "dead", "result": "negative", "interface": "native", "work_key": "question-a",
            "scope": "The owner\u2019s exact hypothesis class",
            "reopen_when": "A proved change of hypothesis",
            "question": {"statement": "Prove A", "assumes": []},
            "question_digest": question, "review": {"state": "proposed"},
        }
        self.intake["attempts"].append(attempt)
        self.sign_attempt(attempt)
        title = "\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a"
        self.contract["synthesis"] = [{
            "id": "source", "title": title, "contribution": "The owner\u2019s conditional input.",
            "next_question": "Supply the physical map", "consumers": ["A"], "results": ["r"],
        }]
        model = self.model()
        expected_view = gr.overview(model)
        expected_reading = gr.gr_synthesis.render(gr.gr_synthesis.read(self.root))

        # Real UTF-8 characters are essential: json.dumps' default ASCII escapes
        # hide this bug even on a Windows host with a non-UTF-8 locale.
        for name, data in [("contract.json", self.contract), ("applications.json", self.intake)]:
            (self.directory / name).write_bytes(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        original_open = Path.open

        def cp1251_open(path, mode="r", buffering=-1, encoding=None, errors=None, newline=None):
            # Path.read_text resolves an omitted encoding to "locale" on Python
            # 3.11; direct Path.open calls leave it as None.
            if "b" not in mode and encoding in {None, "locale"}:
                encoding = "cp1251"
            return original_open(path, mode, buffering, encoding, errors, newline)

        def cp1251_text_encoding(encoding, stacklevel=2):
            return "cp1251" if encoding in {None, "locale"} else encoding

        with patch.object(io, "text_encoding", cp1251_text_encoding, create=True), \
             patch.object(Path, "open", cp1251_open):
            # Exercise the hostile default even when Python UTF-8 mode is on.
            self.assertIn("owner\u0432\u0402\u2122s",
                          (self.directory / "contract.json").read_text())
            loaded = gr.load(self.root)
            self.assertEqual(loaded["contract"]["interfaces"], self.contract["interfaces"])
            self.assertEqual(loaded["attempts"]["dead"]["question_digest"], question)
            self.assertTrue(loaded["attempts"]["dead"]["_accepted"])
            self.assertTrue(loaded["applications"]["app"]["_accepted"])
            self.assertEqual(gr.application_digest(loaded, loaded["applications"]["app"]),
                             application["review"]["digest"])
            reading = gr.gr_synthesis.read(self.root)
            self.assertEqual(reading["pieces"][0]["title"], title)
            self.assertEqual(self.cli("render")[0], 0)
            self.assertEqual(self.cli("render", "--check")[0], 0)
            self.assertEqual((self.directory / "VIEW.md").read_text(encoding="utf-8"), expected_view)
            self.assertEqual((self.directory / "SYNTHESIS.md").read_text(encoding="utf-8"), expected_reading)

    def test_cli_emits_utf8_json_and_errors_with_cp1251_stdio(self):
        title = "\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a \u2192 \u0434\u0435\u0439\u0441\u0442\u0432\u0438\u0435"
        self.contract["synthesis"] = [{
            "id": "source", "title": title, "contribution": "The owner\u2019s conditional input.",
            "next_question": "Supply the physical map", "consumers": ["A"], "results": [],
        }]
        self.save()
        environment = dict(os.environ, PYTHONIOENCODING="cp1251")
        command = [sys.executable, str(Path(gr.__file__).resolve()), "--repo-root", str(self.root)]
        result = subprocess.run(command + ["--json", "puzzle", "source"], env=environment,
                                capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", errors="replace"))
        data = json.loads(result.stdout.decode("utf-8"))
        self.assertEqual(data["pieces"][0]["title"], title)
        self.assertEqual(data["pieces"][0]["contribution"], "The owner\u2019s conditional input.")
        self.assertEqual(result.stderr, b"")

        # Argument-parser failures must use the same encoding as successful output.
        result = subprocess.run(command + [title], env=environment, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 2)
        self.assertIn(title, result.stderr.decode("utf-8"))
        self.assertEqual(result.stdout, b"")

    def test_missing_historical_migration_is_rejected(self):
        self.intake["migration"] = {}
        with self.assertRaisesRegex(gr.AssemblyError, "every historical id"):
            self.model()

    def test_frozen_snapshot_mutation_fails(self):
        (self.root / self.contract["legacy_import"]["snapshot"]).write_text("{}")
        with self.assertRaisesRegex(gr.AssemblyError, "SHA-256 mismatch"):
            self.model()

    def test_cycle_and_dangling_input_fail(self):
        for dep in ["D", "unknown"]:
            with self.subTest(dep=dep):
                self.contract["obligations"][0]["methods"][0]["requires"] = [dep]
                with self.assertRaisesRegex(gr.AssemblyError, "cycle|dangling"):
                    self.model()

    def test_negative_result_cannot_fill_positive_existence(self):
        self.add_result(outcome="negative")
        self.add_app()
        with self.assertRaisesRegex(gr.AssemblyError, "negative result cannot supply a positive"):
            self.model()

    def test_historical_no_go_is_not_automatically_an_application(self):
        self.add_app(result="legacy:old")
        with self.assertRaisesRegex(gr.AssemblyError, "typed intake"):
            self.model()

    def test_finite_certificate_cannot_claim_uniform_family(self):
        self.add_result(kind="exact-finite")
        with self.assertRaisesRegex(gr.AssemblyError, "finite certificate"):
            self.model()

    def test_active_result_budget_is_enforced(self):
        self.contract["registry_budget"]["max_active_results"] = 2
        for name in ["r1", "r2", "r3"]:
            self.add_result(name=name)
        with self.assertRaisesRegex(gr.AssemblyError, "active result registry budget exceeded: 3/2"):
            self.model()

    def test_finite_result_does_not_fill_family_premise(self):
        self.add_result(kind="exact-finite", scope="finite")
        self.add_app()
        with self.assertRaisesRegex(gr.AssemblyError, "finite scope"):
            self.model()

    def test_application_cannot_switch_carrier_without_typed_edge(self):
        self.add_result(interface="other")
        self.add_app()
        with self.assertRaisesRegex(gr.AssemblyError, "different carrier needs an explicit distinct-from edge"):
            self.model()

    def test_passport_does_not_close_internal_goal(self):
        self.add_result(kind="passport")
        self.add_app()
        with self.assertRaisesRegex(gr.AssemblyError, "passport"):
            self.model()

    def test_same_carrier_different_action_needs_transport(self):
        self.contract["interfaces"]["other"] = copy.deepcopy(self.contract["interfaces"]["native"])
        self.contract["interfaces"]["other"]["action"] = "A different complete action"
        self.add_result(interface="other")
        app = self.add_app()
        self.contract["carrier_distinctions"].append({
            "id": "A-native-other", "slot": "A", "left_interface": "native",
            "right_interface": "other", "type": "distinct-from", "reason": "Fixture carrier distinction."})
        app["distinct_from"] = ["A-native-other"]
        with self.assertRaisesRegex(gr.AssemblyError, "every transport map"):
            self.model()

    def test_complete_proved_transport_can_be_accepted(self):
        self.add_result(interface="other")
        app = self.add_app()
        self.contract["carrier_distinctions"].append({
            "id": "A-native-other", "slot": "A", "left_interface": "native",
            "right_interface": "other", "type": "distinct-from", "reason": "Fixture carrier distinction."})
        app["distinct_from"] = ["A-native-other"]
        app["transport"] = {"proof": self.proof, "maps": {k: "Proved fixture map for " + k for k in gr.INTERFACE_FIELDS}}
        self.sign(app)
        self.assertIn("A", gr.evaluate(self.model())["closed"])

    def test_every_hypothesis_needs_a_binding(self):
        self.add_result(hypotheses={"h1": "Remaining hypothesis"})
        self.add_app()
        with self.assertRaisesRegex(gr.AssemblyError, "every hypothesis"):
            self.model()

    def focus(self, rows=()):
        from test_gr_firewall import theorem
        path = self.root / gr.gr_firewall.ARGUMENT
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(theorem(rows, "> Original premise\nProposed argument"), encoding="utf-8")
        with patch.object(gr.gr_firewall, "TASK", TASK):
            return gr.firewall_focus(self.model())

    def test_empty_proof_list_keeps_live_physical_assumptions(self):
        self.add_result(hypotheses={"h1": "Early access"})
        app = self.add_app(bindings={"h1": {"assumption": "Early access"}})
        for state in ("proposed", "accepted"):
            if state == "accepted":
                self.sign(app)
            view = self.focus()
            self.assertIsNone(view["first_unresolved"])
            self.assertEqual(view["remaining"], [])
            self.assertFalse(view["scientific_promotion"])
            self.assertFalse(view["assembly"]["discharged"])
            self.assertEqual(view["assembly"]["applications"], [
                {"id": "app", "review": state, "retained_assumptions": ["Early access"]}])
            self.assertIn("retained assumptions", view["next_check"])
            self.assertIn("second observer", view["next_check"])
            self.assertIn("Apply M1", view["next_check"])

    def test_focus_with_no_owner_does_not_invent_an_application(self):
        with patch.dict(self.contract, task_bindings={}):
            view = self.focus()
        self.assertNotIn("assembly", view)
        self.assertIn("task binding", view["next_check"])
        self.assertFalse(view["scientific_promotion"])

    def test_focus_respects_order_and_separates_review_from_discharge(self):
        self.add_result()
        app = self.add_app()
        view = self.focus(["First", "Second"])
        self.assertEqual(view["first_unresolved"], "- First")
        self.assertIn("first listed premise", view["next_check"])
        self.assertIn("Apply M1", view["next_check"])
        self.assertIn("quoted premises", self.focus()["next_check"])
        app["review"]["state"] = "rejected"
        self.assertEqual(self.focus()["assembly"]["applications"], [])
        app["review"]["state"] = "proposed"
        self.sign(app)
        view = self.focus()
        self.assertTrue(view["assembly"]["discharged"])
        self.assertEqual(view["assembly"]["application"], "app")
        self.assertIn("positive_gr", view["next_check"])
        self.assertNotIn("If the premise fails", view["next_check"])
        self.assertFalse(view["scientific_promotion"])

    def test_retained_assumption_prevents_closure_even_after_review(self):
        self.add_result(hypotheses={"h1": "Admission remains open"})
        app = self.add_app(bindings={"h1": {"assumption": "Admission remains open"}})
        self.sign(app)
        self.assertNotIn("A", gr.evaluate(self.model())["closed"])

    def test_passing_or_proposed_evidence_does_not_discharge_premise(self):
        self.add_result()
        self.add_app()
        self.assertEqual(gr.evaluate(self.model())["closed"], set())

    def test_independent_pinned_acceptance_discharges_exact_target(self):
        self.add_result()
        self.sign(self.add_app())
        model = self.model()
        self.assertEqual(gr.evaluate(model)["closed"], {"A"})
        gr.validate(model)
        self.assertEqual(gr.evaluate(model)["closed"], {"A"})

    def test_self_review_is_rejected(self):
        self.add_result()
        app = self.sign(self.add_app())
        app["review"]["by"] = "author"
        with self.assertRaisesRegex(gr.AssemblyError, "differ"):
            self.model()

    def test_acceptance_requires_named_external_reviewer_and_matching_pin(self):
        self.add_result()
        review = self.sign(self.add_app())["review"]
        del review["external"]
        with self.assertRaisesRegex(gr.AssemblyError, "external human"):
            self.model()
        for flag in (False, 1, "true"):
            review["external"] = flag
            with self.subTest(flag=flag), self.assertRaisesRegex(gr.AssemblyError, "external human"):
                self.model()
        review["external"] = True
        for label in ("Codex CONTROL", "ИИ-рецензент", "AI reviewer", "ChatGPT", "codex_control"):
            review["by"] = label
            with self.subTest(label=label), self.assertRaisesRegex(gr.AssemblyError, "external human"):
                self.model()
        review["by"] = "someone else"
        with self.assertRaisesRegex(gr.AssemblyError, "pinned External-Reviewer"):
            self.model()

    def test_second_acceptance_cannot_borrow_first_reviewer_in_shared_file(self):
        self.add_result()
        first = self.sign(self.add_app("first"))
        second = self.add_app("second")
        digest = gr.application_digest(self.model(), second)
        self.sign_record(second, digest, reviewer="second reviewer")
        self.assertEqual(gr.evaluate(self.model())["closed"], {"A"})
        second["review"]["by"] = first["review"]["by"]
        with self.assertRaisesRegex(gr.AssemblyError, "pinned External-Reviewer"):
            self.model()

    def test_old_review_counts_only_in_its_historical_tree(self):
        self.finish_fixture()
        self.add_result("proved")
        app = self.sign(self.add_app("a-proof", "proved"))
        app["review"].pop("external")
        app["review"]["by"] = "Codex CONTROL"
        self.save()
        self.git("add", gr.gr_firewall.INTAKE)
        self.git("commit", "-qm", "legacy acceptance")
        base = self.git("rev-parse", "HEAD").strip()
        with patch.object(gr, "LEGACY_REVIEW_HEAD", base):
            with self.assertRaisesRegex(gr.AssemblyError, "external human"):
                gr.load(self.root)
            with self.assertRaisesRegex(gr.AssemblyError, "external human"):
                gr.gr_progress.compare(self.root, base, cached=True)
            self.git("commit", "--allow-empty", "-qm", "reused legacy acceptance")
            with self.assertRaisesRegex(gr.AssemblyError, "external human"):
                gr.gr_progress.compare(self.root, base)
            app["review"] = {"state": "proposed"}
            self.save()
            self.git("add", gr.gr_firewall.INTAKE)
            self.git("commit", "-qm", "withdraw old review")
            change = gr.gr_progress.compare(self.root, base)
            self.assertEqual(change["before"]["review_policy"], "historical")
            self.assertEqual(change["after"]["review_policy"], "external")
            self.assertEqual((change["lost"], change["delta_pp"]), (["A"], -25))
            self.assertEqual(self.cli("progress", "--base", base, "--require-increase")[0], 2)

    def test_multiple_independent_proofs_of_one_obligation_are_allowed(self):
        self.add_result("r1")
        self.add_result("r2")
        self.sign(self.add_app("app1", "r1"))
        self.sign(self.add_app("app2", "r2"))
        self.assertEqual(gr.evaluate(self.model())["closed"], {"A"})

    def test_named_target_hypothesis_preserves_a_scoped_conditional_theorem(self):
        self.contract["obligations"][0]["hypotheses"] = {"smooth": "A declared smooth test domain"}
        self.add_result(hypotheses={"h": "A declared smooth test domain"})
        self.sign(self.add_app(bindings={"h": {"target_hypothesis": "smooth"}}))
        self.assertEqual(gr.evaluate(self.model())["closed"], {"A"})
        self.assertFalse(gr.evaluate(self.model())["goals"]["GR"])

    def test_unlisted_target_hypothesis_is_rejected(self):
        self.add_result(hypotheses={"h": "A missing admission condition"})
        self.add_app(bindings={"h": {"target_hypothesis": "admitted"}})
        with self.assertRaisesRegex(gr.AssemblyError, "target hypothesis"):
            self.model()

    def test_nonexistent_consumer_does_not_count_as_a_parent_substitution(self):
        self.add_result()
        self.add_app()["consumer_location"] = "missing.md#parent"
        with self.assertRaisesRegex(gr.AssemblyError, "consumer location"):
            self.model()

    def test_classification_can_close_separately_without_positive_gr(self):
        ob = self.obligation("raw")
        ob.update(outcome="classification", scope_level="finite")
        self.contract["obligations"].append(ob)
        self.contract["goals"].append({"id": "RAW", "requires": ["raw"], "outcome": "classification"})
        self.add_result(outcome="negative", scope="finite", kind="exact-finite")
        self.sign(self.add_app(target="raw"))
        state = gr.evaluate(self.model())
        self.assertTrue(state["goals"]["RAW"])
        self.assertFalse(state["goals"]["GR"])

    def test_classification_cannot_be_relabelled_as_a_positive_goal(self):
        self.contract["obligations"][3]["outcome"] = "classification"
        with self.assertRaisesRegex(gr.AssemblyError, "positive goal"):
            self.model()

    def test_repository_global_closure_is_classification_not_positive_gr(self):
        root = Path(__file__).resolve().parents[1]
        model = gr.load(root)
        d0_goal = next(g for g in model["contract"]["goals"] if g["id"] == "D0-CLOSURE")
        self.assertEqual(d0_goal["outcome"], "classification")
        self.assertEqual(model["obligations"]["global_classification"]["outcome"], "classification")

    def test_reviewed_no_go_stops_only_its_scoped_attempt(self):
        self.add_result(outcome="negative")
        attempt = {"id": "dead-a", "result": "r", "interface": "native", "work_key": "question-a",
                   "scope": "Only this synthetic A route", "reopen_when": "Its actual hypotheses change",
                   "question": {"statement": "Prove A", "assumes": []},
                   "question_digest": gr.work_digest(self.model(), self.contract["task_bindings"][TASK]),
                   "review": {"state": "proposed"}}
        self.intake["attempts"].append(attempt)
        self.sign_attempt(attempt)
        model = self.model()
        self.assertFalse(gr.launch_check(model, TASK, [])["allowed"])
        self.assertTrue(gr.launch_check(model, OTHER, [])["allowed"])
        self.assertEqual(gr.evaluate(model)["closed"], set())
        self.assertTrue(gr.attempts(model, "synthetic")[0]["enforced"])

    def test_prior_attempt_digest_is_available_to_reviewer(self):
        self.add_result(outcome="negative")
        self.intake["attempts"].append({"id": "dead", "result": "r", "interface": "native", "work_key": "q",
                                       "scope": "Finite scope", "reopen_when": "A changed hypothesis",
                                       "question": {"statement": "Prove A", "assumes": []},
                                       "question_digest": gr.work_digest(self.model(), {**self.contract["task_bindings"][TASK], "work_key": "q"}),
                                       "review": {"state": "proposed"}})
        self.save()
        code, out, err = self.cli("application-digest", "dead")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Assembly-Acceptance: dead", out)

    def test_attempt_search_includes_exact_question_and_assumptions(self):
        self.add_result(outcome="negative")
        self.add_result(name="unrelated-zero-mode", outcome="negative")
        self.intake["results"][-1]["statement"] = "For every zero mode, the synthetic source vanishes."
        question = {"statement": "For every z in the declared carrier, nullity A(z)=2.",
                    "assumes": ["The full complex torus domain is retained."]}
        binding = {"interface": "native", "work_key": "question-z",
                   "statement": question["statement"], "assumes": question["assumes"]}
        attempt = {"id": "nullity-counterexample", "result": "r", "interface": "native",
                   "work_key": "question-z", "scope": "A finite exact obstruction",
                   "reopen_when": "The domain excludes the witness", "question": question,
                   "question_digest": gr.work_digest(self.model(), binding),
                   "review": {"state": "proposed"}}
        self.intake["attempts"].append(attempt)
        model = self.model()

        by_question = gr.attempts(model, "For every z")
        by_assumption = gr.attempts(model, "complex torus domain")

        self.assertEqual([row["id"] for row in by_question], ["nullity-counterexample"])
        self.assertEqual([row["id"] for row in by_assumption], ["nullity-counterexample"])

    def test_search_includes_pinned_evidence_and_snapshot_paths(self):
        self.add_result(name="source-result")
        model = self.model()

        rows = gr.search(model, "sources/proof.md")

        self.assertEqual([row["id"] for row in rows], ["source-result"])
        self.assertEqual(rows[0]["evidence_paths"],
                         ["02_REGISTRY/gr_assembly/sources/proof.md", "proof.md"])

    def test_search_groups_only_explicit_navigation_aliases(self):
        self.add_result(name="canonical")
        self.add_result(name="older-index")
        self.intake["results"][-1]["navigation_alias_of"] = "canonical"
        model = self.model()
        before = gr.evaluate(model)
        result = gr.search(model, "older-index")
        self.assertEqual([r["id"] for r in result], ["canonical"])
        self.assertEqual(result[0]["also_indexed_as"], ["older-index"])
        self.assertEqual(gr.evaluate(model), before)
        self.assertEqual(len(model["intake"]["results"]), 2)

    def test_pending_physical_input_is_visible_and_excluded_from_acceptance(self):
        self.add_result(hypotheses={"h": "previous record"})
        self.add_app(bindings={"h": {"assumption": "timely readout at this contact"}})
        model = self.model()
        view = gr.overview(model)
        self.assertIn("[app](../../route.md#parent-step)", view)
        self.assertIn("timely readout at this contact", view)
        self.assertIn("why A", view)
        for submission in (False, True):
            self.assertNotIn("A", gr.evaluate(model, submission=submission)["closed"])

    def test_consolidated_index_is_searchable_but_cannot_prove_a_premise(self):
        self.add_result("primary")
        self.add_result("earlier", interface="other", hypotheses={"filter": "different guard"})
        entry = self.intake["results"].pop()
        entry["navigation_alias_of"] = "primary"
        entry["evidence"].append(self.snapshot("replay.txt", b"early replay"))
        self.intake["results"][0]["index_history"] = [entry]
        self.contract["synthesis"] = [{"id": "source", "title": "Source", "contribution": "Conditional input",
                                       "next_question": "Supply the physical map", "consumers": ["A"], "results": ["primary"]}]
        model = self.model()
        self.assertEqual(gr.result_registry_budget(model)["active_results"], 1)
        self.assertNotIn("earlier", model["results"])
        self.assertEqual(gr.search(model, "different guard")[0]["id"], "primary")
        self.assertEqual(gr.search(model, "earlier")[0]["indexed_interfaces"], ["native", "other"])
        data = gr.gr_synthesis.read(self.root, "earlier")
        alias, = data["pieces"][0]["uses"][0]["alias_records"]
        self.assertEqual(alias["hypotheses"], entry["hypotheses"])
        self.assertNotIn("A", gr.evaluate(model)["closed"])
        self.add_app(result="earlier")
        with self.assertRaisesRegex(gr.AssemblyError, "dangling application"):
            self.model()

    def test_index_history_still_checks_every_source_and_requires_shared_proof(self):
        self.add_result("primary")
        self.add_result("earlier")
        entry = self.intake["results"].pop()
        entry["navigation_alias_of"] = "primary"
        self.intake["results"][0]["index_history"] = [entry]
        extra = self.snapshot("replay.txt", b"early replay")
        entry["evidence"] = [extra]
        with self.assertRaisesRegex(gr.AssemblyError, "missing shared proof"):
            self.model()
        entry["evidence"] = [self.proof, dict(extra, sha256="0" * 64)]
        with self.assertRaisesRegex(gr.AssemblyError, "SHA-256 mismatch"):
            self.model()
        entry["evidence"] = [self.proof]
        entry["outcome"] = "negative"
        with self.assertRaisesRegex(gr.AssemblyError, "preserve outcome"):
            self.model()
        entry["id"] = "primary"
        with self.assertRaisesRegex(gr.AssemblyError, "duplicate index id"):
            self.model()

    def test_generated_synthesis_drift_is_detected_at_existing_render_gate(self):
        self.add_result()
        self.contract["synthesis"] = [{"id": "source", "title": "Source", "contribution": "Conditional input",
                                       "next_question": "Supply the physical map", "consumers": ["A"], "results": ["r"]}]
        self.save()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(gr.main(["--repo-root", str(self.root), "render"]), 0)
        view = self.directory / "SYNTHESIS.md"
        view.write_text(view.read_text() + "Stale edit\n")
        with contextlib.redirect_stderr(io.StringIO()) as error:
            self.assertEqual(gr.main(["--repo-root", str(self.root), "render", "--check"]), 2)
        self.assertIn("synthesis view is stale", error.getvalue())

    def test_changed_hypothesis_reopens_only_with_explicit_delta(self):
        self.add_result(outcome="negative")
        question = gr.work_digest(self.model(), self.contract["task_bindings"][TASK])
        attempt = {"id": "dead", "result": "r", "interface": "native", "work_key": "question-a",
                   "scope": "Old exact hypothesis class", "reopen_when": "A proved change of hypothesis",
                   "question": {"statement": "Prove A", "assumes": []},
                   "question_digest": question, "review": {"state": "proposed"}}
        self.intake["attempts"].append(attempt)
        self.sign_attempt(attempt)
        self.contract["task_bindings"][TASK]["assumes"] = ["A genuinely different declared hypothesis"]
        self.assertFalse(gr.launch_check(self.model(), TASK, [])["allowed"])
        self.contract["task_bindings"][TASK]["reopens"] = {"attempt": "dead", "delta": "The fixed old hypothesis is replaced by this independently justified new one."}
        self.assertTrue(gr.launch_check(self.model(), TASK, [])["allowed"])

    def test_reopening_two_obstructions_requires_both_deltas_and_a_new_question(self):
        self.add_result(outcome="negative")
        binding = self.contract["task_bindings"][TASK]
        for name, assumptions in (("first", []), ("second", ["Fixed clock"])):
            question = {"statement": binding["statement"], "assumes": assumptions}
            attempt = {"id": name, "result": "r", "interface": "native", "work_key": "question-a",
                       "scope": name, "reopen_when": "New input", "question": question,
                       "question_digest": gr.work_digest(self.model(), {**binding, **question}),
                       "review": {"state": "proposed"}}
            self.intake["attempts"].append(attempt)
            self.sign_attempt(attempt)
        first = {"attempt": "first", "delta": "Compare the two signed probes"}
        second = {"attempt": "second", "delta": "Compare two deadlines on the same record"}
        binding["reopens"] = [first, second]
        for unchanged in ([], ["Fixed clock"]):
            binding["assumes"] = unchanged
            self.assertIn("scoped no-go", " ".join(gr.launch_check(self.model(), TASK, [])["reasons"]))
        binding["assumes"] = ["Signed probes", "Two deadlines"]
        for invalid in (first, [second], [first, first, second], [first, {**second, "delta": " "}],
                        [first, None], [first, {**second, "delta": 1}]):
            binding["reopens"] = invalid
            self.assertFalse(gr.launch_check(self.model(), TASK, [])["allowed"])
        binding["reopens"] = [second, first]
        self.assertTrue(gr.launch_check(self.model(), TASK, [])["allowed"])

    def test_acceptance_is_invalidated_by_interface_or_statement_change(self):
        self.add_result()
        self.sign(self.add_app())
        self.contract["interfaces"]["native"]["normalization"] = "A different norm and coefficient"
        with self.assertRaisesRegex(gr.AssemblyError, "stale acceptance"):
            self.model()

    def test_acceptance_marker_cannot_be_replaced_by_arbitrary_green_receipt(self):
        self.add_result()
        app = self.sign(self.add_app())
        decision = self.root / "decisions.md"
        with open(decision, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("PASS every fixture\n")
        self.git("add", "decisions.md")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-q", "-m", "Unrelated receipt")
        app["review"]["decision"]["ref"] = self.git("rev-parse", "HEAD").strip()
        app["review"]["decision"]["sha256"] = hashlib.sha256(decision.read_bytes()).hexdigest()
        with self.assertRaisesRegex(gr.AssemblyError, "acceptance marker missing"):
            self.model()

    def test_and_dependencies_do_not_close_from_only_one_premise(self):
        self.add_result("ra")
        self.add_result("rb")
        self.sign(self.add_app("appb", "rb", "B"))
        self.assertEqual(gr.evaluate(self.model())["closed"], set())
        self.sign(self.add_app("appa", "ra", "A"))
        self.assertEqual(gr.evaluate(self.model())["closed"], {"A", "B"})
        self.assertNotIn("D", gr.readiness(self.model(), {"A", "B"}))

    def test_or_methods_remain_alternatives(self):
        self.contract["obligations"][1]["methods"].append({"id": "alternative", "requires": []})
        self.add_result()
        app = self.add_app(target="B")
        app["method"] = "alternative"
        self.sign(app)
        self.assertEqual(gr.evaluate(self.model())["closed"], {"B"})

    def test_hidden_cycle_in_hypothesis_bindings_fails(self):
        self.add_result(hypotheses={"h": "D is assumed"})
        self.add_app(bindings={"h": {"obligation": "D"}})
        with self.assertRaisesRegex(gr.AssemblyError, "cycle"):
            self.model()

    def test_independent_conditional_lemma_can_start_before_parent_inputs(self):
        self.assertTrue(gr.launch_check(self.model(), OTHER, [])["allowed"])
        self.contract["task_bindings"][OTHER]["start_requires"] = ["A"]
        self.assertIn("unproved start prerequisites", " ".join(gr.launch_check(self.model(), OTHER, [])["reasons"]))

    def test_brief_requires_exact_slot_and_carrier_before_dispatch(self):
        model = self.model()
        task = next(t for t in self.queue["tasks"] if t["id"] == TASK)
        path = self.root / task["brief"]
        path.write_text(path.read_text().replace("Assembly-Slot: `A`", "Assembly-Slot: `B`"))
        with self.assertRaisesRegex(gr.AssemblyError, "Assembly-Slot"):
            gr.brief_binding(self.root, task, model)

    def test_different_carrier_requires_a_typed_distinct_from_edge(self):
        binding = self.contract["task_bindings"][OTHER]
        binding.update({"interface": "other", "carrier": "other"})
        with self.assertRaisesRegex(gr.AssemblyError, "matching distinct-from edge"):
            self.model()

        edge = {"id": "B-native-other", "slot": "B", "left_interface": "native",
                "right_interface": "other", "type": "distinct-from", "reason": "Fixture carrier distinction."}
        self.contract["carrier_distinctions"].append(edge)
        binding["distinct_from"] = [edge["id"]]
        brief = self.root / "00_WORK/tasks" / f"{OTHER}.md"
        body = brief.read_text().replace("Assembly-Carrier: `native`", "Assembly-Carrier: `other`")
        body += "Assembly-Distinct-From: `B-native-other`\n"
        brief.write_text(body)
        model = self.model()
        task = next(t for t in self.queue["tasks"] if t["id"] == OTHER)
        self.assertEqual(gr.brief_binding(self.root, task, model)["distinct_from"], [edge["id"]])

    def test_same_filled_slot_and_carrier_cannot_start_again(self):
        self.add_result()
        self.sign(self.add_app())
        check = gr.launch_check(self.model(), TASK, [])
        self.assertFalse(check["allowed"])
        self.assertIn("already filled with the same carrier", " ".join(check["reasons"]))

    def test_filled_slot_different_carrier_requires_and_uses_distinct_edge(self):
        self.add_result()
        self.sign(self.add_app())
        binding = self.contract["task_bindings"][OTHER]
        binding.update({"obligations": ["A"], "slot": "A", "completion_requires": ["A"],
                        "interface": "other", "carrier": "other"})
        edge = {"id": "A-native-other", "slot": "A", "left_interface": "native",
                "right_interface": "other", "type": "distinct-from", "reason": "Fixture carrier distinction."}
        self.contract["carrier_distinctions"].append(edge)
        binding["distinct_from"] = [edge["id"]]
        brief = self.root / "00_WORK/tasks" / f"{OTHER}.md"
        text = brief.read_text().replace("Assembly-Slot: `B`", "Assembly-Slot: `A`")
        text = text.replace("Assembly-Carrier: `native`", "Assembly-Carrier: `other`")
        text += "Assembly-Distinct-From: `A-native-other`\n"
        brief.write_text(text)
        check = gr.launch_check(self.model(), OTHER, [])
        self.assertTrue(check["allowed"], check["reasons"])

    def test_different_task_label_does_not_avoid_duplicate_gate(self):
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        check = gr.launch_check(self.model(), OTHER, [self.pr()])
        self.assertFalse(check["allowed"])
        self.assertIn("same scientific work", check["reasons"][0])

    def test_different_interface_does_not_avoid_duplicate_gate(self):
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        self.contract["task_bindings"][OTHER]["interface"] = "other"
        self.contract["task_bindings"][OTHER]["carrier"] = "other"
        self.contract["carrier_distinctions"].append({
            "id": "B-native-other", "slot": "B", "left_interface": "native",
            "right_interface": "other", "type": "distinct-from", "reason": "Fixture carrier distinction."})
        self.contract["task_bindings"][OTHER]["distinct_from"] = ["B-native-other"]
        check = gr.launch_check(self.model(), OTHER, [self.pr()])
        self.assertFalse(check["allowed"])
        self.assertIn("same scientific work", check["reasons"][0])

    def test_named_independent_verification_is_allowed(self):
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        self.contract["task_bindings"][OTHER]["mode"] = "verification"
        self.assertTrue(gr.launch_check(self.model(), OTHER, [self.pr()])["allowed"])

    def test_wip_counts_live_executions_even_when_main_queue_is_planned(self):
        self.queue["limits"]["WORKER"] = 1
        check = gr.launch_check(self.model(), OTHER, [self.pr()])
        self.assertFalse(check["allowed"])
        self.assertIn("WIP is 1/1", " ".join(check["reasons"]))

    def test_live_next_resumes_existing_pr_and_never_starts_a_duplicate(self):
        actions = gr.next_actions(self.model(), [self.pr()])
        row = next(a for a in actions if a["task"] == TASK)
        self.assertEqual(row["action"], "resume")
        self.assertIn("#12", row["reasons"][0])
        self.assertEqual(row["live_executions"][0]["url"], "https://github.com/gvakhrushev/d0_15/pull/12")

    def test_live_next_blocks_resume_until_dirty_or_behind_pr_base_is_reconciled(self):
        for state in ("dirty", "behind"):
            actions = gr.next_actions(self.model(), [self.pr(mergeable_state=state)])
            row = next(a for a in actions if a["task"] == TASK)
            self.assertEqual(row["action"], "reconcile-pr-base")
            self.assertTrue(any(f"mergeable_state={state}" in reason for reason in row["reasons"]))
            ready = next(item for item in gr.ready_obligations(self.model(), actions)
                         if item["obligation"] == "A")
            self.assertEqual(ready["next_step"], "update-pr-base-before-resuming")

    def test_live_next_fails_closed_when_pr_merge_state_is_unknown(self):
        actions = gr.next_actions(self.model(), [self.pr(mergeable_state="unknown")])
        row = next(a for a in actions if a["task"] == TASK)
        self.assertEqual(row["action"], "verify-pr-merge-state")

    def test_ready_obligations_report_unlock_and_current_registered_owner(self):
        model = self.model()
        actions = gr.next_actions(model, [])
        row = next(item for item in gr.ready_obligations(model, actions) if item["obligation"] == "A")
        self.assertEqual(row["newly_ready"], ["B", "C"])
        self.assertEqual(row["newly_ready_if_proved"], 2)
        self.assertEqual(row["potential_downstream"], 3)
        self.assertEqual(row["next_step"], "control-launch-review")
        self.assertEqual(row["registered_tasks"][0]["task"], TASK)
        self.assertEqual(row["registered_tasks"][0]["action"], "eligible-for-control")

    def test_registry_budget_reports_remaining_capacity_and_safe_at_capacity_guidance(self):
        model = self.model()
        budget = gr.result_registry_budget(model)
        self.assertEqual(budget["active_results"], 0)
        self.assertEqual(budget["max_active_results"], 10)
        self.assertEqual(budget["remaining"], 10)
        self.assertEqual(budget["state"], "available")

        for index in range(10):
            self.add_result(name=f"r{index}")
        budget = gr.result_registry_budget(self.model())
        self.assertEqual(budget["remaining"], 0)
        self.assertEqual(budget["state"], "at-capacity")
        self.assertIn("Reuse or strengthen", budget["guidance"])
        self.assertIn("provenance", budget["guidance"])
        code, stdout, stderr = self.cli("--json", "next", "--offline")
        self.assertEqual(code, 0, stderr)
        self.assertEqual(json.loads(stdout)["registry_budget"], budget)

    def test_ready_obligation_surfaces_overlap_as_its_next_process_step(self):
        model = self.model()
        actions = gr.next_actions(model, [self.pr(), self.pr(number=13)])
        row = next(item for item in gr.ready_obligations(model, actions) if item["obligation"] == "A")
        self.assertEqual(row["next_step"], "resolve-overlap-through-control")
        self.assertEqual(row["registered_tasks"][0]["action"], "resolve-overlap")
        self.assertEqual([pr["number"] for pr in row["registered_tasks"][0]["live_executions"]], [12, 13])

    def test_stacked_pr_is_routed_for_source_reconciliation_not_called_a_competing_owner(self):
        parent = self.pr(branch="exp/gr-parent", head_sha="c" * 40)
        child = self.pr(number=13, branch="exp/gr-child", base_branch="exp/gr-parent",
                        base_sha="b" * 40, head_sha="d" * 40)
        actions = gr.next_actions(self.model(), [parent, child])
        row = next(item for item in actions if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-stacked-source")
        self.assertEqual(row["stacked_relations"], [{
            "parent": 12, "child": 13,
            "parent_branch": "exp/gr-parent", "child_branch": "exp/gr-child",
            "parent_head_sha": "c" * 40, "child_base_sha": "b" * 40,
            "child_head_sha": "d" * 40, "base_matches_parent_head": False,
        }])
        reason = " ".join(row["reasons"])
        self.assertIn("child base SHA differs", reason)
        self.assertIn("no new execution is authorized", reason)
        ready = next(item for item in gr.ready_obligations(self.model(), actions) if item["obligation"] == "A")
        self.assertEqual(ready["next_step"], "reconcile-stacked-source-through-control")

    def test_stacked_pr_detection_requires_same_repository_and_single_chain(self):
        parent = self.pr(branch="exp/gr-parent")
        foreign_base = self.pr(number=13, branch="exp/gr-child", base_branch="exp/gr-parent",
                               base_repo="someone-else/d0_15")
        row = next(item for item in gr.next_actions(self.model(), [parent, foreign_base]) if item["task"] == TASK)
        self.assertEqual(row["action"], "resolve-overlap")

        sibling = self.pr(number=14, branch="exp/gr-sibling", base_branch="exp/gr-parent")
        row = next(item for item in gr.next_actions(self.model(), [parent, foreign_base, sibling]) if item["task"] == TASK)
        self.assertEqual(row["action"], "resolve-overlap")

    def test_unregistered_child_pr_is_surfaced_by_exact_branch_relation(self):
        parent = self.pr(branch="exp/gr-parent", head_sha="c" * 40)
        child = self.pr(number=13, task="", branch="research/gr-child", base_branch="exp/gr-parent",
                        base_sha="b" * 40, head_sha="d" * 40)
        child["body"] = "Repository: `gvakhrushev/d0_15`\nA research-only source without Task metadata.\n"
        actions = gr.next_actions(self.model(), [parent, child])
        row = next(item for item in actions if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-stacked-source")
        self.assertEqual([item["number"] for item in row["live_executions"]], [12])
        self.assertEqual(row["related_prs"][0]["task"], None)
        self.assertEqual(row["related_prs"][0]["head_sha"], "d" * 40)
        self.assertEqual(row["stacked_relations"][0]["child_base_sha"], "b" * 40)
        self.assertFalse(row["stacked_relations"][0]["base_matches_parent_head"])
        self.assertIn("omit or differ in Task metadata", " ".join(row["reasons"]))
        ready = next(item for item in gr.ready_obligations(self.model(), actions) if item["obligation"] == "A")
        self.assertEqual(ready["next_step"], "reconcile-stacked-source-through-control")

    def test_unregistered_child_on_foreign_repository_is_not_attributed_to_owner(self):
        parent = self.pr(branch="exp/gr-parent")
        child = self.pr(number=13, branch="research/gr-child", base_branch="exp/gr-parent",
                        base_repo="someone-else/d0_15")
        child["body"] = "Research-only source without Task metadata.\n"
        row = next(item for item in gr.next_actions(self.model(), [parent, child]) if item["task"] == TASK)
        self.assertEqual(row["action"], "resume")
        self.assertNotIn("related_prs", row)

    def test_distinct_unregistered_children_are_a_source_fork_not_duplicate_owners(self):
        parent = self.pr(branch="exp/gr-parent", head_sha="c" * 40)
        child_a = self.pr(number=13, branch="research/gr-source-a", base_branch="exp/gr-parent",
                          base_sha="b" * 40, head_sha="d" * 40)
        child_b = self.pr(number=14, branch="research/gr-source-b", base_branch="exp/gr-parent",
                          base_sha="b" * 40, head_sha="e" * 40)
        child_a["body"] = "A separately scoped source.\n"
        child_b["body"] = "A different separately scoped source.\n"
        actions = gr.next_actions(self.model(), [parent, child_a, child_b])
        row = next(item for item in actions if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-source-fork")
        self.assertEqual([item["number"] for item in row["related_prs"]], [13, 14])
        self.assertEqual([item["number"] for item in row["live_executions"]], [12])
        self.assertIn("do not treat branch dependence alone as duplicate ownership", " ".join(row["reasons"]))
        ready = next(item for item in gr.ready_obligations(self.model(), actions) if item["obligation"] == "A")
        self.assertEqual(ready["next_step"], "reconcile-source-fork-through-control")

    def register_source_fork_reconciliation(self, parent, children):
        result_id = self.add_result(f"source-fork-result-{len(self.intake['results'])}")
        self.contract["source_fork_reconciliations"] = [{
            "id": "fixture-source-fork-reconciliation",
            "parent": gr._live_fork_pin(parent),
            "children": [{
                "pin": gr._live_fork_pin(child),
                "merge_base_sha": "f" * 40,
                "child_only_delta": [{
                    "status": "A", "path": f"child-{child['number']}.md",
                    "git_blob": "e" * 40, "parent_git_blob": None,
                }],
                "result_ids": [result_id],
            } for child in sorted(children, key=lambda item: item["number"])],
            "disposition": "comparison-complete-result-only",
            "reopen_when": ["Parent identity changes or child-delta path blobs change"],
        }]

    def source_fork_fixture(self):
        parent = self.pr(branch="exp/gr-parent", head_sha="c" * 40)
        children = [
            self.pr(number=13, branch="research/gr-source-a", base_branch="exp/gr-parent",
                    base_sha="b" * 40, head_sha="d" * 40),
            self.pr(number=14, branch="research/gr-source-b", base_branch="exp/gr-parent",
                    base_sha="b" * 40, head_sha="e" * 40),
        ]
        for child in children:
            child["body"] = "Independent research-only source.\n"
        return parent, children

    def test_exact_source_fork_reconciliation_suppresses_only_the_repeated_comparison(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        model = self.model()
        actions = gr.next_actions(model, [parent, *children])
        row = next(item for item in actions if item["task"] == TASK)
        self.assertEqual(row["action"], "resume")
        record = row["reconciled_source_forks"][0]
        self.assertEqual(record["id"], "fixture-source-fork-reconciliation")
        self.assertEqual([child["number"] for child in record["children"]], [13, 14])
        self.assertTrue(record["children_remain_unaccepted"])
        self.assertEqual(record["disposition"], "comparison-complete-result-only")
        ready = next(item for item in gr.ready_obligations(model, actions) if item["obligation"] == "A")
        self.assertEqual(ready["next_step"], "resume-parent-after-source-fork-comparison")

    def test_source_fork_reconciliation_reopens_on_unchecked_parent_or_changed_child_head(self):
        for changed in ("parent", "child"):
            with self.subTest(changed=changed):
                parent, children = self.source_fork_fixture()
                self.register_source_fork_reconciliation(parent, children)
                if changed == "parent":
                    parent["head"]["sha"] = "9" * 40
                else:
                    children[0]["head"]["sha"] = "8" * 40
                model = self.model()
                row = next(item for item in gr.next_actions(model, [parent, *children]) if item["task"] == TASK)
                self.assertEqual(row["action"], "reconcile-source-fork")

    def test_source_fork_reconciliation_survives_unrelated_parent_head_advance(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        parent["head"]["sha"] = "9" * 40
        parent["_assembly_source_path_blobs_complete"] = True
        parent["_assembly_source_path_blobs"] = {"child-13.md": None, "child-14.md": None}
        row = next(item for item in gr.next_actions(self.model(), [parent, *children]) if item["task"] == TASK)
        self.assertEqual(row["action"], "resume")
        record = row["reconciled_source_forks"][0]
        self.assertEqual(record["comparison_head_sha"], "c" * 40)
        self.assertEqual(record["current_parent_head_sha"], "9" * 40)
        self.assertTrue(record["parent_head_advanced_with_child_paths_unchanged"])

    def test_source_fork_reconciliation_reopens_when_parent_delta_path_changes(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        parent["head"]["sha"] = "9" * 40
        parent["_assembly_source_path_blobs_complete"] = True
        parent["_assembly_source_path_blobs"] = {"child-13.md": "f" * 40, "child-14.md": None}
        row = next(item for item in gr.next_actions(self.model(), [parent, *children]) if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-source-fork")
        self.assertIn("child-13.md", " ".join(row["reasons"]))

    def test_source_fork_reconciliation_fails_closed_on_incomplete_path_snapshot(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        parent["head"]["sha"] = "9" * 40
        parent["_assembly_source_path_blobs_complete"] = False
        row = next(item for item in gr.next_actions(self.model(), [parent, *children]) if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-source-fork")

    def test_prepare_source_fork_path_snapshots_queries_only_matching_advanced_parent(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        parent["head"]["sha"] = "9" * 40
        calls = []

        def lookup(root, sha, paths):
            calls.append((root, sha, paths))
            return {path: None for path in paths}

        model = self.model()
        gr.prepare_source_fork_path_snapshots(model, [parent, *children], self.root, lookup)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][1], "9" * 40)
        self.assertEqual(calls[0][2], ["child-13.md", "child-14.md"])
        self.assertTrue(parent["_assembly_source_path_blobs_complete"])

    def test_prepare_source_fork_path_snapshots_fails_closed_on_partial_lookup(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        parent["head"]["sha"] = "9" * 40
        gr.prepare_source_fork_path_snapshots(
            self.model(), [parent, *children], self.root, lambda *_: {"child-13.md": None})
        self.assertFalse(parent["_assembly_source_path_blobs_complete"])
        row = next(item for item in gr.next_actions(self.model(), [parent, *children]) if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-source-fork")

    def test_source_fork_reconciliation_reopens_on_child_base_or_task_change(self):
        for changed in ("base", "task"):
            with self.subTest(changed=changed):
                parent, children = self.source_fork_fixture()
                self.register_source_fork_reconciliation(parent, children)
                if changed == "base":
                    children[0]["base"]["sha"] = "7" * 40
                else:
                    children[0]["body"] = "Task: `WRK-A4D-TWO`\n"
                model = self.model()
                row = next(item for item in gr.next_actions(model, [parent, *children]) if item["task"] == TASK)
                self.assertEqual(row["action"], "reconcile-source-fork")

    def test_source_fork_reconciliation_reopens_when_a_new_descendant_appears(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        new_child = self.pr(number=15, branch="research/gr-source-c", base_branch="exp/gr-parent",
                            base_sha="b" * 40, head_sha="6" * 40)
        new_child["body"] = "A new research-only source.\n"
        model = self.model()
        row = next(item for item in gr.next_actions(model, [parent, *children, new_child]) if item["task"] == TASK)
        self.assertEqual(row["action"], "reconcile-source-fork")

    def test_source_fork_record_cannot_promote_comparison_to_acceptance(self):
        parent, children = self.source_fork_fixture()
        self.register_source_fork_reconciliation(parent, children)
        self.contract["source_fork_reconciliations"][0]["disposition"] = "accepted"
        with self.assertRaisesRegex(gr.AssemblyError, "cannot accept child evidence"):
            self.model()

    def test_unowned_ready_obligation_requires_control_registration(self):
        self.contract["task_bindings"].pop(TASK)
        self.queue["tasks"] = [task for task in self.queue["tasks"] if task["id"] != TASK]
        model = self.model()
        actions = gr.next_actions(model, [])
        row = next(item for item in gr.ready_obligations(model, actions) if item["obligation"] == "A")
        self.assertEqual(row["next_step"], "register-or-reopen-through-control")
        self.assertEqual(row["registered_tasks"], [])
        self.assertEqual(row["newly_ready_if_proved"], 2)

    def test_ready_pr_is_review_and_duplicate_owners_are_reported(self):
        row = next(a for a in gr.next_actions(self.model(), [self.pr(draft=False, lifecycle="REVIEW")]) if a["task"] == TASK)
        self.assertEqual(row["action"], "review")
        actions = gr.next_actions(self.model(), [self.pr(), self.pr(number=13)])
        row = next(a for a in actions if a["task"] == TASK)
        self.assertEqual(row["action"], "resolve-overlap")
        self.assertEqual(actions[0]["action"], "resolve-overlap")
        reason = " ".join(row["reasons"])
        self.assertIn("#12", reason)
        self.assertIn("#13", reason)
        self.assertEqual([pr["number"] for pr in row["live_executions"]], [12, 13])
        self.assertEqual(row["live_executions"][0]["lifecycle"], "IN_PROGRESS")
        self.assertIn(OTHER, {a["task"] for a in actions})

    def test_retired_binding_does_not_reappear_as_unfinished_work(self):
        self.queue["tasks"] = [t for t in self.queue["tasks"] if t["id"] != TASK]
        model = self.model()
        self.assertNotIn(TASK, {a["task"] for a in gr.next_actions(model, [])})
        actions = gr.next_actions(model, [self.pr(draft=False, lifecycle="REVIEW")])
        self.assertEqual(next(a for a in actions if a["task"] == TASK)["action"], "review")

    def test_offline_next_does_not_call_github_or_authorize_launch(self):
        self.save()
        with patch.object(task_dispatch, "open_prs") as gh:
            code, out, err = self.cli("next", "--offline")
        self.assertEqual((code, err), (0, ""))
        gh.assert_not_called()
        self.assertIn("no launch authorized", out)

    def test_commit_path_blobs_reads_exact_objects_with_one_graphql_request(self):
        commit = "a" * 40
        paths = ["README.md", "02_REGISTRY/gr_assembly/contract.json"]
        stdout = json.dumps({"data": {"repository": {
            "p0": {"oid": "b" * 40}, "p1": None,
        }}})
        completed = subprocess.CompletedProcess(args=["gh"], returncode=0, stdout=stdout, stderr="")
        with patch.object(task_dispatch.subprocess, "run", return_value=completed) as gh:
            result = task_dispatch.commit_path_blobs(self.root, commit, paths)
        self.assertEqual(result, {paths[0]: "b" * 40, paths[1]: None})
        argv = gh.call_args.args[0]
        self.assertEqual(argv[:3], ["gh", "api", "graphql"])
        query = argv[4].removeprefix("query=")
        self.assertIn(f"{commit}:{paths[0]}", query)
        self.assertIn(f"{commit}:{paths[1]}", query)

    def test_commit_path_blobs_rejects_unsafe_paths_without_network_access(self):
        with patch.object(task_dispatch.subprocess, "run") as gh:
            with self.assertRaisesRegex(ValueError, "unsafe repository path"):
                task_dispatch.commit_path_blobs(self.root, "a" * 40, ["../outside"])
        gh.assert_not_called()

    def test_failed_live_lookup_is_not_an_empty_queue(self):
        with patch.object(task_dispatch, "open_prs", side_effect=ValueError("GitHub unavailable")):
            code, out, err = self.cli("next")
        self.assertEqual(code, 2)
        self.assertNotIn("eligible-for-control", out)
        self.assertIn("unavailable", err)

    def test_missing_semantic_binding_or_brief_marker_is_rejected(self):
        del self.contract["task_bindings"][TASK]
        with self.assertRaisesRegex(gr.AssemblyError, "register a scientific interface"):
            gr.validate_queue(self.root, self.model())
        self.contract["task_bindings"][TASK] = self.binding("A", "question-a")
        (self.root / self.queue["tasks"][0]["brief"]).write_text("Base: main\n")
        with self.assertRaisesRegex(gr.AssemblyError, "exactly one Assembly"):
            gr.validate_queue(self.root, self.model())

    def test_dispatch_duplicate_gate_runs_before_launch_text(self):
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        self.save()
        out, err = io.StringIO(), io.StringIO()
        with patch.object(task_dispatch, "open_prs", return_value=[self.pr()]):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = task_dispatch.main([OTHER, "--repo-root", str(self.root)])
        self.assertEqual(code, 2)
        self.assertNotIn("Execute GitHub-first", out.getvalue())
        self.assertIn("same scientific work", err.getvalue())

    def test_lifecycle_start_failure_preserves_queue_and_brief(self):
        self.save()
        before = (self.root / "00_WORK/manifest.json").read_bytes()
        with patch.object(task_lifecycle, "ROOT", self.root), patch.object(task_lifecycle, "MANIFEST", self.root / "00_WORK/manifest.json"):
            with patch.object(task_dispatch, "open_prs", return_value=[self.pr()]):
                with self.assertRaisesRegex(task_lifecycle.LifecycleError, "existing execution"):
                    task_lifecycle.transition(TASK, "start")
        self.assertEqual((self.root / "00_WORK/manifest.json").read_bytes(), before)
        self.assertTrue((self.root / self.queue["tasks"][0]["brief"]).exists())

    def test_retire_requires_actual_accepted_completion(self):
        with self.assertRaisesRegex(gr.AssemblyError, "complete reviewable terminal"):
            gr.retirement_check(self.model(), TASK)
        self.add_result()
        self.sign(self.add_app())
        gr.retirement_check(self.model(), TASK)

    def test_manual_retirement_cannot_bypass_ready_pr_gate(self):
        self.queue["tasks"] = [t for t in self.queue["tasks"] if t["id"] != TASK]
        (self.root / f"00_WORK/tasks/{TASK}.md").unlink()
        self.save()
        event = {"number": 17, "pull_request": {"number": 17, "draft": False, "head": {"ref": "wrk/one"},
                 "body": f"Repository: `gvakhrushev/d0_15`\nTask: `{TASK}`\nClass: `WORKER`\nLifecycle: `REVIEW`\n"
                         f"Baseline: `{'a' * 40}`\nPrimary-Artifact: `proof.md`\n"}}
        with self.assertRaisesRegex(validate_pr_contract.ContractError, "complete reviewable terminal"):
            validate_pr_contract.validate_event(event, self.root)

    def test_ready_review_candidate_does_not_need_its_later_scientific_acceptance(self):
        self.add_result()
        self.add_app()
        model = self.model()
        gr.retirement_check(model, TASK)
        self.assertEqual(gr.evaluate(model)["closed"], set())
        self.assertEqual(gr.evaluate(model, submission=True)["closed"], {"A"})

    def test_ready_rejects_a_partial_result_with_remaining_physical_assumptions(self):
        self.add_result(hypotheses={"admission": "The needed admission is unproved"})
        self.add_app(bindings={"admission": {"assumption": "The needed admission is unproved"}})
        with self.assertRaisesRegex(gr.AssemblyError, "complete reviewable terminal"):
            gr.retirement_check(self.model(), TASK)

    def test_consumed_prerequisite_statement_is_bound_into_acceptance(self):
        self.add_result()
        self.sign(self.add_app(target="B"))
        self.contract["obligations"][0]["statement"] = "A weaker replacement for A"
        with self.assertRaisesRegex(gr.AssemblyError, "stale acceptance"):
            self.model()

    def test_consumed_hypothesis_contract_is_bound_into_acceptance(self):
        self.contract["obligations"][1]["methods"][0]["requires"] = []
        self.add_result(hypotheses={"h": "Exact B"})
        self.sign(self.add_app(bindings={"h": {"obligation": "B"}}))
        self.contract["obligations"][1]["statement"] = "A changed statement for the consumed B hypothesis"
        with self.assertRaisesRegex(gr.AssemblyError, "stale acceptance"):
            self.model()

    def test_unused_alternative_method_does_not_invalidate_existing_proof(self):
        self.add_result()
        self.sign(self.add_app())
        self.contract["obligations"][0]["methods"].append({"id": "another", "requires": []})
        self.assertEqual(gr.evaluate(self.model())["closed"], {"A"})

    def test_negative_result_replacement_invalidates_attempt_acceptance(self):
        self.add_result(outcome="negative")
        attempt = {"id": "dead", "result": "r", "interface": "native", "work_key": "question-a",
                   "scope": "The old exact negative theorem", "reopen_when": "A changed hypothesis",
                   "question": {"statement": "Prove A", "assumes": []},
                   "question_digest": gr.work_digest(self.model(), self.contract["task_bindings"][TASK]),
                   "review": {"state": "proposed"}}
        self.intake["attempts"].append(attempt)
        self.sign_attempt(attempt)
        self.intake["results"][0]["statement"] = "A completely different negative theorem"
        with self.assertRaisesRegex(gr.AssemblyError, "stale acceptance"):
            self.model()

    def test_case_insensitive_live_metadata_matches_the_canonical_dispatcher(self):
        candidate = self.pr()
        candidate["body"] = candidate["body"].replace("Task:", "task:").replace("Class:", "class:").replace("Lifecycle:", "lifecycle:")
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        model = self.model()
        self.assertFalse(gr.launch_check(model, OTHER, [candidate])["allowed"])
        self.assertEqual(next(a for a in gr.next_actions(model, [candidate]) if a["task"] == TASK)["action"], "resume")
        self.queue["limits"]["WORKER"] = 1
        self.contract["task_bindings"][OTHER]["work_key"] = "question-b"
        self.assertIn("WIP is 1/1", " ".join(gr.launch_check(self.model(), OTHER, [candidate])["reasons"]))

    def test_independent_verification_does_not_block_resuming_the_original_work(self):
        self.contract["task_bindings"][OTHER]["work_key"] = "question-a"
        self.contract["task_bindings"][OTHER]["mode"] = "verification"
        model = self.model()
        self.assertTrue(gr.launch_check(model, TASK, [self.pr(task=OTHER)])["allowed"])
        actions = gr.next_actions(model, [self.pr(), self.pr(task=OTHER, number=13)])
        self.assertEqual({a["action"] for a in actions}, {"resume"})

    def test_impact_reuses_existing_dependency_selector_without_replay(self):
        import research_input_closure
        with patch.object(research_input_closure, "select", return_value={"changed": ["shared.py"], "selected": [
                {"certificate": "consumer.py", "reasons": ["changed-input"]}], "provenance_ok": True}) as selector:
            report = gr.impact(self.model(), "base", "head")
        selector.assert_called_once_with(self.root.resolve(), "head", "base")
        self.assertEqual(report["certificate_selection"][0]["path"], "consumer.py")
        self.assertFalse(report["ran"])

    def test_impact_marks_snapshot_and_parent_consumer_changes(self):
        import research_input_closure
        self.add_result()
        app = self.add_app()
        model = self.model()
        changes = [self.proof["path"], self.proof["snapshot"], "route.md",
                   self.contract["route_input"]["snapshot"]]
        for path in changes:
            with self.subTest(path=path), patch.object(
                    research_input_closure, "select",
                    return_value={"changed": [path], "selected": [], "provenance_ok": True}):
                report = gr.impact(model, "base", "head")
            self.assertEqual([row["application"] for row in report["applications_to_review"]], [app["id"]])
            row = report["applications_to_review"][0]
            self.assertEqual(row["changed_paths"], [path])
            if path == "route.md":
                self.assertEqual(row["change_kinds"][path],
                                 ["named parent consumer", "pinned route input"])
            if path == self.contract["route_input"]["snapshot"]:
                self.assertEqual(row["change_kinds"][path], ["pinned route input"])

    def test_impact_marks_pinned_acceptance_decision_changes(self):
        import research_input_closure
        self.add_result()
        app = self.add_app()
        self.sign(app)
        model = self.model()
        path = "decisions.md"
        with patch.object(research_input_closure, "select", return_value={
                "changed": [path], "selected": [], "provenance_ok": True}):
            report = gr.impact(model, "base", "head")
        self.assertEqual([row["application"] for row in report["applications_to_review"]], [app["id"]])
        self.assertEqual(report["applications_to_review"][0]["change_kinds"][path],
                         ["pinned acceptance decision"])

    def test_generated_view_mutation_is_detected(self):
        self.assertEqual(self.cli("render")[0], 0)
        self.assertEqual(self.cli("render", "--check")[0], 0)
        view = (self.directory / "VIEW.md").read_text()
        self.assertIn("python3 tools/gr_assembly.py next", view)
        self.assertNotIn("python tools/", view)
        (self.directory / "VIEW.md").write_text("Fabricated closure\n")
        self.assertEqual(self.cli("render", "--check")[0], 2)

    def test_dispatch_context_uses_available_python3_command(self):
        context = gr.context(self.model(), TASK)
        self.assertIn("Check intake: python3 tools/gr_assembly.py template", context)
        self.assertNotIn("Check intake: python tools/", context)
        self.assertIn(gr.GR_GUIDE, context)
        self.assertIn("python3 -B tools/gr_assembly.py firewall", context)
        self.assertEqual(gr.context(self.model(), "unrelated"), "")

    def test_query_commands_leave_all_source_bytes_unchanged(self):
        self.save()
        before = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        for args in [("check",), ("show",), ("why", "A"), ("search", "finite"), ("attempts",),
                     ("next", "--offline"), ("template", TASK)]:
            with self.subTest(args=args):
                self.assertEqual(self.cli(*args)[0], 0)
        after = {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def finish_fixture(self):
        from test_gr_firewall import PROTOTYPE
        from gr_finish import APPLICATION
        self.add_result(hypotheses={"admission": "Access to the record", "work": "Full physical cost"})
        app = self.add_app(APPLICATION, bindings={"admission": {"assumption": "Access"},
                                                 "work": {"assumption": "Cost"}})
        self.focus()
        for name in (gr.gr_firewall.RUN, gr.gr_firewall.LEAN):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(PROTOTYPE[name], encoding="utf-8")
        self.git("init", "-qb", "main")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("add", ".")
        self.git("commit", "-qm", "one pending application")
        return app

    def add_proof(self, text, value=1):
        g = gr.gr_firewall
        with (self.root / g.ARGUMENT).open("a", encoding="utf-8") as out:
            out.write("\n" + text + "\n")
        run = self.root / g.RUN
        run.write_text(run.read_text().replace("value > 0", f"value > {value}"), encoding="utf-8")
        self.git("add", g.ARGUMENT, g.RUN)

    def test_finish_is_the_existing_goal_and_independent_acceptance_only(self):
        self.finish_fixture()
        self.assertEqual(self.cli("finish", "--require-closed")[0], 2)
        self.assertEqual(self.cli("finish", "--target", "work")[0], 0)
        for name in ("all_devices", "raw_response_terminal", "D", "a_lemma"):
            with self.subTest(name=name):
                self.assertEqual(self.cli("finish", "--target", name)[0], 2)
        self.add_result("proved")
        for name in "ABCD":
            self.sign(self.add_app("done-" + name, result="proved", target=name))
        self.save()
        code, result, _ = self.cli("finish", "--require-closed")
        self.assertEqual(code, 0)
        self.assertTrue(json.loads(result)["stop"])
        self.assertFalse(json.loads(result)["scientific_promotion"])
        self.assertEqual(self.cli("finish", "--target", "work")[0], 2)

    def test_stop_after_submission_is_per_input_and_uses_the_index(self):
        g = gr.gr_firewall
        self.finish_fixture()
        self.add_proof("> Cost\nDerivation in the same norm, in both directions.")
        result = g.compare(self.model(), "HEAD", cached=True)
        self.assertEqual(result["inputs"], ["work"])
        self.assertFalse(result["scientific_promotion"])
        self.git("commit", "-qm", "claim cost for review")
        self.assertEqual(self.cli("finish", "--target", "work")[0], 2)
        self.assertEqual(self.cli("finish", "--target", "admission")[0], 0)
        self.assertEqual(self.cli("finish", "--require-closed")[0], 2)
        self.add_proof("> Cost\nAnother local result.")
        # An unstaged promise does not redeem the staged checkpoint.
        with (self.root / g.ARGUMENT).open("a", encoding="utf-8") as out:
            out.write("> Access\n")
        with self.assertRaisesRegex(ValueError, "no physical input"):
            g.compare(self.model(), "HEAD", cached=True)

    def test_finish_pinned_substitution_then_review_unlocks_only_next_targets(self):
        g = gr.gr_firewall
        app = self.finish_fixture()
        self.focus(["Price on this clock"])
        self.git("add", g.ARGUMENT)
        self.git("commit", "-qm", "current ordered author input")
        view = gr.finish(self.model())
        self.assertEqual(view["first_author_quote"], "> Price on this clock")
        path = self.root / g.ARGUMENT
        path.write_text(path.read_text().replace("- Price on this clock", ""))
        self.add_proof("> Price on this clock\n> Access\n> Cost")
        with self.assertRaisesRegex(ValueError, "quotation alone"):
            g.compare(self.model(), "HEAD", cached=True)
        self.add_proof("The actual comparison and its norm go here.")
        self.assertEqual(g.compare(self.model(), "HEAD", cached=True)["inputs"], ["admission", "work"])
        self.git("commit", "-qm", "submit both inputs")
        self.assertEqual(gr.finish(self.model())["frontier"][0]["next"], "review")
        ref = self.git("rev-parse", "HEAD").strip()
        evidence = {"ref": ref, "path": g.ARGUMENT, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "excerpt": "> Access\n> Cost\n\nThe actual comparison and its norm go here."}
        for k in ("admission", "work"):
            app["hypothesis_map"][k] = {"evidence": evidence}
        self.save()
        self.git("add", g.INTAKE)
        self.assertEqual(g.compare(self.model(), "HEAD", cached=True)["decision"], "proposed substitution")
        self.assertEqual(self.cli("finish", "--require-closed")[0], 2)
        self.git("commit", "-qm", "pin the exact proof")
        self.sign(app)
        self.save()
        self.git("add", g.INTAKE)
        self.assertEqual(g.compare(self.model(), "HEAD", cached=True)["decision"], "accepted application")
        self.assertEqual({r["target"] for r in gr.finish(self.model())["frontier"]}, {"B", "C"})
        self.assertEqual(self.cli("finish", "--target", "D")[0], 2)

    def test_reject_quote_only_and_scope_creep(self):
        g = gr.gr_firewall
        self.finish_fixture()
        self.add_proof("> Access")
        with self.assertRaisesRegex(ValueError, "quotation alone"):
            g.compare(self.model(), "HEAD", cached=True)
        self.contract["obligations"][-1]["statement"] = "Every device and all continuations"
        self.save()
        self.git("add", gr.gr_finish.CONTRACT)
        with self.assertRaisesRegex(ValueError, "GR target"):
            g.compare(self.model(), "HEAD", cached=True)

    def test_unchanged_proof_hidden_replacement_and_assumption_inflation_fail(self):
        app = self.finish_fixture()
        for key, binding in [("work", {"obligation": "B"}), ("work", {"evidence": self.proof}),
                             ("work", {"assumption": "new name for cost"}),
                             ("extra", {"assumption": "uniqueness of all apparatus"})]:
            with self.subTest(key=key, binding=binding):
                candidate = copy.deepcopy(self.intake)
                candidate["applications"][0]["hypothesis_map"][key] = binding
                if key == "extra":
                    candidate["results"][0]["hypotheses"][key] = "unneeded extra condition"
                (self.directory / "applications.json").write_text(json.dumps(candidate))
                self.git("add", gr.gr_firewall.INTAKE)
                with self.assertRaises(ValueError):
                    gr.gr_firewall.compare(self.model(), "HEAD", cached=True)
        self.assertEqual(app["hypothesis_map"]["work"], {"assumption": "Cost"})

    def test_independent_negative_changes_route_once_and_never_promotes(self):
        self.finish_fixture()
        model = self.model()
        b = self.contract["task_bindings"][TASK]
        self.add_result("exclusion", outcome="negative")
        a = {"id": "exclusion", "result": "exclusion", "interface": "native",
             "work_key": b["work_key"], "scope": "only this input", "reopen_when": "new input",
             "question_digest": gr.work_digest(model, b),
             "question": {k: b[k] for k in ("statement", "assumes")}, "review": {"state": "proposed"}}
        self.intake["attempts"].append(a)
        self.sign_attempt(a)
        self.save()
        self.git("add", gr.gr_firewall.INTAKE)
        with patch.object(gr.gr_firewall, "TASK", TASK):
            result = gr.gr_firewall.compare(self.model(), "HEAD", cached=True)
            self.assertEqual(result["decision"], "reviewed route change")
            self.assertFalse(result["scientific_promotion"])
            change = gr.gr_progress.compare(self.root, "HEAD", cached=True)
            self.assertEqual((change["reviewed_exclusions"], change["delta_pp"]), (["exclusion"], 0))
            self.git("commit", "-qm", "review")
            duplicate = copy.deepcopy(a)
            duplicate.update(id="same-question-new-name", review={"state": "proposed"})
            self.intake["attempts"].append(duplicate)
            self.sign_attempt(duplicate)
            self.save()
            self.git("add", gr.gr_firewall.INTAKE)
            with self.assertRaisesRegex(ValueError, "no physical input"):
                gr.gr_firewall.compare(self.model(), "HEAD", cached=True)

    def test_archive_pr_has_no_number_or_branch_escape(self):
        g = gr.gr_firewall
        self.finish_fixture()
        base = self.git("rev-parse", "HEAD").strip()
        p = self.root / gr.gr_finish.SATELLITES[0] / "local.lean"
        p.parent.mkdir(parents=True)
        p.write_text("theorem standalone : True := by trivial")
        self.git("add", ".")
        self.git("commit", "-qm", "new detached lemma")
        head = self.git("rev-parse", "HEAD").strip()
        event = self.root / "event.json"
        event.write_text(json.dumps({"number": 888, "pull_request": {
            "base": {"sha": base}, "head": {"sha": head}}}))
        with patch.object(g, "ROOT", self.root.resolve()), patch.dict(
                os.environ, GITHUB_HEAD_REF="other-branch", GITHUB_EVENT_PATH=str(event)):
            with self.assertRaisesRegex(ValueError, "no physical input"):
                g.ci_check(self.model())

    def test_concurrent_main_merge_uses_actual_parents_and_only_the_pr_delta(self):
        self.finish_fixture()
        g = gr.gr_firewall
        old = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-qb", "topic")
        (self.root / "README.md").write_text("Control update.")
        self.git("add", "README.md")
        self.git("commit", "-qm", "proposal")
        head = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "main")
        path = self.root / gr.gr_finish.SATELLITES[0] / "past.lean"
        path.parent.mkdir(parents=True)
        path.write_text("theorem old : True := by trivial")
        self.git("add", ".")
        self.git("commit", "-qm", "independently integrated work")
        main = self.git("rev-parse", "HEAD").strip()
        self.git("merge", "--no-ff", "-qm", "GitHub merge", "topic")
        merge = self.git("rev-parse", "HEAD").strip()
        event = {"number": 888, "pull_request": {"head": {"sha": head}, "base": {"sha": old}}}
        with patch.object(g, "ROOT", self.root.resolve()), patch.dict(
                os.environ, GITHUB_SHA=merge, GITHUB_REF="refs/pull/888/merge"):
            self.assertEqual(g.ci_revisions(event), (main, merge))
            self.assertEqual(g.compare(self.model(), *g.ci_revisions(event))["decision"], "outside")
            with self.assertRaisesRegex(ValueError, "no physical input"):
                g.compare(self.model(), old, merge)
            with patch.dict(os.environ, GITHUB_REF="refs/pull/999/merge"):
                self.assertEqual(g.ci_revisions(event), (old, head))
            event["pull_request"]["base"]["sha"] = head
            with self.assertRaisesRegex(ValueError, "diverged"):
                g.ci_revisions(event)

    def test_reviewer_can_reject_without_claiming_progress(self):
        app = self.finish_fixture()
        app["review"] = {"state": "rejected"}
        self.save()
        self.git("add", gr.gr_firewall.INTAKE)
        outcome = gr.gr_firewall.compare(self.model(), "HEAD", cached=True)
        self.assertEqual(outcome, {"decision": "outside", "scientific_promotion": False})
        self.assertEqual(self.cli("finish", "--require-closed")[0], 2)
        self.assertEqual(self.cli("finish", "--target", "work")[0], 2)

    def test_progress_one_unit_per_mandatory_obligation_across_alternatives(self):
        self.finish_fixture()
        # D can use B or C. Both require A. Neither B nor C is individually mandatory.
        self.contract["obligations"][-1]["methods"] = [
            {"id": "direct", "requires": ["B"]}, {"id": "other", "requires": ["C"]}]
        self.add_result("proof")
        self.sign(self.add_app("a", "proof", "A"))
        self.sign(self.add_app("a-again", "proof", "A"))
        self.sign(self.add_app("b", "proof", "B"))
        self.save()
        view = gr.gr_progress.report(self.model())
        self.assertEqual((view["accepted"], view["required"], view["percent"]), (1, 2, 50))
        self.assertEqual(set(view["witnesses"]), {"A"})
        self.assertEqual(view["open"], ["D"])
        self.sign(self.add_app("d", "proof", "D"))
        self.save()
        view = gr.gr_progress.report(self.model())
        self.assertEqual(view["percent"], 100)
        self.assertTrue(view["assembly_complete"])
        self.assertFalse(view["scientific_promotion"])

    def test_progress_exact_index_receipt_no_credit_for_conditional_or_repeated_input(self):
        app = self.finish_fixture()
        g = gr.gr_firewall
        self.sign(app)
        self.save()
        self.git("add", g.INTAKE)
        self.assertEqual(self.cli("progress", "--cached", "--require-increase")[0], 2)
        self.git("commit", "-qm", "accepted conditionally with open physical inputs")
        base = self.git("rev-parse", "HEAD").strip()
        self.add_result("proved")
        accepted = self.sign(self.add_app("a-proof", "proved", "A"))
        self.save()
        self.git("add", g.INTAKE)
        # Neither an unstaged file nor a pasted report may decide an index comparison.
        snapshot = self.root / self.proof["snapshot"]
        snapshot.write_text("uncommitted")
        code, out, err = self.cli("progress", "--cached", "--require-increase")
        self.assertEqual((code, err), (0, ""))
        change = json.loads(out)
        self.assertEqual((change["gained"], change["delta_pp"]), (["A"], 25))
        self.assertEqual(change["after"]["witnesses"]["A"]["decision"], accepted["review"]["decision"])
        self.git("add", str(snapshot))
        self.assertEqual(self.cli("progress", "--cached")[0], 2)
        self.git("restore", "--staged", "--worktree", "--", str(snapshot))
        self.git("commit", "-qm", "independent proof of A")
        self.assertEqual(self.cli("progress", "--base", base, "--require-increase")[0], 0)
        self.sign(self.add_app("a-duplicate", "proved", "A"))
        self.save()
        self.git("add", g.INTAKE)
        self.assertEqual(self.cli("progress", "--cached", "--require-increase")[0], 2)

    def test_progress_freezes_the_question_and_detects_loss_even_with_net_growth(self):
        self.finish_fixture()
        self.add_result("proved")
        self.contract["obligations"].append(self.obligation("E", ["A"]))
        self.contract["obligations"][3]["methods"][0]["requires"].append("E")
        self.sign(self.add_app("a", "proved", "A"))
        c = self.sign(self.add_app("c", "proved", "C"))
        before = self.model()
        self.intake["applications"].remove(c)
        self.sign(self.add_app("b", "proved", "B"))
        self.sign(self.add_app("e", "proved", "E"))
        change = gr.gr_progress.delta(before, self.model())
        self.assertEqual((change["gained"], change["lost"], change["delta_pp"]), (["B", "E"], ["C"], 20))
        self.assertFalse(change["increased"])
        self.contract["obligations"][3]["methods"][0]["requires"].remove("C")
        with self.assertRaisesRegex(ValueError, "No comparable percentage"):
            gr.gr_progress.delta(before, self.model())

    def progress_event(self, base, *, draft=False, task="CONTROL-PLANE"):
        head = self.git("rev-parse", "HEAD").strip()
        event = self.root / "event.json"
        event.write_text(json.dumps({"number": 888, "pull_request": {
            "base": {"sha": base}, "head": {"sha": head}, "draft": draft, "body": f"Task: `{task}`"}}))
        summary = self.root / "summary.md"
        with patch.object(gr.gr_firewall, "ROOT", self.root.resolve()), patch.dict(
                os.environ, GITHUB_EVENT_PATH=str(event), GITHUB_STEP_SUMMARY=str(summary)):
            code, output, err = self.cli("progress", "--ci")
        data = json.loads(output)
        self.assertIn(data["ref"], summary.read_text())
        return code, data

    def test_archive_transfer_only_for_pinned_head_merge_and_tagged_bytes(self):
        import gr_archive as archive

        self.finish_fixture()
        self.add_result("proof")
        for ob in "ABCD":
            self.sign(self.add_app(ob.lower(), "proof", ob))
        self.save()
        item = self.root / archive.DIRECTORIES[1] / "paper/GR_old.md"
        item.parent.mkdir(parents=True)
        item.write_text("reviewed archived bytes\n")
        for name in archive.GUIDES:
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("old location\n")
        self.git("add", ".")
        self.git("commit", "-qm", "archive and complete assembly")
        recovery = self.git("rev-parse", "HEAD").strip()
        self.git("tag", archive.TAG.removeprefix("refs/tags/"), recovery)
        item.unlink()
        for name in archive.GUIDES:
            (self.root / name).write_text("recover by tag\n")
        self.git("commit", "-qam", "reduce checkout")
        head = self.git("rev-parse", "HEAD").strip()
        self.git("switch", "-qc", "current", recovery)
        self.git("commit", "--allow-empty", "-qm", "advance main")
        base = self.git("rev-parse", "HEAD").strip()
        self.git("merge", "--no-ff", "-qm", "test merge", head)
        ref = self.git("rev-parse", "HEAD").strip()
        digest, _ = archive.gr_drafts.receipt(self.root, base, ref)
        event = self.root / "pr.json"
        event.write_text(json.dumps({"number": 488, "pull_request": {
            "base": {"sha": base}, "head": {"sha": head}, "draft": False,
            "body": "Task: `CONTROL-PLANE`"}}))
        with patch.multiple(archive, HEAD=head, RECOVERY=recovery, DIGEST=digest, COPIES=1), \
                patch.object(gr.gr_firewall, "ROOT", self.root.resolve()), \
                patch.dict(os.environ, GITHUB_EVENT_PATH=str(event)):
            code, output, _ = self.cli("progress", "--ci")
            change = json.loads(output)
            self.assertEqual((code, change["gate"], change["increased"]),
                             (0, "verified archive transfer", False))
            self.assertIn(digest, gr.gr_progress.summary(change))
            self.assertEqual(self.cli("progress", "--base", base, "--require-increase")[0], 2)
            task = "CONTROL-PLANE"
            for bad in (dict(change, pr=489), dict(change, head=base), dict(change, ref=head),
                        dict(change, base=recovery), dict(change, gained=["A"]),
                        dict(change, after=dict(change["after"], witnesses={}))):
                with self.assertRaises(ValueError):
                    archive.verify(self.root, bad, task)
            with self.assertRaises(ValueError):
                archive.verify(self.root, change, TASK)
            with patch.object(archive, "DIGEST", "0" * 64), self.assertRaisesRegex(ValueError, "delta"):
                archive.verify(self.root, change, task)
            with patch.object(archive, "RECOVERY", head), self.assertRaisesRegex(ValueError, "tagged"):
                archive.verify(self.root, change, task)
            # Even a trusted tag name cannot compensate for a newer copy on the base.
            self.git("switch", "-qc", "altered", base)
            item.write_text("new archived bytes\n")
            self.git("commit", "-qam", "different contents")
            newer = self.git("rev-parse", "HEAD").strip()
            tree = self.git("rev-parse", ref + "^{tree}").strip()
            merged = self.git("commit-tree", tree, "-p", newer, "-p", head, "-m", "merge").strip()
            with self.assertRaisesRegex(ValueError, "tagged"):
                archive.verify(self.root, dict(change, base=newer, ref=merged), task)

    def test_draft_delivery_requires_a_prior_exact_receipt_and_gives_no_credit(self):
        import gr_drafts as delivery

        self.finish_fixture()
        self.add_result("proof")
        for ob in "ABCD":
            self.sign(self.add_app(ob.lower(), "proof", ob))
        self.save()
        self.git("add", ".")
        self.git("commit", "-qm", "complete test goal")
        base = self.git("rev-parse", "HEAD").strip()
        folder = self.root / delivery.PACKAGE
        folder.mkdir(parents=True)
        notice = folder / "DRAFT_C_RU.md"
        notice.write_text(delivery.NOTICE + "\n", encoding="utf-8")
        proof = folder / "work/C3/GR_example.md"
        proof.parent.mkdir(parents=True)
        proof.write_text("Source with no scientific acceptance\n")
        self.git("add", delivery.PACKAGE)
        self.git("commit", "-qm", "candidate")
        change = gr.gr_progress.compare(self.root, base)
        key = "december-c"
        task = "CONTROL-PLANE"
        digest, _ = delivery.receipt(self.root, base, "HEAD")
        with self.assertRaisesRegex(ValueError, "receipt"):
            delivery.verify(self.root, change, key, task)

        # The authority lands before the material, never inside it.
        self.git("switch", "-qc", "approved", base)
        (self.root / delivery.GUIDE).write_text(f"| `{key}` | `{digest}` | approved delta |\n")
        self.git("add", delivery.GUIDE)
        self.git("commit", "-qm", "pin reviewed candidate")
        approved = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", change["ref"], "--", delivery.PACKAGE)
        self.git("commit", "-qm", "deliver identical candidate")
        head = self.git("rev-parse", "HEAD").strip()
        signed = gr.gr_progress.compare(self.root, approved)
        self.assertEqual(delivery.verify(self.root, signed, key, task)["receipt"], digest)
        self.assertEqual(self.progress_event(approved)[0], 2)
        self.assertEqual(self.cli("progress", "--base", approved, "--require-increase")[0], 2)
        event = self.root / "draft-event.json"
        event.write_text(json.dumps({"number": 888, "pull_request": {
            "base": {"sha": approved}, "head": {"sha": head}, "draft": False,
            "body": f"Task: `{task}`\nDraft-Material: {key}\r\n"}}))
        with patch.object(gr.gr_firewall, "ROOT", self.root.resolve()), patch.dict(
                os.environ, GITHUB_EVENT_PATH=str(event)):
            code, output, _ = self.cli("progress", "--ci")
        data = json.loads(output)
        self.assertEqual((code, data["gate"], data["gained"]), (0, "verified draft material", []))
        self.assertFalse(data["scientific_promotion"])
        self.assertFalse(data["increased"])
        self.assertIn(digest, gr.gr_progress.summary(data))
        for modified in (dict(signed, lost=["A"]), dict(signed, reviewed_exclusions=["r"]),
                         dict(signed, after=dict(signed["after"], witnesses={})),
                         dict(signed, scope="GR task"), dict(signed, base=base)):
            with self.assertRaises(ValueError):
                delivery.verify(self.root, modified, key, task)
        with self.assertRaises(ValueError):
            delivery.verify(self.root, signed, key, TASK)
        proof.write_text("Changed after review\n")
        self.git("add", str(proof))
        self.git("commit", "-qm", "stale receipt")
        with self.assertRaisesRegex(ValueError, "receipt"):
            delivery.verify(self.root, gr.gr_progress.compare(self.root, approved), key, task)
        notice.write_text("Undeclared status\n")
        self.git("add", str(notice))
        self.git("commit", "-qm", "lost boundary")
        with self.assertRaisesRegex(ValueError, "scientific boundary"):
            delivery.verify(self.root, gr.gr_progress.compare(self.root, approved), key, task)

    def test_draft_delivery_rejects_mixed_and_ambiguous_submissions(self):
        import gr_drafts as delivery

        key = "december-b"
        field = f"Draft-Material: {key}\n"
        for body in (field + field, field + "draft-material: \n", "Draft-Material: ../other"):
            with self.assertRaises(ValueError):
                delivery.declaration(body)
        addition = ("000000", "100644", "A")
        notice = delivery.PACKAGE + "DRAFT_B_RU.md"
        name = delivery.PACKAGE + "work/B1/file.py"
        for path in (gr.gr_firewall.ARGUMENT, gr.gr_firewall.INTAKE, delivery.GUIDE,
                     gr.gr_finish.CONSUMER, "02_REGISTRY/claims.csv", "AGENTS.md", "01_BOOKS/X.md",
                     "tools/gr_progress.py", delivery.PACKAGE + "work/C2/file.py",
                     delivery.PACKAGE.rstrip("/") + "_copy/file.md"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                delivery.check_paths(key, {notice: addition, name: addition, path: addition})
        for mode in (("100644", "000000", "D"), ("100644", "100644", "M"),
                     ("000000", "120000", "A"), ("000000", "100755", "A")):
            with self.assertRaises(ValueError):
                delivery.check_paths(key, {notice: addition, name: mode})

    def test_past_bills_require_a_unique_digest_for_the_four_edits(self):
        import gr_drafts as d

        key = "comparison-receipts"
        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        files = {folder + path: ("100644", "100644", "M") for path in (
            "PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md", "Preparation.lean",
            "check_scene_clock.py")}
        self.assertEqual(d.check_paths(key, files), d.GUIDE)
        done = {"assembly_complete": True}
        change = dict(base="base", ref="head", before=done, after=done, gained=[], lost=[],
                      reviewed_exclusions=[], scope="GR dependency")
        line = f"| `{key}` | `{'a' * 64}` | reviewed |\n"
        for lines in ("", line * 2, line.replace(key, "comparison-reserve"),
                      line.replace(key, "comparison-funding")):
            guide = d.NOTICE + "\n" + lines
            with self.subTest(approvals=lines), patch.object(d.guard, "GitTree", return_value=lambda _: guide), \
                    patch.object(d, "receipt", return_value=("a" * 64, files)):
                with self.assertRaisesRegex(ValueError, "receipt"):
                    d.verify(self.root, change, key, "CONTROL-PLANE")

    def test_clock_receipt_cannot_add_revisions_or_overwrite_other_inputs(self):
        import gr_drafts as d

        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        key = "comparison-clocks"
        add, edit = ("000000", "100644", "A"), ("100644", "100644", "M")
        paths = {folder + "check_" + name + ".py": add for name in (
            "archive_clock", "order_origin", "order_stream", "scene_clock", "service_clock")}
        paths[folder + "order_stream.py"] = add
        for name in ("ComparisonStorage.lean", "Preparation.lean", "replay_bridge.py",
                     "LOCAL_BALANCE_RU.md", "ONE_COMPARISON_RU.md", "PRECISION_COST_RU.md",
                     "PREPARATION_RU.md", "PRICE_OF_ORDER_RU.md"):
            paths[folder + name] = edit
        self.assertEqual(len(paths), 14)
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for path, valid in paths.items():
            partial = paths.copy()
            del partial[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, partial)
            for mode in (edit if valid == add else add, ("100644", "000000", "D"),
                         (valid[0], "120000", valid[2]), (valid[0], "100755", valid[2])):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        for other in ("00_WORK/manifest.json", "README.md", d.GUIDE,
                      folder + "OBSERVATIONS_RU.md", folder + "JUMP_DESCENT_RU.md"):
            with self.subTest(extra=other), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, other: edit})

    def test_d18_d19_requires_exact_additions_and_originals(self):
        import gr_drafts as d

        key = "december-d18-d19"
        addition = ("000000", "100644", "A")
        paths = dict.fromkeys(d.D18_D19, addition)
        self.assertEqual(len(paths), 31)
        self.assertEqual(d.check_paths(key, paths), d.D18_D19_NOTICE)
        for path in paths:
            rest = paths.copy()
            del rest[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, rest)
            with self.subTest(substitute=path), self.assertRaises(ValueError):
                d.check_paths(key, {**rest, d.GUIDE: addition})
            for mode in (("100644", "100644", "M"), ("000000", "120000", "A"),
                         ("000000", "100755", "A")):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        with self.assertRaises(ValueError):
            d.check_paths(key, {**paths, d.guard.RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md": addition})
        status = {"assembly_complete": True}
        change = dict(base="base", ref="copy", scope="GR dependency", before=status,
                      after=status, gained=[], lost=[], reviewed_exclusions=[])
        with patch.object(d, "receipt", return_value=("0" * 64, paths)), \
                patch.object(d.guard, "git", return_value=d.D18_D19_ORIGINALS) as query:
            with self.assertRaisesRegex(ValueError, "Missing the original D18"):
                d.verify(self.root, change, key, "CONTROL-PLANE")
            query.assert_called_once_with(self.root, "rev-list", "--max-count=1",
                                          d.D18_D19_ORIGINALS, "--not", "copy")

    def test_experiment_references_exclude_scientific_owners_and_archives(self):
        import gr_drafts as d

        key = "experiment-references"
        edit = ("100644", "100644", "M")
        paths = {"04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py": edit,
                 "tools/test_cert_artifact_freshness.py": edit}
        for folder, stem in (("BlackHoleCapacity", "bh_capacity"),
                             ("FiniteHodgeComplex", "finite_hodge"),
                             ("GravityEH", "eh_response")):
            for suffix in ("manifest", "summary"):
                paths[f"05_EXPERIMENTS/{folder}/{stem}_{suffix}.json"] = edit
        for p in ("CriticalCollapseDSS/dss_echo_lattice_summary", "CriticalCollapseDSS/dss_prl2026_manifest",
                  "FiniteHodgeComplex/no_axion_finite_cochain_summary"):
            paths["05_EXPERIMENTS/" + p + ".json"] = edit
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for path in paths:
            subset = paths.copy()
            del subset[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, subset)
            for mode in (("000000", "100644", "A"), ("100644", "000000", "D"),
                         ("100644", "100755", "M"), ("100644", "120000", "M")):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        for path in (d.GUIDE, "02_REGISTRY/claims.csv", "03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean",
                     "90_ARCHIVE/d0_branch_recovery_2026_12_04/branch_manifest.json.gz"):
            with self.subTest(extra=path), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, path: edit})

    def test_affine_replay_is_limited_to_three_existing_programs(self):
        import gr_drafts as d

        batch = "affine-replay"
        edit = ("100644", "100644", "M")
        paths = {p: edit for p in d.AFFINE_REPLAYS}
        self.assertEqual(len(paths), 3)
        self.assertEqual(d.check_paths(batch, paths), d.GUIDE)
        for p in paths:
            rest = {f: mode for f, mode in paths.items() if f != p}
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(batch, rest)
            with self.subTest(substitution=p), self.assertRaises(ValueError):
                d.check_paths(batch, {**rest, p + ".bak": edit})
            for mode in (("100644", "100755", "M"), ("000000", "100644", "A")):
                with self.subTest(path=p, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(batch, {**paths, p: mode})
        for p in (d.GUIDE, d.guard.RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md"):
            with self.subTest(extra=p), self.assertRaises(ValueError):
                d.check_paths(batch, {**paths, p: edit})

    def test_link_repairs_cannot_replace_files_or_edit_the_notices(self):
        import gr_drafts as d

        key = "december-links"
        edit = ("100644", "100644", "M")
        paths = {d.PACKAGE + "work/" + name + "_RU.md": edit for name in d.LINK_REPAIRS}
        self.assertEqual(len(paths), 16)
        self.assertEqual(d.check_paths(key, paths), d.B_NOTICE)
        for p in paths:
            other = {f: mode for f, mode in paths.items() if f != p}
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, other)
            with self.subTest(substitution=p), self.assertRaises(ValueError):
                d.check_paths(key, {**other, d.PACKAGE + "work/B42/RESULT_RU.md": edit})
            for mode in (("000000", "100644", "A"), ("100644", "120000", "T")):
                with self.subTest(path=p, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, p: mode})
        for p in (d.B_NOTICE, d.PACKAGE + "work/B4-09/lemma3.py"):
            with self.subTest(extra=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: edit})

    def test_published_example_links_only_change_the_existing_guide(self):
        import gr_drafts as d

        batch = "core-published-examples"
        edit = ("100644", "100644", "M")
        paths = {d.CORE_NOTICE: edit}
        self.assertEqual(d.check_paths(batch, paths), d.CORE_NOTICE)
        for invalid in ({}, {d.GUIDE: edit}, {**paths, d.TRACK_RUNNER: edit},
                        {d.CORE_NOTICE: ("000000", "100644", "A")},
                        {d.CORE_NOTICE: ("100644", "100755", "M")},
                        {d.CORE_NOTICE: ("100644", "120000", "T")}):
            with self.subTest(paths=invalid), self.assertRaises(ValueError):
                d.check_paths(batch, invalid)

    def test_prefix_arithmetic_only_updates_the_two_existing_programs(self):
        import gr_drafts as d

        batch = "core-prefix-arithmetic"
        edit = ("100644", "100644", "M")
        paths = {
            "04_CERTIFICATES/vp_track28_condensed_liquid_propinquity.py": edit,
            "04_CERTIFICATES/vp_track29_condensed_to_gr.py": edit,
        }
        self.assertEqual(d.check_paths(batch, paths), d.CORE_NOTICE)
        for name in paths:
            rest = {p: mode for p, mode in paths.items() if p != name}
            with self.subTest(missing=name), self.assertRaises(ValueError):
                d.check_paths(batch, rest)
            with self.subTest(replaced=name), self.assertRaises(ValueError):
                d.check_paths(batch, {**rest, name + ".bak": edit})
            for mode in (("000000", "100644", "A"), ("100644", "000000", "D"),
                         ("100644", "100755", "M"), ("100644", "120000", "T")):
                with self.subTest(name=name, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(batch, {**paths, name: mode})
        for extra in (d.GUIDE, d.CORE_NOTICE, d.TRACK_RUNNER, d.CORE_REPORT,
                      d.guard.RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                d.check_paths(batch, {**paths, extra: edit})

    def test_core_regressions_only_modify_reviewed_files(self):
        import gr_drafts as d

        batch = "core-regressions"
        files = [d.CORE_NOTICE, d.CORE_REPORT, d.CORE_DIR + "R5CliffordFockDichotomy.lean",
                 "04_CERTIFICATES/vp_track10_r5_selection_boundary.py",
                 "04_CERTIFICATES/vp_track21_typed_bridges_grfinish_wiring.py",
                 "04_CERTIFICATES/vp_track22_inhomogeneous_gr_spectral_action.py",
                 "04_CERTIFICATES/vp_track23_einstein_maxwell_spectral_a4.py"]
        updated = ("100644", "100644", "M")
        paths = dict.fromkeys(files, updated)
        self.assertEqual(d.check_paths(batch, paths), d.CORE_NOTICE)
        for p in files:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(batch, {k: v for k, v in paths.items() if k != p})
            for mode in (("000000", "100644", "A"), ("100644", "120000", "T"),
                         ("100644", "100755", "M"), ("100644", "000000", "D")):
                with self.subTest(replaced=p, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(batch, {**paths, p: mode})
        for p in (d.TRACK_RUNNER, d.SUPPORT, d.IMPORTS, d.GUIDE, "02_REGISTRY/gr_assembly/GRFinish.lean"):
            with self.subTest(extra=p), self.assertRaises(ValueError):
                d.check_paths(batch, {**paths, p: updated})

    def test_comparison_snapshot_excludes_earlier_inputs_and_ongoing_work(self):
        import gr_drafts as d

        key = "comparison-archive"
        add = ("000000", "100644", "A")
        paths = dict.fromkeys(d.OBSERVATIONS_535, add)
        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        self.assertEqual(len(paths), 40)
        self.assertTrue(all(p.startswith(folder) for p in paths))
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for path in paths:
            partial = paths.copy()
            del partial[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, partial)
            with self.subTest(renamed=path), self.assertRaises(ValueError):
                d.check_paths(key, {**partial, folder + "next.lean": add})
            for mode in (("100644", "100644", "M"), ("000000", "120000", "A"),
                         ("000000", "100755", "A"), ("100644", "000000", "D")):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        for other in ("README.md", "00_WORK/manifest.json", "00_WORK/STATUS.md",
                      "00_WORK/tasks/CTRL-D0-PARALLEL-PROGRAM.md", folder + "OBSERVATIONS_RU.md",
                      folder + "check_readout.py", d.guard.RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md"):
            with self.subTest(extra=other), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, other: ("100644", "100644", "M")})

    def test_repetition_and_carried_readings_have_separate_receipts(self):
        import gr_drafts as d

        root = d.PACKAGE + "work/D8/M1/"
        addition = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        studies = {
            "december-m1-repetition": ("REPEAT_ORIGIN_RU.md", "check_repeat_origin.py"),
            "december-m1-two-signs": ("TWO_SIGNS_RU.md", "check_two_signs.py", "two_signs.txt"),
            "december-m1-finite-trials": (
                "FINITE_TRIALS_RU.md", "check_finite_trials.py", "finite_trials.txt"),
            "december-m1-carried": ("CARRIED_RU.md", "check_carried.py", "carried.txt"),
        }
        for key, names in studies.items():
            paths = {root + name: addition for name in names}
            self.assertEqual(d.check_paths(key, paths), d.GUIDE)
            for other in studies.keys() - {key}:
                cross = {root + name: addition for name in studies[other]}
                for wrong in (cross, {**paths, **cross}):
                    with self.subTest(batch=key, cross=wrong), self.assertRaises(ValueError):
                        d.check_paths(key, wrong)
            for path in paths:
                rest = paths.copy()
                del rest[path]
                with self.subTest(removed=path), self.assertRaises(ValueError):
                    d.check_paths(key, rest)
                for mode in (edit, ("000000", "100755", "A"), ("000000", "120000", "A")):
                    with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                        d.check_paths(key, {**paths, path: mode})
            for extra in (root + "check_m1.py", root + "SUBSTITUTION_RU.md", d.GUIDE,
                          "02_REGISTRY/gr_assembly/GRFinish.lean", "00_WORK/manifest.json"):
                with self.subTest(batch=key, extra=extra), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, extra: edit})

    def test_substitution_appendix_does_not_authorize_changes_to_the_m1_ledger(self):
        import gr_drafts as d

        key = "december-m1-substitution"
        base = d.PACKAGE + "work/D8/M1/"
        addition = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        files = {base + filename: addition
                 for filename in ("SUBSTITUTION_RU.md", "check_substitution.py", "substitution.txt")}
        self.assertEqual(d.check_paths(key, files), d.GUIDE)
        for path in files:
            rest = files.copy()
            del rest[path]
            with self.subTest(removed=path), self.assertRaises(ValueError):
                d.check_paths(key, rest)
            for bad in (edit, ("000000", "100755", "A"), ("000000", "120000", "A")):
                with self.subTest(name=path, mode=bad), self.assertRaises(ValueError):
                    d.check_paths(key, {**rest, path: bad})
            for other in ("M1_LEDGER_RU.md", "check_m1.py", "check_paid_lift.py", "replay.txt",
                          "AMPLITUDE_RU.md", "check_amplitude.py", "amplitude.txt"):
                with self.subTest(name=path, replacement=other), self.assertRaises(ValueError):
                    d.check_paths(key, {**rest, base + other: addition})
        for path in (d.GUIDE, d.PACKAGE + "README.md", "00_WORK/manifest.json",
                     "02_REGISTRY/gr_assembly/GRFinish.lean"):
            with self.subTest(extra=path), self.assertRaises(ValueError):
                d.check_paths(key, {**files, path: edit})

    def test_m1_jump_keeps_the_previous_ledger_and_limits_new_inputs(self):
        import gr_drafts as d

        folder = d.PACKAGE + "work/D8/M1/"
        key = "december-m1-jump"
        edit, new = ("100644", "100644", "M"), ("000000", "100644", "A")
        paths = {folder + p: edit for p in ("M1_LEDGER_RU.md", "check_m1.py", "replay.txt")}
        paths[folder + "check_jump_profile.py"] = new
        paths[folder + "check_paid_lift.py"] = new
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for path, change in paths.items():
            partial = paths.copy()
            del partial[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, partial)
            for mode in (edit if change == new else new, ("100644", "000000", "D"),
                         (change[0], "100755", change[2]), (change[0], "120000", change[2])):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        for other in (d.GUIDE, d.guard.RESEARCH + "D0_GR_CLOSURE_CONTRACT_RU.md",
                      d.PACKAGE + "work/D8/check_record.py", folder + "other.py"):
            with self.subTest(extra=other), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, other: edit})

    def test_b10c_delivery_preserves_input_operators_and_replay_logs(self):
        import gr_drafts as d

        folder = d.PACKAGE + "work/"
        key = "december-b10c"
        edit = ("100644", "100644", "M")
        paths = {folder + p: edit for p in ("B9/jitter.py", "B10c/tree.py", "B10c/RESULT_RU.md")}
        paths[folder + "B10c/test_tree.py"] = ("000000", "100644", "A")
        self.assertEqual(d.check_paths(key, paths), folder + "B10c/RESULT_RU.md")
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {f: mode for f, mode in paths.items() if f != p})
            with self.subTest(replaced=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: ("100644", "120000", "T")})
        for p in ("B10c/tree_output.txt", "B10c/check.py", "B9/check.py", "B4-06b/check.py"):
            with self.subTest(changed=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, folder + p: edit})
        with self.assertRaises(ValueError):
            d.check_paths(key, {**paths, folder + "B10c/test_tree.py": edit})

    def test_d8_reading_and_reference_are_separate_additions(self):
        import gr_drafts as d

        folder = d.PACKAGE + "work/D8/M1/"
        add = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        reading = ("ONE_READING_RU.md", "check_one_reading.py", "one_reading.txt")
        reference = ("FIXED_COMPARISON_RU.md", "check_fixed_comparison.py")
        handover = ("HANDOVER_RU.md", "check_handover.py")
        event = ("FIRST_EVENT_RU.md", "check_first_event.py")
        batches = (("december-m1-one-reading", reading),
                   ("december-m1-fixed-comparison", reference),
                   ("december-m1-handover", handover),
                   ("december-m1-first-event", event))
        for key, names in batches:
            paths = {folder + name: add for name in names}
            self.assertEqual(d.check_paths(key, paths), d.GUIDE)
            for other_key, group in batches:
                if key == other_key:
                    continue
                other = {folder + name: add for name in group}
                for wrong in (other, {**paths, **other}):
                    with self.subTest(batch=key, files=wrong), self.assertRaises(ValueError):
                        d.check_paths(key, wrong)
            for path in paths:
                missing = paths.copy()
                del missing[path]
                with self.subTest(removed=path), self.assertRaises(ValueError):
                    d.check_paths(key, missing)
                for mode in (edit, ("000000", "100755", "A"), ("000000", "120000", "A")):
                    with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                        d.check_paths(key, {**paths, path: mode})
            for extra in (folder + "check_m1.py", folder + "M1_LEDGER_RU.md", d.GUIDE,
                          "02_REGISTRY/gr_assembly/GRFinish.lean", "00_WORK/manifest.json"):
                with self.subTest(batch=key, extra=extra), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, extra: edit})

    def test_amplitude_appendix_does_not_authorize_changes_to_the_m1_ledger(self):
        import gr_drafts as d

        key = "december-m1-amplitude"
        base = d.PACKAGE + "work/D8/M1/"
        addition = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        files = {base + filename: addition
                 for filename in ("AMPLITUDE_RU.md", "check_amplitude.py", "amplitude.txt")}
        self.assertEqual(d.check_paths(key, files), d.GUIDE)
        for path in files:
            rest = files.copy()
            del rest[path]
            with self.subTest(removed=path), self.assertRaises(ValueError):
                d.check_paths(key, rest)
            for bad in (edit, ("000000", "100755", "A"), ("000000", "120000", "A")):
                with self.subTest(name=path, mode=bad), self.assertRaises(ValueError):
                    d.check_paths(key, {**rest, path: bad})
            for other in ("M1_LEDGER_RU.md", "check_m1.py", "check_paid_lift.py", "replay.txt"):
                with self.subTest(name=path, replacement=other), self.assertRaises(ValueError):
                    d.check_paths(key, {**rest, base + other: addition})
        for path in (d.GUIDE, d.PACKAGE + "README.md", "00_WORK/manifest.json"):
            with self.subTest(extra=path), self.assertRaises(ValueError):
                d.check_paths(key, {**files, path: edit})

    def test_b42_margin_delivery_excludes_expected_results_and_operators(self):
        import gr_drafts as d

        folder = d.PACKAGE + "work/B42/"
        key = "december-b42"
        paths = {folder + f: ("100644", "100644", "M")
                 for f in ("margin_near.py", "RESULT_RU.md")}
        self.assertEqual(d.check_paths(key, paths), folder + "RESULT_RU.md")
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {f: mode for f, mode in paths.items() if f != p})
            with self.subTest(replaced=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: ("100644", "120000", "T")})
        for p in ("near_output.txt", "symbol_check.py", "kernel_check.py"):
            with self.subTest(changed=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, folder + p: ("100644", "100644", "M")})

    def test_december_checks_exclude_reports_and_require_every_existing_input(self):
        import gr_drafts as d

        batch = "december-checks"
        scripts = d.PACKAGE + "scripts/"
        edit = ("100644", "100644", "M")
        names = ("README.md", "run.py", "test_replay.py", "lattice_modes.py",
                 "length_test.py", "order_names.py", "order_question.py", "repaired_star.py",
                 "repo_crosscheck.py", "retained_letters.py", "skew.py", "staggered.py",
                 "weak_limit.py")
        paths = {scripts + f: edit for f in names}
        self.assertEqual(len(paths), 13)
        self.assertEqual(d.check_paths(batch, paths), scripts + "README.md")
        for name in paths:
            rest = {p: mode for p, mode in paths.items() if p != name}
            with self.subTest(missing=name), self.assertRaises(ValueError):
                d.check_paths(batch, rest)
            with self.subTest(substitute=name), self.assertRaises(ValueError):
                d.check_paths(batch, {**rest, scripts + "expected/order_question.txt": edit})
            for mode in (("000000", "100644", "A"), ("100644", "000000", "D"),
                         ("100644", "100755", "M"), ("100644", "120000", "T")):
                with self.subTest(name=name, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(batch, {**paths, name: mode})
        for extra in (d.GUIDE, scripts + "axis.py", scripts + "frame_rows.py",
                      scripts + "expected/axis.txt", scripts + "expected/frame_rows.txt"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                d.check_paths(batch, {**paths, extra: edit})

    def test_cold_replay_cannot_deliver_other_calculations_or_reports(self):
        import gr_drafts as d

        scripts = d.PACKAGE + "scripts/"
        paths = {scripts + f: ("100644", "100644", "M")
                 for f in ("lattice_spectrum.py", "run.py", "README.md")}
        paths[scripts + "test_replay.py"] = ("000000", "100644", "A")
        key = "december-replay"
        self.assertEqual(d.check_paths(key, paths), scripts + "README.md")
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {f: mode for f, mode in paths.items() if f != p})
            with self.subTest(replaced=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: ("100644", "120000", "T")})
        for p in ("axis.py", "frame_rows.py", "expected/axis.txt", "expected/frame_rows.txt"):
            with self.subTest(changed=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, scripts + p: ("100644", "100644", "M")})

    def test_book_review_sources_only_updates_the_existing_journal(self):
        import gr_drafts as d

        journal = "02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md"
        key = "book-review-sources"
        edit = ("100644", "100644", "M")
        self.assertEqual(d.check_paths(key, {journal: edit}), d.GUIDE)
        for mode in (("000000", "100644", "A"), ("100644", "100755", "M"),
                     ("100644", "120000", "T"), ("100644", "000000", "D")):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                d.check_paths(key, {journal: mode})
        for other in (d.GUIDE, "01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md",
                      "03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean"):
            for extra in ({other: edit}, {journal: edit, other: edit}):
                with self.subTest(paths=extra), self.assertRaises(ValueError):
                    d.check_paths(key, extra)

    def test_book_review_receipt_does_not_cover_the_worker_or_the_books(self):
        import gr_drafts as d

        path = "02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md"
        key = "book-review"
        add = ("000000", "100644", "A")
        self.assertEqual(d.check_paths(key, {path: add}), d.GUIDE)
        with self.assertRaises(ValueError):
            d.check_paths(key, {})
        for mode in (("100644", "100644", "M"), ("000000", "120000", "A"),
                     ("000000", "100755", "A"), ("100644", "000000", "D")):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                d.check_paths(key, {path: mode})
        for other in ("00_WORK/manifest.json", "00_WORK/tasks/WRK-D0-BOOKS-AND-CLEANUP.md",
                      "01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md",
                      "02_REGISTRY/claims.csv", "02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md",
                      path.replace("REVIEW_RU.md", "README.md")):
            with self.subTest(replaced=other), self.assertRaises(ValueError):
                d.check_paths(key, {other: add})
            with self.subTest(extra=other), self.assertRaises(ValueError):
                d.check_paths(key, {path: add, other: ("100644", "100644", "M")})

    def test_observer_receipt_is_specific_to_one_transition(self):
        import gr_drafts as d

        key = "comparison-observers"
        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        paths = {folder + name: ("100644", "100644", "M") for name in (
            "PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md", "Preparation.lean",
            "check_scene_clock.py")}
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for name in paths:
            with self.subTest(omitted=name), self.assertRaises(ValueError):
                d.check_paths(key, {p: mode for p, mode in paths.items() if p != name})
        done = {"assembly_complete": True}
        change = dict(base="old", ref="new", before=done, after=done, gained=[], lost=[],
                      reviewed_exclusions=[], scope="GR dependency")
        table = d.NOTICE + f"\n| `{key}` | `{'a' * 64}` | observers |"
        stale = d.NOTICE + f"\n| `comparison-carry` | `{'a' * 64}` | carry |"
        for prior in (d.NOTICE, stale, table.replace("a" * 64, "b" * 64), table + "\n" + table):
            with self.subTest(prior=prior), patch.object(d, "receipt", return_value=("a" * 64, paths)), \
                    patch.object(d.guard, "GitTree", side_effect=[lambda _: prior, lambda _: table]):
                with self.assertRaisesRegex(ValueError, "receipt"):
                    d.verify(self.root, change, key, "CONTROL-PLANE")

    def test_carry_receipt_rejects_swapped_approvals_for_the_same_four_paths(self):
        import gr_drafts as d

        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        paths = {folder + name: ("100644", "100644", "M") for name in (
            "PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md", "Preparation.lean",
            "check_scene_clock.py")}
        key = "comparison-carry"
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        done = {"assembly_complete": True}
        change = dict(base="base", ref="head", before=done, after=done, gained=[], lost=[],
                      reviewed_exclusions=[], scope="GR dependency")
        guide = "\n".join((d.NOTICE, f"| `{key}` | `{'a' * 64}` | carry |",
                          f"| `comparison-reserve` | `{'b' * 64}` | reserve |"))
        for label, wrong in ((key, "b"), ("comparison-reserve", "a")):
            with self.subTest(label=label), patch.object(d.guard, "GitTree", return_value=lambda _: guide), \
                    patch.object(d, "receipt", return_value=(wrong * 64, paths)):
                with self.assertRaisesRegex(ValueError, "receipt"):
                    d.verify(self.root, change, label, "CONTROL-PLANE")

    def test_width_delivery_requires_the_actual_historical_merge(self):
        import gr_drafts as d
        from unittest.mock import patch

        key = "december-width"
        addition = ("000000", "100644", "A")
        paths = {d.WIDTH_NOTICE: addition}
        self.assertEqual(d.check_paths(key, paths), d.WIDTH_NOTICE)
        for other in ({}, {d.WIDTH_NOTICE: ("100644", "100644", "M")},
                      {d.WIDTH_NOTICE: ("000000", "120000", "A")},
                      {**paths, d.GUIDE: addition},
                      {**paths, "90_ARCHIVE/d0_m1_necessity_2026_12_23/tower/Tower.lean": addition}):
            with self.subTest(paths=other), self.assertRaises(ValueError):
                d.check_paths(key, other)
        status = {"assembly_complete": True}
        change = dict(base="base", ref="copy", scope="GR research", before=status,
                      after=status, gained=[], lost=[], reviewed_exclusions=[])
        with patch.object(d, "receipt", return_value=("a" * 64, paths)), \
                patch.object(d.guard, "git", return_value=d.WIDTH_MERGE + "\n") as git:
            with self.assertRaisesRegex(ValueError, "Missing the reviewed width history"):
                d.verify(None, change, key, "CONTROL-PLANE")
            git.assert_called_once_with(None, "rev-list", "--max-count=1", d.WIDTH_MERGE,
                                        "--not", "copy")

    def test_additional_drafts_only_allow_twelve_new_regular_files(self):
        import gr_drafts as d

        key = "december-additions"
        add = ("000000", "100644", "A")
        paths = {p: add for p in d.ADDITIONS}
        self.assertEqual(len(paths), 12)
        self.assertEqual(d.check_paths(key, paths), d.PACKAGE + "DRAFT_ADDITIONS_RU.md")
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {name: add for name in paths if name != p})
            for mode in (("100644", "100644", "M"), ("000000", "120000", "A"),
                         ("000000", "100755", "A"), ("100644", "000000", "D")):
                with self.subTest(path=p, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, p: mode})
        for extra in (d.GUIDE, d.PACKAGE + "DRAFT_D_RU.md", d.PACKAGE + "work/D8/OUTPUT.txt",
                      d.PACKAGE + "work/D8/transport/GRID_RU.md", "tools/gr_drafts.py"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, extra: add})

    def test_funding_and_reserve_receipts_are_not_interchangeable(self):
        import gr_drafts as d

        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        paths = {folder + name: ("100644", "100644", "M") for name in (
            "PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md", "Preparation.lean",
            "check_scene_clock.py")}
        receipts = {"comparison-reserve": "1" * 64, "comparison-funding": "2" * 64}
        guide = d.NOTICE + "\n" + "".join(
            f"| `{name}` | `{value}` | reviewed |\n" for name, value in receipts.items())
        done = {"assembly_complete": True}
        change = dict(base="base", ref="head", before=done, after=done, gained=[], lost=[],
                      reviewed_exclusions=[], scope="GR dependency")
        for name, digest in receipts.items():
            with self.subTest(batch=name), patch.object(d.guard, "GitTree", return_value=lambda _: guide), \
                    patch.object(d, "receipt", return_value=(digest, paths)):
                result = d.verify(self.root, change, name, "CONTROL-PLANE")
                self.assertEqual((result["batch"], result["receipt"]), (name, digest))
                other, = set(receipts) - {name}
                with self.assertRaisesRegex(ValueError, "receipt"):
                    d.verify(self.root, change, other, "CONTROL-PLANE")
                with self.assertRaises(ValueError):
                    d.check_paths(name, {**paths, "README.md": ("100644", "100644", "M")})

    def test_retained_reserve_requires_four_existing_regular_files(self):
        import gr_drafts as d

        folder = d.guard.RESEARCH + "sources/d0_condensed_observations_2026-12-29/"
        key = "comparison-reserve"
        edit = ("100644", "100644", "M")
        paths = {folder + name: edit for name in (
            "PRECISION_COST_RU.md", "PRICE_OF_ORDER_RU.md", "Preparation.lean",
            "check_scene_clock.py")}
        self.assertEqual(d.check_paths(key, paths), d.GUIDE)
        for path in paths:
            partial = paths.copy()
            del partial[path]
            with self.subTest(missing=path), self.assertRaises(ValueError):
                d.check_paths(key, partial)
            for mode in (("000000", "100644", "A"), ("100644", "000000", "D"),
                         ("100644", "120000", "M"), ("100644", "100755", "M")):
                with self.subTest(path=path, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(key, {**paths, path: mode})
        for other in (d.GUIDE, "00_WORK/manifest.json", folder + "ComparisonStorage.lean",
                      folder + "check_jump_descent.py"):
            with self.subTest(extra=other), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, other: edit})

    def test_b409_replay_repair_preserves_programs_and_outputs(self):
        import gr_drafts as d

        key = "december-b409"
        notice, levels, one = [d.B409 + name for name in ("README.md", "levels.py", "one_coord.py")]
        edit = ("100644", "100644", "M")
        paths = {notice: ("000000", "100644", "A"), d.B_NOTICE: edit, levels: edit, one: edit}
        self.assertEqual(d.check_paths(key, paths), notice)
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {k: v for k, v in paths.items() if k != p})
            with self.subTest(replaced=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: ("100644", "120000", "T")})
        for p in (d.B409 + "one_coord_output.txt", d.B409 + "window.py", d.GUIDE, d.SUPPORT):
            with self.subTest(extra=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: edit})

        before = {levels: "x = 1\nif __name__ == '__main__': run()\n",
                  one: "y = 2\ndef ricci_check(): old()\ndef modes(): keep()\n"}
        after = {d.B_NOTICE: d.NOTICE, levels: before[levels].replace("if __name__", "class Flat: pass\nif __name__"),
                 one: before[one].replace("old()", "checked()")}
        d.check_b409_sources(before.get, after.get)
        for p, token in ((d.B_NOTICE, d.NOTICE), (levels, "x = 1"), (levels, "run()"), (one, "y = 2"), (one, "keep()")):
            with self.subTest(changed=token), self.assertRaises(ValueError):
                d.check_b409_sources(before.get, {**after, p: after[p].replace(token, "")}.get)

    def test_grid_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-grid-heat", 11, 17, "vp_lean_depth_audit.py")

    def test_flrw_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-flrw-series", 8, 19, "vp_track19_connes_latremoliere.py")

    def test_typed_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-typed-readings", 8, 20, "vp_track20_curved_bianchi_seeley_dewitt.py")

    def test_radial_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-radial-action", 8, 21, "vp_track21_typed_bridges_grfinish_wiring.py")

    def test_charged_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-charged-series", 8, 22, "vp_track22_inhomogeneous_gr_spectral_action.py")

    def test_friedmann_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-friedmann-scaling", 8, 23, "vp_track23_einstein_maxwell_spectral_a4.py")

    def test_kottler_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-kottler-flow", 8, 24, "vp_track24_friedmann_gilkey_ym.py")

    def test_rnds_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-rnds-quartic", 8, 25, "vp_track25_kottler_sm_rg.py")

    def test_charged_rates_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-charge-rates", 8, 26, "vp_track26_rnds_higgs_rg.py")

    def test_condensed_metrics_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-condensed-metrics", 8, 27, "vp_track27_rn_thermo_qcd_rg.py")

    def test_descent_and_metrics_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-descent-and-metrics", 8, 28, "vp_track28_condensed_liquid_propinquity.py")

    def test_variation_focusing_and_mass_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-variation-focusing-and-mass", 14, 29, "vp_track29_condensed_to_gr.py")

    def test_agreement_and_row_error_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-agreement-and-row-error", 8, 32, "vp_track32_condensed_positive_energy_kerr_newman.py")

    def test_comparison_boundaries_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-comparison-boundaries", 7, 33, "vp_track33_two_verifier_condensed_gr_finish.py")

    def test_local_evidence_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-local-evidence", 8, 34, "vp_track34_two_verifier_contradiction_seams.py")

    def test_frame_response_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-frame-response", 10, 35, "vp_track35_resource_closure_and_42_realization.py")

    def test_fixed_grid_readout_draft_preserves_sources_and_existing_checks(self):
        self.check_example_batch("core-fixed-grid-readout", 7, 37, "vp_track37_causal_interval_and_geodesic_closure.py")

    def check_example_batch(self, batch, count, previous, script_before):
        import gr_drafts as d

        addition = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        paths = {p: edit for p in (d.SUPPORT, d.IMPORTS, d.CORE_REPORT, d.CORE_NOTICE, d.TRACK_RUNNER)}
        imports, rows, commands = "", "", ""
        for number, (script, modules) in d.TRACK_BATCHES[batch][1].items():
            paths["04_CERTIFICATES/" + script] = addition
            commands += f'    ("Track {number}", "{script}"),\n'
            for module in modules:
                file = module.replace(".", "/") + ".lean"
                paths["03_FORMALIZATION/" + file] = addition
                imports += "import " + module + "\n"
                rows += f"{module},{file},EXPLICIT_SUPPORT,04_CERTIFICATES/{script}\n"
        self.assertEqual(len(paths), count)
        self.assertEqual(d.check_paths(batch, paths), d.CORE_NOTICE)
        for other in d.TRACK_BATCHES.keys() - {batch}:
            with self.subTest(other=other), self.assertRaises(ValueError):
                d.check_paths(other, paths)
        with self.assertRaises(ValueError):
            d.check_paths("core-support", paths)
        for extra in (d.GUIDE, "02_REGISTRY/claims.csv", gr.gr_firewall.ARGUMENT,
                      gr.gr_finish.CONSUMER, d.CORE_DIR + "CoreFamily.lean",
                      "04_CERTIFICATES/vp_lean_depth_audit.py", "tools/gr_drafts.py"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                d.check_paths(batch, {**paths, extra: edit})
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(batch, {k: v for k, v in paths.items() if k != p})
            for mode in (("100644", "000000", "D"), ("000000", "120000", "A"),
                         edit if paths[p] == addition else addition):
                with self.subTest(path=p, mode=mode), self.assertRaises(ValueError):
                    d.check_paths(batch, {**paths, p: mode})

        marker = "## Воспроизведение из корня репозитория\n"
        runner = f'    ("Track {previous}", "{script_before}"),\n'
        before = {d.SUPPORT: "old\n", d.IMPORTS: "import D0.A\n",
                  d.TRACK_RUNNER: runner + "]\n", d.CORE_NOTICE: d.NOTICE + "\n" + marker + "old\n"}
        after = {d.SUPPORT: before[d.SUPPORT] + rows, d.IMPORTS: before[d.IMPORTS] + imports,
                 d.TRACK_RUNNER: runner + commands + "]\n",
                 d.CORE_NOTICE: before[d.CORE_NOTICE].replace(marker, "two sections\n" + marker)}
        d.check_track_indexes(batch, before.get, after.get)
        for altered in ("", runner * 2):
            with self.subTest(previous=altered), self.assertRaises(ValueError):
                old = {**before, d.TRACK_RUNNER: before[d.TRACK_RUNNER].replace(runner, altered)}
                d.check_track_indexes(batch, old.get, after.get)
        for p in after:
            for replacement in ("overwrite\n" + after[p], after[p] + "extra\n"):
                with self.subTest(tampered=p), self.assertRaises(ValueError):
                    d.check_track_indexes(batch, before.get, {**after, p: replacement}.get)
        for p, changes in ((d.SUPPORT, rows), (d.IMPORTS, imports), (d.TRACK_RUNNER, commands)):
            for line in changes.splitlines(keepends=True):
                for altered in ("", line * 2):
                    with self.subTest(path=p, row=line), self.assertRaises(ValueError):
                        d.check_track_indexes(batch, before.get, {**after, p: after[p].replace(line, altered)}.get)

    def test_core_support_restricts_paths_and_both_index_changes(self):
        import gr_drafts as d

        key = "core-support"
        addition = ("000000", "100644", "A")
        edit = ("100644", "100644", "M")
        modules = [f"Example{i:02d}" for i in range(15)]
        scripts = ["vp_lean_depth_audit"] + [f"vp_example{i}" for i in range(17)]
        paths = {d.CORE_NOTICE: addition, d.CORE_REPORT: addition, d.SUPPORT: edit, d.IMPORTS: edit}
        paths.update({d.CORE_DIR + name + ".lean": addition for name in modules})
        paths.update({"04_CERTIFICATES/" + name + ".py": addition for name in scripts})
        self.assertEqual(d.check_paths(key, paths), d.CORE_NOTICE)
        for extra in (d.GUIDE, "02_REGISTRY/claims.csv", gr.gr_firewall.ARGUMENT,
                      gr.gr_finish.CONSUMER, "tools/gr_drafts.py", "02_REGISTRY/gr_assembly/GRFinish.lean",
                      d.CORE_DIR + "Other.lean", d.CORE_DIR + "../Other.lean", "04_CERTIFICATES/vp_extra.py"):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, extra: addition})
        for p in paths:
            with self.subTest(missing=p), self.assertRaises(ValueError):
                d.check_paths(key, {k: v for k, v in paths.items() if k != p})
            with self.subTest(replaced=p), self.assertRaises(ValueError):
                d.check_paths(key, {**paths, p: ("000000", "120000", "A")})

        before = {d.IMPORTS: "import D0.A\nimport D0.Z\n", d.SUPPORT: "old record\n"}
        rows = "".join(f"D0.GRClosure.{m},D0/GRClosure/{m}.lean,EXPLICIT_SUPPORT,"
                       "04_CERTIFICATES/vp_lean_depth_audit.py\n" for m in modules)
        imports = "".join(f"import D0.GRClosure.{m}\n" for m in modules)
        after = {d.IMPORTS: f"import D0.A\n{imports}import D0.Z\n", d.SUPPORT: before[d.SUPPORT] + rows}
        d.check_core_indexes(paths, before.get, after.get)
        for replacement in (rows, after[d.SUPPORT].replace("EXPLICIT_SUPPORT", "CLAIM"),
                            after[d.SUPPORT] + rows, after[d.SUPPORT].replace("old", "new")):
            with self.assertRaisesRegex(ValueError, "EXPLICIT_SUPPORT"):
                d.check_core_indexes(paths, before.get, {**after, d.SUPPORT: replacement}.get)
        for replacement in (imports, before[d.IMPORTS], after[d.IMPORTS] + imports,
                            after[d.IMPORTS].replace("D0.A", "D0.B"), after[d.IMPORTS] + "axiom x : False\n"):
            with self.assertRaisesRegex(ValueError, "imports"):
                d.check_core_indexes(paths, before.get, {**after, d.IMPORTS: replacement}.get)

    def test_progress_covers_gr_modules_pilot_and_registered_sources_only(self):
        p = gr.gr_progress
        self.add_result()
        self.proof["path"] = p.SOURCES + "one_clock/owner.py"
        model = self.model()
        for path in ("03_FORMALIZATION/D0/Geometry/A4DComparisonJetNonselection.lean",
                     "03_FORMALIZATION/D0/Geometry/NonvacuumBrinkmannStencil.lean",
                     "03_FORMALIZATION/D0/Research/D0GRProof.lean",
                     p.PILOT + "direct/round88/proof.md", p.PILOT + "open/check_open.py",
                     "02_REGISTRY/gr_assembly/decisions/evidence.md",
                     p.SOURCES + "d0_full42_interval_banach_2026-10-22/RESULT.json",
                     p.SOURCES + "one_clock/extra.py"):
            with self.subTest(path=path):
                self.assertNotEqual(p.scope(model, model, {path}, "CONTROL-PLANE", {}), "outside")
        others = {"01_BOOKS/BOOK_03.md", "03_FORMALIZATION/D0/Foundation/VerificationCore.lean",
                  "02_REGISTRY/gr_assembly/examples/source_replay.json",
                  "03_FORMALIZATION/D0/Algebra/Group.lean", ".github/workflows/guards.yml",
                  p.PILOT + "pilot_status.py", p.SOURCES + "one_clock_other/extra.py",
                  p.SOURCES + "d0_cmb_heat_window_2026_11_26/check.py"}
        self.assertEqual(p.scope(model, model, others, None, {}), "outside")

    def stage_lean_views(self, claim="old", *, theorem="same", status="OPEN",
                         gravity=True, support="", bound=False):
        import generate_lean_views as views

        registry = self.root / "02_REGISTRY"
        (registry / "claims.csv").write_text(
            "claim_id,lean_module,lean_theorem,lean_status,release_status,assumption_ids\n"
            + (f"FIELD,D0.Gravity.Response,{theorem},{status},PROOF-TARGET,\n" if gravity else "")
            + f"BIT,D0.Example.{claim},bit,LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS,CERT-CLOSED,"
              f"{'AX' if bound else ''}\n")
        (registry / "assumptions.csv").write_text(
            "assumption_id,lean_name,lean_file,claim_id,used_by_theorem\n"
            "AX,variable,D0/Gravity/Data.lean,FIELD,same\n")
        (registry / "formal_support.csv").write_text("lean_module\n" + support)
        for path, render in ((views.ALL, views.render_all), (views.CLAIMMAP, views.render_claimmap)):
            dst = self.root / path.relative_to(views.ROOT)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(render(registry).encode())
        self.git("add", "02_REGISTRY", "03_FORMALIZATION")

    def test_progress_compares_complete_lean_records_against_both_git_trees(self):
        self.finish_fixture()
        self.stage_lean_views()
        self.git("commit", "-qm", "one gravity row and one unrelated row")
        base = self.git("rev-parse", "HEAD").strip()
        self.stage_lean_views("new")
        self.assertEqual(gr.gr_progress.compare(self.root, base, cached=True)["scope"], "outside")
        self.git("commit", "-qm", "regenerate both files for the unrelated module")
        self.stage_lean_views("new", theorem="changed")
        # Index and working tree can differ from the revision whose CI event is being tested.
        self.assertEqual(self.progress_event(base)[1]["gate"], "informational")
        for changes in ({"theorem": "changed"}, {"status": "LEAN_PROVED"},
                        {"gravity": False}, {"support": "D0.Gravity.Other\n"}, {"bound": True}):
            with self.subTest(changes=changes):
                self.stage_lean_views("new", **changes)
                self.git("commit", "-qm", "change one protected field")
                self.assertEqual(self.progress_event(base)[1]["gate"], "STOP")
                self.assertEqual(self.progress_event(base, draft=True)[1]["gate"], "draft")

    def test_progress_retains_stale_manual_and_mixed_dependencies(self):
        self.finish_fixture()
        self.stage_lean_views()
        self.git("commit", "-qm", "baseline")
        base = self.git("rev-parse", "HEAD").strip()
        self.stage_lean_views("new")
        paths = sorted(gr.gr_progress.LEAN_INDEXES)
        for name in paths:
            with self.subTest(name=name):
                self.stage_lean_views("new")
                with (self.root / name).open("a") as f:
                    f.write("-- unregistered change\n")
                self.git("add", name)
                self.git("commit", "-qm", "manual edit")
                self.assertEqual(self.progress_event(base)[1]["gate"], "STOP")
        stale = self.git("rev-parse", "HEAD").strip()
        self.stage_lean_views("new")
        self.git("commit", "-qm", "exact regenerated views")
        self.assertEqual(self.progress_event(stale)[1]["gate"], "STOP")
        other = self.root / "03_FORMALIZATION/D0/Mixed.lean"
        other.write_text("import D0.Gravity.Response\n")
        self.git("add", "03_FORMALIZATION")
        self.git("commit", "-qm", "common index and direct import")
        code, result = self.progress_event(base)
        self.assertEqual((code, result["gate"], result["dependency"]["source"]),
                         (2, "STOP", "03_FORMALIZATION/D0/Mixed.lean"))

    def test_progress_follows_gr_dependency_in_a_mixed_book_pr_and_its_removal(self):
        self.finish_fixture()
        base = self.git("rev-parse", "HEAD").strip()
        book = self.root / "01_BOOKS/BOOK_07_GRAVITY.md"
        book.parent.mkdir(exist_ok=True)
        book.write_text("See D0_GR_CLOSURE_CONTRACT_RU.md")
        interval = self.root / "05_EXPERIMENTS/CausalIntervals"
        interval.mkdir(parents=True)
        driver = interval / "check_price.py"
        driver.write_text("from fractions import Fraction")
        self.git("add", ".")
        self.git("commit", "-qm", "book and unrelated experiment")
        self.assertEqual(self.progress_event(base)[1]["gate"], "informational")
        driver.write_text("import check_gr_execution as clock")
        self.git("add", "05_EXPERIMENTS")
        pending = gr.gr_progress.compare(self.root, base, cached=True)
        self.assertEqual(pending["dependency"]["reference"], "check_gr_execution")
        self.git("commit", "-qm", "apply the clock to the experiment")
        linked = self.git("rev-parse", "HEAD").strip()
        driver.write_text("uncommitted edit")
        code, data = self.progress_event(base)
        self.assertEqual((code, data["scope"], data["delta_pp"]), (2, "GR dependency", 0))
        self.assertIn("05_EXPERIMENTS/CausalIntervals/check_price.py", (self.root / "summary.md").read_text())
        self.assertEqual(self.progress_event(base, draft=True)[1]["gate"], "draft")
        self.git("rm", "-qf", "05_EXPERIMENTS/CausalIntervals/check_price.py")
        self.git("commit", "-qm", "remove the only visible dependency")
        code, data = self.progress_event(linked)
        self.assertEqual((code, data["dependency"]["side"]), (2, "before"))

    def test_progress_reads_the_experiments_own_guide_only(self):
        self.finish_fixture()
        package = self.root / "90_ARCHIVE/neutral"
        package.mkdir(parents=True)
        (package / "README.md").write_text("[§7](../../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md)")
        self.git("add", "90_ARCHIVE")
        self.git("commit", "-qm", "record the source of the archived calculation")
        base = self.git("rev-parse", "HEAD").strip()
        other = self.root / "90_ARCHIVE/neutral_other"
        other.mkdir()
        (other / "calc.py").write_text("x = 1")
        self.git("add", "90_ARCHIVE")
        self.git("commit", "-qm", "unrelated helper")
        self.assertEqual(self.progress_event(base)[1]["gate"], "informational")
        (package / "calc.py").write_text("x = 1")
        self.git("add", "90_ARCHIVE")
        self.git("commit", "-qm", "new helper for the existing proof")
        code, data = self.progress_event(base)
        self.assertEqual((code, data["dependency"]["source"]), (2, "90_ARCHIVE/neutral/README.md"))

    def test_withdrawal_is_loss_only_in_exact_draft_and_cannot_modify_a_proof(self):
        import gr_withdrawal as withdrawal

        g = gr.gr_firewall
        self.finish_fixture()
        self.add_result("proof")
        app = self.add_app("verified", "proof", "A")
        value = gr.application_digest(self.model(), app)
        decision = self.directory / "reviews/old.md"
        decision.parent.mkdir()
        decision.write_text(f"Assembly-Acceptance: verified {value}\n")
        note = self.root / g.RESEARCH / "sources/fixture.md"
        note.write_text("Original theorem and internal decision")
        self.git("add", ".")
        self.git("commit", "-qm", "internal signature")
        app["review"] = {"state": "accepted", "by": "Codex", "digest": value,
                         "decision": {"ref": self.git("rev-parse", "HEAD").strip(),
                                      "path": decision.relative_to(self.root).as_posix(),
                                      "sha256": hashlib.sha256(decision.read_bytes()).hexdigest()}}
        self.save()
        self.git("add", ".")
        self.git("commit", "-qm", "record internal signature")
        base = self.git("rev-parse", "HEAD").strip()

        app["review"] = {"state": "proposed"}
        self.save()
        note.write_text("Original theorem")
        self.git("add", ".")
        pin = withdrawal.documents_digest([note.relative_to(self.root).as_posix()], g.GitTree(self.root, ""))
        with patch.object(gr, "LEGACY_REVIEW_HEAD", base), patch.object(withdrawal, "DOCUMENTS", pin):
            def allowed():
                self.git("add", "-A")
                return withdrawal.is_withdrawal(self.root, base, "")
            self.assertFalse(allowed())  # incomplete removal
            decision.unlink()
            self.assertTrue(allowed())
            for name in [g.ARGUMENT, g.RUN, g.LEAN, g.INTAKE, note]:
                path = self.root / name
                saved = path.read_text()
                if name == g.INTAKE:
                    path.write_text(saved.replace("Synthetic result proof", "Replacement result"))
                else:
                    path.write_text(saved + " changed")
                self.assertFalse(allowed(), name)
                path.write_text(saved)
            self.assertTrue(allowed())
            self.git("commit", "-qm", "withdraw internal signature")
            code, data = self.progress_event(base, draft=True)
            self.assertEqual((code, data["gate"], data["lost"]), (0, "withdrawal", ["A"]))
            self.assertFalse(data["increased"])
            self.assertEqual(self.progress_event(base)[0], 2)
            self.assertEqual(self.cli("progress", "--base", base, "--require-increase")[0], 2)

    def test_external_decisions_cannot_be_withdrawn_as_internal(self):
        from gr_withdrawal import withdrawn
        for by, external in [("Codex", True), ("Outsider", False)]:
            row = {"review": {"state": "accepted", "by": by, "external": external}}
            with self.assertRaisesRegex(ValueError, "external decision"):
                withdrawn({"applications": [], "attempts": [row]})

    def test_progress_ready_gate_uses_task_and_paths_without_blocking_other_projects(self):
        self.finish_fixture()
        base = self.git("rev-parse", "HEAD").strip()
        (self.root / "README.md").write_text("Now at 100% according to this report")
        self.git("add", "README.md")
        self.git("commit", "-qm", "non-research governance")
        code, data = self.progress_event(base)
        self.assertEqual((code, data["gate"], data["delta_pp"]), (0, "informational", 0))
        self.assertEqual(self.progress_event(base, task=TASK)[0], 2)
        p = self.root / "02_REGISTRY/research/sources/another_gr_branch/result.md"
        p.parent.mkdir(parents=True)
        p.write_text("Just another GR report")
        self.git("add", str(p))
        self.git("commit", "-qm", "renaming the branch cannot bypass the check")
        self.assertEqual(self.progress_event(base, draft=True)[0], 0)
        code, data = self.progress_event(base)
        self.assertEqual((code, data["gate"], data["delta_pp"]), (2, "STOP", 0))
        self.add_result("proved")
        self.sign(self.add_app("a", "proved", "A"))
        self.save()
        self.git("add", gr.gr_firewall.INTAKE)
        self.git("commit", "-qm", "pin reviewed A")
        code, data = self.progress_event(base)
        self.assertEqual((code, data["gate"], data["delta_pp"]), (0, "increase", 25))
        text = (self.root / "summary.md").read_text()
        self.assertIn(data["after"]["witnesses"]["A"]["digest"], text)
        self.assertIn(data["after"]["witnesses"]["A"]["reviewer"], text)

    def test_lean_audit_compares_source_ranges_not_declaration_counts(self):
        f = gr.gr_finish
        log = "GR_PRIOR old 1 3\nGR_USED " + f.ROOT_THEOREM + "\nGR_CHECKED " + f.ROOT_THEOREM
        self.assertFalse(f.parse_audit(log, [(4, 7)])["scientific_promotion"])
        self.assertEqual(f.parse_audit(log, [])["remaining_inputs"], ["Limits", "Admission", "Work"])
        applied = "GR_REMAINS #[D0.GRFinish.Family.Limits, D0.GRFinish.Family.Work]\n" + log
        self.assertEqual(f.parse_audit(applied, [])["remaining_inputs"], ["Limits", "Work"])
        with self.assertRaisesRegex(ValueError, "outside the consumer"):
            f.parse_audit(log, f.changed_ranges("a\nb\nc", "a\nb2\nc"))
        with self.assertRaisesRegex(ValueError, "not checked"):
            f.parse_audit("GR_USED another", [])

    def test_path_traversal_is_rejected(self):
        self.proof["snapshot"] = gr.DIRECTORY + "/sources/../../../outside.md"
        self.add_result()
        with self.assertRaisesRegex(gr.AssemblyError, "unsafe repository path"):
            self.model()


def load_tests(loader, tests, pattern):
    """Run helper controls in the existing assembly guard."""
    import test_d0_helper_routes
    import test_gr_firewall
    import test_gr_team

    for module in (test_d0_helper_routes, test_gr_firewall, test_gr_team):
        tests.addTests(loader.loadTestsFromModule(module))
    return tests


if __name__ == "__main__":
    unittest.main()
