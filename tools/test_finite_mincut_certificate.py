#!/usr/bin/env python3
"""Regression tests for the original finite min-cut certificate inputs."""
from contextlib import redirect_stdout
from fractions import Fraction
from itertools import combinations, permutations, product
import csv
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CERT = ROOT / "04_CERTIFICATES" / "vp_finite_mincut_holographic_entropy.py"
sys.path.insert(0, str(CERT.parent))
spec = importlib.util.spec_from_file_location("finite_mincut", CERT)
certificate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(certificate)


PASSPORT = ROOT / "05_EXPERIMENTS/FiniteHolography"


def passport_data():
    return [json.loads((PASSPORT / f"finite_mincut_entropy_{suffix}.json").read_text(encoding="utf8"))
            for suffix in ("manifest", "summary")]


def brute_min_cut(cap, source, sink, n):
    others = [v for v in range(n) if v not in (source, sink)]
    return min(
        sum(c for (u, v), c in cap.items() if u in side and v not in side)
        for size in range(len(others) + 1)
        for subset in combinations(others, size)
        for side in [{source, *subset}]
    )


class FiniteMincutTest(unittest.TestCase):
    def test_all_small_directed_graphs(self):
        edges = [(u, v) for u in range(3) for v in range(3) if u != v]
        for capacities in product(range(3), repeat=len(edges)):
            cap = dict(zip(edges, capacities))
            for source, sink in permutations(range(3), 2):
                flow, cut = certificate.max_flow_min_cut(cap, source, sink, 3)
                expected = brute_min_cut(cap, source, sink, 3)
                self.assertEqual((flow, cut), (expected, expected), (cap, source, sink))

    def test_original_network_and_both_partitions(self):
        manifest, summary = passport_data()
        self.assertEqual(manifest["claim_id"], "D0-MINCUT-001")
        self.assertEqual(summary["claim_id"], manifest["claim_id"])
        with (ROOT / "02_REGISTRY/claims.csv").open(encoding="utf-8-sig", newline="") as stream:
            row, = [r for r in csv.DictReader(stream) if r["claim_id"] == manifest["claim_id"]]
        self.assertEqual(row["python_cert"], CERT.name)
        self.assertEqual(manifest["cert"], CERT.relative_to(ROOT).as_posix())
        inputs = manifest["inputs"]
        vertices = inputs["vertices"]
        self.assertEqual(vertices, [0, 1, 2, 3])
        self.assertEqual((inputs["source"], inputs["sink"]), (0, 3))
        arcs = inputs["directed_arcs"]
        cap = {(u, v): c for u, v, c in arcs}
        self.assertEqual(len(arcs), len(cap))
        self.assertEqual(cap, {(i, j): 2 if j == i + 2 else 0
                              for i in vertices for j in vertices if (i < 2) != (j < 2)})
        # Check what the program actually sends to the solver.
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                certificate, "output_path", return_value=Path(tmp) / "out.json"), patch.object(
                certificate, "max_flow_min_cut", wraps=certificate.max_flow_min_cut) as solve:
            with redirect_stdout(io.StringIO()):
                certificate.run_certificate()
            solve.assert_called_once_with(cap, 0, 3, 4)
        for source, sink in product(vertices, repeat=2):
            if source == sink:
                with self.assertRaises(ValueError):
                    certificate.max_flow_min_cut(cap, source, sink, 4)
                continue
            minimum = brute_min_cut(cap, source, sink, 4)
            self.assertEqual(minimum, 2 if sink == source + 2 else 0)
            self.assertEqual(certificate.max_flow_min_cut(cap, source, sink, 4), (minimum, minimum))

        def capacity(side):
            return sum(c for (i, j), c in cap.items() if i in side and j not in side)

        self.assertEqual(summary["min_cut_source_side"], [0, 2])
        self.assertEqual(inputs["fixed_partition"], [0, 1])
        self.assertEqual(capacity(summary["min_cut_source_side"]), summary["min_cut"])
        self.assertEqual(capacity(inputs["fixed_partition"]), summary["fixed_partition_cut"])
        self.assertEqual(inputs["normalization_divisor"], 4)
        self.assertEqual(summary["fixed_partition_cut"], inputs["normalization_divisor"] * summary["S_EE"])
        self.assertNotEqual(summary["min_cut"], summary["fixed_partition_cut"])

    def test_small_capacities_and_order_of_addition(self):
        for c in (1e-12, 1e-13, 5e-324):
            self.assertEqual(certificate.max_flow_min_cut({(0, 1): c}, 0, 1, 2), (c, c))
        # Three parallel paths. A float accumulator can lose both units.
        for order in permutations((1, 2, 3)):
            cap = {edge: 1e16 if i == 1 else 1.0
                   for i in order for edge in ((0, i), (i, 4))}
            exact = brute_min_cut({k: Fraction(v) for k, v in cap.items()}, 0, 4, 5)
            self.assertEqual(exact, 10**16 + 2)
            self.assertEqual(certificate.max_flow_min_cut(cap, 0, 4, 5), (exact, exact))

    def test_degenerate_networks(self):
        for cap in ({}, {(0, 0): 1, (1, 1): 3}, {(1, 0): 2, (0, 1): 0}):
            self.assertEqual(certificate.max_flow_min_cut(cap, 0, 1, 2), (0, 0))
        for args in [({}, 0, 0, 0), ({}, 0, 0, 1), ({}, -1, 1, 2), ({}, 0, 2, 2),
                     ({(0, 2): 1}, 0, 1, 2)]:
            with self.assertRaises(ValueError):
                certificate.max_flow_min_cut(*args)
        for c in (-1, float("inf"), float("-inf"), float("nan")):
            with self.assertRaises(ValueError):
                certificate.max_flow_min_cut({(0, 1): c}, 0, 1, 2)

    def test_reverse_zero_does_not_erase_forward_capacity(self):
        self.assertEqual(certificate.max_flow_min_cut({(0, 1): 2, (1, 0): 0}, 0, 1, 2),
                         (2, 2))

    def test_original_inputs_and_optimized_mode(self):
        program = f"""
import importlib.util, json, pathlib, sys
sys.path.insert(0, {str(CERT.parent)!r})
spec = importlib.util.spec_from_file_location('finite_mincut_under_test', {str(CERT)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.output_path = lambda *args: pathlib.Path('result.json')
module.run_certificate()
"""
        for flags in ([], ["-O"]):
            with self.subTest(flags=flags), tempfile.TemporaryDirectory() as temp:
                result = subprocess.run([sys.executable, "-B", *flags, "-c", program],
                                        cwd=temp, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = json.loads((Path(temp) / "result.json").read_text())
                manifest, summary = passport_data()
                self.assertEqual(manifest["status"], data["status"])
                self.assertEqual(manifest["negative_controls"], data["negative_controls"])
                self.assertEqual(summary["tokens"], data["substatuses"])
                for key in ("max_flow", "min_cut", "fixed_partition_cut", "S_EE", "S_EE_scope", "status"):
                    self.assertEqual(summary[key], data[key], key)
                self.assertEqual(data["max_flow"], 0)
                self.assertEqual(data["min_cut"], 0)
                self.assertEqual(data["fixed_partition_cut"], 4)
                self.assertEqual(data["S_EE"], 1)
                self.assertIn("not computed quantum entropy", data["S_EE_scope"])
                self.assertNotIn("PASS_FINITE_MINCUT_ENTANGLEMENT_A4", result.stdout)

    def test_false_historical_equality_fails_under_optimization(self):
        program = f"""
import importlib.util, sys
sys.path.insert(0, {str(CERT.parent)!r})
spec = importlib.util.spec_from_file_location('finite_mincut_under_test', {str(CERT)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.max_flow_min_cut = lambda *args: (4.0, 4.0)
module.run_certificate()
"""
        result = subprocess.run([sys.executable, "-B", "-O", "-c", program],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("original 0->3 network", result.stderr)

    def test_disagreeing_flow_and_cut_fails_under_optimization(self):
        program = f"""
import importlib.util, sys
sys.path.insert(0, {str(CERT.parent)!r})
spec = importlib.util.spec_from_file_location('finite_mincut_under_test', {str(CERT)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.max_flow_min_cut = lambda *args: (0.0, 4.0)
module.run_certificate()
"""
        result = subprocess.run([sys.executable, "-B", "-O", "-c", program],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("differs from independently computed min-cut", result.stderr)


if __name__ == "__main__":
    unittest.main()
