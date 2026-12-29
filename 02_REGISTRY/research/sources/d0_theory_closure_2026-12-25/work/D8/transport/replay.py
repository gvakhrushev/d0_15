"""Run the four checks. stdout is recorded in OUTPUT.txt for comparison."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled")
    here = Path(__file__).resolve().parent
    for name in ("symbol", "cubic", "rank", "records"):
        subprocess.run([sys.executable, "-B", f"check_{name}.py"], check=True, cwd=here)
