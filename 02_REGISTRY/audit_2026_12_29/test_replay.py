"""Exercise the published replay checks on isolated copies, including both E(2) inputs."""
import json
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
