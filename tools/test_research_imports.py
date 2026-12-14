"""Read-only Lean import navigation on a synthetic local module tree."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

if __package__:
    from .research_find import main
    from .research_imports import imports, render_imports
else:
    from research_find import main
    from research_imports import imports, render_imports


class ResearchImportsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        reg = self.root / "02_REGISTRY"
        reg.mkdir()
        (reg / "claims.csv").write_text(
            "claim_id,lean_module\n"
            "PAIR,D0.A;D0.B\n"
            "GATE,D0.A\n"
            "END,D0.F;D0.Group.E\n"
            "UNOWNED,\n"
            "STALE,D0.Missing\n", encoding="utf-8")
        base = self.root / "03_FORMALIZATION/D0"
        (base / "Group").mkdir(parents=True)
        files = {
            "A": "-- import D0.H\n/- outer\n/- inner -/\nimport D0.I\n-/\n"
                 "import Mathlib\nimport D0.C -- import D0.H\nimport D0.B\n",
            "B": "import D0.D\n",
            "C": "import D0.D\n",
            "D": "import D0.C\nimport D0.Group.E\n",
            "Group/E": "import D0.F\n",
            "F": "import D0.Missing\n",
            "G": "import D0.A\n",
            "H": "import D0.B\n",
            "I": "import D0.G\n",
        }
        for name, content in files.items():
            (base / f"{name}.lean").write_text(content, encoding="utf-8")

    def test_directions_diamond_and_cycle(self):
        data = imports(self.root, "D0.A", 100, None)
        self.assertEqual([(r["id"], r["depth"]) for r in data["imports"]],
                         [("D0.B", 1), ("D0.C", 1), ("D0.D", 2),
                          ("D0.Group.E", 3), ("D0.F", 4)])
        self.assertEqual([(r["id"], r["via"]) for r in data["importers"]],
                         [("D0.G", "D0.A"), ("D0.I", "D0.G")])
        self.assertNotIn("D0.H", data["nodes"])  # H → B ← A is not an import chain.
        self.assertIn(("D0.D", "D0.C"), [(e["source"], e["target"]) for e in data["edges"]])

    def test_comments_external_modules_and_original_line_numbers(self):
        data = imports(self.root, "D0/A.lean", 1, None)
        self.assertEqual(set(data["nodes"]), {"D0.A", "D0.B", "D0.C", "D0.G"})
        self.assertEqual({(e["target"], e["line"], e["path"]) for e in data["edges"]
                          if e["source"] == "D0.A"},
                         {("D0.C", 7, "03_FORMALIZATION/D0/A.lean"),
                          ("D0.B", 8, "03_FORMALIZATION/D0/A.lean")})
        self.assertEqual(imports(self.root, "D0.F", 1, None)["imports"], [])

    def test_header_boundaries_and_aggregate_visibility(self):
        base = self.root / "03_FORMALIZATION"
        (base / "D0.lean").write_text("import D0.All\n", encoding="utf-8")
        (base / "D0/All.lean").write_text(
            "module\n/-! Aggregate -/\npublic import D0.A\n"
            "def literal := \"\nimport D0.I\n\"\n", encoding="utf-8")
        top = imports(self.root, "D0", 1, "D0.A")
        self.assertEqual(top["path"], ["D0", "D0.All", "D0.A"])
        self.assertEqual([e["line"] for e in top["edges"]], [1, 3])
        self.assertEqual(set(imports(self.root, "D0.All")["nodes"]), {"D0", "D0.All", "D0.A"})
        # A short display should keep the source importer ahead of the aggregate.
        text = render_imports(imports(self.root, "D0.A"), 1)
        self.assertIn("D0/G.lean:1", text)
        self.assertNotIn("D0/All.lean:3", text)

    def test_multiple_owners_and_claims(self):
        data = imports(self.root, "PAIR", 1, None)
        self.assertEqual(set(data["roots"]), {"D0.A", "D0.B"})
        self.assertEqual(set(data["nodes"]["D0.A"]["claims"]), {"PAIR", "GATE"})
        self.assertEqual(data["nodes"]["D0.B"]["claims"], ["PAIR"])
        self.assertEqual({r["id"] for r in data["imports"]}, {"D0.C", "D0.D"})
        self.assertEqual({r["id"] for r in data["importers"]}, {"D0.G", "D0.H"})
        self.assertEqual(imports(self.root, "PAIR", 0, "END")["path"],
                         ["D0.B", "D0.D", "D0.Group.E"])
        self.assertEqual(imports(self.root, "PAIR", 0, "GATE")["path"], ["D0.A"])

    def test_directed_path_preserves_all_locations_and_scope(self):
        data = imports(self.root, "GATE", 1, "03_FORMALIZATION/D0/Group/E.lean")
        self.assertEqual(data["path"], ["D0.A", "D0.B", "D0.D", "D0.Group.E"])
        self.assertEqual([e["line"] for e in data["edges"]], [8, 1, 2])
        self.assertEqual(data["nodes"]["D0.Group.E"]["path"], "03_FORMALIZATION/D0/Group/E.lean")
        self.assertIn("import", data["scope"].lower())
        self.assertIn("theorem", data["scope"].lower())
        text = render_imports(json.loads(json.dumps(data)), 1)
        self.assertIn(data["scope"], text)
        self.assertIn("D0/A.lean:8", text)
        self.assertIn("D0/D.lean:2", text)
        self.assertEqual(imports(self.root, "END", 100, "PAIR")["path"], [])

    def test_read_only_cli(self):
        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

        before = snapshot()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--imports", "GATE", "--to", "D0.D", "--json"], self.root)
        self.assertEqual(json.loads(out.getvalue())["path"], ["D0.A", "D0.B", "D0.D"])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--imports", "PAIR", "--depth", "0", "--json"], self.root)
        data = json.loads(out.getvalue())
        self.assertEqual(set(data["nodes"]), {"D0.A", "D0.B"})
        self.assertEqual(data["edges"], [])
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--imports", "D0.A"], self.root)
        self.assertIn("D0.B", out.getvalue())
        self.assertEqual(snapshot(), before)

    def test_package_entrypoint_from_repo_root(self):
        output = subprocess.check_output(
            [sys.executable, "-B", "-m", "tools.research_find", "--imports", "D0",
             "--depth", "0", "--json"],
            cwd=Path(__file__).resolve().parents[1], text=True)
        data = json.loads(output)
        self.assertEqual(data["roots"], ["D0"])
        self.assertEqual(data["nodes"]["D0"]["path"], "03_FORMALIZATION/D0.lean")

    def test_invalid_names_depth_and_options(self):
        for key in ("UNKNOWN", "UNOWNED", "STALE", "D0.Missing", "../D0/A.lean"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                imports(self.root, key, 1, None)
        with self.assertRaises(ValueError):
            imports(self.root, "PAIR", -1, None)
        with self.assertRaises(ValueError):
            imports(self.root, "GATE", 1, "UNKNOWN")
        for extras in (["--graph", "GATE"], ["--depth", "-1"], ["--to", "UNKNOWN"],
                       ["--depth", "1", "--to", "END"], ["other"]):
            with self.subTest(extras=extras), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main(["--imports", "D0.A", *extras], self.root)
                self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
