"""Reproduce FOUR_CLEAN_RU through FOUR_SINGULAR_RU. Python 3 and SymPy only."""

from pathlib import Path
import os
import subprocess
import sys


def main():
    if not __debug__:
        raise SystemExit("Run without -O and without PYTHONOPTIMIZE")
    root = Path(__file__).resolve().parent / "four_recoding"
    tests = (
        "check_clean gfull_11 gfull_15 gfull_16 gfull_21 gfull_22 "
        "gfull_23 gfull_26 gfull_29 gfull_31 "
        "pole_check pair_graph parallel_check sing_cert sing_check "
        "sing_null spcompact spfields triple_cert triplet"
    ).split()
    env = {**os.environ, "PYTHONHASHSEED": "0"}
    for name in tests:
        print(f"\n--- {name}.py ---", flush=True)
        subprocess.run([sys.executable, "-B", name + ".py"], cwd=root, env=env, check=True)
    print(
        "\nExecuted all contraction and elimination checks. See the statements for coefficient comparisons."
    )


if __name__ == "__main__":
    main()
