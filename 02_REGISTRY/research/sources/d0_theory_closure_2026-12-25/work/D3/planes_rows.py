"""Two outcomes of D4 SAME_MASS inside a common initial homogeneous region."""

from fractions import Fraction as Q
from itertools import product
from math import isqrt
from types import ModuleType
import subprocess
import sys

import numpy as np

PIN = "d077c93ef51f49bbad3fa151b757c50c87282f7e"
W = "02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4"


def read(name):
    ref = f"{PIN}:{W}/{name}.py"
    src = subprocess.check_output(["git", "show", ref])
    mod = ModuleType(name)
    mod.__file__ = ref
    sys.modules[name] = mod
    exec(compile(src, ref, "exec"), mod.__dict__)
    return mod


read("mass_data")
rows = read("mass_rows")
trap = read("mass_trap")


def check(k, j, bit):
    n = 4**j
    dilation = 2 ** (2 * (k + 32) * (1 - bit))
    c = Q(1, 8 * dilation * isqrt(dilation))
    # The same checked subdomain of FLRW data lies in each core.
    radius = (8 - Q(8, 2**k)) * dilation
    for dt, dx in product((-3, 3), repeat=2):
        z = (Q(trap.rounded(n * trap.TARGET_T) + dt, n)) * c
        w = (trap.RHO + Q(dx, n)) * c / 2
        v = 2 * w / (1 - w * w)
        assert 0 < z * v < 1
        tan_sum = (z + v) / (1 - z * v)
        assert tan_sum**2 < (1 + tan_sum**2) * (c * radius) ** 2
    trap.SQK = c
    node, edge = trap.coordinates(n)
    cut, worst, bad, vals = rows.all_tests(n, "same", (node, edge))
    assert len(vals) == 148 and not bad and max(worst.values()) <= cut
    a, b = trap.readings(n, node)
    assert b < 0 and (a < 0) == bool(bit)
    for x in product((-1, 0, 1), repeat=4):
        e, ell, y = node(x, 0)
        g = e.T @ np.diag(rows.ETA).astype(object) @ e
        X = [n * trap.RHO + x[1], x[2], x[3]]
        q = np.array([0, X[1] - X[2], X[2] - X[0], X[0] - X[1]], dtype=object)
        for p in ((1, 0, 0, 0), (0, 1, 1, 1), (0, *X)):
            assert q @ g @ np.array(p, dtype=object) == 0
    print(
        "bit",
        bit,
        "j",
        j,
        "accepted",
        len(vals),
        "mixed zero",
        3**5,
        "D+",
        "+" if a > 0 else "-",
        "D- -",
        "y0",
        node(rows.ORIGIN, 0)[2][0],
    )


if __name__ == "__main__":
    for j in (12, 16):
        for bit in (0, 1):
            check(12, j, bit)
