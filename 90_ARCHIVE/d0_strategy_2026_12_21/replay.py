"""Run the archived checks from a checkout. Requires Python 3 and SymPy."""
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q8 = ROOT / '02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-17'


def main():
    if not __debug__:
        raise SystemExit("Assertions are required. Remove -O and PYTHONOPTIMIZE.")
    # The seven Python programs are kept in their original derivations.
    # Do not interpret their surrounding Markdown as shell commands.
    source = (HERE / "D0-name-transport-2026-12-21.md").read_text(encoding="utf-8")
    parts = re.findall(r"^```sh\n([^\n]*python3 -B - <<'PY')\n(.*?)^PY\n(?:\)\n)?```$",
                       source, flags=re.MULTILINE | re.DOTALL)
    assert len(parts) == 7
    for i, (command, program) in enumerate(parts, 1):
        print(f"§§1–20  {i}/{len(parts)}", flush=True)
        subprocess.run([sys.executable, "-B", "-"], input=program.encode("utf-8"),
                       cwd=Q8 if command.startswith("(cd ") else ROOT, check=True)
    for name in ("register-ready", "joint-transfer", "prefix"):
        script = HERE / f"D0-{name}-check.py"
        print(script.name, flush=True)
        subprocess.run([sys.executable, "-B", str(script)], cwd=HERE, check=True)


if __name__ == "__main__":
    main()
