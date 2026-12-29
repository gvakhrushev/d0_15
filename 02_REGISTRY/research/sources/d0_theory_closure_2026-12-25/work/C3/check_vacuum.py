"""Run the independent B19-vacuum continuation checks from any directory."""

from pathlib import Path
from subprocess import run
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    checks = ("vacuum_cells.py", "vacuum_tide.py", "vacuum_position.py",
              "vacuum_novikov.py", "vacuum_chain.py", "vacuum_exact.py",
              "vacuum_spheres.py", "vacuum_pair.py")
    for name in checks:
        print("==", name, "==", flush=True)
        run([sys.executable, "-B", str(root/name)], cwd=root, check=True)
