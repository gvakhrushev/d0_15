#!/usr/bin/env python3
"""Network-free controls for the conditional external comparisons in Book 08."""
import contextlib
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "04_CERTIFICATES"))
import numpy as np
import cert_runtime as runtime
import qso_levels as qso
import vp_phi_qso_redshift_levels_desi_dr1 as dr1
import vp_phi_qso_redshift_levels_sdss_dr16q as sdss
import vp_phi_step_h_desi_dr2 as step
import vp_icecube_hese_baseline_comparison as bins
import vp_neutrino_phason_decoherence_passport as events
import vp_sparc_hull_boundary_response_kernel as sparc


class SurveyTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.cache = self.root / "05_EXPERIMENTS/_EXTERNAL_DATA_CACHE"
        root = patch.object(runtime, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)

    def test_fetch_requires_sha_and_only_touches_cache(self):
        path = self.cache / "table"
        digest = hashlib.sha256(b"abc").hexdigest()
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"abc")) as fetch:
            self.assertIsNone(runtime.pinned_input(path, digest, "https://example.invalid"))
            with self.assertRaises(ValueError):
                runtime.pinned_input(self.root / "report", digest, "https://example.invalid", fetch=True)
            fetch.assert_not_called()
            self.assertEqual(path, runtime.pinned_input(path, digest, "https://example.invalid", fetch=True))
            self.assertEqual(path.read_bytes(), b"abc")
            self.assertEqual(path, runtime.pinned_input(path, digest, "https://example.invalid", fetch=True))
            fetch.assert_called_once()
        with patch("urllib.request.urlopen", return_value=io.BytesIO(b"changed")):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                runtime.pinned_input(self.cache / "other", digest, "https://example.invalid", fetch=True)
        self.assertEqual(list(self.cache.iterdir()), [path])

    def test_qso_missing_catalogues_do_not_verify_a_recorded_result(self):
        for script in (dr1, sdss, step):
            with self.subTest(script=script.__name__), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(1, script.main(check=True))
                self.assertEqual(0, script.main())
                self.assertIn("SKIP_", out.getvalue())
                self.assertNotIn("PASS", out.getvalue())
        self.assertFalse(self.cache.exists())

    def test_sdss_header_is_variable_but_identifiers_and_values_are_pinned(self):
        path = self.cache / "vizier.tsv"
        first = b"#Date 1\n------------------\t-----------\na\t  2.1\nb\t  \n"
        other = b"#Date 2\n------------------\t-----------\nb\t\na\t2.1\n"
        sha = hashlib.sha256(b"a\t2.1\nb\t\n").hexdigest()
        for content in (first, other, other.replace(b"\na", b"\nb"), other.replace(b"2.1", b"2.2")):
            with patch("urllib.request.urlopen", return_value=io.BytesIO(content)):
                if content in (first, other):
                    runtime.pinned_input(path, sha, "url", fetch=True, digest=sdss.rows_sha256)
                    self.assertEqual(path.read_bytes(), content)
                    path.unlink()
                else:
                    with self.assertRaises(ValueError):
                        runtime.pinned_input(path, sha, "url", fetch=True, digest=sdss.rows_sha256)
                    self.assertFalse(path.exists())

    def test_qso_bins_tail_and_registered_widths(self):
        prereg = json.loads((qso.PASSPORT / "phi_p_desi_01_preregistration.json").read_text())
        leg = prereg["qso_leg"]
        self.assertEqual(leg["levels_n"], list(qso.LEVELS))
        self.assertEqual(leg["primary_half_width"], qso.PRIMARY_DELTA)
        self.assertEqual(leg["diagnostic_half_widths"], list(qso.DIAGNOSTIC_DELTAS))
        self.assertEqual(prereg["bao_leg"]["alpha_reject"], step.ALPHA_REJECT)
        z = [qso.PHI**(1+x)-1 for x in (0.0, .009, -.009, .011, -.019, .025, .04)]
        result = qso.counts_for_levels(np.array(z + [math.nan, 0., -1.]), (1.,), .01)
        self.assertEqual(result["finite_positive_redshifts"], len(z))
        self.assertEqual([result[k] for k in ("pooled_core", "pooled_adjacent_equal_width_control",
                                             "pooled_outer_equal_width_control")], [3, 2, 1])
        self.assertAlmostEqual(float(result["pooled_one_sided_p_value"]), .5)
        with self.assertRaises(ValueError):
            qso.binomial_tail(0, 0)

    def test_bins_preserve_minimum_and_maximum_and_count_each_event_once(self):
        energies = [19719.76, 19720., 220000., 4802843.]
        rows = [dict(energy=x, reconstruction="Track", damping_d0=.5) for x in energies]
        result = bins.compare(rows)
        self.assertEqual([2, 1, 1], result["counts"])
        self.assertEqual(energies[::3], result["bin_edges_native_units"][::3])
        self.assertEqual(.25, result["diagnostic_only"]["mu_high_damped"])
        self.assertEqual(events.BASELINE_SKIP_TOKEN, result["physical_status"])
        with self.assertRaises(ValueError):
            bins.compare(rows[:2] + rows[3:])

    def test_event_inputs_are_validated_independently_of_ready_label(self):
        manifest = self.root / "manifest.json"
        data = {"event_count": 2, "status": "READY", "files": []}
        for name in ("hese12_events", "hese12_license"):
            data["files"].append({"label": name, "local_path": str(self.cache / name),
                                  "url": "https://example.invalid", "sha256": "0"*64})
        manifest.write_text(json.dumps(data))
        with patch.object(events, "MANIFEST_PATH", manifest):
            with contextlib.redirect_stdout(io.StringIO()) as message:
                self.assertEqual(1, bins.main(check=True))
                self.assertEqual(0, bins.main())
            self.assertIn(events.SKIP_TOKEN, message.getvalue())
            self.assertFalse(self.cache.exists())
            self.cache.mkdir(parents=True)
            for second, expected in [("1\t40000\tTrack", "duplicate"), ("2\t0\tTrack", "energy"),
                                     ("2\t40000\tother", "direction"), ("2\t40000\tTrack", None)]:
                text = ("id\tenergy\treconstruction\tra\tdec\n"
                        "1\t22000\tShower\t0\t0\n" + second + "\t0\t0\n")
                for entry, content in zip(data["files"], [text, "license"]):
                    path = Path(entry["local_path"])
                    path.write_text(content)
                    entry["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
                manifest.write_text(json.dumps(data))
                if expected:
                    with self.assertRaisesRegex(ValueError, expected):
                        events.event_curve()
                else:
                    self.assertEqual([1, 2], [r["id"] for r in events.event_curve()])
                self.assertEqual(json.loads(manifest.read_text()), data)

    def test_radial_recurrence_matches_direct_sum(self):
        r = [1., 3., 4., 6., 8.]
        force = [-1., 6., 3., 8., 4.]
        weights = [0., 7., 0., 5., 0.]
        for i, actual in enumerate(sparc.response(r, force)):
            direct = sum(weights[j]*math.exp((r[j]-r[i])*sparc.PHI/8) for j in range(i+1))
            self.assertAlmostEqual(direct, actual)
        with self.assertRaises(ValueError):
            sparc.parse("tiny sample")

    def test_gas_sign_changes_target_and_short_curves_are_skipped(self):
        rows = [(i, 4+i, -3 if i == 1 else i, 2, 0) for i in range(1, 7)]
        signed, squared = (sparc.score({"a": rows, "b": rows[:4]}, flag) for flag in (True, False))
        self.assertEqual(6, signed["rows"])
        self.assertEqual(1, signed["negative_total_force_rows"])
        self.assertEqual(0, squared["negative_total_force_rows"])
        self.assertNotEqual(signed["rmse_zero"], squared["rmse_zero"])


if __name__ == "__main__":
    unittest.main()
