#!/usr/bin/env python3
"""Checks that the assumption review is a derived, fail-closed view."""
import csv
from pathlib import Path
import shutil
import tempfile
import unittest

import assumption_review as review


class AssumptionReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / '02_REGISTRY').mkdir()
        for name in ('claims.csv', 'assumptions.csv'):
            shutil.copyfile(review.ROOT / '02_REGISTRY' / name,
                            self.root / '02_REGISTRY' / name)

    def test_deterministic_review_without_changing_source(self):
        p = self.root / '02_REGISTRY' / 'assumptions.csv'
        before = p.read_bytes()
        a, count, links = review.render(self.root)
        b, _, _ = review.render(self.root)
        self.assertEqual(a, b)
        self.assertEqual((count, links), (31, 45))
        self.assertEqual(before, p.read_bytes())
        self.assertIn('NONAUTHORITATIVE_AUDIT', a)

    def test_missing_or_new_assumption_requires_review(self):
        p = self.root / '02_REGISTRY' / 'assumptions.csv'
        with p.open(encoding='utf-8', newline='') as f:
            data = list(csv.DictReader(f))
        data.pop()
        with p.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader(); writer.writerows(data)
        with self.assertRaisesRegex(ValueError, 'assumption audit tags require review'):
            review.render(self.root)

    def test_unknown_claim_reference_fails(self):
        p = self.root / '02_REGISTRY' / 'claims.csv'
        with p.open(encoding='utf-8', newline='') as f:
            data = list(csv.DictReader(f))
        data[0]['assumption_ids'] = 'ASSUMP-DOES-NOT-EXIST'
        with p.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader(); writer.writerows(data)
        with self.assertRaisesRegex(ValueError, 'unknown assumption reference'):
            review.render(self.root)

    def test_duplicate_claim_id_fails(self):
        p = self.root / '02_REGISTRY' / 'claims.csv'
        with p.open(encoding='utf-8', newline='') as f:
            data = list(csv.DictReader(f))
        data.append(data[0].copy())
        with p.open('w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader(); writer.writerows(data)
        with self.assertRaisesRegex(ValueError, 'duplicate claim_id'):
            review.render(self.root)


if __name__ == '__main__':
    unittest.main()
