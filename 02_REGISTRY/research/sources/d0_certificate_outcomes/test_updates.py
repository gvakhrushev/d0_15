"""Verify the three independent updates, raw output and control of mixed files."""
import hashlib
from itertools import product
import unittest

if __package__:
    from . import check, inventory, outcomes as o, pointers, updates
else:
    import check
    import inventory
    import outcomes as o
    import pointers
    import updates


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = inventory.inventory()
        cls.registered = cls.audit["registered"]
        cls.sources = inventory._table(inventory.ROOT / inventory.ARCHIVE / "experiment-files.csv",
                                       "file", pointers.FILES_PIN)

    def compare(self, digests):
        return updates.compare(self.registered, self.sources, digests.get)

    def test_independent_batches_and_partial_edits(self):
        all_files = [k for group in updates.GROUPS.values() for k in group]
        self.assertEqual(len(set(all_files)), len(all_files))
        old = {k: self.sources[k]["sha256"] for k in all_files if k in self.sources}
        old.update({"04_CERTIFICATES/" + k: row["sha256"]
                    for k, row in self.registered.items() if "04_CERTIFICATES/" + k in all_files})
        old.update(updates.SCHEMAS)
        self.assertEqual(set(old), set(all_files) | set(updates.SCHEMAS))
        for flags in product((False, True), repeat=len(updates.GROUPS)):
            digests = dict(old)
            want = {}
            for (rev, group), flag in zip(updates.GROUPS.items(), flags):
                if flag:
                    digests.update(group)
                want[rev] = rev if flag else "snapshot"
            got = self.compare(digests)
            self.assertFalse(got["issues"])
            self.assertEqual(got["groups"], want)
        for rev, group in updates.GROUPS.items():
            for path, pin in group.items():
                with self.subTest(file=path):
                    self.assertNotEqual(pin, old[path])
                    self.assertEqual(len(bytes.fromhex(pin)), 32)
                    mixed = self.compare({**old, path: pin})
                    self.assertTrue(mixed["issues"])
                    self.assertEqual(mixed["groups"][rev], "mixed")
                    unknown = self.compare({**old, path: "0"*64})
                    self.assertTrue(unknown["issues"])
                    self.assertEqual(unknown["groups"][rev], "unknown")
        for path in old:
            report = self.compare({k: v for k, v in old.items() if k != path})
            self.assertIn(path, str(report["issues"]))

    def test_current_group_identities(self):
        data = check.report()
        self.assertFalse(data["issues"])
        links = data["experiment_pointers"]
        changed = {k for k, v in links["revisions"]["files"].items() if v["revision"] != "snapshot"}
        revised = {doc["file"] for doc in links["revised_documents"]}
        self.assertEqual(revised, changed & self.sources.keys())
        count = 0
        for b in data["bindings"]:
            path = "04_CERTIFICATES/" + b["cert"]
            self.assertTrue(b["match"])
            self.assertEqual(b["snapshot_match"], path not in changed)
            if path in changed:
                rev = b["revision"]
                self.assertEqual(b["current_sha256"], updates.GROUPS[rev][path])
                self.assertNotEqual(b["current_sha256"], b["sha256"])
                self.assertFalse(data["programs"][b["cert"]]["entry_and_rows_match_snapshot"])
                self.assertEqual(links["revisions"]["groups"][rev], rev)
                count += 1
        self.assertEqual(data["snapshot_bindings"], 135 - count)
        self.assertEqual(len([k for k in changed if k.endswith(".py")]), count)
        missing = [r for r in links["rows"] if r["current_status"] == "NO_FILE"]
        self.assertEqual(len(missing), 2)
        self.assertEqual(links["retained_missing_paths"], sum(r["retained"] for r in missing))
        # Each revised passport binds either a direct claim or related claims only.
        for doc in links["revised_documents"]:
            self.assertNotEqual(bool(doc["claim_id"]), bool(doc["related_claim_ids"]))
            if doc["related_claim_ids"]:
                self.assertIsNone(doc["certificate"])

    def test_revised_dss_is_a_distinct_log(self):
        ref = self.registered[o.DSS]
        lines = ref["tail"].split("\n")
        for i, line in enumerate(lines):
            if line.startswith("PASS_MANIFEST_CITES_SOURCE "):
                lines[i] = "PASS_MANIFEST_CITES_SOURCE  local citation fields checked for arXiv:2601.14358"
            if line.startswith("SKIP_DSS_NOTEBOOK_REPRODUCTION_TOOL_REQUIRED "):
                lines[i] = "SKIP_DSS_NOTEBOOK_REPRODUCTION_TOOL_REQUIRED  no notebook evaluation in this program"
        text = "\n".join(lines)
        self.assertEqual(hashlib.sha256(text.encode()).hexdigest(), o.DSS_FIELDS_LOG)
        updated = dict(ref, tail=text)
        record = o.interpret(ref, updated)
        self.assertFalse(record["issues"])
        self.assertFalse(record["exact_log"])
        self.assertEqual((record["data"], record["verdict"]), ("citation_fields", "partial"))
        for change in (dict(status="PASS"), dict(returncode="1"), dict(claims="wrong"),
                       dict(tail=text.replace("SKIP_", "PASS_")), dict(tail=text.rstrip())):
            result = o.interpret(ref, dict(updated, **change))
            self.assertTrue(result["issues"])
            self.assertNotEqual(result["verdict"], "partial")


if __name__ == "__main__":
    unittest.main()
