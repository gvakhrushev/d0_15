"""Compile the archived proof and import its application into a clean third module."""
from pathlib import Path
import os
import re
import subprocess
import tempfile

from check import COVER, HERE, PINS, ROOT, pinned


def main():
    pinned(COVER, PINS[COVER])
    project = ROOT / "03_FORMALIZATION"
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    libraries = subprocess.check_output(["lake", "env", "printenv", "LEAN_PATH"],
                                        cwd=project, env=env, text=True).strip()
    names = ["D0Audit.PDG." + t for t in ("cover", "nearest")]
    names.extend("D0Audit.PDG.Passport." + t for t in
                 ("includes", "positive", "full_cover", "as_log", "exists_best", "any_best", "median_pair"))
    with tempfile.TemporaryDirectory() as d:
        out = Path(d).resolve()
        env["LEAN_PATH"] = os.pathsep.join([str(out), libraries])
        probe = out / "CheckImports.lean"
        probe.write_text("import Passport\n" + "".join("#print axioms " + t + "\n" for t in names))
        for src in (COVER, HERE / "Passport.lean", probe):
            args = ["lean", "-DwarningAsError=true", "-R", str(src.parent),
                    "-o", str(out / (src.stem + ".olean")), str(src)]
            run = subprocess.run(args, cwd=project, env=env, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            if run.returncode:
                raise SystemExit(run.stdout or f"Lean failed on {src.name}")
            print("Imported", src.name, flush=True)
        for theorem in names:
            match = re.search(re.escape("'" + theorem + "' depends on axioms: ") +
                              r"\[([^\]]*)\]", run.stdout)
            if f"'{theorem}' does not depend on any axioms" in run.stdout:
                continue
            if not match or not set(match[1].split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}:
                raise SystemExit(f"Unexpected axioms for {theorem}\n{run.stdout}")
        print("Checked", len(names), "declarations")


if __name__ == "__main__":
    main()
