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
        self.assertEqual(rows[0]["snippet"], r"x + y = 0 \tag{IW34}")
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

    def test_contract_headings_and_explicit_intro_links(self):
        self.write(finder.CONTRACT, "# Контракт\n## B. Источник\nПервый.\n"
                   "## C. Что именно склеиваем\nТот же носитель.\n" + "\n" * 6 +
                   f"[Источник]({finder.PAPER.name})\n")
        anchor = "#b-источник"
        self.write(self.proof, "# Работа\n\n[Другой текст](" + finder.PAPER.name + ")\n"
                   "[Код](sources/d0_gr_2026-11-18/followups/now/check.py)\n\n"
                   f"[Условия B–D]({finder.CONTRACT.name}{anchor})\n"
                   "## Подстановка\n$$\nx = y \\tag{JD14}\n$$\n")
        for query in ("условие C", "condition c", "Что именно склеиваем"):
            with self.subTest(query=query):
                row = self.rows(query)[0]
                self.assertEqual((row["path"], row["line"]), (str(finder.CONTRACT), 4))
                self.assertEqual(row["heading"], "C. Что именно склеиваем")
                self.assertIn("Тот же носитель", row["snippet"])
                self.assertEqual(row["links"], [str(finder.PAPER)])
        row = self.rows("jd14")[0]
        self.assertEqual(row["heading"], "Подстановка")
        self.assertEqual(row["links"], [str(self.check), str(finder.CONTRACT) + anchor])
        self.assertEqual(row["snippet"], r"x = y \tag{JD14}")
        (self.root / finder.CONTRACT).unlink()
        self.assertEqual(self.rows("JD14")[0]["links"], [str(self.check)])

    def test_formula_excerpt_uses_math_before_closing_environment(self):
        for sep in ("", " ", "\n"):
            with self.subTest(separator=sep):
                self.write(self.proof, "# Статья\n## Расчёт\n$$\n\\begin{aligned}\n"
                           "a &= 1,\\\\\nx &\\le y +\nz\n\\end{aligned}" + sep +
                           "\\tag{JD14}\n$$\n")
                row = self.rows("JD14")[0]
                self.assertEqual(row["snippet"], r"x &\le y + z \tag{JD14}")
                self.assertEqual(row["line"], 8 + sep.count("\n"))
                self.assertEqual(row["kind"], "formula")

    def test_multiline_inequality_without_aligned_environment(self):
        self.write(self.proof, "# Работа\n## Оценка\n$$\ns |B|\n"
                   "\\ge 0.014 - e\n>0.013 - e.\n\\tag{JE14}\n$$\n")
        row = self.rows("JE14")[0]
        self.assertEqual(row["snippet"], r"s |B| \ge 0.014 - e >0.013 - e. \tag{JE14}")
        self.assertEqual(row["line"], 7)

    def test_boxed_display_and_continued_fraction_keep_the_left_side(self):
        for left, right in (("$$", "$$"), (r"\[", r"\]")):
            with self.subTest(left=left):
                self.write(self.proof, "# Работа\n## Оценка\n[Проза](" + finder.PAPER.name +
                           ")\n" + left + "\n\\boxed{\n|a-b|\n\\le c,\n c=1.\n}\\tag{JH20}\n" +
                           right + "\n" + left + "\n|x|\n\\le y+\n\\frac{a\n+b}{c}.\n"
                           "\\tag{JH21}" + right + "\n")
                for label, number, expected in (
                        ("JH20", 9, r"\boxed{ |a-b| \le c, c=1. } \tag{JH20}"),
                        ("JH21", 16, r"|x| \le y+ \frac{a +b}{c}. \tag{JH21}")):
                    row = self.rows(label)[0]
                    self.assertEqual(row["snippet"], expected)
                    self.assertEqual((row["path"], row["line"]), (str(self.proof), number))
                    self.assertEqual(row["links"], [])

    def test_display_excerpt_does_not_cross_a_fence_or_previous_tag(self):
        for boundary in ("~~~\nignored\n~~~", r"a=b \tag{JH19}"):
            with self.subTest(boundary=boundary):
                self.write(self.proof, "# Work\n$$\nprevious\n" + boundary +
                           "\nx\n\\le y.\n\\tag{JH20}\n$$\n")
                self.assertEqual(self.rows("JH20")[0]["snippet"], r"x \le y. \tag{JH20}")

    def test_inline_display_opener_stops_before_prose(self):
        self.write(self.proof, "# Work\nPrevious text.\n$$ x = y\n\\tag{AA5} $$\n")
        self.assertEqual(self.rows("AA5")[0]["snippet"], r"x = y \tag{AA5}")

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


class ResearchCitationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.notes = self.root / finder.RESEARCH
        self.notes.mkdir(parents=True)
        self.first = self.notes / "D0_GR_FIRST.md"
        self.second = self.notes / "D0_GR_SECOND.md"
        self.first.write_text(
            "# Первый\n\\tag{AA1}\nBB2–3, BB2 и bb3\n[BB2](D0_GR_SECOND.md#CC4)\n"
            "~~~python\n## Fake\n\\tag{AA1} CC4\n~~~\n"
            "CC40, DCC4, CC4b, https://example.org/CC4\n", encoding="utf-8")
        self.second.write_text(
            "# Второй\n\\tag{BB2}\n\\tag{BB3}\nCC4\n"
            "## Третий\n\\tag{CC4}\n", encoding="utf-8")

    def test_range_preserves_each_mention_and_definition_line(self):
        from research_citations import citations
        result = citations(self.root, "aa1")
        self.assertEqual((result["label"], result["definition_line"]), ("AA1", 2))
        self.assertEqual(result["incoming"], [])
        self.assertEqual(len(result["outgoing"]), 1)
        edge = result["outgoing"][0]
        self.assertEqual(edge["source"], result["section"])
        self.assertEqual(edge["source"]["path"], str(self.first.relative_to(self.root)))
        self.assertEqual(edge["target"]["path"], str(self.second.relative_to(self.root)))
        self.assertEqual(edge["target"]["labels"], ["BB2", "BB3"])
        self.assertCountEqual([(m["line"], m["label"], m["definition_line"])
                               for m in edge["mentions"]],
                              [(3, "BB2", 2), (3, "BB3", 3), (4, "BB2", 2)])

    def test_incoming_does_not_reverse_the_citation(self):
        from research_citations import citations
        middle = citations(self.root, "BB3")
        self.assertEqual(middle["definition_line"], 3)
        self.assertEqual(middle["section"]["line"], 1)
        self.assertEqual(middle["incoming"][0]["target"], middle["section"])
        self.assertEqual(middle["outgoing"][0]["source"], middle["section"])
        end = citations(self.root, "CC4", depth=2)
        self.assertEqual(end["section"]["line"], 5)
        self.assertEqual(end["outgoing"], [])
        self.assertCountEqual([(e["depth"], e["source"]["heading"], e["target"]["heading"])
                               for e in end["incoming"]],
                              [(1, "Второй", "Третий"), (2, "Первый", "Второй")])

    def test_depth_and_limit_are_distinct(self):
        from research_citations import citations
        isolated = citations(self.root, "BB2", depth=0)
        self.assertEqual(isolated["incoming"] + isolated["outgoing"], [])
        limited = citations(self.root, "AA1", depth=2, limit=1)
        self.assertEqual(limited["outgoing_total"], 2)
        self.assertEqual(len(limited["outgoing"]), 1)
        self.assertEqual(limited["outgoing"][0]["depth"], 1)
        self.assertEqual(len(limited["outgoing"][0]["mentions"]), 3)

    def test_only_unique_definitions_in_research_notes_are_roots(self):
        from research_citations import citations
        (self.notes / "OTHER.md").write_text("\\tag{AA1}\n\\tag{ZZ9}\n", encoding="utf-8")
        (self.notes / "D0_GR_EXTRA.md").write_text(
            "# Other\n\\tag{BB2}\n~~~\n\\tag{ZZ9}\n~~~\n", encoding="utf-8")
        self.assertEqual(citations(self.root, "AA1")["definition_line"], 2)
        for label in ("BB2", "ZZ9", "XX99"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                citations(self.root, label)

    def test_read_only_cli_and_rendered_json(self):
        from research_citations import render_citations

        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        args = ["--citations", "AA1", "--depth", "2", "--limit", "1"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main(args + ["--json"], self.root), 0)
        data = json.loads(out.getvalue())
        self.assertEqual((data["depth"], data["limit"], data["outgoing_total"]), (2, 1, 2))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main(args, self.root), 0)
        self.assertEqual(out.getvalue().strip(), render_citations(data).strip())
        self.assertIn("AA1", out.getvalue())
        self.assertIn("BB2", out.getvalue())
        self.assertEqual(before, snapshot())

    def test_shortest_directed_route_preserves_every_hop(self):
        from research_citations import citations, render_citations
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main(["--citations", "AA1", "--to", "cc4", "--limit", "1", "--json"],
                        self.root)
        data = json.loads(out.getvalue())
        self.assertEqual((data["target"], data["target_definition_line"]), ("CC4", 6))
        self.assertEqual([e["depth"] for e in data["path"]], [1, 2])
        self.assertEqual([e["mentions"][0]["label"] for e in data["path"]], ["BB2", "CC4"])
        self.assertIn("CC4", render_citations(data))
        self.assertIsNone(citations(self.root, "CC4", target="AA1")["path"])
        self.assertEqual(citations(self.root, "BB2", target="BB3")["path"], [])
        # A cycle through CC4 must not mask a shorter direct link.
        with self.first.open("a", encoding="utf-8") as f:
            f.write("CC4\n")
        with self.second.open("a", encoding="utf-8") as f:
            f.write("AA1\n")
        self.assertEqual(len(citations(self.root, "AA1", target="CC4")["path"]), 1)

    def test_explicit_paper_links_need_both_the_caption_and_the_printed_label(self):
        from research_citations import citations
        paper = self.root / finder.PAPER
        paper.write_text(
            "# Earlier\n    x = 1.    (RC3)\n## Later\n    x = 2.    (RC3)\n"
            "    y = 3.    (CP13)\n    y = 4.    (CP14)\n    z = 5.    (ZZ9)\n"
            "    v = 6.    (CC4)\n~~~\n    x = 5.    (TT9)\n~~~\n", encoding="utf-8")
        with self.first.open("a", encoding="utf-8") as f:
            f.write(f"[RC3]({paper.name}#L2) [RC3]({paper.name}#L4-L6)\n"
                    f"[CP13–14]({paper.name}#L5-L7) [CC4]({paper.name}#L8)\n"
                    f"[TT9]({paper.name}#L10) [ZZ9]({paper.name}#L2-L6) ZZ9\n")
        for label, line in (("RC3@2", 2), ("RC3@4", 4), ("cp13", 5), ("CP14", 6), ("CC4@8", 8)):
            result = citations(self.root, "AA1", target=label)
            self.assertEqual(result["target_definition_line"], line)
            self.assertEqual(result["target_section"]["path"], str(finder.PAPER))
            self.assertEqual(len(result["path"]), 1)
            self.assertEqual(result["path"][0]["mentions"][0]["definition_line"], line)
        # Existing note definition takes precedence. CC4 in the paper is a separate node.
        self.assertEqual(len(citations(self.root, "AA1", target="CC4")["path"]), 2)
        self.assertEqual(citations(self.root, "CP13")["incoming_total"], 1)
        with self.assertRaisesRegex(ValueError, "RC3@2, RC3@4"):
            citations(self.root, "RC3")
        for unknown in ("TT9", "ZZ9", "CP13@6", "CC4@5", "CP13@"):
            with self.subTest(label=unknown), self.assertRaises(ValueError):
                citations(self.root, unknown)

    def test_paper_must_stay_in_the_checkout(self):
        from research_citations import citations
        paper = self.root / finder.PAPER
        with self.first.open("a", encoding="utf-8") as f:
            f.write(f"[ZZ9]({paper.name}#L2)\n")
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "source.md"
            target.write_text("# Hidden\n    x = 3.    (ZZ9)\n", encoding="utf-8")
            paper.symlink_to(target)
            with self.assertRaises(ValueError):
                citations(self.root, "ZZ9")

    def test_cli_rejects_conflicting_modes_and_invalid_requests(self):
        for extra in (["--to", "UNKNOWN99"], ["--graph", "AA1"], ["--imports", "AA1"],
                      ["--to", "CC4", "--depth", "2"],
                      ["text"], ["--depth", "-1"], ["--limit", "0"]):
            with self.subTest(extra=extra), contextlib.redirect_stderr(io.StringIO()), \
                 self.assertRaises(SystemExit) as error:
                finder.main(["--citations", "AA1", *extra], self.root)
            self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
