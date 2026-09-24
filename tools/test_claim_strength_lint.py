#!/usr/bin/env python3
"""Negative and positive fixtures for the public claim-strength lint."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import importlib.util

ROOT = Path(__file__).resolve().parents[1]
LINT_PATH = Path(__file__).resolve().parent / "lint_public_claim_strength.py"
FIX = Path(__file__).resolve().parent / "fixtures" / "claim_strength"


def load_linter():
    spec = importlib.util.spec_from_file_location("lint_public_claim_strength", LINT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


LINT = load_linter()


def rule_ids(findings: list[str]) -> set[str]:
    found = set()
    for finding in findings:
        parts = finding.split(": ")
        if len(parts) >= 2:
            found.add(parts[1])
    return found


class ClaimStrengthLintTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = LINT.load_rules()
        cls.expected = {rule["id"] for rule in cls.spec["rules"]}

    def test_rule_table_covers_known_repairs(self):
        self.assertGreaterEqual(len(self.expected), 14)
        self.assertIn("forcing-routes-unqualified-independence", self.expected)
        self.assertIn("core-formalized-gravity-closure", self.expected)

    def test_negative_fixtures_hit_every_rule(self):
        text = (FIX / "negative" / "overstatement.md").read_text(encoding="utf-8")
        findings = LINT.scan_lines(
            "tools/fixtures/claim_strength/negative/overstatement.md",
            text.splitlines(),
            self.spec,
            [],
            True,
        )
        missing = self.expected - rule_ids(findings)
        self.assertFalse(missing, f"negative fixture missed {sorted(missing)}")

    def test_positive_fixtures_are_silent(self):
        text = (FIX / "positive" / "scoped.md").read_text(encoding="utf-8")
        findings = LINT.scan_lines(
            "tools/fixtures/claim_strength/positive/scoped.md",
            text.splitlines(),
            self.spec,
            [],
            True,
        )
        self.assertEqual(findings, [])

    def test_allowlist_suppresses_one_line(self):
        lines = ["U_A is physical time."]
        raw = LINT.scan_lines("README.md", lines, self.spec, [], True)
        self.assertTrue(any("ua-is-physical-time" in item for item in raw))
        allow = [{"path": "README.md", "rule_id": "ua-is-physical-time", "line": 1}]
        self.assertEqual(LINT.scan_lines("README.md", lines, self.spec, allow, True), [])

    def test_absent_rule_ignores_nearby_citation(self):
        lines = [
            "enforcing area-preservation there topologically forces the quadratic response.",
            "See BornAreaPreservationNoGo.",
        ]
        findings = LINT.scan_lines("README.md", lines, self.spec, [], True)
        self.assertTrue(any("born-area-uniqueness-stale" in item for item in findings))

    def test_public_tree_is_clean(self):
        self.assertEqual(LINT.scan_tree(ROOT, self.spec, []), [])

    def test_shared_premise_ledger_activates_route_rule(self):
        self.assertTrue(LINT.routes_block_independence(ROOT, self.spec))
        quiet = {
            "verified": [
                {"independent": True, "independent_now": True},
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "02_REGISTRY").mkdir()
            (root / "02_REGISTRY" / "forcing_routes.json").write_text(
                '{"verified": [{"independent": true, "independent_now": true}]}',
                encoding="utf-8",
            )
            self.assertFalse(LINT.routes_block_independence(root, self.spec))
        self.assertTrue(quiet["verified"][0]["independent_now"])

    def test_bad_rule_table_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rules.json"
            path.write_text('{"schema": "d0-claim-strength/1", "rules": []}', encoding="utf-8")
            with self.assertRaises(ValueError):
                LINT.load_rules(path)


if __name__ == "__main__":
    unittest.main()
