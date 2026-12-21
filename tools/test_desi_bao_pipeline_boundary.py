#!/usr/bin/env python3
"""Check legacy abstention and the separate retrospective DR2 shape test."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CERT_DIR = ROOT / "04_CERTIFICATES"
REAL_RUNNER = CERT_DIR / "vp_desi_bao_sde_real_data.py"
DIAGNOSTIC = CERT_DIR / "vp_desi_bao_sde_failure_diagnostics.py"


def run_python(program):
    return subprocess.run([sys.executable, "-B", "-O", "-c", program], cwd=ROOT,
                          capture_output=True, text=True)


sys.path.insert(0, str(CERT_DIR))
import numpy as np
import vp_desi_bao_sde_real_data as bao


class ShapeTest(unittest.TestCase):
    def test_projection_matches_generalized_least_squares(self):
        y, g = np.array([1., 2., 5.]), np.array([1., 1., 2.])
        cov = np.array([[2., 1., 0.], [1., 3., 0.], [0., 0., 1.]])
        inv = np.linalg.inv(cov)
        residual = y - g*((g @ inv @ y)/(g @ inv @ g))
        score = bao.shape_score(y, cov, g)
        self.assertAlmostEqual(score["chi2"], float(residual @ inv @ residual), places=8)
        self.assertEqual(2, score["dof"])
        self.assertEqual(score, bao.shape_score(y, cov, 11*g))
        self.assertNotEqual(score, bao.shape_score(y, np.diag(cov.diagonal()), g))
        for bad in (cov[:2], cov*0, np.triu(cov), cov*np.nan):
            with self.assertRaises((ValueError, np.linalg.LinAlgError)):
                bao.shape_score(y, bad, g)

    def test_observable_order_and_independent_quadrature(self):
        self.assertEqual(bao.theta(0), 0)
        self.assertEqual(bao.ORDER[-2:], [(2.33, "DH_over_rs"), (2.33, "DM_over_rs")])
        with self.assertRaises(ValueError):
            bao.calculate("0.295 7.9 DM_over_rs", "1", {})
        nodes, weights = np.polynomial.legendre.leggauss(96)
        for correction in (bao.theta, lambda z: 0):
            distances = bao.vector(correction)
            for pred, (z, kind) in zip(distances, bao.ORDER):
                def dh(t):
                    return np.exp(-correction(t))/np.sqrt(0.31559480312316*(1+t)**3+0.68440519687684)
                dm = z/2 * (weights @ [dh(z*(x+1)/2) for x in nodes])
                reference = {"DM_over_rs": dm, "DH_over_rs": dh(z),
                             "DV_over_rs": np.cbrt(z*dh(z)*dm**2)}
                self.assertAlmostEqual(pred, reference[kind], places=11)
        self.assertNotEqual(bao.vector(bao.theta)[2], bao.vector(lambda z: 0)[2])

    def test_bad_hash_rejected_with_or_without_optimization(self):
        program = f"""
import sys, pathlib, tempfile
sys.path.insert(0, {str(CERT_DIR)!r})
import cert_runtime as rt
with tempfile.TemporaryDirectory() as d:
    rt.ROOT = pathlib.Path(d)
    key = '05_EXPERIMENTS/_EXTERNAL_DATA_CACHE/test'
    path = rt.ROOT / key
    path.parent.mkdir(parents=True)
    path.write_bytes(b'changed')
    rt.pinned_input(key, '0'*64, 'https://example.invalid/')
"""
        for opt in ([], ["-O"]):
            result = subprocess.run([sys.executable, "-B", *opt, "-c", program], capture_output=True, text=True)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("SHA-256 mismatch", result.stderr)


class DesiBaoPipelineBoundaryTest(unittest.TestCase):
    def test_ready_flags_and_missing_file_do_not_create_data_or_issue_verdict(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"status": "READY", "official_data_status": "READY",
                                            "sample_data": False,
                                            "local_path": str(root / "missing.csv")}))
            before = manifest.read_bytes()
            program = f"""
import importlib.util
spec = importlib.util.spec_from_file_location('desi_demo', {str(REAL_RUNNER)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.ROOT = {str(root)!r}
module.MANIFEST = __import__('pathlib').Path({str(manifest)!r})
module.PASSPORT_DIR = __import__('pathlib').Path({str(root)!r})
module.CACHE_DIR = __import__('pathlib').Path({str(root / 'cache')!r})
raise SystemExit(module.main())
"""
            result = run_python(program)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("SKIP_DESI_BAO_SDE_VALUE_PIPELINE_NOT_IMPLEMENTED", result.stdout)
            self.assertNotIn("FAIL_DESI_BAO_SDE_REAL_DATA", result.stdout)
            self.assertNotIn("PASS_DESI_BAO_SDE_REAL_DATA", result.stdout)
            self.assertEqual(manifest.read_bytes(), before)
            self.assertEqual({p.name for p in root.iterdir()}, {"manifest.json"})

    def test_hash_verified_file_does_not_imply_implemented_confrontation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data.csv"
            data.write_text("not a validated observational pipeline\n")
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"status": "READY", "sample_data": False,
                                            "local_path": str(data),
                                            "sha256": hashlib.sha256(data.read_bytes()).hexdigest()}))
            program = f"""
import importlib.util, pathlib, sys
sys.path.insert(0, {str(CERT_DIR)!r})
spec = importlib.util.spec_from_file_location('desi_diagnostic', {str(DIAGNOSTIC)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.MANIFEST = pathlib.Path({str(manifest)!r})
module.output_path = lambda *_: pathlib.Path({str(root / 'result.json')!r})
raise SystemExit(module.main())
"""
            result = run_python(program)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("SKIP_BAO_SDE_VALIDATED_VALUE_PIPELINE_REQUIRED",
                          (root / "result.json").read_text())
            self.assertNotIn("DATA_PRESENT_RUN_REAL_DATA_RUNNER", result.stdout)

    def test_altered_frozen_coefficient_fails_under_optimization(self):
        program = f"""
import importlib.util, sys
sys.path.insert(0, {str(CERT_DIR)!r})
spec = importlib.util.spec_from_file_location('desi_diagnostic', {str(DIAGNOSTIC)!r})
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.POLY_C = 360
module.main()
"""
        result = run_python(program)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("frozen S_DE polynomial coefficients", result.stderr)


if __name__ == "__main__":
    unittest.main()
