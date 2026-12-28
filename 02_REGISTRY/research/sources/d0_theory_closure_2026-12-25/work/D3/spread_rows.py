"""Replay all single-site comparisons of SPREAD with the pinned D4 counter."""

from math import isqrt
from functools import lru_cache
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


def record(n, site, wrong=False):
    M = n**6

    @lru_cache(None)
    def node(x, meter):
        E = M * np.eye(4, dtype=object)
        q = abs(x[0] + site)
        top = q**3 * M**4
        bot = 8**4 * n**3
        y = isqrt(isqrt(top // bot))
        assert bot * y**4 <= top < bot * (y + 1) ** 4
        E[0, 0] += y + int((2 * y + 1) ** 4 * bot <= 16 * top)
        if wrong:
            E[0, 0] += x[1] * M // (4 * n)
        return E, M, np.zeros(4, dtype=object)

    return node, lambda x, meter, i: [0] * 6


for n in (64, 256):
    for site in (0, 1, n // 8):
        cut, worst, bad, vals = rows.all_tests(n, "cusp", record(n, site))
        assert not bad and len(vals) == 148
        print(n, site, "accepted", len(vals), "max/cut", max(worst.values()) / cut)

cut, worst, bad, vals = rows.all_tests(4096, "transverse", record(4096, 0, True))
print("transverse", len(bad), "rejections")
assert bad
