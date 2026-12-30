"""Check the import comparison without executing programs or rewriting inputs."""
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import dependencies as dep, inventory
else:
    import dependencies as dep
    import inventory

FOLDER = dep.ROOT / "04_CERTIFICATES"
GW = "gw_protocols.py"
RUNTIME = "cert_runtime.py"
GW_USERS = {"vp_echo_no_detection_overclaim.py", "vp_echo_passport_negative_controls.py",
            "vp_horizon_hum_empirical_passport.py"}


class DependencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = inventory.inventory()
        cls.bindings = data["bindings"]
        cls.registered = data["registered"]

    def test_snapshot_or_reviewed_gw_change(self):
        for name, (digest, _) in dep.BASE.items():
            self.assertEqual(digest, self.registered[name]["sha256"])
        report = dep.audit(self.bindings)
        self.assertEqual(report, json.loads(json.dumps(report)))
        self.assertEqual(report["issues"], [])
        digest = hashlib.sha256((FOLDER / GW).read_bytes()).hexdigest()
        changed = digest != dep.BASE[GW][0]
        self.assertEqual(report["summary"], dict(
            entries=121, importing_entries=61, dependencies=47, additional_files=29,
            direct_edges=104, reachable_pairs=110, changed=int(changed),
            affected=3 if changed else 0, issues=0))
        self.assertEqual(report["affected"], {u: [GW] for u in GW_USERS} if changed else {})
        self.assertEqual(report["changed"], [
            dict(name=GW, expected_sha256=dep.BASE[GW][0], actual_sha256=dep.KNOWN[GW], known=True)
        ] if changed else [])

    def test_explicit_imports_only(self):
        raw = ("\ufeffimport a, b as c\nfrom d import e\nfrom f.g import h\n"
               "def inner():\n    import j\n__import__('dynamic')\n").encode()
        self.assertEqual(dep._imports(raw, "probe"), {"a.py", "b.py", "d.py", "f.py", "j.py"})

    def test_lost_intermediate_does_not_hide_transitive_change(self):
        read = Path.read_bytes

        def altered(path):
            if path == FOLDER / GW:
                return b"def invalid("
            if path == FOLDER / RUNTIME:
                return read(path) + b"\n# altered\n"
            return read(path)

        with patch.object(Path, "read_bytes", altered):
            report = dep.audit(self.bindings)
        self.assertTrue(report["issues"])
        self.assertEqual([(r["name"], r["known"]) for r in report["changed"]],
                         [(RUNTIME, False), (GW, False)])
        self.assertEqual(len(report["affected"]), 19)
        for user in GW_USERS:
            self.assertEqual(report["affected"][user], [RUNTIME, GW])

    def test_symlink_cannot_supply_verified_bytes(self):
        link = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == FOLDER / GW or link(p)):
            report = dep.audit(self.bindings)
        self.assertTrue(report["issues"])
        self.assertEqual(report["affected"], {u: [GW] for u in GW_USERS})
        self.assertIsNone(report["changed"][0]["actual_sha256"])
        self.assertFalse(report["changed"][0]["known"])

    def test_file_is_also_an_entry(self):
        target = "vp_gravastar_gw_falsifier.py"
        entries = [{"cert": user} for user in GW_USERS | {target}]
        read = Path.read_bytes
        with patch.object(Path, "read_bytes",
                          lambda p: read(p) + (b"\n" if p == FOLDER / target else b"")):
            report = dep.audit(entries)
        self.assertTrue(report["issues"])
        self.assertEqual(set(report["affected"]), GW_USERS)
        for user in GW_USERS:
            self.assertIn(target, report["affected"][user])


if __name__ == "__main__":
    unittest.main()
