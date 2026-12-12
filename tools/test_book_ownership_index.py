#!/usr/bin/env python3
"""Regression tests for book ownership inference boundaries."""
import csv
import io
from pathlib import Path
import tempfile
import unittest

import book_ownership_index as index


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
            registry.write_text("claim_id,book,notes\nD0-A,BOOK_04,a\nD0-B,BOOK_06/01,b\nD0-C,METROLOGY,c\n")
            content, counts = index.render(registry)
        rows = {r["claim_id"]: r for r in csv.DictReader(io.StringIO(content))}
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows["D0-B"]["source_book"], "BOOK_06/01")
        self.assertEqual(rows["D0-B"]["primary_book"], "")
        self.assertEqual(rows["D0-B"]["related_books"], "BOOK_06;BOOK_01")
        self.assertEqual(sum(counts.values()), 3)

    def test_malformed_csv_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            registry = Path(directory) / "claims.csv"
            registry.write_text("claim_id,book\nD0-A,BOOK_04,unquoted\n")
            with self.assertRaisesRegex(ValueError, "malformed"):
                index.render(registry)


if __name__ == "__main__":
    unittest.main()
