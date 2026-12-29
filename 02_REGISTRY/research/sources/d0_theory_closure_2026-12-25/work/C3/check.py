"""Run independent C3 checks. Use python3 -B check.py from this folder."""

from pathlib import Path
from subprocess import run
import sys

if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    for script in ("geometry.py", "offset_check.py", "refinement.py", "packing.py", "smooth_check.py"):
        print("==", script, "==", flush=True)
        run([sys.executable, "-B", str(folder / script)], cwd=folder, check=True)
