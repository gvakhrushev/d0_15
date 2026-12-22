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

    def test_math_delimiters_and_examples(self):
        valid = ("An inline $x$ and $`y`$ cost \\$3. `$`\n"
                 "$$u+v$$\n$$\nx+y\n$$\n$$ t+\nz $$\n"
                 "```text\n$$\n```\n```math\nF_N\n```\n")
        self.assertEqual(self.check(valid)["math"], [])
        self.assertEqual(self.check("An unfinished $x\n$$\ny\n## Heading\n$$z\n")["math"],
                         ["unpaired inline dollar at 1", "unclosed display at 2",
                          "unclosed display at 5"])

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


    def test_navigation_follows_the_entry_contract_one_step(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / 'AGENTS.md').write_text('[first](target.md#scope) [web](https://example.com/x.md)')
            (root / 'README.md').write_text('[root](AGENTS.md)')
            (root / '02_REGISTRY/research').mkdir(parents=True)
            (root / '02_REGISTRY/research/README.md').write_text('Entry')
            path = root / 'target.md'
            path.write_text('# Scope\n[broken](missing.md)\n`[literal](not-a-link.md)`')
            self.assertEqual(list(audit.navigation_issues(audit.navigation_paths(root))),
                             [(path, 2, 'missing file missing.md')])

    def test_relative_links_and_duplicate_headings(self):
        issues = self.check(
            '# One\n# One\n<a name="legacy"></a>\n'
            '[heading](BOOK_00.md#one-1) [line](#L1-L2) [old](#legacy)\n'
            '[url](https://example.com) `[code](missing.md)`\n'
            '~~~\n# Sample\n[code](absent.md)\n~~~\n'
            '[bad](#sample) [missing](missing.md) [back](#L2-L1) [beyond](#L99)\n'
        )
        self.assertEqual(len(issues['links']), 4)
        self.assertIn('unknown heading #sample', issues['links'][0])
        self.assertIn('missing file missing.md', issues['links'][1])

    def test_footnotes_need_one_definition_and_at_least_one_use(self):
        issues = self.check(
            'OK[^ok] `[^sample]` and missing[^missing]\n'
            '[^ok]: reference\n[^ok]: extra\n[^forgot]: orphan\n'
        )
        self.assertEqual(issues['footnotes'],
                         ['duplicate ok at 3', 'undefined missing', 'unused forgot at 4'])


if __name__ == '__main__':
    unittest.main()
