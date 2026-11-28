#!/usr/bin/env python3
"""Keep the status model aligned with the live registry and proof firewall."""
import csv
import importlib.util
import os
from pathlib import Path
import unittest

import d0_status_model as model

ROOT = Path(os.environ.get("D0_STATUS_REPO_ROOT", Path(__file__).resolve().parents[1]))


class StatusModelTest(unittest.TestCase):
    def test_existing_registry_statuses_are_admitted(self):
        with (ROOT / "02_REGISTRY/claims.csv").open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertTrue(rows)
        self.assertEqual({r["lean_status"] for r in rows} - model.VALID_LEAN_STATUS, set())
        self.assertEqual({r["release_status"] for r in rows} - model.CANONICAL_RELEASE_STATUS, set())

    def test_lean_status_vocabulary_matches_coverage_validator(self):
        path = ROOT / "03_FORMALIZATION/tools/check_claim_map_coverage.py"
        spec = importlib.util.spec_from_file_location("claim_map_coverage", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        self.assertLessEqual(module.ALLOWED_STATUSES, model.VALID_LEAN_STATUS)

    def test_unclosed_and_conditional_categories_are_not_core_promotions(self):
        for name in ("FORMALISM", "PROOF-TARGET", "OPEN", "DEPRECATED"):
            with self.subTest(status=name):
                self.assertIsNone(model.RELEASE_TO_D0STATUS[name])
                self.assertFalse(model.can_promote_to_core(model.RELEASE_TO_D0STATUS[name]))
        for name in ("BRIDGE-ASSUMPTIONS-EXPLICIT", "PASSPORT-CLOSED", "EMPIRICAL-PASSPORT"):
            with self.subTest(status=name):
                self.assertFalse(model.can_promote_to_core(model.RELEASE_TO_D0STATUS[name]))
        expected = {
            "CORE_CLOSED": True, "CERT_CLOSED": True, "NO_GO": True,
            "BRIDGE_CALIBRATION": False, "EMPIRICAL_PASSPORT": False,
            "EXTERNAL_DATA_REQUIRED": False,
        }
        for status, allowed in expected.items():
            with self.subTest(constructor=status):
                self.assertEqual(model.can_promote_to_core(status), allowed)
        self.assertFalse(model.can_promote_to_core("NOT_A_D0_STATUS"))
        self.assertFalse(model.can_promote_to_core(None))

    def test_proof_and_release_are_independent_axes(self):
        with (ROOT / "02_REGISTRY/claims.csv").open(newline="", encoding="utf-8") as f:
            rows = {r["claim_id"]: r for r in csv.DictReader(f)}
        expected = {
            "D0-GAP-W-COPY-CAP-M1-001": ("LEAN_PROVED", "PROOF-TARGET"),
            "D0-CVFT-F3": ("OPEN", "CERT-CLOSED"),
        }
        for claim, pair in expected.items():
            with self.subTest(claim=claim):
                self.assertEqual((rows[claim]["lean_status"], rows[claim]["release_status"]), pair)


if __name__ == "__main__":
    unittest.main()
