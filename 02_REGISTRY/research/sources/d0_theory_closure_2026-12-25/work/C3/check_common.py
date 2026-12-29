"""Run C3 fixed-time checks without changing the stored output."""

from pathlib import Path
from subprocess import run
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    for script in ("common_exact.py", "common_sign.py", "common_geometry.py", "common_slice.py",
                   "common_tidal.py", "common_lattice.py", "common_moment.py", "common_surface.py",
                   "common_cell.py", "common_sum.py"):
        print(f"== {script} ==", flush=True)
        run([sys.executable, "-B", "-W", "error", str(root/script)], cwd=root, check=True)
