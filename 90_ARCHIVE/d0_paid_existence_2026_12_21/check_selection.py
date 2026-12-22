"""D0 #461. Conditional probabilities of alternatives at a fixed past.

Use the #334 integer displacements and admissions. The probability law for
the selection of orders is a separate mathematical input (SELECTION_RU.md).
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, isqrt
import sys

import numpy as np

from check_closure import core
from check_physical_necessity import c, original
from check_reproduction import contacts
from check_work_order import local

if not __debug__:
    raise SystemExit("Run without -O")


def open_and_closed():
    # Same primitive golden birth, same full final labels and unit work
    # coefficients on EVERY permutation step in both clocks.
    a, b = [c.complete_birth(local(3, j), j) for j in (0, 1)]
    assert (a["g"] != b["g"]).nnz == (a["bare"] != b["bare"]).nnz == 0
    assert a["size"] == b["size"] and a["middle"] == b["middle"]
    def K(clock):
        T = contacts(clock, 3, 1)
        counts = (T[:-1] & T[1:]).sum(axis=(1, 2))
        assert min(counts) == max(counts)
        return int(counts[0])
    assert (K(a), K(b)) == (4, 2)
    assert b["ones"]-a["ones"] == 4*(K(a)-K(b))
    print("Matched open weights, different closed counts:", a["ones"], b["ones"])


def separation():
    # The observed integers in a seven-node row. Bound 128 permits
    # arbitrary errors of two ticks. Isolate the other changed site by
    # choosing one of the FOUR coordinate directions (no wrap-around).
    n = 2**20
    m, d = n**6, isqrt(n)
    center = (0,)*4
    rows = [center]+[tuple(j*int(i == a) for i in range(4))
                     for a in range(4) for j in range(1, 7)]
    def sixth(x, axis):
        return sum((-1)**j*comb(6, j)*x[tuple(j*int(i == axis) for i in range(4))]
                   for j in range(7))
    for t, a in product((-2, 0, 2), range(4)):
        x = {p: m + n**4*p[1]**2//32 + t*(-1)**sum(p) for p in rows}
        assert sixth(x, a) == 64*t
        for sign in (-1, 1):
            y = x.copy()
            y[center] += d*sign
            assert abs(sixth(y, a)) > 128
            for z in rows[1:]:
                other = y.copy()
                other[z] -= d
                b = next(i for i in range(4) if z[i] == 0)
                assert abs(sixth(other, b)) > 128
    print("Sixth-difference separation: raw radius 128, shift", d)


def odds():
    # Exhaust a small, exact incidence system. Nine distinct parents,
    # several favourable proposals from each, both directions represented.
    U = list(product(range(3), repeat=2))
    masses = {x: F(i+1, 45) for i, x in enumerate(U)}
    assert sum(masses.values()) == 1
    m, r, d = 2, F(1, 3), 8
    out, parent = defaultdict(F), {}
    for x in U:
        for j, sign in product(range(m), (-1, 1)):
            y = list(x)
            y[j] += sign*d
            # Only one sign wins per coordinate.
            if sign == (-1)**(x[j]+j):
                y = tuple(y)
                assert y not in parent and y not in masses
                parent[y] = x
                out[y] += masses[x]*r/(2*m)
            else:
                out[x] += masses[x]*r/(2*m)
        out[x] += masses[x]*(1-r)
    assert sum(out.values()) == 1 and len(parent) == 18
    for y, x in parent.items():
        assert out[y] >= r*out[x]/(2*m)
    good = sum(out[x] for x in U)
    assert good*(1+r/2) <= 1
    # Correlated histories: the bound uses consecutive conditional masses.
    s, arrival = F(1), F(0)
    for i in range(1, 129):
        arrival += F(1, 2*i)
        s /= 1+F(1, 2*i)
        assert (1+arrival)*s <= 1
    assert np.isclose(float(s), .0781, atol=.001)
    print("Issued mass on nine centres", good, "distinct alternatives", len(parent))
    print("Conditional survival bound after 128 releases %.9f" % float(s))


def trigger():
    # Certified rational bounds for p, from p+p^2=1.
    l, u = F(618, 1000), F(619, 1000)
    assert l*l+l < 1 < u*u+u and 2*l > 1 > 2*u*u
    for r in (3, 10, 20, 40):
        assert F(2)**(r-1)*l**r > F(1, 2)
        assert F(2)**(r-1)*u**(2*r) < F(1, 2)
    # Deterministic allocation of 2m signed questions from golden cylinders.
    # Exact pairs a+b*p, p^2=1-p. Multiplication by p and p^2.
    def sign(v):
        a, b = v
        if not b:
            return a >= 0
        c0 = 2*a-b
        if b > 0:
            return c0 >= 0 or c0*c0 <= 5*b*b
        return c0 >= 0 and c0*c0 >= 5*b*b
    def split(x):
        a, b = x
        return (b, a-b), (a-b, 2*b-a)
    for m in (1, 2, 13, 74):
        leaves = [(1, 0)]
        while not sign((1-4*m*leaves[0][0], -4*m*leaves[0][1])):
            leaves = [y for x in leaves for y in split(x)]
        a, b, j = 0, 0, 0
        buckets = [[0, 0] for _ in range(2*m)]
        for v, w in leaves:
            if sign((2*m*a-j-1, 2*m*b)):
                j += 1
            buckets[j][0] += v
            buckets[j][1] += w
            a, b = a+v, b+w
        assert (a, b) == (1, 0)
        assert all(sign((4*m*v-1, 4*m*w)) for v, w in buckets)
    print("Golden prefix tests: 2p > 1 > 2p^2, each signed draw has mass >= 1/(4m).")


def curved(X):
    return c.scene.field(1.21+np.einsum("ij,j->i", X, c.scene.P[0]))


def jumps(n, sample, markers):
    # All affected loops of an outgoing link pass through its base.
    # The owner evaluates the union at the base in joint mode.
    spacing = 96*n**40
    d = isqrt(n)
    for i, sign in product(range(74), (-1, 1)):
        point = [0]*4
        if 16 <= i < 64:
            point[((i-16)//6) % 4] = 1
        u = np.zeros(74, dtype=int)
        u[i] = sign*d
        raw = original(n, sample, markers, {tuple(point): u})
        yield i, sign, F(-raw, spacing)


def fields():
    markers = c.literal_retention()
    lapse = core(np.diag([1., -1., -1.])/16)
    print("n, d, maximum gain / reference on the curved solution and on the lapse, winning rows")
    for n in (8, 16, 32, 64):
        sol = list(jumps(n, curved, markers))
        off = list(jumps(n, lapse, markers))
        assert len(sol) == len(off) == 148
        top = max(v for _, _, v in sol)
        own = max(v for _, _, v in off)
        wins = [(i, s) for i, s, v in off if v >= 1]
        print(n, isqrt(n), "%.9g %.12g" % (float(top), float(own)), wins, flush=True)
        assert wins == [(5, -1)]
        assert abs(own/isqrt(n)-F(2, 3)) < F(1, n*n)
        assert top < 1
        # At flat data a two-coordinate excursion pays 96*n^41 units.
        # The full spectrum coefficient is 33*j(1)*(2*l-2)*q*D2.
        x, z = (0,)*4, (2, 0, 0, 0)
        u, v = np.zeros(74, dtype=int), np.zeros(74, dtype=int)
        u[66], v[64] = n**3, -n**3
        assert original(n, "flat", markers, {x: u, z: v}) == -96*n**41
        # Lower bounds 33*j(1)>=33/2^20 and log(phi)>1/3.
        assert 11*96*n**41 > 2**20*80*n**6
    print("1184 signed jumps and 4 saddle comparisons on original integer counts.")
    print("Conditional selection law only. GR_closed=false.")


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    open_and_closed()
    separation()
    odds()
    trigger()
    fields()
