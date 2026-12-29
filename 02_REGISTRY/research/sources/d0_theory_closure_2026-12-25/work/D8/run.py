"""Recompute D8 checks without altering recorded output. Run with python3 -B."""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = (
    "dimension",
    "calibration",
    "twotests",
    "orientation",
    "symbol",
    "sparse",
    "shear",
    "record",
    "cone",
    "sheets",
    "vanish",
    "static",
    "static_law",
    "straight",
    "words",
    "area",
    "blind",
    "one_name",
    "energy",
    "path",
    "rectangles",
    "flat_double",
    "scalar",
    "scalar_alias",
    "bianchi",
    "impulse_identities",
    "impulse",
    "impulse_shear",
    "signal",
    "point",
    "charge",
    "rosen",
    "burnett",
    "circle_identities",
    "circle",
    "stored_temporal",
    "stored_transfer",
    "stored_wave",
    "resonance",
    "regular",
    "critical",
    "diagonal_counter",
    "subcritical",
    "longitudinal",
    "addresses",
    "three",
    "golden",
    "trap",
    "direction",
    "average",
    "sharp",
    "orders",
    "pair",
    "after",
    "active",
    "one_question",
    "center",
    "refusal",
    "polar",
    "four_torus",
    "four_symbols",
    "four_singular",
    "four_rank",
    "four_recoding",
    "pressure_id",
    "pressure",
    "negative_second",
    "negative_raw",
    "single",
    "response",
    "angular_response",
    "one_square",
    "drift",
    "trace",
    "same_price",
    "repeated_bit",
    "ray",
    "square_sum",
    "curlfree",
    "curlwave",
    "curlwave_raw",
    "first_slice",
    "price_null",
    "contact",
    "thin",
    "axis_lift",
    "alphabet",
    "flux_cut",
    "free_mask",
)


def check(case):
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "PYTHONHASHSEED": "0"}
    filename = f"check_{case}.py"
    process = subprocess.run(
        [sys.executable, "-B", filename],
        cwd=HERE,
        env=env,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    return f"--- {filename} ---\n{process.stdout.rstrip()}\n"


def main():
    if not __debug__:
        raise SystemExit("Re-run with assertions enabled.")
    with ThreadPoolExecutor(max_workers=3) as pool:
        for output in pool.map(check, SUITE):
            print(output, end="", flush=True)


if __name__ == "__main__":
    main()
