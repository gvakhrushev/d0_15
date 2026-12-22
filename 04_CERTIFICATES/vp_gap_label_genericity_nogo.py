#!/usr/bin/env python3
"""D0-GAP-LABEL-GENERICITY-NOGO-001. A bounded test of 25 recorded levels.

The comparison concerns label compatibility only. It does not compute an
operator spectrum or assert that every allowed gap opens.
"""

import json
import random
from fractions import Fraction as F
from math import ceil, isqrt
from pathlib import Path

LABELS = Path(__file__).resolve().parents[1] / "02_REGISTRY" / "gap_labels.json"
TOL = F(2, 100000)
LIMIT = 60


def root_bounds(n):
    scale = 10**16
    lo = isqrt(n*scale**2)
    return F(lo, scale), F(lo+1, scale)


GOLDEN = tuple((x-1)/2 for x in root_bounds(5))
CONTROL = tuple(x-1 for x in root_bounds(2))


def residual(v, n, m, slope=GOLDEN):
    return max(abs(v - n - m*x) for x in slope)


def matches(v, slope):
    # Modulo 1 the integer n disappears. Recover the nearest lift and
    # check that the whole root enclosure is inside the tolerance.
    for m in range(-LIMIT, LIMIT+1):
        n = round(v - m*slope[0])
        if residual(v, n, m, slope) < TOL:
            yield n, m


def verify(rows):
    if [r["gap_idx"] for r in rows] != list(range(25)) or len({r["ids"] for r in rows}) != 25:
        raise ValueError("expected the 25 different registered levels")
    worst = F(0)
    for r in rows:
        v, label = r["ids"], r["k0_label"]
        n, m = label["n"], label["m"]
        if type(n) is not int or type(m) is not int or not m or not 0 < v < 1:
            raise ValueError("invalid label")
        if list(matches(v, GOLDEN)) != [(n, m)] or residual(r["trace_val"], n, m) >= TOL:
            raise ArithmeticError(f"incompatible or ambiguous bounded label {r['gap_idx']}")
        worst = max(worst, residual(v, n, m))
    return worst


def main():
    rows = json.loads(LABELS.read_text(encoding="utf-8"), parse_float=F)
    worst = verify(rows)
    ids = [r["ids"] for r in rows]
    random_levels = [F(random.Random(20260728+i).random()) for i in range(len(rows))]
    for values, slope in ((ids, CONTROL), (random_levels, GOLDEN)):
        if any(list(matches(v, slope)) for v in values):
            raise ArithmeticError("unexpected bounded match in a control")
    # The frequency module contains many more candidates than this list.
    lo, hi = (8*x - 4 for x in GOLDEN)
    if not 0 < lo < hi < 1 or any(lo-TOL <= u <= hi+TOL for u in ids):
        raise ArithmeticError("missing control for non-exhaustion")
    print(f"PASS 25 bounded labels |m| <= {LIMIT}, tolerance {float(TOL)}, "
          f"max residual <= {ceil(worst*10**8)}e-8. Both controls 0/25.")
    print("Membership alone does not determine which gaps open or their widths.")


if __name__ == "__main__":
    main()
