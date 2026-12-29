"""Повторить собственные проверки C2 из любого каталога."""
from pathlib import Path
from runpy import run_path
import sys


def main():
    if not __debug__:
        raise RuntimeError("Проверкам нужны включённые assert. Запустите Python без -O.")
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    for filename in ("c2_symbol.py", "ordinary.py", "lines.py", "side.py", "axis.py",
                     "mean.py", "free_y.py", "record.py", "witness.py"):
        print("==", filename, flush=True)
        run_path(str(root / filename), run_name="__main__")


if __name__ == "__main__":
    main()
