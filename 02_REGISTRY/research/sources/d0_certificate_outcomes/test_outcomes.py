"""Offline hostile cases. Only the QNM gate itself is run, in a temporary tree."""
from contextlib import redirect_stderr, redirect_stdout
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import check, inventory, outcomes as o
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import check
    import inventory
    import outcomes as o


class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = inventory.inventory()
        cls.refs = cls.audit["registered"]

    def evaluate(self, name, **kwargs):
        ref = self.refs[name]
        return o.interpret(ref, dict(ref, **kwargs))

    def current(self, name):
        return next(b for b in self.audit["bindings"] if b["cert"] == name)

    def test_population_and_scopes(self):
        data = check.report()
        self.assertFalse(data["issues"])
        self.assertFalse(data["auto_promote"])
        self.assertEqual(data["population"],
                         dict(claims=130, bindings=135, matched_bindings=135, programs=121))
        self.assertEqual(data["summary"]["process"], {"zero": 121})
        self.assertEqual(data["summary"]["runner"], {"PASS": 118, "SKIP": 3})
        self.assertTrue(all(r["all_archived_logs_match"] for r in data["archival_reviews"]))
        for name, expected in {
            o.E8: ("PASS", "not_required", "identity"),
            o.STEP: ("PASS", "hashes_checked", "rejected"),
            o.QNM: ("PASS", "model_and_table_missing", "blocked"),
            o.SDSS: ("SKIP", "raw_cache_missing", "skipped"),
            o.DESI: ("SKIP", "raw_cache_missing", "skipped"),
            o.DSS: ("SKIP", "manifest_only", "partial"),
            o.MINCUT: ("PASS", "finite_example", "finite_check"),
            "vp_spectral_action_eh_coefficient.py": ("PASS", "unknown", "review_only"),
        }.items():
            p = data["programs"][name]
            self.assertEqual((p["runner"], p["data"], p["verdict"]), expected)
            self.assertTrue(p["scope"])
        for name in (o.SDSS, o.DESI):
            review, = [r for r in data["archival_reviews"] if r["programs"] == name]
            self.assertIn("--check", review["separate"])
            self.assertNotIn("--check", data["programs"][name]["scope"])
        for name in (o.DSS, "vp_final_external_passports.py", "vp_ckm_phason_holonomy_k0.py"):
            self.assertIn("PASS", self.refs[name]["tail"])
            self.assertIn(self.evaluate(name)["verdict"], {"partial", "metadata"})

    def test_every_pinned_record_refuses_wrong_identity_and_damaged_log(self):
        for name in sorted({b["cert"] for b in self.audit["bindings"]}):
            text = self.refs[name]["tail"]
            for mutation in (dict(tail=""), dict(tail=text[:-1]), dict(tail=text+"PASS"),
                             dict(tail="SKIP\n"+text), dict(tail="FAIL\n"+text),
                             dict(tail="PASS\n"+text), dict(tail=text+"Traceback (most recent call last)"),
                             dict(status="OPEN"), dict(cert="another.py"), dict(claims=""),
                             dict(returncode="1"), dict(returncode="-9", status="FAIL"),
                             dict(returncode="124", status="TIMEOUT")):
                with self.subTest(name=name, change=list(mutation)):
                    p = self.evaluate(name, **mutation)
                    self.assertTrue(p["issues"])
                    self.assertIn(p["verdict"], {"interrupted", "unknown"})
                    self.assertFalse(p["exact_log"])

    def test_status_cannot_override_log(self):
        for name in (o.DSS, o.SDSS, o.DESI):
            self.assertTrue(self.evaluate(name, status="PASS")["issues"])
        for name in (o.STEP, o.E8, o.QNM):
            self.assertTrue(self.evaluate(name, status="SKIP")["issues"])
        for name, other in [(o.E8, o.STEP), (o.QNM, o.E8), (o.STEP, o.QNM), (o.SDSS, o.DESI)]:
            self.assertEqual(self.evaluate(name, tail=self.refs[other]["tail"])["verdict"], "unknown")
        changed_p = self.refs[o.STEP]["tail"].replace("1.47381734624e-1652", "0.99")
        self.assertEqual(self.evaluate(o.STEP, tail=changed_p)["verdict"], "unknown")
        self.assertEqual(self.evaluate(o.E8, status="TIMEOUT", returncode="124")["process"], "timeout")

    def test_failures_and_alternate_modes(self):
        for (name, log), expected in o.ABSENT.items():
            for code, status in [("0", "SKIP"), ("1", "FAIL")]:
                p = self.evaluate(name, tail=log, status=status, returncode=code)
                self.assertEqual(p["data"], expected.data)
                self.assertEqual(p["verdict"], "skipped")
                self.assertEqual(bool(p["issues"]), code == "1")
        self.assertTrue(self.evaluate(o.STEP, tail="SKIP_CACHE_REQUIRED\n\n", status="SKIP")["issues"])
        for log in ["", o.HEADER+"\n\n", o.TOKEN+"\n\n", self.refs[o.QNM]["tail"]+"PASS\n\n",
                    o.HEADER+"\n"+o.TOKEN+"\n"+o.MODEL+"\n"+o.UNWIRED+"\n\n"]:
            self.assertIsNone(o.qnm(log))

    def test_qnm_reasons(self):
        prefix = o.HEADER + "\n" + o.TOKEN + "\n"
        for text in ["  ", "bad\u2028PASS", "bad\x85FAIL", "x\0y", "bad\nSKIP", "bad PASS_X"]:
            log = prefix + "reason: failed to parse model JSON: " + text + "\n\n"
            self.assertTrue(self.evaluate(o.QNM, tail=log)["issues"])
        for text, label in [(o.EMPTY, "empty_table"),
                            (o.MODEL + "\n" + o.EMPTY, "model_missing_and_empty_table")]:
            record = self.evaluate(o.QNM, tail=prefix + text + "\n\n")
            self.assertEqual((record["data"], record["verdict"]), (label, "blocked"))
            self.assertFalse(record["issues"])

    def test_scope_selection(self):
        with self.assertRaises(ValueError):
            check.report(claim="D0-TRACEABILITY-STATUS-TAXONOMY-001")
        with self.assertRaises(ValueError):
            check.report(claim="D0-GRAV-QNM-001", cert=o.E8)
        many = next(r for r in self.audit["reviews"] if ";" in r["programs"])
        focus = check.report(claim=many["claim_id"])
        self.assertEqual(set(focus["programs"]), set(many["programs"].split(";")))
        one = check.report(claim=many["claim_id"], cert=many["programs"].split(";")[0])
        self.assertFalse(one["archival_reviews"][0]["all_archived_logs_match"])
        shared = check.report(cert="vp_final_external_passports.py")
        self.assertEqual(shared["summary"]["claims"], 4)
        self.assertEqual(shared["summary"]["programs"], 1)
        both = check.report(cert="vp_carrier_not_icosahedral.py")
        self.assertEqual(both["summary"]["claims"], 1)
        self.assertEqual(len(next(iter(both["programs"].values()))["evidence"]["claims"].split(";")), 2)

    def test_native_csv(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "native.csv"

            def write(*rows):
                with path.open("w", encoding="utf-8", newline="") as stream:
                    writer = csv.DictWriter(stream, fieldnames=o.COLUMNS, extrasaction="ignore")
                    writer.writeheader()
                    writer.writerows(rows)

            row = self.refs[o.E8]
            write(row)
            p = check.report(results=path, cert=o.E8)["programs"][o.E8]
            self.assertEqual(p["source"], "reported_no_execution_hash")
            self.assertTrue(p["exact_log"])
            missing = check.report(results=path, cert=o.STEP)
            self.assertTrue(missing["issues"])
            self.assertEqual(missing["programs"][o.STEP]["verdict"], "missing")
            write(row, dict(row, cert="another.py"))
            self.assertIn("unexpected owner", str(check.report(results=path, cert=o.E8)["issues"]))
            write(row, row)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                o.load_results(path)
            for claims in ["", " " + row["claims"], row["claims"] + " ", row["claims"] + ";",
                           "Z;A", "A;A", "A|B", "A,B", "A; B", "foo\nbar", "A\u2028B"]:
                write(row, dict(row, cert="other.py", claims=claims))
                with self.subTest(claims=claims), self.assertRaises(ValueError):
                    o.load_results(path)
            for mutation in [dict(cert="../filename.py"), dict(claims="\0"), dict(returncode=""),
                             dict(returncode=" 0"), dict(returncode="00"), dict(returncode="True")]:
                write(dict(row, **mutation))
                with self.assertRaises(ValueError):
                    o.load_results(path)
            for raw in ("", "cert,cert,tail", ",".join(o.COLUMNS), ",".join(o.COLUMNS)+"\nwrong"):
                path.write_text(raw, encoding="utf8")
                with self.assertRaises(ValueError):
                    o.load_results(path)

    def test_cli(self):
        for args, code in [
            (["--cert", o.E8, "--expect", "identity"], 0),
            (["--cert", o.QNM, "--expect", "blocked"], int(not self.current(o.QNM)["snapshot_match"])),
            (["--cert", o.STEP, "--expect", "rejected"], 0),
            (["--cert", o.STEP, "--expect", "identity"], 1),
            (["--cert", o.DSS, "--expect", "identity"], 1),
            (["--cert", "vp_spectral_action_eh_coefficient.py", "--expect", "review_only"], 1),
        ]:
            stream = io.StringIO()
            with redirect_stdout(stream):
                self.assertEqual(check.main(args+["--json"]), code)
            self.assertIs(json.loads(stream.getvalue())["auto_promote"], False)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exc:
            check.main(["--expect", "identity"])
        self.assertEqual(exc.exception.code, 2)

    def test_qnm_real_gate(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            scripts = root / "04_CERTIFICATES"
            inputs = scripts / "data"
            inputs.mkdir(parents=True)
            ref = self.refs[o.QNM]
            binding = self.current(o.QNM)
            self.assertTrue(binding["match"])
            original = binding["snapshot_match"]
            for name, pin in [(o.QNM, binding["current_sha256"]),
                              ("cert_runtime.py", check.dependencies.BASE["cert_runtime.py"][0])]:
                raw = (inventory.ROOT / "04_CERTIFICATES" / name).read_bytes()
                self.assertEqual(sha256(raw).hexdigest(), pin)
                (scripts / name).write_bytes(raw)
            model = inputs / "qnm_delta0_model.json"
            table = inputs / "qnm_extracted_modes.csv"

            def run(reason, code=0):
                # -E ignores PYTHONOPTIMIZE. -S avoids external packages.
                proc = subprocess.run([sys.executable, "-E", "-B", "-S", str(scripts / o.QNM)],
                                      cwd=root, capture_output=True, timeout=15)
                log = (proc.stdout+b"\n"+proc.stderr).decode(errors="replace")[-4000:]
                self.assertEqual(proc.returncode, code, log)
                p = self.evaluate(o.QNM, tail=log, returncode=str(code),
                                  status="FAIL" if code else "PASS")
                self.assertEqual(p["data"], reason, log)
                self.assertEqual(bool(p["issues"]), bool(code))
                self.assertIn(p["verdict"], {"blocked", "not_implemented", "interrupted"})
                return log

            self.assertEqual(run("model_and_table_missing"), ref["tail"])
            header = ("event_id,mode_label,omega_real,omega_imag,sigma_real,sigma_imag,"
                      "source,extraction_method\n")
            table.write_text(header, encoding="utf8")
            run("model_missing" if original else "model_missing_and_empty_table")
            table.unlink()
            model.write_text("bad json", encoding="utf8")
            if original:
                run("table_missing")
            else:
                run("unknown", 1)
            table.write_text(header, encoding="utf8")
            if original:
                run("unreadable")
            else:
                run("unknown", 1)
            model.write_text("{}", encoding="utf8")
            bad = run("unknown", 1)
            self.assertIn("violate the frozen schema", bad)
            self.assertIn(o.HEADER, bad)
            self.assertNotIn(o.TOKEN, bad)
            model.write_text(json.dumps(dict(
                model_version="test", delta0_source="D0.NumberTheory",
                pre_registered_before_data=True, mode_formula="fixture", free_parameters=[],
                allowed_fit_parameters=["mass"],
                forbidden_fit_parameters=["delta0", "generation_count", "ladder_spacing"],
            )), encoding="utf8")
            empty = run("schema_only" if original else "empty_table")
            table.write_text(header + "fixture,n,2,-1,1,1,test,test\n", encoding="utf8")
            present = run("schema_only")
            self.assertEqual(present == empty, original)
            for raw in ["", header + "fixture\n", header + "fixture,n,NaN,-1,0,0,test,test\n"]:
                table.write_text(raw, encoding="utf8")
                if original:
                    self.assertEqual(run("schema_only"), present)
                else:
                    run("unknown", 1)
            table.write_text("event_id\nfixture\n", encoding="utf8")
            run("unknown", 1)


if __name__ == "__main__":
    unittest.main()
