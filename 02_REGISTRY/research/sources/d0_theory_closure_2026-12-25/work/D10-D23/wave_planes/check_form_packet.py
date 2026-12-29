"""Exact 148 tests near the boundary of one packet in FORM_PACKET_RU.md."""
from fractions import Fraction as F
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from subprocess import check_output
import sys

import numpy as np


ROOT = Path(__file__).resolve().parent
COMMIT = 'c8004beaf2a423da3a8b0b93d3511faf42fe4e59'
D4 = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D4/'


def source(name):
    """Use the two pinned D4 modules without rewriting the working tree."""
    path = f'{COMMIT}:{D4}{name}.py'
    data = check_output(['git', 'show', path], cwd=ROOT)
    module = module_from_spec(spec_from_loader(name, loader=None))
    sys.modules[name] = module
    exec(compile(data, path, 'exec'), module.__dict__)
    return module


source('mass_data')
rows = source('mass_rows')
j = 6
n = 2**(16*j)
h, r, a = F(1, n), F(1, 2**(2*j)), F(1, 2**(7*j+4))
M = n**6
assert h == r**8 and a*a*r == h/256
# Integers relative to (2**(-j), 0, 0), on the h-grid.
site = (1, int(F(3, 4)*r/h), int(F(5, 8)*r/h))
# Internal index 0 is timelike in mass_rows.  Column 3 is time.
E = np.array([[F(1, 8), F(1, 4), F(-1, 8), 1],
              [-1, 0, 0, 0],
              [0, 1, 0, 0],
              [0, 0, 1, 0]], dtype=object)
assert rows.det_adj((E*M).astype(object))[0] == M**4


def cutoff(x):
    s = 2*abs(x)-1
    if s <= 0:
        return F(1)
    if s >= 1:
        return F(0)
    return 1-462*s**6+1980*s**7-3465*s**8+3080*s**9-1386*s**10+252*s**11


@lru_cache(None)
def u(x):
    v = -a*h*r*(1, 0, -1, 0)[x[0] % 4]
    for i in range(3):
        v *= cutoff(x[i]*h/r)
    return v


def D(f, x, i):
    return (f(rows.shift(x, i, 1))-f(rows.shift(x, i, -1)))/(2*h)


@lru_cache(None)
def perturb(x):
    g = np.zeros((4, 4), dtype=object)
    for i in range(3):
        g[1, i] = D(lambda y: D(u, y, 2), x, i)
        g[2, i] = -D(lambda y: D(u, y, 1), x, i)
    assert sum(g.diagonal()) == 0
    return g


def packet(drop):
    @lru_cache(None)
    def node(x, meter):
        g = perturb(tuple(z+y for z, y in zip(x, site))).copy()
        if drop:
            g[:, 1:] = 0
        A = E @ (rows.UNIT+g)
        e = np.array([round(c*M) for c in A.flat], dtype=object).reshape(4, 4)
        return e, M, np.zeros(4, dtype=object)

    return node, lambda x, meter, direction: (0,)*6


def run():
    x = (0, 0, int(F(3, 4)*r/h))
    vals = [perturb(rows.shift(x, 0, k))[1, 0] for k in range(5)]
    assert all(abs(z-y) > a for z, y in zip(vals, vals[1:]))
    assert vals[0] == vals[2] == vals[4] == 0
    assert vals[1] == -vals[3]
    assert all(perturb(site)[i, 0] for i in (1, 2))
    print('core', [int(np.sign(z)) for z in vals], 'a^2*r/h', a*a*r/h)
    for drop in (False, True):
        cut, worst, fail, values = rows.all_tests(n, 'packet', packet(drop))
        assert len(values) == 148 and cut == F(9, 8*2**(8*j))
        if drop:
            assert any(e[0] == 'K' for e in fail)
        else:
            assert not fail and all(val <= cut for val in worst.values())
        print('dropped' if drop else 'packet', 'rejected', len(fail), 'of', len(values),
              'families', sorted(set(e[0] for e in fail)))


if __name__ == '__main__':
    run()
