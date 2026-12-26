"""Run the independent B19-vacuum continuation checks from any directory."""

from pathlib import Path
from subprocess import run
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for name in ("vacuum_exact.py", "vacuum_spheres.py"):
        print("==", name, "==", flush=True)
        run([sys.executable, "-B", str(root/name)], cwd=root, check=True)
