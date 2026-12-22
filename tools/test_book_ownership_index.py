#!/usr/bin/env python3
"""Regression tests for book ownership inference boundaries."""
import csv
import io
from pathlib import Path
import tempfile
import unittest

import book_ownership_index as index
from book_claim_coverage import book_index, render


class BookOwnershipIndexTest(unittest.TestCase):
    def test_single_book_has_explicit_primary(self):
        self.assertEqual(index.parse_book_field("BOOK_04"), ("BOOK_04", "", "SINGLE_EXPLICIT_PRIMARY"))

    def test_multiple_books_do_not_determine_primary(self):
        self.assertEqual(index.parse_book_field("BOOK_06/01"),
                         ("", "BOOK_06;BOOK_01", "MULTIBOOK_UNRESOLVED_PRIMARY"))

    def test_nonbook_labels_do_not_invent_infrastructure_ownership(self):
        self.assertEqual(index.parse_book_field("METROLOGY"), ("", "", "NONBOOK_UNCLASSIFIED"))
        self.assertEqual(index.parse_book_field("Lean formalization"), ("", "", "NONBOOK_UNCLASSIFIED"))

    def test_invalid_or_duplicate_book_codes_stay_unresolved(self):
        self.assertEqual(index.parse_book_field("BOOK_10"), ("", "", "INVALID_BOOK_SYNTAX"))
        self.assertEqual(index.parse_book_field("BOOK_02/02"), ("", "", "DUPLICATE_BOOK_UNRESOLVED"))
        self.assertEqual(index.parse_book_field(""), ("", "", "EMPTY_UNRESOLVED"))

    def test_index_preserves_source_and_all_claims(self):
        with tempfile.TemporaryDirectory() as directory:
            registry = Path(directory) / "claims.csv"
            registry.write_text(
                "claim_id,book,section,lean_module,lean_status,release_status\n"
                "D0-A,BOOK_04,§04.3,,,\nD0-B,BOOK_06/01,§01.2,,,\n"
                "D0-C,METROLOGY,§01.2,,,\n")
            headings = {"§04.3": {"line": 23}, "§01.2": {"line": 9}}
            content, total, unmentioned = render(index.load_claims(registry), {}, headings)
        rows = {r["claim_id"]: r for r in csv.DictReader(io.StringIO(content))}
        self.assertEqual((len(rows), total, unmentioned), (3, 3, 3))
        self.assertEqual(rows["D0-B"]["declared_book"], "BOOK_06/01")
        self.assertEqual(rows["D0-B"]["primary_book"], "BOOK_01")
        self.assertEqual(rows["D0-B"]["related_books"], "BOOK_06")
        self.assertEqual(rows["D0-B"]["line"], "9")
        self.assertEqual(rows["D0-B"]["book_mentions"], "")
        self.assertEqual(rows["D0-C"]["primary_book"], "")
        self.assertEqual(rows["D0-C"]["classification"], "NONBOOK_UNCLASSIFIED")

    def test_missing_section_and_different_book_are_rejected(self):
        claim = dict(claim_id="D0-A", book="BOOK_04", section="§04.3")
        with self.assertRaisesRegex(ValueError, "D0-A.*no matching"):
            index.location(claim, {})
        for book in ["BOOK_01", "BOOK_01/06", "BOOK_04/04", "BOOK_11", ""]:
            with self.subTest(book=book), self.assertRaisesRegex(ValueError, "outside"):
                index.location(dict(claim, book=book), {"§04.3": {"line": 23}})

    def test_only_real_unique_headings_can_own_a_link(self):
        with tempfile.TemporaryDirectory() as directory:
            books = Path(directory) / "01_BOOKS"
            books.mkdir()
            p = books / "BOOK_04_test.md"
            p.write_text("~~~\n## 04.2 Example\n~~~\n## 04.2 Test\n")
            self.assertEqual(book_index(books.parent)[1]["§04.2"]["line"], 4)
            for extra in ("## 04.2 Repeated", "## 03.2 Different book"):
                p.write_text("## 04.2 Test\n" + extra)
                with self.assertRaisesRegex(ValueError, "duplicate"):
                    book_index(books.parent)

    def test_malformed_csv_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            registry = Path(directory) / "claims.csv"
            registry.write_text("claim_id,book\nD0-A,BOOK_04,unquoted\n")
            with self.assertRaisesRegex(ValueError, "malformed"):
                index.load_claims(registry)


if __name__ == "__main__":
    unittest.main()
