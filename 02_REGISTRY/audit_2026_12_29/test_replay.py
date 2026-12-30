"""Exercise the published replay checks on isolated copies, including both E(2) inputs."""
import ast
import csv
import hashlib
import json
import os
import runpy
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

INPUTS = Path(__file__).resolve().parent / "inputs"
COMMANDS = (("jacobian_verify.py",), ("gw_switch.py", "--verify"), ("warp_verify.py",),
            ("control_support.py",))
GENERATORS = ("controlled_wall.py", "degree_jacobian.py")


class AuditInventory(unittest.TestCase):
    def test_archive(self):
        root = INPUTS.parent
        chapters = [p for p in root.glob("*.md") if p.name != "README.md"]
        files = [p for p in INPUTS.rglob("*") if p.is_file()
                 and "__pycache__" not in p.parts and not p.name.startswith(".")]
        self.assertEqual((len(chapters), len(files)), (9, 250))
        # Compute the file list from the evidence, not from untrusted paths
        # in the checksum file. Detect missing and repeated entries as well.
        expected = []
        for path in chapters + files:
            self.assertFalse(path.is_symlink(), path)
            name = path.relative_to(root).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            expected.append(f"{digest}  {name}")
        self.assertCountEqual((root / "SHA256SUMS").read_text().splitlines(), expected)


    def test_declarations(self):
        script = INPUTS.parent / "replay_declarations.py"
        join = runpy.run_path(str(script))["declarations"]
        ref = "CLAIM\tA\tD0.Example\tD0.x\ttheorem\tpropext\t\n"
        other = ref.replace("\tA\t", "\tB\t")
        typ = 'TYPE\tD0.x\ttrue\t∀ x, x = x\n'
        log = ref + typ + other
        source = ("https://github.com/gvakhrushev/d0_15/blob/"
                  "1cc7a6992de75eafaacb1e1072604421b3f9aca2/03_FORMALIZATION/D0/Example.lean")
        data = ('claim_id,module,name,kind,axioms,syntactic_bridges,is_prop,statement,source\r\n'
                + ''.join(f'{key},D0.Example,D0.x,theorem,propext,,true,"∀ x, x = x",{source}\r\n'
                          for key in "AB"))
        self.assertEqual(join(log), data.encode("utf-8-sig"))
        for bad in (ref, typ, log + typ, log + "error: stopped\n", log + "CLAIM\tA\n"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                join(bad)

        # A well-formed miniature log is still not the pinned audit.
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "log", Path(tmp) / "declarations.csv"
            src.write_text(log, encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", "-B", "-O", script, src, dst],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unexpected declarations.csv SHA-256", result.stderr)
            self.assertFalse(dst.exists())


class ReplayTests(unittest.TestCase):
    def invoke(self, command, *flags):
        return subprocess.run([sys.executable, "-I", "-B", *flags, *command],
                              cwd=self.folder, text=True, capture_output=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        (self.folder / "logs").mkdir()
        for name in [cmd[0] for cmd in COMMANDS] + [
            *GENERATORS, "logs/controlled-wall.txt",
            "degree_jacobian.json", "gw-switch-bounds.csv", "gw-switch.json",
            "warp-system.json", "warp-dual.json",
        ]:
            shutil.copyfile(INPUTS / name, self.folder / name)

    def test_verifiers_need_assertions(self):
        for cmd in COMMANDS:
            with self.subTest(script=cmd[0]):
                normal = self.invoke(cmd)
                self.assertEqual(normal.returncode, 0, normal.stderr)
                for flag in ("-O", "-OO"):
                    result = self.invoke(cmd, flag)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("without -O", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_generators_reject_optimization_before_running_source(self):
        for name in GENERATORS:
            for flag in ("-O", "-OO"):
                with self.subTest(script=name, flag=flag):
                    result = self.invoke((name,), flag)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("without -O", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_historical_assertions_cannot_be_silently_disabled(self):
        for script in sorted(INPUTS.glob("*.py")):
            tree = ast.parse(script.read_bytes(), filename=script.name)
            if not any(isinstance(node, ast.Assert) for node in ast.walk(tree)):
                continue
            with self.subTest(script=script.name):
                # Check the stop before running a copy. An "assert __debug__"
                # is itself removed by the optimizer.
                stops = [i for i, node in enumerate(tree.body)
                         if isinstance(node, ast.If) and ast.unparse(node.test) == "not __debug__"
                         and isinstance(node.body[0], ast.Raise)]
                self.assertEqual(len(stops), 1)
                for node in tree.body[:stops[0]]:
                    if isinstance(node, (ast.Import, ast.ImportFrom)):
                        continue
                    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                        continue
                    # native_exact.py also defines three local paths/constants.
                    self.assertEqual(script.name, "native_exact.py")
                    self.assertIsInstance(node, ast.Assign)
                if script.name in GENERATORS or any(c[0] == script.name for c in COMMANDS):
                    continue  # Covered by the file-specific tests above.
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / script.name
                    shutil.copyfile(script, path)
                    for flag in ("-O", "-OO"):
                        result = subprocess.run(
                            [sys.executable, "-I", "-B", flag, path.name], cwd=folder,
                            text=True, capture_output=True, timeout=60)
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertRegex(result.stderr.splitlines()[-1], r"-O|[Aa]ssertions")
                        self.assertEqual(result.stdout, "")
                    self.assertEqual(list(Path(folder).iterdir()), [path])
                    self.assertEqual(path.read_bytes(), script.read_bytes())

    def test_inherited_optimization_cannot_publish_review_without_certificates(self):
        # Mirror all seven review inputs, but deliberately omit 04_CERTIFICATES.
        for name in ("python_reviews.py", "claims.csv", "formal-passports.csv",
                     "passports.csv", "registered.csv", "python-tests.txt"):
            shutil.copyfile(INPUTS / name, self.folder / name)
        registry = self.folder / "02_REGISTRY" / "claims.csv"
        registry.parent.mkdir()
        shutil.copyfile(INPUTS.parents[1] / "claims.csv", registry)
        report = self.folder / "python-reviews.csv"
        for level in ("1", "2"):
            with self.subTest(level=level):
                result = subprocess.run(
                    [sys.executable, "-B", "-S", "python_reviews.py"], cwd=self.folder,
                    env={**os.environ, "PYTHONOPTIMIZE": level}, text=True,
                    capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 1)
                self.assertIn("without -O", result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertFalse(report.exists())

    def test_e2_valid_replay_is_portable(self):
        original = (INPUTS / "logs/controlled-wall.txt").read_text()
        path = self.folder / "other-run"
        path.write_text(original.replace("exit 0 elapsed 410.367", "exit 0 elapsed 318.2"))
        self.assertNotEqual(original, path.read_text())
        result = self.invoke(("control_support.py", path.name))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (INPUTS / "logs/control-support.txt").read_text())

        data = json.loads((INPUTS / "degree_jacobian.json").read_text())
        path.write_text(json.dumps(data, sort_keys=True))
        result = self.invoke(("jacobian_verify.py", path.name))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (INPUTS / "logs/jacobian-verify.txt").read_text())

    def test_e2_control_rejects_failed_or_changed_run(self):
        original = (INPUTS / "logs/controlled-wall.txt").read_text()
        path = self.folder / "hostile-log"
        for old, new in [
            ("exit 0 elapsed", "exit 1 elapsed"),
            ("exit 0 elapsed 410.367", "exit 0 elapsed nan"),
            ("exit 0 elapsed 410.367\n", ""),
            ("K10 ['-8',", "K10 [-8.875,"),
            ("K10 ['-8',", "K10 ['8',"),
            ("EULER_JAC_COLUMN N31", "EULER_JAC_COLUMN N32"),
            ("RESIDUAL_DIRECTION N32", "RESIDUAL_DIRECTION N31"),
            ("MINIMUM_SUPPORT_COUNT 8", "MINIMUM_SUPPORT_COUNT 9"),
            ("NONLINEAR_STATIONARITY_OPEN", "NONLINEAR_STATIONARITY_CLOSED"),
            ("1cc7a6992de75eaf", "0" * 16),
        ]:
            with self.subTest(old=old, new=new):
                self.assertEqual(original.count(old), 1)
                path.write_text(original.replace(old, new))
                result = self.invoke(("control_support.py", path.name))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("AssertionError", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_e2_export_binds_all_entries_and_names(self):
        original = (INPUTS / "degree_jacobian.json").read_text()
        path = self.folder / "hostile-export"
        data = json.loads(original)
        # Row 12 is outside the selected 8+6 minor. The ranks also survive this edit.
        data["matrices"]["forward_step_1_50"]["rows"][12][3] = "999999"
        for name, raw in [
            ("entry", json.dumps(data)),
            ("revision", original.replace("1cc7a6992de75eaf", "0" * 16)),
            ("path", original.replace("stationarity_deg_reduce", "unrelated")),
            ("label", original.replace('"f0"', '"other"')),
            ("duplicate", original.replace("{", '{"revision": "foreign",', 1)),
        ]:
            with self.subTest(change=name):
                self.assertNotEqual(raw, original)
                path.write_text(raw)
                result = self.invoke(("jacobian_verify.py", path.name))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("AssertionError", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_unambiguous_integer_witnesses(self):
        # Python equality identifies 1 with true and can hide rounding of a
        # non-integral number. A repeated key also hides the first value.
        for name, command, before, after in [
            ("gw-switch.json", COMMANDS[1], '"minimum":52', '"minimum":0,"minimum":52'),
            ("gw-switch.json", COMMANDS[1], '"minimum":52', '"minimum":52.000000000000000001'),
            ("gw-switch.json", COMMANDS[1], '"minimum":1,', '"minimum":true,'),
            ("warp-dual.json", COMMANDS[2], '"power":7', '"power":6,"power":7'),
            ("warp-dual.json", COMMANDS[2], '"power":7', '"power":7.000000000000000001'),
            ("warp-dual.json", COMMANDS[2], '[[1,[', '[[true,['),
        ]:
            with self.subTest(name=name, change=after):
                data = json.loads((INPUTS / name).read_bytes())
                raw = json.dumps(data, separators=(",", ":"))
                self.assertIn(before, raw)
                (self.folder / name).write_text(raw.replace(before, after, 1))
                result = self.invoke(command)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("AssertionError", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_exchange_endpoints_and_change_the_report_digest(self):
        # Neither event occurs in a k=0 witness. Exchanging all four
        # endpoints leaves the totals, minima, margins and witnesses intact.
        table = self.folder / "gw-switch-bounds.csv"
        report = self.folder / "gw-switch.json"
        data = json.loads(report.read_bytes())
        with table.open(newline="") as f:
            rows = list(csv.reader(f))
        a, b = [r for r in rows if r[1] == "0" and r[0] in
                ("GW190408_181802-v2", "GW190413_052954-v2")]
        self.assertNotEqual(a[2:], b[2:])
        a[2:], b[2:] = b[2:], a[2:]
        with table.open("w", newline="") as f:
            csv.writer(f).writerows(rows)
        data["bounds_sha256"] = hashlib.sha256(table.read_bytes()).hexdigest()
        report.write_text(json.dumps(data))
        result = self.invoke(COMMANDS[1])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unexpected event endpoints", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_equivalent_witnesses(self):
        report = self.folder / "gw-switch.json"
        report.write_text(json.dumps(json.loads(report.read_bytes()), sort_keys=True))
        gw = self.invoke(COMMANDS[1])
        self.assertEqual(gw.returncode, 0, gw.stderr)
        # The polynomial witness may be scaled and rows supplied in any order.
        dual = json.loads((self.folder / "warp-dual.json").read_bytes())
        dual["scale"] *= 2
        dual["rows"] = [[i, [2*x for x in row]] for i, row in reversed(dual["rows"])]
        (self.folder / "other.json").write_text(json.dumps(dual, sort_keys=True))
        result = self.invoke(("warp_verify.py", "other.json"))
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_changed_or_missing_evidence(self):
        def bad_determinant(data):
            data["matrices"]["rational_exact"]["determinant_8p6"] = "17/53"

        def missing_matrix(data):
            del data["matrices"]["reduced_exact"]

        def bad_minimum(data):
            data["controls"]["0"]["replace_A"]["minimum"] += 1

        for name, cmd, change in [
            ("degree_jacobian.json", COMMANDS[0], bad_determinant),
            ("degree_jacobian.json", COMMANDS[0], missing_matrix),
            ("gw-switch.json", COMMANDS[1], bad_minimum),
        ]:
            with self.subTest(mutation=change.__name__):
                data = json.loads((INPUTS / name).read_text())
                change(data)
                (self.folder / name).write_text(json.dumps(data))
                result = self.invoke(cmd)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("AssertionError", result.stderr)


if __name__ == "__main__":
    unittest.main()
