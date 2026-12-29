"""Use real pinned rows and inject failures in memory. No program is executed."""
import csv
import io
import os
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import inventory as inv
else:
    import inventory as inv

REGISTRY = inv.ROOT / "02_REGISTRY/claims.csv"
FOLDER = inv.ROOT / "04_CERTIFICATES"
ID = "D0-E8-COLDEA-ANCHOR-001"
PROGRAM = "vp_e8_coldea_anchor.py"


def changed(path, content):
    read = Path.read_bytes
    with patch.object(Path, "read_bytes", lambda p: content if p == path else read(p)):
        return inv.inventory()


def registry(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
    return changed(REGISTRY, stream.getvalue().encode())


class InventoryTests(unittest.TestCase):
    def setUp(self):
        with REGISTRY.open(encoding="utf-8-sig", newline="") as stream:
            self.rows = list(csv.DictReader(stream))
        self.row = next(r for r in self.rows if r["claim_id"] == ID)

    def failures(self, report):
        self.assertEqual(len(report["bindings"]), 135)
        self.assertTrue(report["issues"])
        return [b for b in report["bindings"] if not b["match"]]

    def test_baseline_and_unrelated_edit(self):
        data = inv.inventory()
        self.assertEqual(data["issues"], [])
        self.assertEqual(len(data["reviews"]), 130)
        self.assertEqual(len(data["bindings"]), 135)
        self.assertEqual(len({b["cert"] for b in data["bindings"]}), 121)
        for b in data["bindings"]:
            self.assertTrue(b["match"])
            self.assertEqual(b["issues"], [])
            self.assertEqual(b["sha256"], data["registered"][b["cert"]]["sha256"])
        other = next(r for r in self.rows if r["lean_status"] != inv.STATUS)
        other["notes"] += " (unrelated)"
        self.assertEqual(registry(self.rows[::-1]), data)

    def test_row_and_binding_changes(self):
        self.row["notes"] += " changed"
        failure, = self.failures(registry(self.rows))
        self.assertEqual(failure["claim_id"], ID)
        self.assertIn("notes", str(failure["issues"]))
        self.row["python_cert"] = f"old/{PROGRAM};{PROGRAM};unreviewed.py"
        report = registry(self.rows)
        failure, = self.failures(report)
        self.assertIn(f"{PROGRAM} count 1 -> 2", str(failure["issues"]))
        self.assertIn("missing program unreviewed.py", report["issues"])

    def test_new_missing_and_reclassified(self):
        self.rows.append(dict(self.row, claim_id="EXTRA"))
        report = registry(self.rows)
        failure, = self.failures(report)
        self.assertEqual(failure["cert"], PROGRAM)
        self.assertIn("EXTRA", failure["runner_owners"])
        self.assertIn("EXTRA", str(report["issues"]))
        self.rows.pop()
        self.row["lean_status"] = "LEAN_PROVED"
        failure, = self.failures(registry(self.rows))
        self.assertIn("lean_status", str(failure["issues"]))
        self.rows.remove(self.row)
        failure, = self.failures(registry(self.rows))
        self.assertIn("missing registry row", str(failure["issues"]))

    def test_runner_owner_outside_review(self):
        row = next(r for r in self.rows if r["claim_id"] == "D0-CKM-K0-001")
        self.assertEqual(row["lean_status"], "OPEN")
        old = row["python_cert"]
        row["python_cert"] = PROGRAM
        failed = self.failures(registry(self.rows))
        self.assertEqual({f["cert"] for f in failed}, {PROGRAM, old})
        self.assertTrue(all("runner owners" in str(f["issues"]) for f in failed))
        row["python_cert"] = old
        row["release_status"] = "CERT-CLOSED"
        failure, = self.failures(registry(self.rows))
        self.assertEqual(failure["cert"], old)
        self.assertIn("release status", str(failure["issues"]))

    def test_shared_file_bytes(self):
        name = "vp_noncommutative_solenoid_gravity.py"
        failures = self.failures(changed(FOLDER / name, b"changed"))
        self.assertEqual({b["claim_id"] for b in failures},
                         {"D0-SOLENOID-001", "D0-SOLENOID-GRAVITY-001"})
        for b in failures:
            self.assertIn("SHA-256", str(b["issues"]))
        # The other registered owner (D0-CARRIER-NOT-ICOSAHEDRAL-001) is LEAN_PROVED.
        failure, = self.failures(changed(FOLDER / "vp_carrier_not_icosahedral.py", b"changed"))
        self.assertEqual(failure["claim_id"], "D0-QUASICRYSTAL-PROJECTION-001")

    def test_search(self):
        tree = list(os.walk(FOLDER))
        without = [(d, ds, [f for f in fs if f != PROGRAM]) for d, ds, fs in tree]
        nested = [(str(FOLDER / "alias"), [], [PROGRAM])]
        for entries, word in [(without, "missing"), (without + nested, "unexpected path"),
                              (tree + nested, "ambiguous")]:
            with self.subTest(word), patch.object(os, "walk", return_value=entries):
                failure, = self.failures(inv.inventory())
                self.assertIn(word, str(failure["issues"]))
        is_link = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == FOLDER / PROGRAM or is_link(p)):
            failure, = self.failures(inv.inventory())
            self.assertIn("symlink", str(failure["issues"]))

    def test_unavailable_search(self):
        def incomplete(folder, onerror, followlinks):
            onerror(PermissionError("unreadable subtree"))
            return []
        with patch.object(os, "walk", incomplete):
            self.assertEqual(len(self.failures(inv.inventory())), 135)
        is_file = Path.is_file
        with patch.object(Path, "is_file", lambda p: p != REGISTRY and is_file(p)):
            self.assertEqual(len(self.failures(inv.inventory())), 135)

    def test_reject_corruption(self):
        for name in inv.PINS:
            with self.subTest(name), self.assertRaisesRegex(ValueError, "SHA-256"):
                changed(inv.ROOT / inv.ARCHIVE / name, b"changed")
        for data in (b"claim_id,claim_id\na,b", b'claim_id\n"unfinished', b"claim_id\na,b"):
            with self.subTest(data), self.assertRaises(ValueError):
                changed(REGISTRY, data)
        with self.assertRaisesRegex(ValueError, "duplicate claim_id"):
            registry(self.rows + [self.row])


if __name__ == "__main__":
    unittest.main()
