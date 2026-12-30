#!/usr/bin/env python3
"""Regression checks for malformed registry CSV records."""
import csv
import io
from pathlib import Path
import tempfile
import unittest

from csv_integrity import missing_support_files, record_width_errors


def records(text):
    return list(csv.DictReader(io.StringIO(text, newline="")))


class CsvIntegrityTest(unittest.TestCase):
    def test_support_references_survive_task_retirement(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            brief = root / "00_WORK/tasks/WRK-X.md"
            brief.parent.mkdir(parents=True)
            brief.touch()
            book = root / "01_BOOKS/BOOK_01.md"
            book.parent.mkdir()
            book.touch()
            references = "WRK-X; 01_BOOKS/BOOK_01.md#section; 00_WORK/tasks/WRK-X.md; note"
            self.assertEqual(list(missing_support_files(root, references)), [])
            brief.unlink()
            self.assertEqual(list(missing_support_files(root, references)),
                             ["00_WORK/tasks/WRK-X.md"])
            self.assertEqual(list(missing_support_files(root, "01_BOOKS/BOOK_01.md;WRK-X")), [])

    def test_quoted_commas_remain_one_field(self):
        rows = records('claim_id,notes\nD0-X,"first, second"\n')
        self.assertEqual(record_width_errors(rows), [])
        self.assertEqual(rows[0]["notes"], "first, second")

    def test_unquoted_extra_field_is_rejected(self):
        rows = records('claim_id,notes\nD0-X,first, second\n')
        self.assertEqual(record_width_errors(rows), [(2, "1 extra field(s)")])

    def test_short_row_is_rejected(self):
        rows = records('claim_id,notes\nD0-X\n')
        self.assertEqual(record_width_errors(rows), [(2, "missing field(s): notes")])


if __name__ == "__main__":
    unittest.main()
