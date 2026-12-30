"""Negative controls for replay.py. No network access or Lean build required."""

import importlib.util
from hashlib import sha1
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location("replay402", Path(__file__).with_name("replay.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


class ReplayTests(unittest.TestCase):
    def test_git_batch(self):
        data = b"a\n\0b"
        oid = sha1(b"blob 4\0" + data).hexdigest()
        row = oid.encode() + b" blob 4\n" + data + b"\n"
        self.assertEqual(r.unpack(row, [oid]), {oid: data})
        for change in (
            row[:-1],
            row + row,
            row.replace(b"blob", b"tree"),
            row.replace(data, b"1234"),
            row.replace(b" 4\n", b" 9\n"),
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                r.unpack(change, [oid])

    def test_certificate(self):
        where = r.path(r.ALIAS)
        tree = {where: ("120000", "ref"), r.CERT: ("100644", "original")}
        objects = {"ref": b"../../../" + r.CERT.encode(), "original": b"-- archived"}
        self.assertEqual(r.resolve(tree, objects, r.ALIAS), objects["original"])
        for changed in (b"/tmp/other", objects["ref"] + b"\n", b"../../../alternate.lean"):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                r.resolve(tree, dict(objects, ref=changed), r.ALIAS)
        tree[r.CERT] = ("120000", "original")
        with self.assertRaises(ValueError):
            r.resolve(tree, objects, r.ALIAS)

    def test_inputs(self):
        archive, review = r.tree(r.ROOT, r.AUTHOR), r.tree(r.ROOT, r.REVIEW)
        docs = [
            r.json.loads(r.git(r.ROOT, "cat-file", "blob", review[f][1]))
            for f in (r.FIRST, r.SECOND)
        ]
        new = set(
            r.git(
                r.ROOT,
                "diff",
                "--no-renames",
                "--name-only",
                "--diff-filter=A",
                r.BEFORE,
                r.AUTHOR,
                "--",
                r.PREFIX + "D0/",
            )
            .decode()
            .splitlines()
        )
        targets, active = r.check_intake(archive, review, *docs, new)
        self.assertEqual((len(targets), len(active)), (21, 119))
        for k, v in (
            ("source_head", r.REVIEW),
            ("scientific_promotion", True),
            ("physical_GR_closed", True),
        ):
            with self.subTest(key=k), self.assertRaises(ValueError):
                r.check_intake(archive, review, docs[0], dict(docs[1], **{k: v}), new)
        with self.assertRaises(ValueError):
            r.check_intake(archive, review, *docs, new - {r.path(r.ALIAS)})
        with self.assertRaises(ValueError):
            r.check_intake(
                archive, {**review, r.path(r.ALIAS): archive[r.path(r.ALIAS)]}, *docs, new
            )
        docs[1]["not_included"][0]["source_git_blob"] = "0" * 40
        with self.assertRaises(ValueError):
            r.check_intake(archive, review, *docs, new)

    def test_imports(self):
        for name in ("Other.A", "D0../../other", "D0.A \n", "D0./A"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                r.path(name)
        tree = {r.path("D0.A"): ("100644", "a"), r.path("D0.B"): ("100644", "b")}
        bodies = {"a": b"import D0.B\n", "b": b"-- first\n"}
        self.assertEqual(list(r.closure({"D0.A"}, tree, bodies)), ["D0.B", "D0.A"])
        with self.assertRaises(ValueError):
            r.closure({"D0.A"}, tree, dict(bodies, b=b"import D0.A\n"))
        with self.assertRaises(KeyError):
            r.closure({"D0.A"}, tree, dict(bodies, b=b"import D0.Missing\n"))

    def test_preserve_files(self):
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)
            r.extract(dest, {"D0.A": b"-- first\n"}, {"D0.A"})
            with self.assertRaises(FileExistsError):
                r.extract(dest, {"D0.A": b"-- second\n"}, {"D0.A"})
            self.assertEqual((dest / "D0/A.lean").read_bytes(), b"-- first\n")

    def test_incomplete_or_changed_reports(self):
        row = "THEOREM\tD0.A\tx\tQuot.sound\n"
        many = "".join(f"THEOREM\tD0.A\tx{i}\tpropext\n" for i in range(766))
        for evidence, error in (
            (row, "inventory"),
            (row + row, "x"),
            (row.replace("Quot.sound", "sorryAx"), "x"),
            (row.replace("D0.A", "D0.B"), "x"),
            (many, "different declarations"),
            ("AXIOM\tother\n" + row, "axioms"),
            ("AUDIT_COMPLETE\n" + row, "after completion"),
        ):
            with self.subTest(reason=error), self.assertRaisesRegex(ValueError, error):
                r.audit({"D0.A"}, "AXIOM\t" + r.NATIVE + "\n" + evidence + "AUDIT_COMPLETE\n")
        with self.assertRaisesRegex(ValueError, "completion marker"):
            r.audit({"D0.A"}, row)

    def test_signed_basis_change(self):
        self.assertEqual(r.check_signs(), 12)


if __name__ == "__main__":
    unittest.main()
