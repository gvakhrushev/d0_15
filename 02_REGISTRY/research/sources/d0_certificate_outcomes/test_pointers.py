"""Read-only checks on the pinned experimental references and simulated changes."""
import csv
import json
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import inventory, pointers
else:
    import inventory
    import pointers

ROOT = inventory.ROOT
ARCHIVE = ROOT / inventory.ARCHIVE
CUT = "04_CERTIFICATES/vp_finite_mincut_holographic_entropy.py"
DSS = "04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py"
EH = "04_CERTIFICATES/vp_spectral_action_einstein_tensor_response.py"


def row(report, ref):
    found, = (r for r in report["rows"] if r["ref"] == ref)
    return found


class PointerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bindings = inventory.inventory()["bindings"]
        cls.baseline = pointers.audit(cls.bindings)

    def changed(self, path, value):
        read = Path.read_bytes
        with patch.object(Path, "read_bytes", lambda p: value if p == path else read(p)):
            return pointers.audit(self.bindings)

    def test_complete_join_and_original_fields(self):
        report = self.baseline
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["summary"], dict(
            rows=32, sources=7, id_rows=25, distinct_ids=24, aliases=6, not_registered=18,
            claim_ids=0, paths=7, missing_paths=2, certificate_paths=5, registry_certificates=4,
            python_certificates=2, python_bindings=2, python_claims=2))
        with (ARCHIVE / "experiment-pointers.csv").open(encoding="utf-8-sig", newline="") as f:
            for r, prior in zip(report["rows"], csv.DictReader(f)):
                self.assertEqual({k: r[k] for k in prior}, prior)
                self.assertTrue(r["source_match"])
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)
        self.assertEqual(pointers.audit(reversed(self.bindings)), report)

    def test_scope_is_not_a_verdict(self):
        for ref, owner in [(DSS, "D0-CRITICAL-COLLAPSE-001"), (CUT, "D0-MINCUT-001")]:
            r = row(self.baseline, ref)
            self.assertEqual(r["current_claim_ids"], [owner])
            self.assertEqual(r["binding_claim_ids"], [owner])
            self.assertTrue(r["target_match"])
        self.assertEqual(row(self.baseline, "D0-GRAV-DSS-001")["alias_target"], "")
        self.assertFalse(row(self.baseline, "D0-GRAV-FINITE-MINCUT-001")["current_claim_ids"])
        with (ARCHIVE / "experiment-pointers.csv").open(encoding="utf-8-sig", newline="") as f:
            missing = [record for record in csv.DictReader(f) if record["status"] == "NO_FILE"]
        self.assertEqual(sorted(x["kind"] for x in missing), ["certificate", "module"])
        self.assertIn(EH, {x["ref"] for x in missing})
        for expected in missing:
            r = row(self.baseline, expected["ref"])
            self.assertEqual(r["path"], expected["path"])
            self.assertEqual(r["retained"], r["source_revision"] == "snapshot")
            self.assertEqual((r["status"], r["current_status"]), ("NO_FILE", "NO_FILE"))
            self.assertFalse(r["current_path"] or r["binding_claim_ids"] or r["current_claim_ids"])

    def test_source_and_target_tampering(self):
        source = ROOT / row(self.baseline, DSS)["file"]
        report = self.changed(source, source.read_bytes().replace(b"2601.14358", b"0000.00000"))
        self.assertEqual(len(report["issues"]), 1)
        self.assertFalse(row(report, DSS)["source_match"])
        self.assertTrue(row(report, DSS)["target_match"])
        report = self.changed(ROOT / CUT, b'print("PASS_FINITE_MINCUT_ENTANGLEMENT_A4")')
        self.assertTrue(report["issues"])
        self.assertFalse(row(report, CUT)["target_match"])
        is_link = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == ROOT / DSS or is_link(p)):
            self.assertIn("symlink", str(pointers.audit(self.bindings)["issues"]))

    def test_path_and_alias_not_guessed(self):
        registry = ROOT / "02_REGISTRY/claims.csv"
        token = Path(CUT).name.encode()
        wrong = registry.read_bytes().replace(token, b"elsewhere/" + token)
        report = self.changed(registry, wrong)
        self.assertIn("registry owners", str(report["issues"]))
        self.assertEqual(row(report, CUT)["current_claim_ids"], [])
        self.assertEqual(row(report, CUT)["binding_claim_ids"], ["D0-MINCUT-001"])
        aliases = ROOT / "02_REGISTRY/aliases.csv"
        key = b"D0-GRAV-DSS-001,LEGACY_BOOK_LABEL,"
        report = self.changed(aliases, aliases.read_bytes().replace(key, key + b"D0-MINCUT-001"))
        self.assertTrue(report["issues"])
        self.assertEqual(row(report, "D0-GRAV-DSS-001")["alias_target"], "D0-MINCUT-001")
        self.assertEqual(report["summary"]["claim_ids"], 0)

    def test_new_claim_and_new_target_require_review(self):
        registry = ROOT / "02_REGISTRY/claims.csv"
        key = "D0-GRAV-FINITE-MINCUT-001"
        report = self.changed(registry, registry.read_bytes().replace(b"D0-MINCUT-001", key.encode()))
        self.assertEqual(row(report, key)["current_status"], "CLAIM")
        self.assertEqual(row(report, key)["current_claim_ids"], [key])
        self.assertEqual(row(report, CUT)["archived_claim_ids"], ["D0-MINCUT-001"])
        self.assertTrue(report["issues"])
        is_file = Path.is_file
        with patch.object(Path, "is_file", lambda p: p == ROOT / EH or is_file(p)):
            report = self.changed(ROOT / EH, b'print("PASS_FINITE_A2_EINSTEIN_RESPONSE")')
        self.assertIn("NO_FILE -> OK", str(report["issues"]))
        self.assertEqual(row(report, EH)["current_path"], EH)
        self.assertIsNone(row(report, EH)["target_match"])
        self.assertFalse(row(report, EH)["binding_claim_ids"])

    def test_archive_and_binding_identity(self):
        for name in ("experiment-pointers.csv", "experiment-files.csv"):
            with self.subTest(name), self.assertRaisesRegex(ValueError, "SHA-256"):
                self.changed(ARCHIVE / name, b"changed")
        first, *rest = self.bindings
        for broken in [rest, self.bindings + [first], [dict(first, sha256="wrong")] + rest,
                       [dict(first, cert="other/" + first["cert"])] + rest]:
            with self.assertRaisesRegex(ValueError, "binding"):
                pointers.audit(broken)
        flagged = [dict(b, match=False) if b["claim_id"] == "D0-MINCUT-001" else b
                   for b in self.bindings]
        self.assertIn("inventory mismatch", str(pointers.audit(flagged)["issues"]))


if __name__ == "__main__":
    unittest.main()
