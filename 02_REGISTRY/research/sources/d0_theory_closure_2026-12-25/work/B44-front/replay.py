"""Replay fixed calculations. Matching a negative witness is not a claim of GR closure."""
import argparse
from difflib import unified_diff
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STUDIES = ("dimension", "dial", "corners", "readout", "d3", "d3b", "readers", "anti", "gain", "balance",
           "window", "null_front", "twins", "curved_raw", "raw_zero", "raw_twins", "recovery", "versions", "one_grid",
           "lines", "pairs", "units", "mean", "closed", "anchors", "metric", "corner_price", "endpoints", "cyclic", "trace", "s_bridge", "mass")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("studies", nargs="*", help=" ".join(STUDIES))
    names = parser.parse_args().studies or STUDIES
    if any(name not in STUDIES for name in names):
        parser.error("Select from " + ", ".join(STUDIES))
    env = dict(os.environ, PYTHONIOENCODING="utf-8", OPENBLAS_NUM_THREADS="1")
    env.pop("PYTHONOPTIMIZE", None)
    failed = []
    for name in names:
        script = f"check_{name}.py"
        reference = HERE / f"{name}_expected.txt"
        result = subprocess.run([sys.executable, "-B", script], cwd=HERE,
                                env=env, stdout=subprocess.PIPE)
        expected = reference.read_bytes()
        if result.returncode or result.stdout != expected:
            failed.append(name)
            print(f"{name} — расхождение, код {result.returncode}", file=sys.stderr)
            diff = unified_diff(expected.decode("utf-8").splitlines(keepends=True),
                                result.stdout.decode("utf-8", "replace").splitlines(keepends=True),
                                fromfile=reference.name, tofile=script)
            sys.stderr.writelines(diff)
            continue
        print(f"{name} — вывод совпал", flush=True)
    if failed:
        raise SystemExit("Не воспроизведены " + ", ".join(failed))
    if "d3" in names:
        print("A2 — полная эквивалентность опровергнута. Контрпример воспроизведён.")
    if {"dimension", "d3b", "gain"} <= set(names):
        print("Вывод с измеренными входами. Обязательность из одного M1 не установлена.")


if __name__ == "__main__":
    main()
