#!/usr/bin/env python3
"""Checks that the assumption review is a derived, fail-closed view."""
import csv
import io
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
        self.assertEqual((count, links), (31, 30))
        with p.with_name("claims.csv").open(encoding="utf-8", newline="") as f:
            original = list(csv.DictReader(f))
        expected = {(assumption, r["claim_id"]) for r in original
                    for assumption in r["assumption_ids"].split(";") if assumption}
        actual = {(r["assumption_id"], cid) for r in csv.DictReader(io.StringIO(a))
                  for cid in r["direct_claim_refs"].split(";") if cid}
        self.assertEqual(actual, expected)
        self.assertEqual(len(actual), links)
        self.assertEqual(before, p.read_bytes())
        self.assertIn('NONAUTHORITATIVE_AUDIT', a)

    def test_external_interpretations_do_not_enter_independent_arithmetic(self):
        text, _, _ = review.render(self.root)
        records = {r["assumption_id"]: r for r in csv.DictReader(io.StringIO(text))}
        for key, claim in (("FROBENIUS-1877", "FROBENIUS-DIVISION-3D"),
                           ("JONES-INDEX", "JONES-SLOT-SELECTOR"),
                           ("SMITH-ONE-POSITIVE", "MULTIPARTITE-LORENTZIAN")):
            r = records["ASSUMP-" + key]
            self.assertEqual(r["ledger_claim_id"], "D0-" + claim + "-001")
            self.assertEqual(r["direct_claim_refs"], "")

    def test_hst_is_only_used_by_the_gaussian_coupling(self):
        text, _, _ = review.render(self.root)
        records = {r["assumption_id"]: r for r in csv.DictReader(io.StringIO(text))}
        hst = records["ASSUMP-HST-EXTERNAL"]
        self.assertEqual(hst["ledger_claim_id"], "D0-HST-ARCHIVE-001")
        self.assertEqual(set(hst["direct_claim_refs"].split(";")), {
            "D0-HST-ARCHIVE-001", "D0-ARCHIVE-ENTROPY-001", "D0-ARCHIVE-GAUSSIAN-CHANNEL-001",
        })
        with (self.root / "02_REGISTRY/claims.csv").open(encoding="utf-8", newline="") as f:
            claims = {r["claim_id"]: r for r in csv.DictReader(f)}
        for k in ("D0-QM-BORN-001", "D0-QM-BORN-002", "D0-GAUGE-MATTER-001",
                  "D0-LEAN-CORE-001", "D0-LEAN-BRIDGE-001"):
            self.assertEqual(claims[k]["assumption_ids"], "", k)
        for k in ("D0-LEAN-CORE-001", "D0-LEAN-BRIDGE-001"):
            self.assertEqual(claims[k]["release_status"], "FORMALISM")

    def test_unit_normalization_and_general_exclusion_have_different_hypotheses(self):
        p = self.root / "02_REGISTRY" / "claims.csv"
        with p.open(encoding="utf-8", newline="") as f:
            claims = {r["claim_id"]:r for r in csv.DictReader(f)}
        unit = ("D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001",
                "D0-POSTCORE-DIXMIER-WODZICKI-PASSPORT-001",
                "D0-POSTCORE-EXTENSION-BOUNDARY-001",
                "D0-ALPHA-ANALYTIC-FORMALISM-BOUNDARY-001",
                "D0-RAW-ALPHA-ANALYTIC-RESIDUE-BOUNDARY-001",
                "D0-X5-ALPHA-BOUNDARY-001")
        for k in unit:
            with self.subTest(claim=k):
                self.assertEqual(claims[k]["lean_status"], "LEAN_PROVED")
                self.assertEqual(claims[k]["uses_bridge_assumptions"], "False")
                self.assertEqual(claims[k]["assumption_ids"], "")
        self.assertEqual(claims["D0-CVFT-F1"]["lean_status"], "LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS")
        self.assertEqual(claims["D0-CVFT-F1"]["assumption_ids"], "ASSUMP-LINDEMANN-LNPHI")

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
