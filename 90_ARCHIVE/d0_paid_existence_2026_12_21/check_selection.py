"""D0 #461. Stabilization of a comparison and selection at a fixed past.

Use the #334 integer displacements and admissions. The probability law for
the selection of orders is a separate mathematical input (SELECTION_RU.md).
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, product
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


def joint_count(n, sample, markers, changes):
    # A node and its outgoing links have all affected loops in the
    # owner's joint support. Return the integer change of K in q*D2 units.
    inputs = {}
    for i, step in changes:
        point = [0]*4
        if 16 <= i < 64:
            point[((i-16)//6) % 4] = 1
        u = inputs.setdefault(tuple(point), np.zeros(74, dtype=int))
        assert u[i] == 0
        u[i] = step
    return -original(n, sample, markers, inputs)


def jumps(n, sample, markers):
    for i, sign in product(range(74), (-1, 1)):
        count = joint_count(n, sample, markers, [(i, sign*isqrt(n))])
        yield i, sign, F(count, 96*n**40)


def distinguishability(counts, b):
    # Ordered, independent runs. Check the actual integer comparator,
    # including ties, before using its concentration formula.
    changed = 0
    for v, w in product(counts, repeat=2):
        plus, minus = v+b >= w, v >= w+b
        assert plus-minus == int(-b <= v-w < b)
        changed += plus-minus
    assert all((v+b >= v) and (v < v+b) for v in counts)
    return F(changed, len(counts)**2)


def affine_controls(markers):
    # Goal from the continuum y equation at the origin, choices from
    # the independent integer experiment. One slot in each of m copies.
    n = 8
    b = 96*n**40
    print("case,goal,shared,one,two,four")
    for slope in (F(0), F(1, 4), F(1, 16), F(1, 32), F(1, 64)):
        def field(x):
            v = np.zeros((len(x), 74))
            v[:, :16] = np.eye(4).ravel()
            v[:, 64] = c.a*np.tanh(np.log1p(float(slope)*x[:, 0])/4)
            return v
        low, high = [joint_count(n, field, markers, [(66, r)]) for r in (1, -1)]
        assert (low, high) == (-4*slope*b, 4*slope*b)
        goal = int(3*slope/4 == 0)
        checks = [int(m*(high-low) < b) for m in (1, 2, 4)]
        print(slope, goal, int(high-high < b), *checks, sep=",")


def blind_bit(markers, lapse):
    # Restricted exact controls for the theorem, not a simulation of
    # uniform sampling on the entire spacetime volume.
    n = 8
    b = 96*n**40
    assert distinguishability([0, b], b) == F(3, 4)
    axes = (0, 5, 16, 64, 66, 70)
    print("Two independent runs, 4 of 6 overlapping inputs, n=8, response gap")
    for label, sample, expected in (("flat", "flat", 1), ("curved", curved, 1),
                                    ("affine", "affine", F(5, 9)), ("lapse", lapse, F(7, 9))):
        counts = [joint_count(n, sample, markers, zip(sites, word))
                  for sites in combinations(axes, 4)
                  for word in product((-1, 1), repeat=4)]
        assert len(counts) == 240
        p = distinguishability(counts, b)
        print(label, p, "pairs", len(counts)**2, "shared reconstruction", 1)
        assert p == expected

    # Each slot is in a separate old copy. Exhaust the signed block
    # by its two extreme counts. No bound on computation time is inferred.
    print("Two extremal orientations, m=floor(sqrt(n)), spread in reference units")
    print("n, m, curved e11, lapse e11, affine y, flat y")
    for n in (8, 16, 32, 64):
        b, m = 96*n**40, isqrt(n)
        spread = []
        for sample, i in ((curved, 5), (lapse, 5), ("affine", 66), ("flat", 66)):
            pair = [joint_count(n, sample, markers, [(i, s)]) for s in (-1, 1)]
            spread.append(F(m*abs(pair[1]-pair[0]), b))
        assert spread[0] < 1 <= spread[1] and spread[2:] == [2*m, 0]
        print(n, m, *("%.9g" % float(v) for v in spread))

    print("Affine and flat controls on m=n^2 different y addresses at time zero")
    print("n, m, affine gap, n*gap, flat gap, shared reconstruction")
    for n in (8, 16, 32, 64):
        b, m = 96*n**40, n*n
        for sign in (-1, 1):
            delta = [(66, sign)]
            assert joint_count(n, "flat", markers, delta) == 0
            assert joint_count(n, "affine", markers, delta) == -sign*b
        # y enters only at the base of each loop. No other y can affect
        # those terms. Every base has the same affine data on this slice.
        p = F(sum(comb(m, k)**2 for k in range(m+1)), 4**m)
        assert p == F(comb(2*m, m), 4**m)
        assert F(1, 4*m) <= p*p <= F(1, m+1)
        print(n, m, "%.10f %.10f" % (float(p), float(n*p)), 1, 1)
    # Four real joint calls, with every one of the 74 slots touched before
    # any internal equation is imposed. Cross terms must not be discarded.
    for sample in (curved, lapse):
        for sign in (-1, 1):
            steps = [(i, sign*(-1)**i) for i in range(74)]
            v = joint_count(32, sample, markers, steps)
            if sample is curved:
                assert abs(v) < 96*32**40
            else:
                assert abs(F(v, 96*32**40)-sign*F(2, 3)) < F(1, 1000)
    print("Four simultaneous 74-input changes evaluated by the original counter.")


def fields():
    markers = c.literal_retention()
    lapse = core(np.diag([1., -1., -1.])/16)
    affine_controls(markers)
    blind_bit(markers, lapse)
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
    print("Conditional results. No M1 requirement of anonymous readout. GR_closed=false.")


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "NumPy", np.__version__)
    open_and_closed()
    separation()
    odds()
    trigger()
    fields()
