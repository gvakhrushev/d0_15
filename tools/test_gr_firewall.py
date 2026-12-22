"""Adversarial tests for the PR 334 scope guard. Synthetic Git, no network."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import gr_firewall as guard


def theorem(rows, body):
    return "\n".join([guard.HEADING, *("- " + row for row in rows),
                      guard.PROOF, body, r"\tag{Ск16}", r"\tag{Ск17}", Path(guard.RUN).name, Path(guard.LEAN).name])


PROTOTYPE = {
    guard.ARGUMENT: theorem(["A", "B", "C"], "Combined proof"),
    guard.RUN: "def main():\n    value = read()\n    need(value > 0, 'input')\nif __name__ == '__main__':\n    main()\n",
    guard.LEAN: "theorem initial (n : Nat) : n = n := by rfl\n",
}
NEXT = {**PROTOTYPE, guard.ARGUMENT: theorem(["B", "C"], "> A\nProof of A on this input"),
        guard.RUN: PROTOTYPE[guard.RUN].replace("    need(", "    need(value < 2, 'A')\n    need(")}


class FirewallTests(unittest.TestCase):
    def assess(self, **edits):
        new = {**NEXT, **edits}
        paths = {p for p in new if new[p] != PROTOTYPE.get(p)}
        return guard.assess(paths, PROTOTYPE.get, new.get)

    def test_substitution_is_a_proposal(self):
        decision = self.assess()
        self.assertEqual(decision["claimed_substitutions"], ["- A"])
        self.assertEqual(decision["remaining"], ["- B", "- C"])
        self.assertFalse(decision["scientific_promotion"])
        self.assertEqual(self.assess(**{
            guard.ARGUMENT: theorem(["C"], "> A\n> B\nCoupled argument")
        })["remaining"], ["- C"])

    def test_local_math_relabel_and_missing_explanation(self):
        detached = guard.RESEARCH + "another_proof.md"
        for items in ({detached: "unrelated result"},
                      {guard.ARGUMENT: PROTOTYPE[guard.ARGUMENT]},
                      {guard.ARGUMENT: theorem(["B", "C"], "gone")},
                      {guard.ARGUMENT: theorem(["A", "C"], "> B")},
                      {guard.ARGUMENT: theorem(["B", "new C"], "> A")},
                      {guard.ARGUMENT: theorem(["A", "B", "C"], "expanded")},
                      {guard.ARGUMENT: theorem(["A", "A"], "duplicate")},
                      {guard.ARGUMENT: guard.PROOF + "\n" + guard.HEADING},
                      {guard.LEAN: ""}):
            with self.subTest(files=items), self.assertRaises(ValueError):
                self.assess(**items)
        empty = lambda _: ""
        self.assertEqual(guard.assess(["README.md"], empty, empty)["decision"], "outside")

    def test_comments_print_dead_helpers_or_removal_are_not_checks(self):
        old = PROTOTYPE[guard.RUN]
        for code in (old, old + "# pass", old + "\ndef unused():\n    need(False)\n",
                     old.replace("input", "renamed"), old.replace("need", "print"),
                     old.replace("value > 0", "value > 0 ") + "print('result')\n", "if"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                self.assess(**{guard.RUN: code})
        self.assertFalse(guard.changed_check("", "-- theorem dummy : True := by trivial", guard.LEAN))
        self.assertTrue(guard.changed_check("", PROTOTYPE[guard.LEAN], guard.LEAN))
        lean = PROTOTYPE[guard.LEAN]
        self.assertFalse(guard.changed_check(lean, lean.replace("initial", "later"), guard.LEAN))
        self.assertFalse(guard.changed_check(lean, lean + "theorem dummy : True := by trivial", guard.LEAN))
        for line in ("need(True)", "assert 3 > 2", "close(value,value)", "assert n == n"):
            self.assertFalse(guard.changed_check(old, old.replace("    need", "    " + line + "\n    need"), guard.RUN))
        with self.assertRaises(ValueError):
            self.assess(**{guard.ARGUMENT: theorem(["B", "C"], "> A\nCombined proof")})
        with self.assertRaises(ValueError):
            self.assess(**{guard.ARGUMENT: NEXT[guard.ARGUMENT].replace("Ск17", "Outcome")})

    def test_only_a_validated_matching_receipt_counts(self):
        owner = {"slot": "S", "interface": "I", "work_key": "K"}
        model = {"contract": {"task_bindings": {guard.TASK: owner}},
                 "results": {"R": {"interface": "I"}}}
        before = {"applications": [], "attempts": []}
        after = {"applications": [{"id": "ap", "result": "R", "obligation": "S"}],
                 "attempts": [{"id": "no", "interface": "I", "work_key": "K"}]}
        for table in after:
            model[table] = {x["id"]: dict(x, _accepted=False) for x in after[table]}
        self.assertFalse(guard.reviewed_changes(model, before, after))
        for table in after:
            for row in model[table].values():
                row["_accepted"] = True
        self.assertEqual(set(guard.reviewed_changes(model, before, after)), {"ap", "no"})
        self.assertFalse(guard.reviewed_changes(model, after, after))
        owner.update(slot="other", work_key="other")
        self.assertFalse(guard.reviewed_changes(model, before, after))

    def test_per_commit_index_ci_merge_and_later_detour(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            model = {"root": root}
            def git(*args):
                return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()
            def write(files):
                for name, body in files.items():
                    path = root / name
                    path.parent.mkdir(exist_ok=True, parents=True)
                    path.write_text(body, encoding="utf-8")
                git("add", "--", *files)
            git("init", "-qb", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "commit.gpgsign", "false")
            write({guard.ARGUMENT: "old"})
            git("commit", "-qm", "original")
            base = git("rev-parse", "HEAD")
            git("checkout", "-qb", "topic")
            with patch.object(guard, "BEFORE", base), patch.object(guard, "ROOT", root):
                write(PROTOTYPE)
                self.assertEqual(guard.compare(model, "HEAD", cached=True)["decision"], "prototype")
                git("commit", "-qm", "one prototype")
                git("checkout", "-q", "main")
                write({guard.RESEARCH + "other.md": "other owner"})
                git("commit", "-qm", "unrelated upstream change")
                git("checkout", "-q", "topic")
                # This is an automatic merge of reviewed main. The pre-commit
                # check and the subsequent full-line review must agree.
                git("merge", "--no-ff", "--no-commit", "-q", "main")
                self.assertEqual(guard.compare(model, "HEAD", cached=True)["decision"], "outside")
                with self.assertRaisesRegex(ValueError, "isolated"):
                    # No trusted main ancestor.
                    with patch.object(guard, "main_ref", return_value="HEAD"):
                        guard.compare(model, "HEAD", cached=True)
                write({guard.RESEARCH + "other.md": "manual change to upstream research"})
                with self.assertRaisesRegex(ValueError, "isolated"):
                    guard.compare(model, "HEAD", cached=True)
                git("restore", "--staged", "--worktree", "--source=main", "--", guard.RESEARCH + "other.md")
                write({guard.RUN: PROTOTYPE[guard.RUN] + "# manual change\n"})
                with self.assertRaisesRegex(ValueError, "isolated"):
                    guard.compare(model, "HEAD", cached=True)
                # Even the result of an automatic merge cannot import a
                # changed replay without changing the integrated proof.
                with patch.object(guard, "automatic_main_merge", return_value=True):
                    with self.assertRaisesRegex(ValueError, "isolated"):
                        guard.compare(model, "HEAD", cached=True)
                git("restore", "--staged", "--worktree", "--source=HEAD", "--", guard.RUN)
                git("commit", "-qm", "bring in main")
                write(NEXT)
                self.assertEqual(guard.compare(model, "HEAD", cached=True)["remaining"], ["- B", "- C"])
                git("commit", "-qm", "substitution")
                head = git("rev-parse", "HEAD")
                event = root / "pull-request.json"
                event.write_text(json.dumps({"number": 334, "pull_request": {
                    "head": {"sha": head}, "base": {"sha": git("rev-parse", "main")}}}))
                with patch.dict(os.environ, GITHUB_HEAD_REF=guard.BRANCH, GITHUB_EVENT_PATH=str(event)):
                    self.assertEqual(guard.ci_check(model)["head"], head)
                # Keep both cases on the synthetic repository's own commits.
                with patch.dict(os.environ, GITHUB_HEAD_REF="outside", GITHUB_EVENT_PATH=str(event)):
                    self.assertIsNone(guard.ci_check(model))
                # A later removal of a local note or a good combined diff cannot mask a detour.
                extra = guard.RESEARCH + "detour.md"
                write({extra: "yet another calculation"})
                git("commit", "-qm", "local detour")
                git("rm", "-q", extra)
                git("commit", "-qm", "erase detour")
                with self.assertRaisesRegex(ValueError, "isolated"):
                    guard.check_line(model, "HEAD")


if __name__ == "__main__":
    unittest.main()
