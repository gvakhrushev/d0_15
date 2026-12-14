"""Synthetic working-tree controls for the local proof reader."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import research_find as finder


class ResearchFindTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.proof = finder.RESEARCH / "D0_GR_EXAMPLE.md"
        self.check = finder.GR / "followups/now/check.py"
        self.write(self.check, "raise AssertionError('may not run')\n")
        self.write(self.proof, "# Work\n[Check](sources/d0_gr_2026-11-18/followups/now/check.py)\n"
                   "## Формула\nIW34 mentioned first\nx + y = 0\n\\tag{IW34}\n"
                   "## Others\nIW340, IW34b, IW35–42, DIW34\n")
        self.write(finder.INDEX, "# Доказательства\n[IW1–42](../../D0_GR_EXAMPLE.md#L4-L6)\n")
        self.write(finder.PAPER, "## 7ic.3. Full price\n[IW33–IW35](D0_GR_EXAMPLE.md)\n"
                   "### 7ic.33. Full price\n[Proof](D0_GR_EXAMPLE.md)\nSee §7fu.\n"
                   "## 7fu. Correction\nFull text.\n")

    def write(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")

    def rows(self, query):
        return finder.search(self.root, query, 10)["results"]

    def test_formula_first_then_mentions_even_with_shortened_ranges(self):
        rows = self.rows("iw34")
        self.assertEqual([row["kind"] for row in rows], ["formula", "mention", "mention"])
        self.assertEqual(rows[0]["line"], 6)
        self.assertEqual(rows[0]["heading"], "Формула")
        self.assertIn("x + y = 0", rows[0]["snippet"])
        self.assertEqual(rows[0]["links"], [str(self.check)])
        self.assertIn([str(self.proof) + "#L4-L6"], [r["links"] for r in rows])
        self.assertEqual(len(self.rows("IW43")), 0)

    def test_section_numbers_are_exact_and_rank_above_mentions(self):
        self.assertEqual([r["line"] for r in self.rows("§7ic.3")], [1])
        self.assertEqual([r["line"] for r in self.rows("7ic.33")], [3])
        self.assertEqual([r["line"] for r in self.rows("§7fu")], [6, 5])
        self.assertEqual(self.rows("7ic"), [])
        self.assertEqual(self.rows("7fu")[0]["snippet"], "Full text.")
        self.assertEqual(self.rows(".*"), [])

    def test_nested_followup_fences_and_literal_query(self):
        self.write(self.check.parent / "notes/RU.md",
                   "# Сводка\n~~~python\n# 7fu. ложный заголовок\n~~~\n" +
                   "я" * 260 + "Полная цена [x]\n")
        rows = self.rows("полная цена [x]")
        self.assertEqual(rows[0]["heading"], "Сводка")
        self.assertEqual(rows[0]["line"], 5)
        self.assertIn("Полная цена [x]", rows[0]["snippet"])
        self.assertEqual(len(self.rows("§7fu")), 2)

    def test_missing_and_external_links_do_not_become_local_sources(self):
        self.write("../private.py", "private")
        self.write(finder.INDEX, "# Check\nIW34 [missing](unknown.py) [remote](https://site/x.py)"
                   " [outside](../../../../../private.py) [alias](alias.py)\n")
        (self.root / finder.GR / "alias.py").symlink_to(self.root.parent / "private.py")
        row = next(r for r in self.rows("IW34") if r["path"] == str(finder.INDEX))
        self.assertEqual(row["links"], [])

    def test_json_limit_text_and_read_only_operation(self):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        with patch("subprocess.run", side_effect=AssertionError("no external commands")), \
             contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main(["IW34", "--limit", "1", "--json"], self.root), 0)
        data = json.loads(out.getvalue())
        self.assertEqual((data["documents"], data["matching_sections"], len(data["results"])),
                         (3, 3, 1))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main(["IW34", "--limit", "1"], self.root)
        self.assertIn(f"{self.proof}:6 [formula]", out.getvalue())
        self.assertNotIn(str(finder.INDEX), out.getvalue())
        self.assertEqual(before, snapshot())

    def test_cli_rejects_invalid_requests(self):
        for args in (["  "], ["§"], ["IW34", "--limit", "0"], [], ["--depth", "2"],
                     ["--to", "X"], ["--graph", "A", "unexpected"],
                     ["--graph", "A", "--depth", "2", "--to", "B"]):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()), \
                 self.assertRaises(SystemExit) as result:
                finder.main(args, self.root)
            self.assertEqual(result.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
