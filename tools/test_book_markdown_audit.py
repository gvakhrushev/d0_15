#!/usr/bin/env python3
"""Structural and negative controls for book Markdown screening."""
from pathlib import Path
import tempfile
import unittest

import book_markdown_audit as audit


class BookMarkdownAuditTest(unittest.TestCase):
    def check(self, text):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            book = root / 'BOOK_00.md'
            book.write_text(text, encoding='utf-8')
            return audit.audit_book(book, root)

    def test_escaped_and_inline_code_pipes_are_not_table_separators(self):
        row = r'| a\|b | `x|y` | value |'
        self.assertEqual(audit.cells(row), [r'a\|b', '`x|y`', 'value'])
        issues = self.check('| A | B |\n| --- | --- |\n| `x|y` | a\\|b |\n')
        self.assertEqual(issues['tables'], [])

    def test_bad_table_and_glued_heading_are_reported(self):
        issues = self.check('end.## 04.9 title\n\n| a | b |\n| --- | --- |\n| 1 | 2 | 3 |\n')
        self.assertEqual(len(issues['glued_headings']), 1)
        self.assertEqual(len(issues['tables']), 1)

    def test_fences_and_footnotes(self):
        issues = self.check('```lean\n[^b04-12]\n')
        self.assertEqual(len(issues['fences']), 1)
        self.assertEqual(len(issues['footnotes_in_code']), 1)
        self.assertEqual(self.check('```lean\nexample\n```\n')['fences'], [])
        self.assertEqual(len(self.check('```lean\n```not-a-close\n')['fences']), 1)

    def test_missing_certificate_and_broken_selector(self):
        issues = self.check('`D0.Matter.finite variational selector_x` vp_missing.py\n')
        self.assertEqual(issues['selector_identifiers'], [1])
        self.assertEqual(issues['certificates'], ['vp_missing.py'])


if __name__ == '__main__':
    unittest.main()
