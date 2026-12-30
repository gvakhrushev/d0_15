#!/usr/bin/env python3
"""Focused dispatch regressions; GitHub calls are mocked, Git writes use local test repos."""
from __future__ import annotations

import contextlib
import io
import json
import pathlib
import posixpath
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import task_dispatch as dispatch
from test_check_criteria import CriteriaTests

TASK = "EXP-TEST-001"
BRANCH = "exp/test-001"


def pr(number=12, task=TASK, lifecycle="IN_PROGRESS", draft=True, branch=BRANCH):
    return {
        "number": number, "state": "open", "html_url": f"https://github.com/{dispatch.REPO}/pull/{number}",
        "body": (f"Task: `{task}`\n" if task else "") + f"Lifecycle: `{lifecycle}`\n",
        "draft": draft, "mergeable_state": "clean", "head": {"ref": branch, "sha": "a" * 40},
    }


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = pathlib.Path(self.temp.name)
        (self.root / "00_WORK/tasks").mkdir(parents=True)
        self.queue()
        (self.root / f"00_WORK/tasks/{TASK}.md").write_text(
            f"Base: `main`\nBranch: `{BRANCH}`\nPrimary artifact: `memo.md`\n", encoding="utf-8",
        )

    def queue(self, state="PLANNED", present=True):
        tasks = [{"id": TASK, "class": "EXPENSIVE", "state": state,
                  "brief": f"00_WORK/tasks/{TASK}.md"}] if present else []
        (self.root / "00_WORK/manifest.json").write_text(json.dumps({"tasks": tasks}), encoding="utf-8")

    def run_dispatch(self, pages=None, extra=(), error=None, raw=None):
        result = subprocess.CompletedProcess([], 0, stdout=raw if raw is not None else json.dumps(pages or [[]]))
        out, err = io.StringIO(), io.StringIO()
        with patch.object(dispatch.subprocess, "run", return_value=result, side_effect=error) as gh:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = dispatch.main([TASK, "--repo-root", str(self.root), *extra])
        return code, out.getvalue(), err.getvalue(), gh

    def test_new_launch_requires_successful_lookup_and_planned_queue(self):
        code, out, err, gh = self.run_dispatch()
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Open execution: none (GitHub checked)", out)
        self.assertIn("open the Draft PR", out)
        command = gh.call_args.args[0]
        self.assertIn("--paginate", command)
        self.assertIn("--slurp", command)
        self.assertEqual(command[command.index("--method") + 1], "GET")
        self.assertEqual(gh.call_args.kwargs["cwd"], self.root.resolve())

    def test_programme_focus_survives_new_resume_review_and_offline_resolution(self):
        scenarios = [
            (None, (), "Open execution: none (GitHub checked)"),
            ([[pr()]], (), "Resume this PR"),
            ([[pr(draft=False, lifecycle="REVIEW")]], (), "Continue review"),
            (None, ("--offline",), "no launch authorized"),
        ]
        for pages, extra, action in scenarios:
            with self.subTest(action=action):
                code, out, err, _ = self.run_dispatch(pages, extra=extra)
                self.assertEqual((code, err), (0, ""))
                self.assertIn(action, out)
                self.assertEqual(out.count(dispatch.M1_METHOD), 1)
                self.assertIn("second observer", out)
                self.assertIn("our rule and every alternative", out)
                self.assertIn("Stop if neither outcome", out)
                self.assertIn("tools/check_criteria.py", out)
                self.assertEqual(out.count("#prospective-minimality-and-physical-execution"), 1)
                self.assertIn("Reuse pinned proof owners", out)
                self.assertIn("exact missing parent substitution", out)
                self.assertIn("missing application/changed route", out)
                self.assertNotIn("verdict/PASS-FAIL", out)

    def test_scoped_stop_in_dispatch_preserves_history_and_review(self):
        import gr_assembly as gr

        root, tid = gr.ROOT, gr.gr_firewall.TASK
        model = gr.load(root)
        decision = {"stop": True, "frontier": [], "quantifier": "one admitted family",
                    "progress": {"accepted": 5, "required": 5}}

        def run(*, state="clean", review=False, offline=False):
            entry = pr(334, tid, "REVIEW" if review else "IN_PROGRESS", not review, gr.gr_firewall.BRANCH)
            entry["mergeable_state"] = state
            out = io.StringIO()
            with patch.object(gr, "load", return_value=model), patch.object(dispatch, "open_prs", return_value=[entry]):
                with contextlib.redirect_stdout(out):
                    self.assertEqual(dispatch.main([tid] + (["--offline"] if offline else [])), 0)
            return out.getvalue()

        for kwargs, expected in [({}, "Keep this PR"), ({"state": "dirty"}, "Update this PR against its base"),
                                 ({"offline": True}, "no launch authorized"), ({"review": True}, "Continue review")]:
            with self.subTest(kwargs=kwargs), patch.object(gr, "finish", return_value=decision):
                text = run(**kwargs)
                self.assertIn(expected, text)
                self.assertIn("5/5 accepted", text)
                self.assertEqual(text.count(gr.GR_STOP), 1)
                self.assertIn("one admitted family", text)
                self.assertIn("RAW-216", text)
                self.assertIn("finish --require-closed", text)
                self.assertNotIn("Resume this PR", text)
                self.assertNotIn("finish --target", text)
                self.assertIn("original task", text)
                for assumption in model["contract"]["task_bindings"][tid]["assumes"]:
                    self.assertIn(assumption, text)

        out = io.StringIO()
        with patch.object(gr, "load", return_value=model), patch.object(gr, "finish", return_value=decision):
            with contextlib.redirect_stdout(out):
                self.assertEqual(gr.main(["next", "--offline"]), 0)
        actions = json.loads(out.getvalue())["actions"]
        stopped = [row["task"] for row in actions if gr.GR_STOP in " ".join(row["reasons"])]
        self.assertEqual(stopped, [tid])
        self.assertTrue(all(row["action"] == "unverified-planning" for row in actions))

        # Even an empty frontier cannot establish acceptance on its own.
        with patch.object(gr, "finish", return_value={"stop": False, "frontier": []}):
            text = run()
        self.assertIn("Resume this PR", text)
        self.assertIn("finish --target", text)
        self.assertNotIn(gr.GR_STOP, text)

    def test_entry_points_and_generated_briefs_share_the_m1_method(self):
        import task_brief_scaffold
        import validate_agent_protocol

        root = pathlib.Path(dispatch.__file__).resolve().parents[1]
        path, anchor = dispatch.M1_METHOD.split("#")
        heading = "Necessity from M1 and independent verification"
        self.assertEqual(anchor, heading.lower().replace(" ", "-"))
        self.assertIn("### " + heading, (root / path).read_text(encoding="utf-8").splitlines())
        for entry in ("README.md", "AGENTS.md", "00_WORK/README.md", "02_REGISTRY/RESEARCH_LEDGER.md",
                      "02_REGISTRY/research/D0_RESEARCH_MAP_RU.md"):
            target = posixpath.relpath(path, posixpath.dirname(entry) or ".") + "#" + anchor
            self.assertIn(f"]({target})", (root / entry).read_text(encoding="utf-8"), entry)
        for cls, branch, tid in (("WORKER", "wrk/test", "WRK-TEST-001"), ("EXPENSIVE", "exp/test", TASK)):
            with self.subTest(cls=cls):
                argv = ["task_brief_scaffold.py", "--id", tid, "--class", cls,
                        "--branch", branch, "--artifact", "memo.md", "--why",
                        "An independent check is needed for the proposed physical premise."]
                out = io.StringIO()
                with patch("sys.argv", argv), contextlib.redirect_stdout(out):
                    self.assertEqual(task_brief_scaffold.main(), 0)
                brief = out.getvalue()
                validate_agent_protocol.validate_brief({"id": tid, "class": cls}, brief)
                self.assertIn(f"](../../{dispatch.M1_METHOD})", brief)
                self.assertIn("second observer", brief)
                with self.assertRaisesRegex(validate_agent_protocol.ProtocolError, "removable_individually"):
                    validate_agent_protocol.validate_brief(
                        {"id": tid, "class": cls}, brief + "\n```d0-criteria\ncase,goal,x,y\np,1,1,1\nn,0,0,0\n```")

    def test_bad_criteria_do_not_authorize_launch_or_resume(self):
        block = "\n```d0-criteria\ncase,goal,x,y\np,1,1,1\nn,0,0,0\n```"
        existing = pr()
        existing["body"] += block
        code, out, err, _ = self.run_dispatch([[existing]])
        self.assertEqual(code, 2)
        self.assertIn("removable_individually", err)
        self.assertNotIn("Resume this PR", out)
        with (self.root / f"00_WORK/tasks/{TASK}.md").open("a") as f:
            f.write(block)
        code, out, err, _ = self.run_dispatch()
        self.assertEqual(code, 2)
        self.assertIn("removable_individually", err)
        self.assertNotIn("open the Draft PR", out)

    def test_dirty_or_behind_pr_is_reconciled_before_resume(self):
        for state in ("dirty", "behind"):
            candidate = pr()
            candidate["mergeable_state"] = state
            code, out, err, _ = self.run_dispatch([[candidate]])
            with self.subTest(state=state):
                self.assertEqual((code, err), (0, ""))
                self.assertIn(f"Merge state: {state.upper()}", out)
                self.assertIn("Update this PR against its base", out)
                self.assertNotIn("Resume this PR", out)

    def test_unknown_merge_state_is_refreshed_or_fails_closed(self):
        listing = pr()
        listing["mergeable_state"] = None
        detail = {"number": listing["number"], "state": "open", "mergeable_state": "dirty"}
        results = [
            subprocess.CompletedProcess([], 0, stdout=json.dumps([[listing]]), stderr=""),
            subprocess.CompletedProcess([], 0, stdout=json.dumps(detail), stderr=""),
        ]
        out, err = io.StringIO(), io.StringIO()
        with patch.object(dispatch.subprocess, "run", side_effect=results) as gh:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = dispatch.main([TASK, "--repo-root", str(self.root)])
        self.assertEqual((code, err.getvalue()), (0, ""))
        self.assertIn("Merge state: DIRTY", out.getvalue())
        self.assertNotIn("Resume this PR", out.getvalue())
        self.assertEqual(gh.call_count, 2)

    def test_unavailable_merge_state_refresh_never_offers_resume(self):
        listing = pr()
        listing["mergeable_state"] = None
        first = subprocess.CompletedProcess([], 0, stdout=json.dumps([[listing]]), stderr="")
        out, err = io.StringIO(), io.StringIO()
        with patch.object(dispatch.subprocess, "run", side_effect=[first, FileNotFoundError("gh unavailable")]):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = dispatch.main([TASK, "--repo-root", str(self.root)])
        self.assertEqual(code, 2)
        self.assertIn("merge-state lookup", err.getvalue())
        self.assertIn("No resume or launch authorized", err.getvalue())
        self.assertNotIn("Resume this PR", out.getvalue())

    def test_exact_metadata_resumes_pr_on_later_page_with_different_branch(self):
        unrelated = pr(task=TASK + "-OTHER", branch="exp/other")
        code, out, err, _ = self.run_dispatch([[unrelated], [pr(branch="exp/existing")]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("PR: #12", out)
        self.assertIn("Head: exp/existing @ " + "a" * 40, out)
        self.assertIn("Resume this PR", out)
        self.assertNotIn("open the Draft PR", out)

    def test_existing_pr_is_found_after_queue_and_brief_retirement(self):
        self.queue(present=False)
        (self.root / f"00_WORK/tasks/{TASK}.md").unlink()
        code, out, err, _ = self.run_dispatch([[pr(draft=False, lifecycle="REVIEW")]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Status: READY; Lifecycle: REVIEW", out)
        self.assertIn("Continue review", out)
        self.assertNotIn("Resume this PR", out)

    def test_crlf_pr_metadata_is_resolved_without_branch_or_queue(self):
        self.queue(present=False)
        candidate = pr(branch="exp/existing")
        candidate["body"] = candidate["body"].replace("\n", "\r\n")
        code, out, err, _ = self.run_dispatch([[candidate]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("PR: #12", out)
        self.assertIn("Lifecycle: IN_PROGRESS", out)

    def test_blocked_execution_requires_existing_blocker_resolution(self):
        code, out, err, _ = self.run_dispatch([[pr(lifecycle="BLOCKED")]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Resolve the blocker in this PR", out)

    def test_lifecycle_mismatch_does_not_restart_research(self):
        code, out, err, _ = self.run_dispatch([[pr(draft=False)]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Inspect/fix this PR's lifecycle", out)
        self.assertNotIn("Resume this PR", out)

    def test_multiple_exact_executions_fail_without_launch(self):
        code, out, err, _ = self.run_dispatch([[pr(), pr(number=13)]])
        self.assertEqual(code, 2)
        self.assertIn("ambiguous open execution", err)
        self.assertIn("#12, #13", err)
        self.assertNotIn("Execute GitHub-first", out)

    def test_repeated_task_metadata_is_not_a_safe_match(self):
        candidate = pr()
        candidate["body"] += f"Task: `{TASK}`\n"
        code, out, err, _ = self.run_dispatch([[candidate]])
        self.assertEqual(code, 2)
        self.assertIn("ambiguous Task metadata", err)
        self.assertNotIn("Execute GitHub-first", out)

    def test_branch_fallback_resumes_legacy_pr_without_task_metadata(self):
        code, out, err, _ = self.run_dispatch([[pr(task=None)]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("branch fallback; Task metadata missing", out)
        self.assertIn("Resume this PR", out)

    def test_conflicting_task_metadata_on_queued_branch_blocks_new_execution(self):
        code, out, err, _ = self.run_dispatch([[pr(task="EXP-OTHER")]])
        self.assertEqual(code, 2)
        self.assertIn("conflicting Task metadata", err)
        self.assertNotIn("Execute GitHub-first", out)

    def test_task_mentions_in_prose_or_title_are_not_task_metadata(self):
        candidate = pr(task="EXP-OTHER", branch="exp/other")
        candidate["title"] = TASK
        candidate["body"] += f"Depends on {TASK}.\nTask: `{TASK}-LONGER`\n"
        code, out, err, _ = self.run_dispatch([[candidate]])
        self.assertEqual((code, err), (0, ""))
        self.assertIn("Open execution: none", out)

    def test_lookup_failures_never_print_launch(self):
        errors = [FileNotFoundError("gh unavailable"), subprocess.TimeoutExpired("gh", 30),
                  subprocess.CalledProcessError(1, "gh", stderr="authentication required\nmore detail")]
        for error in errors:
            with self.subTest(error=error):
                code, out, err, _ = self.run_dispatch(error=error)
                self.assertEqual(code, 2)
                self.assertIn("GitHub open-PR lookup unavailable", err)
                self.assertIn("No launch authorized", err)
                self.assertNotIn("Execute GitHub-first", out)

    def test_invalid_github_response_fails_closed(self):
        for raw in ["not json", "[]", "{}", '[{"number":12}]', '[[{"state":"closed"}]]',
                    '[[{"state":"open","body":""}]]']:
            with self.subTest(raw=raw):
                code, out, err, _ = self.run_dispatch(raw=raw)
                self.assertEqual(code, 2)
                self.assertIn("Invalid GitHub PR response", err)
                self.assertNotIn("Execute GitHub-first", out)

    def test_multiple_legacy_prs_on_queued_branch_are_ambiguous(self):
        code, out, err, _ = self.run_dispatch([[pr(task=None), pr(number=13, task=None)]])
        self.assertEqual(code, 2)
        self.assertIn("ambiguous open execution", err)
        self.assertNotIn("Execute GitHub-first", out)

    def test_offline_is_explicitly_unverified_and_never_calls_github(self):
        code, out, err, gh = self.run_dispatch(extra=("--offline",))
        self.assertEqual((code, err), (0, ""))
        gh.assert_not_called()
        self.assertIn("GitHub status: UNVERIFIED", out)
        self.assertIn("no launch authorized", out)
        self.assertNotIn("Execute GitHub-first", out)

    def test_absent_queue_without_execution_is_not_launchable(self):
        self.queue(present=False)
        code, out, err, _ = self.run_dispatch()
        self.assertEqual(code, 2)
        self.assertIn("not in the local queue; no open execution found", err)
        self.assertNotIn("Execute GitHub-first", out)

    def test_absent_queue_offline_does_not_claim_no_execution_exists(self):
        self.queue(present=False)
        code, out, err, gh = self.run_dispatch(extra=("--offline",))
        self.assertEqual(code, 2)
        gh.assert_not_called()
        self.assertIn("GitHub status UNVERIFIED", err)
        self.assertNotIn("no open execution found", err)

    def test_nonplanned_queue_without_pr_requires_reconciliation(self):
        self.queue(state="IN_PROGRESS")
        code, out, err, _ = self.run_dispatch()
        self.assertEqual(code, 2)
        self.assertIn("reconcile before launching", err)
        self.assertNotIn("Execute GitHub-first", out)



class QueueTests(unittest.TestCase):
    """Real temporary Git refs, simulated GitHub publishing and live metadata."""
    def setUp(self):
        import task_queue as q
        self.q = q
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "work"
        (self.root / "00_WORK/tasks").mkdir(parents=True)
        self.manifest = dict(schema="d0-work/1", limits=dict(CONTROL=2, WORKER=3, EXPENSIVE=1),
                             tasks=[{"id": q.PARENT, "class": "CONTROL", "state": "PLANNED",
                                     "parent": "ROOT", "affected_claims": [], "exit_condition": "integrate"}])
        for key, track in (("A", "records"), ("B", "books"), ("C", "records")):
            tid, branch, path = self.brief(key)
            self.manifest["tasks"].append(dict(id=tid, **{"class": "WORKER"}, state="PLANNED",
                                               parent=q.PARENT, brief=path, track=track,
                                               exit_condition="complete result", affected_claims=["X"]))
        self.tid, self.branch, _ = self.brief("A")
        self.refs = {"main": "a" * 40}

    def brief(self, key):
        tid, branch = "WRK-D0-" + key, "wrk/d0-" + key.lower()
        path = f"00_WORK/tasks/{tid}.md"
        text = (f"# {tid}\nRepository: {dispatch.REPO}\nBranch: {branch}\nBase: main\n"
                f"Primary artifact: {key}.md\nParent: {self.q.PARENT}\nClass: WORKER\n"
                "Execution: GitHub-first\n")
        for title in ("Why delegated", "GitHub execution contract", "Chat handoff"):
            text += f"## {title}\nAn independent acceptance check with a named counterexample.\n"
        (self.root / path).write_text(text)
        return tid, branch, path

    def live(self, *prs):
        return self.q.queue_rows(self.root, self.manifest, list(prs), self.refs)

    def test_fronts_and_capacity_include_unlisted_review(self):
        self.assertEqual([r["available"] for r in self.live()["rows"]], [True, True, False])
        self.manifest["limits"]["WORKER"] = 2
        old = pr(21, "WRK-RETIRED", "REVIEW", False, "wrk/old")
        view = self.live(old)
        self.assertEqual([r["available"] for r in view["rows"]], [True, False, False])
        self.assertEqual(view["other_prs"][0]["number"], 21)
        self.manifest["tasks"].pop(1)
        self.assertTrue(self.live()["rows"][-1]["available"])

    def test_branch_only_and_active_pr_hold_the_lane(self):
        self.refs[self.branch] = "b" * 40
        self.assertIn("without open PR", self.live()["rows"][0]["reason"])
        for lifecycle in ("IN_PROGRESS", "BLOCKED", "REVIEW"):
            p = pr(2, self.tid, lifecycle, lifecycle != "REVIEW", self.branch)
            p["body"] += "Agent: session-1\nBlocker: input\n"
            board = self.live(p)
            self.assertEqual(board["worker_wip"], 1)
            self.assertEqual(board["rows"][0]["pr"]["agent"], "session-1")
            self.assertEqual(board["rows"][0]["pr"]["lifecycle"], lifecycle)
            self.assertEqual([r["available"] for r in board["rows"]], [False, True, False])
        self.assertFalse(any(r["available"] for r in self.live(p, p)["rows"]))

    def test_offline_wrong_base_and_changed_tree_never_launch(self):
        q = self.q
        with patch.object(q, "open_prs", return_value=[]) as github, patch.object(q, "remote", return_value=self.refs):
            self.assertFalse(any(r["available"] for r in q.snapshot(self.root, self.manifest, offline=True)["rows"]))
            github.assert_not_called()
            for output in (["b" * 40], [self.refs["main"], " M unrelated"]):
                with patch.object(q, "run", side_effect=output), self.assertRaises(ValueError):
                    q.require_start(self.root, self.manifest, self.tid)

    def git(self, *args):
        return self.q.run(self.root, "git", *args)

    def setup_git(self):
        import task_lifecycle as life
        root = self.root
        (root / "02_REGISTRY").mkdir()
        (root / "02_REGISTRY/claims.csv").write_text("claim_id,release_status\nX,TEST\n")
        (root / "02_REGISTRY/assumptions.csv").write_text("id\n")
        self.git("init", "-q")
        self.git("config", "user.name", "Queue Test")
        self.git("config", "user.email", "queue@example.invalid")
        self.git("config", "commit.gpgSign", "false")
        self.git("config", "branch.autoSetupMerge", "false")
        self.git("switch", "-c", "control/test")
        self.git("init", "--bare", "-q", "../remote.git")
        self.git("remote", "add", "origin", "../remote.git")
        for key, val in (("ROOT", root), ("MANIFEST", root / self.q.MANIFEST)):
            handle = patch.object(life, key, val)
            handle.start()
            self.addCleanup(handle.stop)
        life.write_manifest(self.manifest)
        life.render_views()
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.refs["main"] = self.git("rev-parse", "HEAD")
        return life

    def view(self, *args, prs=()):
        q = self.q
        out, err = io.StringIO(), io.StringIO()
        with patch.object(q, "ROOT", self.root), patch.object(q, "open_prs", return_value=prs) as opened, \
             patch.object(q, "remote", return_value=self.refs) as remote, \
             contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = q.main(["--json", *args])
            if "--offline" in args:
                opened.assert_not_called()
                remote.assert_not_called()
        self.assertEqual((code, err.getvalue()), (0, ""))
        return json.loads(out.getvalue())

    def test_old_checkout_reads_new_rows_and_branches_without_granting_start(self):
        life = self.setup_git()
        old = self.refs["main"]
        self.manifest["tasks"].pop(1)
        (self.root / f"00_WORK/tasks/{self.tid}.md").unlink()
        self.manifest["tasks"][1]["track"] = "editions"
        tid, branch, path = self.brief("D")
        self.manifest["tasks"].append(dict(self.manifest["tasks"][1], id=tid, brief=path, track="new"))
        self.manifest["limits"]["WORKER"] = 5
        life.write_manifest(self.manifest)
        self.git("add", ".")
        self.git("commit", "-qm", "retire A, move B to another track and add D")
        self.refs["main"] = self.git("rev-parse", "HEAD")
        self.refs["wrk/d0-b"] = "b" * 40
        current = self.view()
        self.assertEqual([r["available"] for r in current["rows"]], [False, True, True])
        self.git("switch", "--detach", old)
        refs = self.git("show-ref")
        board = self.view(prs=[pr(7, tid, branch=branch), pr(8, "WRK-OTHER", branch="wrk/other")])
        self.assertEqual((board["main"], board["worker_wip"], board["limit"]), (self.refs["main"], 3, 5))
        self.assertEqual([r["task"] for r in board["rows"]], ["WRK-D0-B", "WRK-D0-C", tid])
        self.assertEqual(board["rows"][0]["track"], "editions")
        self.assertIn("origin/wrk/d0-b", board["rows"][0]["reason"])
        self.assertEqual(board["rows"][2]["pr"]["number"], 7)
        self.assertEqual(self.view("--track", "new")["rows"][0]["task"], tid)
        self.assertIn("fresh worktree", board["hold"])
        self.assertFalse(any(r["available"] for r in board["rows"]))
        offline = self.view("--offline")
        self.assertEqual(offline["rows"][0]["task"], self.tid)
        self.assertIn("UNVERIFIED", offline["hold"])
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("status", "--porcelain"),
                          self.git("show-ref")), (old, "", refs))

    def test_local_edits_cannot_hide_or_redirect_a_published_task(self):
        self.setup_git()
        (self.root / self.q.MANIFEST).write_text("unfinished")
        (self.root / self.manifest["tasks"][1]["brief"]).unlink()
        board = self.view()
        self.assertEqual(board["rows"][0]["branch"], self.branch)
        self.assertIn("clean worktree", board["hold"])
        self.assertFalse(any(r["available"] for r in board["rows"]))
        self.assertEqual((self.root / self.q.MANIFEST).read_text(), "unfinished")

    def test_unfetched_main_reads_full_blobs_at_one_sha(self):
        import base64
        self.setup_git()
        q, invoke = self.q, self.q.run
        self.refs["main"] = "a" * 40
        paths = [t["brief"] for t in self.manifest["tasks"][1:]]
        large = self.root / paths[0]
        oid = self.git("hash-object", paths[0])
        body = base64.b64encode(large.read_bytes()).decode()
        replies = []
        for group in ([q.MANIFEST], paths):
            objects = {}
            for i, path in enumerate(group):
                text = (self.root / path).read_text()
                objects[f"p{i}"] = dict(oid=self.git("hash-object", path), isTruncated=path == paths[0],
                                        text="Branch: wrk/wrong" if path == paths[0] else text)
            replies.append((group, {"data": {"repository": objects}}))

        def lookup(root, *argv, **kwargs):
            if argv[0] != "gh":
                return invoke(root, *argv, **kwargs)
            if "graphql" in argv:
                group, response = replies.pop(0)
                for path in group:
                    self.assertIn(self.refs["main"] + ":" + path, argv[-1])
                return json.dumps(response)
            self.assertEqual(argv[-1], f"repos/{q.REPO}/git/blobs/{oid}")
            return json.dumps(dict(sha=oid, encoding="base64", content=body))

        large.unlink()
        with patch.object(q, "run", side_effect=lookup):
            board = self.view()
        self.assertEqual(board["rows"][0]["branch"], self.branch)
        self.assertFalse(any(r["available"] for r in board["rows"]))
        self.assertFalse(replies)

    def test_incomplete_published_view_does_not_fall_back_to_checkout(self):
        q = self.q
        self.setup_git()
        bad = dict(oid="a" * 40, isTruncated=False, text="{}")
        for response in ({"errors": ["failed"]}, {"data": None},
                         {"data": {"repository": {"p0": None}}}, {"data": {"repository": {"p0": bad}}}):
            with patch.object(q, "run", side_effect=[ValueError("uncached"), json.dumps(response)]), \
                 self.assertRaises(ValueError):
                q.published_queue(self.root, "a" * 40)
        with patch.object(q, "run", return_value=json.dumps(
                dict(sha=bad["oid"], encoding="base64", content="e30="))), self.assertRaises(ValueError):
            q.github_text(self.root, dict(bad, isTruncated=True))

    def test_hidden_brief_cannot_redirect_claim_even_if_status_is_clean(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            path = self.manifest["tasks"][1]["brief"]
            self.git("push", "-q", "origin", "HEAD:refs/heads/" + self.branch)
            self.git("update-index", "--assume-unchanged", path)
            brief = self.root / path
            brief.write_text(brief.read_text().replace(self.branch, "wrk/other"))
            self.assertFalse(self.git("status", "--porcelain"))
            board = q.snapshot(self.root)
            self.assertIn("without open PR", board["rows"][0]["reason"])
            self.assertIn("brief", board["hold"])
            with self.assertRaisesRegex(ValueError, "brief"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-1")
            self.assertEqual(self.git("branch", "--show-current"), "control/test")
            self.assertNotIn("wrk/other", q.remote(self.root))
            self.assertFalse(bodies)

    def test_hidden_or_replaced_start_inputs_are_preserved(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            wrong = life.load_manifest()
            wrong["limits"]["WORKER"] += 1
            with self.assertRaisesRegex(ValueError, "manifest"):
                q.claim(self.root, wrong, self.tid, "session-1")
            for view in q.VIEWS:
                path = self.root / view
                original = path.read_bytes()
                for flag in ("assume-unchanged", "skip-worktree"):
                    self.git("update-index", "--" + flag, view)
                    changed = original + b"\n"
                    path.write_bytes(changed)
                    self.assertFalse(self.git("status", "--porcelain"))
                    with self.assertRaisesRegex(ValueError, "index"):
                        q.claim(self.root, life.load_manifest(), self.tid, "session-1")
                    self.assertEqual(path.read_bytes(), changed)
                    self.assertNotIn(self.branch, q.remote(self.root))
                    self.assertEqual(self.git("branch", "--show-current"), "control/test")
                    self.git("update-index", "--no-" + flag, view)
                    path.write_bytes(original)
            self.assertFalse(bodies)
            q.claim(self.root, life.load_manifest(), self.tid, "session-1")
            self.assertEqual(len(bodies), 1)

    def test_renamed_managed_branch_cannot_hide_reservation(self):
        self.setup_git()
        q = self.q
        brief = self.root / self.manifest["tasks"][1]["brief"]
        brief.write_text(brief.read_text().replace(self.branch, "wrk/other"))
        self.git("commit", "-qam", "invalid branch change")
        self.refs.update(main=self.git("rev-parse", "HEAD"))
        self.refs[self.branch] = self.git("rev-parse", "HEAD^")
        offline = self.view("--offline")
        self.assertEqual(offline["rows"][0]["branch"], "wrk/other")
        self.assertFalse(any(r["available"] for r in offline["rows"]))
        with patch.object(q, "open_prs", return_value=[]), patch.object(q, "remote", return_value=self.refs):
            with self.assertRaisesRegex(ValueError, "canonical branch"):
                q.snapshot(self.root)
            with self.assertRaisesRegex(ValueError, "canonical branch"):
                q.require_start(self.root, self.manifest, self.tid)

    @contextlib.contextmanager
    def local_publication(self):
        life, q, bodies = self.setup_git(), self.q, []
        self.git("push", "-q", "origin", "HEAD:refs/heads/main")
        invoke = q.run

        def local(root, *argv, **kwargs):
            if argv[0] == "gh":
                self.assertIn("--draft", argv)
                bodies.append(argv[argv.index("--body") + 1])
                return "local PR"
            return invoke(root, *argv, **kwargs)

        def refs(root):
            heads = self.git("ls-remote", "--heads", "origin")
            return {ref.removeprefix("refs/heads/"): sha for sha, ref in
                    (line.split() for line in heads.splitlines())}

        with patch.object(q, "open_prs", return_value=[]), patch.object(q, "remote", side_effect=refs), \
             patch.object(q, "run", side_effect=local), contextlib.redirect_stdout(io.StringIO()):
            yield life, bodies

    def test_pickup_does_not_accept_python_equal_manifest_edits(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            for key, replacement in (("WORKER", 3.0), ("EXPENSIVE", True)):
                changed = life.load_manifest()
                changed["limits"][key] = replacement
                self.assertEqual(changed, self.manifest)
                with self.assertRaisesRegex(ValueError, "manifest"):
                    q.require_start(self.root, changed, self.tid)
            self.assertFalse(bodies)

    def test_transient_manifest_cannot_change_limits_in_the_reservation(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            changed = life.load_manifest()
            changed["limits"]["WORKER"] = 3.0
            expected = life.load_manifest()
            life.find_task(expected, self.tid)["state"] = "IN_PROGRESS"
            with patch.object(life, "load_manifest", return_value=changed):
                q.claim(self.root, self.manifest, self.tid, "session-1")
            head = q.remote(self.root)[self.branch]
            self.assertEqual(self.git("show", head + ":" + q.MANIFEST), json.dumps(expected, indent=2))
            self.assertEqual(len(bodies), 1)

    def test_clean_stat_cache_cannot_hide_edits_to_start_outputs(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            invoke = q.run

            def cached(root, *args, **kwargs):
                if "status" in args and "--porcelain" in args:
                    return ""  # size and timestamp can match a cached index entry
                return invoke(root, *args, **kwargs)

            with patch.object(q, "run", side_effect=cached):
                for view in q.VIEWS:
                    path = self.root / view
                    original = path.read_bytes()
                    edit = (original.replace(b'    "WORKER": 3,', b'  "WORKER": 3.0,')
                            if view == q.MANIFEST else b"?" + original[1:])
                    self.assertNotEqual(edit, original)
                    self.assertEqual(len(edit), len(original))
                    path.write_bytes(edit)
                    self.assertTrue(q.snapshot(self.root)["hold"])
                    with self.assertRaises(ValueError):
                        q.claim(self.root, life.load_manifest(), self.tid, "session-1")
                    self.assertEqual(path.read_bytes(), edit)
                    self.assertNotIn(self.branch, q.remote(self.root))
                    path.write_bytes(original)
            self.assertFalse(bodies)

    def test_edits_during_start_are_neither_overwritten_nor_published(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            before = self.git("rev-parse", "HEAD")
            readme, status = self.root / "README.md", self.root / "00_WORK/STATUS.md"
            expected = {p: p.read_bytes() + b"\nindependent edit\n" for p in (readme, status)}
            lookup = q.published_queue

            def edit_during_refresh(root, sha):
                result = lookup(root, sha)
                if self.git("branch", "--show-current") == self.branch:
                    for path, data in expected.items():
                        path.write_bytes(data)
                    self.git("add", "--", "README.md")
                return result

            with patch.object(q, "published_queue", side_effect=edit_during_refresh):
                with self.assertRaisesRegex(ValueError, "clean worktree"):
                    q.claim(self.root, self.manifest, self.tid, "session-1")
            self.assertEqual(self.git("rev-parse", "HEAD"), before)
            self.assertEqual(self.git("show", ":README.md"), expected[readme].decode().strip())
            self.assertEqual(self.git("diff", "--cached", "--name-only"), "README.md")
            self.assertEqual({p: p.read_bytes() for p in expected}, expected)
            self.assertEqual(life.load_manifest(), self.manifest)
            self.assertNotIn(self.branch, q.remote(self.root))
            self.assertFalse(bodies)

    def test_transient_inputs_during_render_do_not_enter_the_commit(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            generate = life.generate_views
            readme = self.root / "README.md"
            claims = self.root / "02_REGISTRY/claims.csv"

            def transient_edits(*args, **kw):
                a, b = readme.read_bytes(), claims.read_bytes()
                try:
                    readme.write_bytes(a + b"\nunrelated text\n")
                    claims.write_bytes(b + b"Y,OTHER\n")
                    return generate(*args, **kw)
                finally:
                    readme.write_bytes(a)
                    claims.write_bytes(b)

            with patch.object(life, "generate_views", side_effect=transient_edits):
                q.claim(self.root, self.manifest, self.tid, "session-1")
            head = q.remote(self.root)[self.branch]
            self.assertNotIn("unrelated text", self.git("show", head + ":README.md"))
            self.assertNotIn("OTHER", self.git("show", head + ":00_WORK/STATUS.md"))
            self.assertEqual(len(bodies), 1)

    def test_late_changes_do_not_enter_the_reservation(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            readme = self.root / "README.md"
            invoke = q.run

            def edit_before_commit(root, *argv, **kw):
                if argv[:2] == ("git", "commit"):
                    readme.write_bytes(readme.read_bytes() + b"\nindependent edit\n")
                return invoke(root, *argv, **kw)

            with patch.object(q, "run", side_effect=edit_before_commit):
                with self.assertRaisesRegex(ValueError, "start commit differs"):
                    q.claim(self.root, self.manifest, self.tid, "session-1")
            self.assertIn(b"independent edit", readme.read_bytes())
            self.assertNotIn(self.branch, q.remote(self.root))
            self.assertFalse(bodies)

    def test_push_uses_only_the_checked_commit(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            invoke = q.run

            def advance_before_push(root, *argv, **kw):
                if argv[:2] == ("git", "push"):
                    invoke(root, "git", "commit", "--allow-empty", "-qm", "other owner")
                return invoke(root, *argv, **kw)

            with patch.object(q, "run", side_effect=advance_before_push):
                with self.assertRaisesRegex(ValueError, "local branch moved"):
                    q.claim(self.root, self.manifest, self.tid, "session-1")
            self.assertEqual(q.remote(self.root)[self.branch], self.git("rev-parse", "HEAD^"))
            self.assertFalse(bodies)

    def test_real_claim_draft_contract_collision_and_retirement(self):
        import validate_pr_contract
        q = self.q
        with self.local_publication() as (life, bodies):
            q.claim(self.root, self.manifest, self.tid, "session-1")
            sha = self.git("rev-parse", "HEAD")
            self.assertEqual(self.git("rev-parse", "--symbolic-full-name", "@{upstream}"),
                             "refs/remotes/origin/" + self.branch)
            event = pr(task=self.tid, branch=self.branch)
            event.update(body=bodies[0], base={"sha": self.refs["main"]})
            event["head"]["sha"] = sha
            validate_pr_contract.validate_event({"action": "opened", "pull_request": event}, self.root)
            self.assertEqual(q.remote(self.root)[self.branch], sha)
            with self.assertRaises(ValueError):
                q.require_start(self.root, self.manifest, self.tid)
            self.git("commit", "--allow-empty", "-qm", "competing child")
            ref = "refs/heads/" + self.branch
            with self.assertRaises(ValueError):
                self.git("push", f"--force-with-lease={ref}:", "origin", f"HEAD:{ref}")
            self.assertEqual(q.remote(self.root)[self.branch], sha)
            for action in ("block", "resume", "retire"):
                life.transition(self.tid, action)
            event.update(draft=False, body=bodies[0].replace("IN_PROGRESS", "REVIEW"))
            validate_pr_contract.validate_event({"action": "ready_for_review", "pull_request": event}, self.root)
            self.assertNotIn(self.tid, [t["id"] for t in life.load_manifest()["tasks"]])

    def test_retry_after_main_moves_before_lifecycle_start(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            start = life.transition
            new = self.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "advance main")

            def advance(*args, **kwargs):
                self.assertEqual(self.git("branch", "--show-current"), self.branch)
                self.git("push", "-q", "origin", new + ":refs/heads/main")
                start(*args, **kwargs)

            with patch.object(life, "transition", side_effect=advance), self.assertRaisesRegex(
                    ValueError, "fresh worktree"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-1")
            self.assertEqual(self.git("rev-parse", "HEAD"), self.refs["main"])
            self.assertFalse(self.git("status", "--porcelain"))
            self.assertNotIn(self.branch, q.remote(self.root))
            self.git("merge", "--ff-only", "origin/main")
            q.claim(self.root, life.load_manifest(), self.tid, "session-1")
            self.assertEqual(self.git("rev-parse", "HEAD^"), new)
            self.assertEqual(q.remote(self.root)[self.branch], self.git("rev-parse", "HEAD"))
            self.assertEqual(len(bodies), 1)
            self.assertIn(f"Baseline: {new}", bodies[0])

    def test_retry_rechecks_reservation_and_pr_before_writing(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            self.git("switch", "-c", self.branch)
            event = pr(task=self.tid, branch=self.branch)
            with patch.object(q, "open_prs", side_effect=[[], [event]]), self.assertRaisesRegex(
                    ValueError, "PR #12"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.git("push", "-q", "origin", "HEAD:refs/heads/" + self.branch)
            with self.assertRaisesRegex(ValueError, "without open PR"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(q.remote(self.root)[self.branch], self.refs["main"])
            self.assertEqual(self.git("rev-parse", "HEAD"), self.refs["main"])
            self.assertFalse(self.git("status", "--porcelain"))
            self.assertFalse(bodies)

    def test_retry_preserves_local_work_and_existing_branch_elsewhere(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            self.git("branch", self.branch)
            with self.assertRaises(ValueError):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(self.git("branch", "--show-current"), "control/test")
            self.git("switch", self.branch)
            self.git("commit", "--allow-empty", "-qm", "unpublished work")
            head = self.git("rev-parse", "HEAD")
            with self.assertRaisesRegex(ValueError, "fresh worktree"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(self.git("rev-parse", "HEAD"), head)
            self.assertFalse(self.git("status", "--porcelain"))
            self.assertNotIn(self.branch, q.remote(self.root))
            self.assertFalse(bodies)

    def test_retry_preserves_pending_merge_with_clean_index(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            self.git("switch", "-c", self.branch)
            other = self.git("commit-tree", "HEAD^{tree}", "-p", "HEAD", "-m", "other work")
            self.git("merge", "--no-ff", "--no-commit", other)
            self.assertFalse(self.git("status", "--porcelain"))
            with self.assertRaisesRegex(ValueError, "operation in progress"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(self.git("rev-parse", "MERGE_HEAD"), other)
            self.assertFalse(self.git("status", "--porcelain"))
            self.assertNotIn(self.branch, q.remote(self.root))
            self.assertFalse(bodies)

    def test_retry_rejects_tracking_or_dirty_branch(self):
        q = self.q
        with self.local_publication() as (life, bodies):
            self.git("switch", "-c", self.branch)
            self.git("branch", "--set-upstream-to=origin/main")
            with self.assertRaisesRegex(ValueError, "upstream"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(self.git("rev-parse", "--abbrev-ref", "@{u}"), "origin/main")
            self.git("config", f"branch.{self.branch}.remote", "missing")
            with self.assertRaisesRegex(ValueError, "upstream"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            for setting in ("merge", "remote"):
                self.git("config", "--unset-all", f"branch.{self.branch}.{setting}")
            self.git("config", f"branch.{self.branch}.pushRemote", "origin")
            with self.assertRaisesRegex(ValueError, "upstream"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual(self.git("config", f"branch.{self.branch}.pushRemote"), "origin")
            self.git("config", "status.showUntrackedFiles", "no")
            (self.root / "notes").write_text("private")
            with self.assertRaisesRegex(ValueError, "clean worktree"):
                q.claim(self.root, life.load_manifest(), self.tid, "session-2")
            self.assertEqual((self.root / "notes").read_text(), "private")
            self.assertEqual(self.git("rev-parse", "HEAD"), self.refs["main"])
            self.assertFalse(self.git("status", "--porcelain", "--untracked-files=no"))
            self.assertNotIn(self.branch, q.remote(self.root))
            self.assertFalse(bodies)

    def test_registration_renders_and_rolls_back_unknown_claim(self):
        import argparse
        life, q = self.setup_git(), self.q
        tid, _, _ = self.brief("D")
        args = argparse.Namespace(enqueue=tid, track="books", affected=["INVALID"], goal="extend")
        with patch.object(q, "open_prs", return_value=[]), patch.object(q, "remote", return_value=self.refs), \
             contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "nonexistent claim"):
                q.enqueue(self.root, life.load_manifest(), args)
            self.assertFalse(self.git("diff", "--name-only"))
            args.affected = ["X"]
            q.enqueue(self.root, life.load_manifest(), args)
            self.assertIn(tid, (self.root / "00_WORK/STATUS.md").read_text())
            self.assertFalse(q.queue_rows(self.root, life.load_manifest(), [], self.refs)["rows"][-1]["available"])
            with self.assertRaisesRegex(ValueError, "already registered"):
                q.enqueue(self.root, life.load_manifest(), args)


if __name__ == "__main__":
    unittest.main()
