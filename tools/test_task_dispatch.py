#!/usr/bin/env python3
"""Focused dispatch regressions; all GitHub calls are mocked and read-only."""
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
from test_prune_merged_branches import PruneTests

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


if __name__ == "__main__":
    unittest.main()
