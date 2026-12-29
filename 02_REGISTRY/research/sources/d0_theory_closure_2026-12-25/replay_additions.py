"""Finite C3, D8 and D10 controls. Run in the complete tree with assertions enabled."""
from fractions import Fraction
from hashlib import sha256
from math import isqrt
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
WORK = HERE / "work"
ROLES = WORK / "D10-D23" / "roles"
ISSUER = HERE.parent / "d0_gr_2026-11-18" / "followups" / "2026-12-18"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def run(path):
    print(path.relative_to(HERE), flush=True)
    data = subprocess.check_output([sys.executable, "-B", "-W", "error", path],
                                   cwd=path.parent)
    print(data.decode("utf-8"), end="", flush=True)
    return data


def issued_lines():
    """Combine marker weights before measuring, independently of the sum of two bills."""
    sys.path.insert(0, str(ISSUER))
    import check_gr_execution as original

    table = original.late_marker_table()
    for n in (64, 256):
        root = isqrt(n)
        m, scale = n**6, n**12 * root
        # Identity frame, a single K_1 component and two unit scale readings.
        field = [0] * 74
        for i in (0, 5, 10, 15, 64, 65):
            field[i] = m
        field[26] = -5 * m // (2 * n**2 * root)
        for blocks in (1, 2):
            # The second block repeats only the i=0 component of the contraction.
            weights = {key: (j, sign * (blocks if key[2] == 0 else 1))
                       for key, pair in table.items() if pair for j, sign in (pair,)}
            rows = original.issued_differences(n, lambda _: field, weights, widths=(m, scale))
            require(len(rows) == 74 and all(len(row) == 2 for row in rows), "signed probes")
            unit = 512 * scale**4 // n**8
            values = {(i, s): Fraction(abs(x), unit) for i, row in enumerate(rows)
                      for s, x in zip((-1, 1), row)}
            limit = Fraction(9 * blocks, 8 * root)
            above = [k for k, v in values.items() if v > limit]
            peak = max(values.values())
            expected = [(18, -1), (18, 1), (33, -1), (33, 1)] if blocks == 1 else []
            require(above == expected, f"unexpected excess at {n}, {blocks} blocks")
            require(peak == Fraction(10 if blocks == 1 else 15, 8 * root), "peak")
            yield (f"n={n} blocks={blocks} peak={peak} limit={limit} "
                   f"above={above} sides={len(values)}\n")


def check_price(data):
    first = (ROLES / "price_support_expected.txt").read_bytes()
    require(sha256(first).hexdigest() == "b50092859081a6ef6fc5dd2434f1094be3aa7d88780ba59b271fddbbe8f20071", "changed eight-line record")
    require(data.startswith(first), "first eight lines differ")
    require(data[len(first):] == "".join(issued_lines()).encode("ascii"), "issued rows differ")


def main():
    require(__debug__, "Run without -O or PYTHONOPTIMIZE")
    # Both original programs check their own arithmetic, including their controls.
    beat = run(WORK / "C3" / "exchange_beat.py").splitlines()
    require(len(beat) == 6 and b"28 rational scales" in beat[-1], "C3 incomplete")
    readings = run(WORK / "D8" / "check_grid.py").splitlines()
    require(len(readings) == 4 and all(
        row.startswith(f"n {n} original signed rows 3996 ".encode("ascii"))
        for row, n in zip(readings[1:], (16, 64, 256))), "D8 incomplete")
    check_price(run(ROLES / "check_price_support.py"))
    print("C3, D8 and D10 finite checks passed. No change to GR acceptance.")


if __name__ == "__main__":
    main()
