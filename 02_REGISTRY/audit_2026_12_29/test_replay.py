"""Exercise the three documented verifiers on isolated copies."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

INPUTS = Path(__file__).resolve().parent / "inputs"
COMMANDS = (("jacobian_verify.py",), ("gw_switch.py", "--verify"), ("warp_verify.py",))


class ReplayTests(unittest.TestCase):
    def invoke(self, command, *flags):
        return subprocess.run([sys.executable, "-I", "-B", *flags, *command],
                              cwd=self.folder, text=True, capture_output=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for name in [cmd[0] for cmd in COMMANDS] + [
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
