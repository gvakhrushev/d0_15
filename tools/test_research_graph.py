"""Directed registry navigation on a synthetic graph with cycles and diamonds."""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from research_graph import graph, render_graph
from research_find import main


class ResearchGraphTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        reg = self.root / "02_REGISTRY"
        reg.mkdir()
        (reg / "claims.csv").write_text(
            "claim_id,book,section,lean_module,assumption_ids\n"
            "A,BOOK_01/02,1.2,D0.Gate,X;Y\n" +
            "".join(f"{i},BOOK_01,2.3,,\n" for i in "BCDEFGHI"), encoding="utf-8")
        (reg / "assumptions.csv").write_text(
            "assumption_id,claim_id,status\nX,A,EXPLICIT\nY,I,EXPLICIT\nZ,A,EXPLICIT\n",
            encoding="utf-8")
        (reg / "book_ownership_index.csv").write_text(
            "claim_id,primary_book\nA,BOOK_02\n", encoding="utf-8")
        edges = [dict(claim=a, presupposes=b, evidence=a + b)
                 for a, b in ("BD", "CD", "AC", "AB", "DC", "DE", "EF", "HB", "GA", "IG")]
        (reg / "presupposition_edges.json").write_text(json.dumps({"edges": edges}), encoding="utf-8")

    def test_cli_path_and_unlinked_claim(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--graph", "A", "--to", "D", "--json"], self.root)
        self.assertEqual(json.loads(out.getvalue())["path"], ["A", "B", "D"])
        with (self.root / "02_REGISTRY/claims.csv").open("a", encoding="utf-8") as f:
            f.write("J,BOOK_01,3,,\n")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            main(["--graph", "J"], self.root)
        self.assertIn("9 of 10 registered IDs", out.getvalue())
        self.assertIn("Independence is undetermined", out.getvalue())

    def test_directions_do_not_mix_and_cycles_terminate(self):
        data = graph(self.root, "A", 100, None)
        self.assertEqual([(n["id"], n["depth"]) for n in data["prerequisites"]],
                         [("B", 1), ("C", 1), ("D", 2), ("E", 3), ("F", 4)])
        self.assertEqual([n["id"] for n in data["consumers"]], ["G", "I"])
        self.assertNotIn("H", data["nodes"])  # H → B ← A does not imply H → A.
        self.assertIn("DC", [e["evidence"] for e in data["edges"]])

    def test_shortest_path_including_ordered_evidence_ignores_neighborhood_limit(self):
        data = graph(self.root, "A", 1, "E")
        self.assertEqual(data["path"], ["A", "B", "D", "E"])
        self.assertEqual([e["evidence"] for e in data["edges"]], ["AB", "BD", "DE"])
        self.assertIn("D → E  DE", render_graph(data, 1))
        self.assertEqual(graph(self.root, "A", 0, "A")["path"], ["A"])
        reverse = graph(self.root, "E", 5, "A")
        self.assertEqual(reverse["path"], [])
        self.assertIn("No directed path", render_graph(reverse, 5))

    def test_depth_metadata_and_separate_assumption_links(self):
        data = graph(self.root, "A", 1, None)
        self.assertEqual(set(data["nodes"]), set("ABCG"))
        self.assertEqual(data["nodes"]["A"]["assumption_ids"], ["X", "Y"])
        self.assertEqual(data["nodes"]["A"]["related_assumption_ids"], ["X", "Z"])
        self.assertEqual(data["assumptions"]["Y"]["claim_id"], "I")
        text = render_graph(json.loads(json.dumps(data)), 1)
        self.assertIn("BOOK_02", text)
        self.assertIn("D0.Gate", text)
        self.assertIn("1 more", text)
        self.assertIn("[1] G", text)
        self.assertEqual(graph(self.root, "A", 0, None)["edges"], [])

    def test_comparisons_do_not_create_shortcuts(self):
        path = self.root / "02_REGISTRY/presupposition_edges.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["source"] = "original"
        data["comparisons"] = [dict(claim="A", related="D", evidence="Shared notation", source_line=91)]
        path.write_text(json.dumps(data), encoding="utf-8")
        direct = graph(self.root, "A", 1, "D")
        self.assertEqual(direct["path"], ["A", "B", "D"])
        self.assertIn("Shared notation [old L91]", render_graph(direct, 1))
        reverse = graph(self.root, "D", 1, "A")
        self.assertEqual(reverse["path"], [])
        self.assertIn("excluded from paths", render_graph(reverse, 1))
        visible = graph(self.root, "A", 1, None)
        self.assertNotIn("D", visible["nodes"])
        self.assertIn("Shared notation", render_graph(visible, 1))
        self.assertEqual(graph(self.root, "D", 0, None)["comparisons"], [])
        for other in ("B", "bad"):
            data["comparisons"][0]["related"] = other
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                graph(self.root, "A", 1, None)

    def test_bad_inputs(self):
        for args in (("not-real", 2, None), ("A", 2, "not-real"), ("A", -1, None)):
            with self.assertRaises(ValueError):
                graph(self.root, *args)


if __name__ == "__main__":
    unittest.main()
