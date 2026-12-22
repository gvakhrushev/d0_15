"""Counterexamples for the finite criteria check. Included in test_task_dispatch.py."""
import contextlib
import io
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import check_criteria as criteria
import task_lifecycle
import validate_pr_contract


class CriteriaTests(unittest.TestCase):
    def test_golden_pair_recheck_after_each_removal(self):
        # Exact pairs a+b*phi, with phi²=phi+1. Goal is the unordered pair of roots.
        phi, psi = (0, 1), (1, -1)
        values = [(1, 0), (-1, 0), (0, 0), phi, psi]
        rows = ["case,goal,A,B,C,D"]
        for i, (x, y) in enumerate(itertools.product(values, repeat=2)):
            a, b = x
            c, d = y
            bits = [{x, y} == {phi, psi}, (a+c, b+d) == (1, 0),
                    (a*c+b*d, a*d+b*c+b*d) == (-1, 0),
                    (a*a+b*b, 2*a*b+b*b) == (a+1, b),
                    (c*c+d*d, 2*c*d+d*d) == (c+1, d)]
            rows.append(",".join([str(i)] + [str(int(v)) for v in bits]))
        result = criteria.audit("\n".join(rows))
        self.assertFalse(result["ok"])
        self.assertEqual(result["removable_individually"], list("ABCD"))
        self.assertEqual(result["keep"], ["A", "B"])
        reduced = criteria.audit("\n".join(",".join(row.split(",")[:4]) for row in rows))
        self.assertTrue(reduced["ok"])
        self.assertEqual(result["loss_if_removed"], reduced["loss_if_removed"])
        self.assertEqual(set(reduced["loss_if_removed"]), {"A", "B"})

    def test_overrestriction_and_insufficient_filter_are_reported_before_pruning(self):
        result = criteria.audit("case,goal,x,y\nok,1,1,1\nlost,1,1,0\nleak,0,1,1")
        self.assertFalse(result["ok"])
        self.assertEqual(result["rejected_valid"], {"lost": ["y"]})
        self.assertEqual(result["admitted_invalid"], ["leak"])
        self.assertNotIn("keep", result)

    def test_alternative_reductions_can_have_different_sizes(self):
        data = "case,goal,A,B,C\np,1,1,1,1\nn1,0,0,1,0\nn2,0,1,0,0"
        result = criteria.audit(data)
        self.assertEqual(result["keep"], ["A", "B"])
        self.assertEqual(result["loss_if_removed"], {"A": "n1", "B": "n2"})
        self.assertTrue(criteria.audit("case,goal,C\np,1,1\nn1,0,0\nn2,0,0")["ok"])

    def test_rejects_vacuity_ambiguous_rows_and_bad_bits(self):
        for text in ["", "case,goal,x\na,1,1", "case,goal,x\nb,0,0", "case,goal,x,x\na,1,1,1\nb,0,0,0",
                     "case,goal,x\na,1,1\na,0,0", "case,goal,x\na,1,1\nb,0,?", "case,goal,x\na,1,1\nb,0"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                criteria.audit(text)

    def test_cli_returns_distinct_status_for_mismatch_and_invalid_input(self):
        for row, status in [("b,0,0", 0), ("b,0,1", 1), ("b,0", 2)]:
            out = io.StringIO()
            with patch("sys.stdin", io.StringIO("case,goal,x\na,1,1\n" + row)), \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(criteria.main([]), status)
                if status != 2:
                    self.assertEqual(json.loads(out.getvalue())["ok"], status == 0)

    def test_pr_checks_only_explicit_claims_and_checks_all_blocks(self):
        body = ("Repository: `gvakhrushev/d0_15`\nTask: `CONTROL-PLANE`\nClass: `CONTROL`\n"
                "Lifecycle: `REVIEW`\nBaseline: `abcdef1`\nPrimary-Artifact: `README.md`\n")
        good = "```d0-criteria\ncase,goal,x\na,1,1\nb,0,0\n```\n"
        bad = good.replace("b,0,0", "b,0,1")
        pr = {"number": 4, "body": body + good + bad.replace("d0-criteria", "csv")}
        validate_pr_contract.validate_event({"pull_request": pr}, Path.cwd())
        for block in (bad, good.rstrip("`\n")):
            pr["body"] = body + good + block
            with self.assertRaisesRegex(validate_pr_contract.ContractError, "PR #4"):
                validate_pr_contract.validate_event({"pull_request": pr}, Path.cwd())

    def test_lifecycle_keeps_invalid_brief_and_queue_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "brief.md"
            path.write_text("```d0-criteria\ncase,goal,x,y\na,1,1,1\nb,0,0,0\n```")
            task = {"id": "WRK-X", "brief": "brief.md", "class": "WORKER"}
            for state, action in [("PLANNED", "start"), ("BLOCKED", "resume"), ("IN_PROGRESS", "retire")]:
                task["state"] = state
                with patch.object(task_lifecycle, "ROOT", root), \
                        patch.object(task_lifecycle, "load_manifest", return_value={"tasks": [task]}), \
                        patch.object(task_lifecycle, "write_manifest") as write, \
                        self.assertRaisesRegex(task_lifecycle.LifecycleError, "removable_individually"):
                    task_lifecycle.transition("WRK-X", action)
                write.assert_not_called()
                self.assertTrue(path.is_file())
                self.assertEqual(task["state"], state)


if __name__ == "__main__":
    unittest.main()
