"""Synthetic working-tree controls for the local proof reader."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import research_find as finder
from research_citations import citations, render_citations


class ClaimLocationsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name, text in {
            "02_REGISTRY/claims.csv": (
                "claim_id,book,section,lean_module,lean_theorem,lean_status,python_cert,"
                "release_status,assumption_ids,notes\n"
                "D0-A,BOOK_01,first,D0.A,test,LEAN_PROVED,test.py,NO-GO,,First note\n"
                "D0-AA,BOOK_01/02,second,,,OPEN,,PROOF-TARGET,ASSUMP-A,Second note\n"),
            "02_REGISTRY/aliases.csv": (
                "legacy_id,kind,canonical_claim_id,note\n"
                "D0-OLD,CANONICAL_TARGET,D0-A,Old name\n"
                "D0-TAG,LEGACY_BOOK_LABEL,,Heading\n"),
            "02_REGISTRY/assumptions.csv": (
                "assumption_id,claim_id,status,justification,failure_meaning,lean_name,lean_file,used_by_theorem\n"
                "ASSUMP-A,D0-A,EXPLICIT,Requires extra input,No transfer,D0.A.test,D0/A.lean,D0-A\n"),
            "01_BOOKS/BOOK_01_A.md": "D0-AA D0-AA\nD0-TAG\nD0-OLD\n",
            "03_FORMALIZATION/D0/A.lean": "-- theorem test\n\ntheorem test : True := by trivial\n",
            "04_CERTIFICATES/test.py": "raise AssertionError('do not run')\n",
        }.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def query(self, value, *options):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            self.assertEqual(finder.main(["--claim", value, "--json", *options], root=self.root), 0)
        return json.loads(stdout.getvalue())

    def test_shared_inputs_use_only_explicit_links(self):
        ledger = dict(
            verified=[dict(section="§1.2", object="Two readings", claim_ids=["D0-AA"],
                           independent=False, verdict="Same operation")],
            repaired=[dict(section="§1.3", object="Selection", claim_id="D0-A",
                           independent_now=True, repair="Assume an order", negative_control="Unordered")],
            adjudicated_by_hand=[])
        path = self.root / "02_REGISTRY/forcing_routes.json"
        path.write_text(json.dumps(ledger), encoding="utf-8")
        reviews = self.query("D0-OLD")["results"][0]["route_reviews"]
        self.assertEqual([r["negative_control"] for r in reviews], ["Unordered"])
        self.assertIn("repaired #1", reviews[0]["source"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main(["--claim", "D0-AA"], root=self.root)
        self.assertIn("Same operation", out.getvalue())
        self.assertNotIn("Assume an order", out.getvalue())
        from research_claims import route_reviews
        with self.assertRaisesRegex(ValueError, "unknown claim"):
            route_reviews(path.parent, {"D0-AA"})

    def test_section_is_explicit_and_search_is_exact(self):
        claims = self.root / "02_REGISTRY/claims.csv"
        claims.write_text(claims.read_text().replace(",first,", ",§01.2,")
                          .replace(",second,", ",§01.2a,"))
        book = self.root / "01_BOOKS/BOOK_01_A.md"
        book.write_text("## 01.2 First response\n## 01.2a Another response\n")
        result = self.query("§01.2")
        self.assertEqual(result["match_count"], 1)
        row = result["results"][0]
        self.assertEqual(row["claim_id"], "D0-A")
        self.assertEqual(row["mentions"], [])
        self.assertEqual(row["reading"]["path"], "01_BOOKS/BOOK_01_A.md#L1")
        self.assertEqual(self.query("another response")["results"][0]["claim_id"], "D0-AA")

    def test_unregistered_book_section_remains_a_text_hit(self):
        book = self.root / "01_BOOKS/BOOK_01_A.md"
        book.write_text("## 01.6 New example\n[Check](../04_CERTIFICATES/test.py)\n"
                        "### 01.6.1 Other\n## 01.6a Next\n", encoding="utf-8")
        result = self.query("§01.6", "--limit", "1")
        self.assertEqual((result["results"], result["match_count"]), ([], 0))
        self.assertEqual(result["research"]["matching_sections"], 1)
        source, = result["research"]["results"]
        self.assertEqual(source["links"], ["04_CERTIFICATES/test.py"])
        self.assertEqual((source["path"], source["line"]), ("01_BOOKS/BOOK_01_A.md", 1))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main(["--claim", "§01.6"], self.root)
        self.assertIn("outside the claim registry", out.getvalue())
        self.assertIn("04_CERTIFICATES/test.py", out.getvalue())

    def test_exact_id_isolated_no_inferred_book_link(self):
        result = self.query("d0-a")
        self.assertEqual(result["match_count"], 1)
        row = result["results"][0]
        self.assertFalse(row["mentions"])
        self.assertEqual(row["source"], "02_REGISTRY/claims.csv#L2")
        self.assertEqual(row["declaration_sites"], {"test": ["03_FORMALIZATION/D0/A.lean#L3"]})
        self.assertEqual(row["certificates"], ["04_CERTIFICATES/test.py"])
        self.assertEqual(row["declared_assumptions"], [])
        self.assertEqual(row["related_assumptions"], ["ASSUMP-A"])

    def test_assumption_reports_both_directions_and_limits(self):
        result = self.query("ASSUMP-A")
        self.assertEqual(result["match_count"], 2)
        row = result["assumptions"]["ASSUMP-A"]
        self.assertEqual(row["status"], "EXPLICIT")
        self.assertEqual(row["source"], "02_REGISTRY/assumptions.csv#L2")
        self.assertEqual(row["declaration_sites"], ["03_FORMALIZATION/D0/A.lean#L3"])
        self.assertEqual(row["named_uses"], [])
        self.assertEqual(self.query("second note")["results"][0]["mentions"],
                         ["01_BOOKS/BOOK_01_A.md#L1"])
        self.assertEqual(len(self.query("note", "--limit", "1")["results"]), 1)

    def test_named_uses_are_kept_distinct_from_the_claim(self):
        path = self.root / "02_REGISTRY/assumptions.csv"
        path.write_text(path.read_text().replace("D0/A.lean,D0-A", "D0/A.lean,foo;bar"))
        a = self.query("D0-A")["assumptions"]["ASSUMP-A"]
        self.assertEqual(a["named_uses"], ["foo", "bar"])

    def test_old_name_and_standalone_label(self):
        self.assertEqual(self.query("D0-OLD")["results"][0]["claim_id"], "D0-A")
        label = self.query("D0-TAG")
        self.assertEqual(label["results"], [])
        self.assertEqual(label["label"]["mentions"], ["01_BOOKS/BOOK_01_A.md#L2"])
        self.assertEqual(self.query("absent")["match_count"], 0)

    def test_topic_links_do_not_promote_local_questions(self):
        from frontier_links import COLUMNS
        directory = self.root / "02_REGISTRY/frontier"
        directory.mkdir()
        (directory / "continuation_frontier.csv").write_text(
            ",".join(COLUMNS) + "\n"
            "D0-A,D0-LEGACY-001,,NO-GO,D0.A,test.py,,Finite witness,,False\n"
            ",D0-QUESTION-001,,PROOF-TARGET,,,D0-A,,Derive a common comparison map,True\n",
            encoding="utf-8")
        question = self.query("d0-question-001")
        self.assertNotIn("research", question)
        self.assertEqual(question["results"], [])
        self.assertEqual(question["topics"][0]["depends_on"], "D0-A")
        self.assertEqual(self.query("D0-LEGACY-001")["results"][0]["claim_id"], "D0-A")
        self.assertEqual(self.query("D0-A")["topics"][0]["source"],
                         "02_REGISTRY/frontier/continuation_frontier.csv#L2")

    def test_aliases_track_first_lines_and_reject_shadowing(self):
        from book_claim_coverage import alias_view, book_references
        refs = book_references(self.root)
        row = dict(legacy_id="D0-OLD", kind="CANONICAL_TARGET", canonical_claim_id="D0-A")
        self.assertEqual(list(alias_view([row], {"D0-A"}, refs))[0]["first_reference"],
                         "BOOK_01_A.md:3")
        for change in [dict(legacy_id="D0-A"), dict(canonical_claim_id="D0-NONE"),
                       dict(legacy_id="D0-NONE"), dict(kind="LEGACY_BOOK_LABEL")]:
            with self.subTest(change), self.assertRaises(ValueError):
                list(alias_view([dict(row, **change)], {"D0-A"}, refs))
        with self.assertRaises(ValueError):
            list(alias_view([row, row], {"D0-A"}, refs))


class StatusComparisonTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "02_REGISTRY/claims.csv"
        self.path.parent.mkdir()
        self.header = "claim_id,release_status,lean_status,uses_bridge_assumptions,assumption_ids,notes\n"
        self.path.write_text(self.header +
                             "A,PROOF-TARGET,OPEN,False,,Old statement\n"
                             "B,CORE_BRIDGE_SPLIT,LEAN_PROVED,True,X;Y,Old note\n"
                             "C,CERT-CLOSED,PYTHON_CERTIFIED,False,,C\n", encoding="utf-8")
        self.git("init", "-q")
        self.git("add", "02_REGISTRY/claims.csv")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--no-gpg-sign", "-qm", "initial")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def compare(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(finder.main(["--status-since", "HEAD", *args], self.root), 0)
        return out.getvalue()

    def test_identity_reordering_and_working_copy(self):
        self.assertEqual(json.loads(self.compare("--json"))["match_count"], 0)
        self.path.write_text(self.header +
                             'B,CORE_BRIDGE_SPLIT,LEAN_PROVED,True,"Y; X","New\nnote"\n'
                             "D,PROOF-TARGET,OPEN,False,,D\n"
                             "A,CORE_BRIDGE_SPLIT,LEAN_PROVED,True,Z,New statement\n", encoding="utf-8")
        status = self.git("status", "--porcelain")
        diff = json.loads(self.compare("--json"))
        self.assertEqual(diff["base"], self.git("rev-parse", "HEAD"))
        self.assertEqual(diff["match_count"], 3)
        self.assertEqual(diff["counts"], dict(added=1, removed=1, release_status=1, lean_status=1,
                                              uses_bridge_assumptions=1, assumption_ids=1))
        a, c, d = diff["results"]
        self.assertEqual([x["claim_id"] for x in (a, c, d)], ["A", "C", "D"])
        self.assertEqual(a["before"]["notes"], "Old statement")
        self.assertTrue(a["before"]["source"].endswith("claims.csv#L2"))
        self.assertEqual(a["after"]["source"], "02_REGISTRY/claims.csv#L5")
        self.assertIsNone(c["after"])
        self.assertIsNone(d["before"])
        brief = self.compare("--limit", "1")
        self.assertIn("PROOF-TARGET → CORE_BRIDGE_SPLIT", brief)
        self.assertIn("Showing 1. Use --limit 3", brief)
        self.assertEqual(self.git("status", "--porcelain"), status)

    def test_reject_missing_ref_incomplete_and_duplicate_records(self):
        pristine = self.path.read_text(encoding="utf-8")
        for arg, text in [("absent", pristine), ("HEAD", "claim_id\nA\n"),
                          ("HEAD", pristine+"D,too short\n"), ("HEAD", pristine+pristine.splitlines()[1])]:
            self.path.write_text(text, encoding="utf-8")
            with self.subTest(arg=arg), contextlib.redirect_stderr(io.StringIO()), \
                    self.assertRaises(SystemExit) as result:
                finder.main(["--status-since", arg], self.root)
            self.assertEqual(result.exception.code, 2)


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

    def test_study_links_are_traced_back_to_the_actual_book_line(self):
        first = finder.STUDIES / "first.md"
        second = finder.STUDIES / "second.md"
        self.write(first, "# Study\n## 2. Нужна энергия?\n### Проверка\nEnergyCheck.\n## 3. Other\nElsewhere.\n")
        self.write(second, "# Another study\n## 2. Нужна энергия?\nEnergyCheck.\n")
        book = finder.BOOKS / "BOOK_07_EXAMPLE.md"
        citation = f"{first}#2-нужна-энергия"
        self.write(book, f"## 07.53 Project\n### Test\n[Energy](../{citation})\n"
                   f"`[inline](../{citation})`\n```md\n[example](../{citation})\n```\n"
                   f"[File](../{first}) [Revision](https://example.org/{citation})\n")
        expected = [dict(section="§07.53", line=3, path=str(book), target=citation)]
        self.assertEqual(self.rows("Нужна энергия")[0]["cited_by"], expected)
        one, two = self.rows("EnergyCheck")
        self.assertEqual(one["cited_by"], expected)
        self.assertNotIn("cited_by", two)
        self.assertNotIn("cited_by", self.rows("Elsewhere")[0])
        self.assertEqual(one["links"], [])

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

    def test_current_price_and_cyrillic_formula_labels(self):
        self.write(finder.ARGUMENT, "# Контракт\n## На одной записи\nCost и Info\n"
                   "x = y \\tag{Ск1}\n## Новый шаг\nСк1 и Кв12–14\ny = z \\tag{Ск11а}\n")
        self.write(self.proof, "# Другая цена\n## Cost−Info\nf = g \\tag{Кв13}\n")
        self.assertEqual(self.rows("Cost-Info")[0]["path"], str(finder.ARGUMENT))
        self.assertEqual(self.rows("ск1")[0]["snippet"], r"x = y \tag{Ск1}")
        self.assertEqual(len(self.rows("Ск11")), 0)
        self.assertEqual(self.rows("Кв13")[1]["heading"], "Новый шаг")
        path = citations(self.root, "Ск11а", target="кв13")["path"]
        self.assertEqual(path[0]["mentions"][0]["text"], "Кв12–14")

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

    def test_book_and_contract_headings_precede_mentions_and_sources(self):
        book = finder.BOOKS / "BOOK_07_Fields.md"
        self.write(book, "# Fields\nSee §7.7с.6.\n## 07.53. Energy\n" + "\n"*8 +
                   "[Study](../90_ARCHIVE/d0_closure_2026_12_22/study.md#L2)\n"
                   "## 07.53a Other\n### 07.53.1 Detail\n## 07.530 Next\n"
                   "~~~\n## 07.54 Example code\n~~~\n")
        self.write(finder.STUDIES / "study.md", "## 07.53 Source\n[Text](text.pdf)\n")
        self.write(finder.STUDIES / "text.pdf", "A link target, never parsed.")
        self.write(finder.ARGUMENT, "# Proof\n## 7.7с.6. Два обмена\n"
                   "## 7.7с.60 Other\nSee §07.53.\n")
        hits = self.rows("§07.53")
        self.assertEqual(hits, self.rows("07.53"))
        self.assertEqual(len(hits), 3)
        self.assertEqual((hits[0]["path"], hits[0]["line"]), (str(book), 3))
        self.assertEqual(hits[0]["links"], [str(finder.STUDIES / "study.md") + "#L2"])
        self.assertIn(str(finder.STUDIES / "text.pdf"), hits[1]["links"])
        self.assertEqual(self.rows("§07.54"), [])
        self.assertEqual(self.rows("§07.53A")[0]["heading"], "07.53a Other")
        self.assertEqual(self.rows("§7.7с.6")[0]["path"], str(finder.ARGUMENT))
        self.assertEqual(self.rows("§7.7с"), [])

    def test_book_cites_revisions_separately_from_local_files(self):
        prefix = "https://github.com/gvakhrushev/d0_15/blob/"
        pin = prefix + "a"*40 + "/02_REGISTRY/guide.md#проверка"
        self.write(finder.BOOKS / "BOOK_03_TEST.md",
                   f"## 03.27.6 Example\n[Proof]({pin}) [Again]({pin})\n"
                   f"[Branch]({prefix}main/guide.md)\n"
                   f"[Parent]({prefix}{'a'*40}/../guide.md)\n"
                   f"[Other]({pin.replace('d0_15/', 'other/')})\n")
        with patch("subprocess.run", side_effect=AssertionError("no external commands")):
            row, = self.rows("§03.27.6")
            self.assertEqual(row["links"], [])
            self.assertEqual(row["pinned"], [pin])
            with contextlib.redirect_stdout(io.StringIO()) as out:
                finder.main(["03.27.6"], self.root)
            self.assertIn("Cited revision (not fetched) " + pin, out.getvalue())

    def test_search_includes_only_selected_local_material(self):
        self.write(finder.STUDIES / "old.md", "# Original\nOld calibration.\n")
        self.write("90_ARCHIVE/other/unrelated.md", "Old calibration.\n")
        self.write("02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md", "# Guide\nOld calibration.\n")
        # A leftover local review must not appear among the proof sources.
        self.write("02_REGISTRY/gr_assembly/reviews/application.md", "# Review\nOld calibration.\n")
        self.write("05_EXPERIMENTS/CausalIntervals/README.md", "# Data\nOld calibration.\n")
        self.assertEqual([r["heading"] for r in self.rows("old calibration")],
                         ["Guide", "Data", "Original"])

    def test_nested_followup_fences_and_literal_query(self):
        self.write(self.check.parent / "notes/RU.md",
                   "# Сводка\n~~~python\n# 7fu. ложный заголовок\n~~~\n" +
                   "я" * 260 + "Полная цена [x]\n")
        rows = self.rows("полная цена [x]")
        self.assertEqual(rows[0]["heading"], "Сводка")
        self.assertEqual(rows[0]["line"], 5)
        self.assertIn("Полная цена [x]", rows[0]["snippet"])
        self.assertEqual(len(self.rows("§7fu")), 2)

    def test_exact_section_groups_only_unnumbered_subheadings(self):
        self.write(finder.BOOKS / "BOOK_07_EXAMPLE.md",
                   "## 07.4 Solution\n### Example\n[used](run.py)\n"
                   "#### Detail\n[also used](extra.py)\n"
                   "### 07.4.1 Other\n[other](skip.py)\n"
                   "## 07.5 Separate\n### Proof\n[other](skip.py)\n"
                   "## Notes\n[separate](run.py)\n")
        for name in ("run", "extra", "skip"):
            self.write(finder.BOOKS / (name + ".py"), "")
        self.assertEqual(self.rows("07.4")[0]["links"],
                         ["01_BOOKS/run.py", "01_BOOKS/extra.py"])
        self.assertEqual(self.rows("§07.5")[0]["links"], ["01_BOOKS/skip.py"])
        self.assertEqual(self.rows("§07.4.1")[0]["links"], ["01_BOOKS/skip.py"])
        self.assertEqual(self.rows("Detail")[0]["heading"], "Detail")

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
                     ["AA1", "--reverse"], ["--graph", "A", "--reverse"],
                     ["AA1", "--common", "BB2"], ["--graph", "A", "--common", "BB2"],
                     ["--imports", "A", "--common", "BB2"],
                     ["--status-since", "HEAD", "--claim", "D0-A"],
                     ["--status-since", "HEAD", "--to", "D0-A"],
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
        isolated = citations(self.root, "BB2", depth=0)
        self.assertEqual(isolated["incoming"] + isolated["outgoing"], [])
        limited = citations(self.root, "AA1", depth=2, limit=1)
        self.assertEqual(limited["outgoing_total"], 2)
        self.assertEqual(len(limited["outgoing"]), 1)
        self.assertEqual(limited["outgoing"][0]["depth"], 1)
        self.assertEqual(len(limited["outgoing"][0]["mentions"]), 3)

    def test_only_unique_definitions_in_research_notes_are_roots(self):
        (self.notes / "OTHER.md").write_text("\\tag{AA1}\n\\tag{ZZ9}\n", encoding="utf-8")
        (self.notes / "D0_GR_EXTRA.md").write_text(
            "# Other\n\\tag{BB2}\n~~~\n\\tag{ZZ9}\n~~~\n", encoding="utf-8")
        self.assertEqual(citations(self.root, "AA1")["definition_line"], 2)
        for label in ("BB2", "ZZ9", "XX99"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                citations(self.root, label)

    def test_read_only_cli_and_rendered_json(self):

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
        paper = self.root / finder.PAPER
        with self.first.open("a", encoding="utf-8") as f:
            f.write(f"[ZZ9]({paper.name}#L2)\n")
        with tempfile.TemporaryDirectory() as outside:
            target = Path(outside) / "source.md"
            target.write_text("# Hidden\n    x = 3.    (ZZ9)\n", encoding="utf-8")
            paper.symlink_to(target)
            with self.assertRaises(ValueError):
                citations(self.root, "ZZ9")

    def test_reverse_paths_cli(self):
        args = ["--citations", "CC4", "--reverse", "--depth", "2"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main([*args, "--json"], self.root)
        data = json.loads(out.getvalue())
        self.assertEqual(data["paths_total"], 2)
        self.assertEqual([r["depth"] for r in data["paths"]], [1, 2])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            finder.main([*args, "--limit", "1"], self.root)
        self.assertIn("Shortest paths from citing sections (1/2)", out.getvalue())

    def test_common_cli_defaults_to_one_hop_and_preserves_both_paths(self):
        args = ["--citations", "AA1", "--common", "bb3"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main([*args, "--json"], self.root), 0)
        data = json.loads(out.getvalue())
        self.assertEqual((data["common"], data["common_definition_line"]), ("BB3", 3))
        self.assertEqual(data["common_section"]["labels"], ["BB2", "BB3"])
        self.assertEqual((data["depth"], data["matches_total"]), (1, 1))
        match, = data["matches"]
        self.assertEqual(match["section"], data["common_section"])
        self.assertEqual(match["right_path"], [])
        self.assertEqual(match["left_path"], citations(self.root, "AA1", target="BB3")["path"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main([*args, "--depth", "2", "--json"], self.root), 0)
        deeper = json.loads(out.getvalue())
        self.assertEqual(deeper["matches_total"], 2)
        last = deeper["matches"][1]
        for side, label in (("left_path", "AA1"), ("right_path", "BB3")):
            path = citations(self.root, label, target="CC4")["path"]
            self.assertEqual(last[side], path)
            self.assertEqual(last["section"], path[-1]["target"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(finder.main([*args, "--depth", "2"], self.root), 0)
        self.assertEqual(out.getvalue().strip(), render_citations(deeper).strip())
        self.assertIn("Unverified mentions", out.getvalue())
        self.assertIn("Common sections (2/2)", out.getvalue())
        self.assertIn("CC4", out.getvalue())

    def test_common_zero_hop_aliases_and_mutual_citations(self):
        self.assertEqual(citations(self.root, "AA1", common="BB2", depth=0)["matches"], [])
        same = citations(self.root, "BB2", common="BB3", depth=0)
        self.assertEqual(same["matches"], [dict(section=same["section"],
                                                left_path=[], right_path=[])])
        self.second.write_text("# Other\n\\tag{BB2}\nAA1\n", encoding="utf-8")
        cycle = citations(self.root, "AA1", common="BB2", depth=100)
        self.assertEqual(cycle["matches_total"], 2)
        self.assertEqual([(m["section"]["labels"], len(m["left_path"]), len(m["right_path"]))
                          for m in cycle["matches"]], [(["AA1"], 0, 1), (["BB2"], 1, 0)])

    def test_common_orders_by_max_depth_then_sum_then_section_before_limiting(self):
        # The four matches have path lengths (1,3), (2,2), (2,1), (1,2) in file order.
        self.first.write_text(
            "# Left\n\\tag{AA1}\nXX1 DD4 VV1\n# Right\n\\tag{BB2}\nYY2 EE5\n"
            "# Far\n\\tag{VV1}\n# Both\n\\tag{FF6}\n"
            "# Zulu\n\\tag{EE5}\n# Alpha\n\\tag{DD4}\n"
            "# One\n\\tag{XX1}\nEE5 FF6\n# Two\n\\tag{YY2}\nDD4 FF6 ZZ9\n"
            "# Three\n\\tag{ZZ9}\nVV1\n", encoding="utf-8")
        self.second.unlink()
        result = citations(self.root, "AA1", common="BB2", depth=3)
        self.assertEqual([m["section"]["heading"] for m in result["matches"]],
                         ["Zulu", "Alpha", "Both", "Far"])
        limited = citations(self.root, "AA1", common="BB2", depth=3, limit=1)
        self.assertEqual(limited["matches_total"], 4)
        self.assertEqual(limited["matches"], result["matches"][:1])
        self.assertEqual(len(limited["matches"][0]["left_path"]), 2)

    def test_common_ignores_shared_citers_ambiguous_labels_and_distinct_paper_lines(self):
        (self.root / finder.PAPER).write_text(
            "# One\n    x = 1.    (CP13)\n# Two\n    x = 2.    (CP13)\n", encoding="utf-8")
        for path, label, line in ((self.first, "AA1", 2), (self.second, "BB2", 4)):
            path.write_text(f"# Start\n\\tag{{{label}}}\nDD4 ZZ9 [CP13]({finder.PAPER.name}#L{line})\n"
                            "# Duplicate\n\\tag{DD4}\n", encoding="utf-8")
        with self.first.open("a", encoding="utf-8") as f:
            f.write("# Cites both\n\\tag{CC3}\nAA1 BB2\n")
        self.assertEqual(citations(self.root, "AA1", common="BB2", depth=5)["matches"], [])
        linked = citations(self.root, "AA1", common="cp13@2")
        self.assertEqual((linked["common"], linked["common_definition_line"]), ("CP13", 2))
        self.assertEqual(linked["matches_total"], 1)
        for label in ("DD4", "ZZ9", "CP13"):
            with self.subTest(label=label), self.assertRaises(ValueError):
                citations(self.root, "AA1", common=label)

    def test_cli_rejects_conflicting_modes_and_invalid_requests(self):
        for mode in (dict(target="CC4"), dict(reverse=True)):
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                citations(self.root, "AA1", common="BB2", **mode)
        for extra in (["--to", "UNKNOWN99"], ["--graph", "AA1"], ["--imports", "AA1"],
                      ["--to", "CC4", "--depth", "2"], ["--to", "CC4", "--reverse"],
                      ["--common", "UNKNOWN99"], ["--common", "BB2", "--reverse"],
                      ["--common", "BB2", "--to", "CC4"],
                      ["text"], ["--depth", "-1"], ["--limit", "0"]):
            with self.subTest(extra=extra), contextlib.redirect_stderr(io.StringIO()), \
                 self.assertRaises(SystemExit) as error:
                finder.main(["--citations", "AA1", *extra], self.root)
            self.assertEqual(error.exception.code, 2)


class ReverseCitationsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.notes = self.root / finder.RESEARCH
        self.notes.mkdir(parents=True)
        self.path = self.notes / "D0_GR_TEST.md"
        self.path.write_text(
            "# Root\n\\tag{AA1}\nDD4\n"
            "# Left\n\\tag{BB2}\n\\tag{BB3}\nAA1\n"
            "# Right\n\\tag{CC3}\nAA1\n"
            "# Diamond\n\\tag{DD4}\nCC3, BB2–3, BB3\n"
            "# End\n\\tag{EE5}\nDD4\n"
            "# Noise\n\\tag{FF6}\nhttps://example.org/AA1\n~~~\nAA1\n~~~\n",
            encoding="utf-8")

    def reverse(self, label="aa1", **options):
        return citations(self.root, label, reverse=True, **options)

    def test_cycle_and_diamond_give_one_shortest_path_per_other_section(self):
        result = self.reverse(depth=100)
        self.assertEqual(result["paths_total"], 4)
        paths = result["paths"]
        self.assertEqual([(r["source"]["heading"], r["depth"]) for r in paths],
                         [("Left", 1), ("Right", 1), ("Diamond", 2), ("End", 3)])
        path = paths[-1]["path"]
        self.assertEqual([e["depth"] for e in path], [1, 2, 3])
        self.assertEqual([e["source"]["heading"] for e in path], ["End", "Diamond", "Left"])
        self.assertEqual(path[-1]["target"], result["section"])
        self.assertEqual([(m["label"], m["line"], m["definition_line"])
                          for m in path[1]["mentions"]], [("BB2", 13, 5), ("BB3", 13, 6)])
        rendered = render_citations(result)
        self.assertIn("Unverified mentions", rendered)
        self.assertIn("Diamond → Left", rendered)
        self.assertIn("D0_GR_TEST.md:13 → BB3", rendered)

    def test_bound_depth_separately_from_number_of_complete_paths(self):
        self.assertEqual(self.reverse(depth=0)["paths"], [])
        self.assertEqual(self.reverse()["paths_total"], 2)
        self.assertEqual(self.reverse(depth=2)["paths_total"], 3)
        result = self.reverse(depth=3, limit=3)
        self.assertEqual(result["paths_total"], 4)
        self.assertEqual(len(result["paths"]), 3)
        self.assertEqual(len(result["paths"][-1]["path"]), 2)
        self.assertIn("(3/4)", render_citations(result))
        for options in (dict(target="DD4"), dict(depth=-1), dict(limit=0)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                self.reverse(**options)

    def test_ambiguous_mentions_do_not_create_a_bridge(self):
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write("# Duplicate\n\\tag{DD4}\n")
        with self.assertRaisesRegex(ValueError, "ambiguous formula"):
            self.reverse("DD4")
        with self.assertRaisesRegex(ValueError, "unknown formula"):
            self.reverse("ZZ9")
        self.assertEqual(self.reverse(depth=5)["paths_total"], 3)

    def test_many_tied_routes_stay_bounded_by_sections(self):
        # Two choices at each layer, without enumerating all combinations.
        layers = ["# Start\n\\tag{AA1}\n"]
        refs = "AA1"
        for n in range(1, 33):
            for prefix in ("BB", "CC"):
                layers.append(f"# {prefix} {n}\n\\tag{{{prefix}{n}}}\n{refs}\n")
            refs = f"BB{n} CC{n}"
        self.path.write_text("".join(layers), encoding="utf-8")
        result = self.reverse(depth=32, limit=3)
        self.assertEqual(result["paths_total"], 64)
        self.assertEqual([r["depth"] for r in result["paths"]], [1, 1, 2])

    def test_source_paper_paths_resolve_only_the_linked_lines(self):
        (self.root / finder.PAPER).write_text(
            "# First\n    x = 1.    (CP13)\n# Second\n    x = 2.    (CP13)\n",
            encoding="utf-8")
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(f"# Proof\n\\tag{{JH20}}\n[CP13]({finder.PAPER.name}#L2)\n"
                         f"# Another\n\\tag{{GG7}}\n[CP13]({finder.PAPER.name}#L4)\n"
                         "# Late\n\\tag{HH8}\nJH20\n"
                         "# Plain\n\\tag{II9}\nCP13\n")
        with self.assertRaisesRegex(ValueError, "CP13@2, CP13@4"):
            self.reverse("CP13")
        result = self.reverse("cp13@2", depth=2)
        self.assertEqual(result["paths_total"], 2)
        path = result["paths"][1]["path"]
        self.assertEqual([e["source"]["labels"] for e in path], [["HH8"], ["JH20"]])
        self.assertEqual(path[-1]["target"]["path"], str(finder.PAPER))
        self.assertEqual(path[-1]["mentions"][0]["definition_line"], 2)
        self.assertEqual(self.reverse("CP13@4", depth=3)["paths_total"], 1)


if __name__ == "__main__":
    unittest.main()
