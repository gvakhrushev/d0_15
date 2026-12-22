"""D0 #461. Anonymous predicates and the full source on the lapse family.

Use the unchanged integer experiment from #334. No selection equation is
imposed in sampling the signed fields. See CLOSURE_RU.md for the limits.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
import sys

import numpy as np
import sympy as sp

from check_physical_necessity import c, original

if not __debug__:
    raise SystemExit("Run without -O")


def extrema(groups):
    return max(max(v)-min(v) for v in groups.values())


def finite():
    # A binary report sees a subset and, in another question, its complement.
    # Enumerate every report on every predicate of a three-valued setting.
    for n in range(1, 8):
        full = (1 << n)-1
        subsets = range(1 << n)
        size = [bin(i).count("1") for i in subsets]
        tests = [(f"cap{r}", [min(r, a) for a in size], max(0, n-2*r))
                 for r in range(n+1)]
        tests += [("labelled", list(subsets), 0),
                  ("parity", [x % 2 for x in size], 2*(n//2))]
        if n == 4:
            # (a,b) represents a+b*p, p^2=1-p. Old AA, AB, BA, BB.
            weights = [(1, -1), (-1, 2), (-1, 2), (2, -3)]
            def law(s):
                return tuple(sum(weights[j][i] for j in range(4) if s >> j & 1)
                             for i in range(2))
            tests += [("gold", [law(s) for s in subsets], 1),
                      ("flag", [(law(s & 3), law(s & 12)) for s in subsets], 0)]
        K = (9, 2, 5)
        worlds = [(tuple(sum(1 << i for i, u in enumerate(x) if pred >> u & 1)
                         for pred in range(1 << len(K))), sum(K[u] for u in x))
                  for x in product(range(len(K)), repeat=n)]
        for name, w, expected in tests:
            binary, totals = defaultdict(list), defaultdict(list)
            for s in subsets:
                binary[w[s], w[full ^ s]].append(size[s])
            d = extrema(binary)
            assert d == expected, (name, n, d)
            for sets, count in worlds:
                totals[tuple(w[s] for s in sets)].append(count)
            assert extrema(totals) == d*(max(K)-min(K))
            if n == 4:
                print("observer", name, "d", d, "spread", extrema(totals))
    # Compulsory receipt. Even arbitrary unknown origins z cannot hide tau
    # when the initial signs, all claims and their return verdicts are kept.
    for tau, z in product(range(16), repeat=2):
        assert [la for la in range(16) if z ^ tau ^ la == z] == [tau]
    print("All assignments of three settings on 1..7 addresses, all predicates checked.")


def geometry():
    # Independent, symbolic computation from the metric including time-dependent N.
    X = sp.symbols("t x y z")
    N = sp.Function("N")(*X)
    g = sp.diag(N**2, -1, -1, -1)
    inv = g.inv()
    axes = range(4)

    def d(f, i):
        return sp.diff(f, X[i])

    G = [[[sp.simplify(sum(inv[a, b]*(d(g[b, j], i)+d(g[b, i], j)
                 - d(g[i, j], b))/2 for b in axes))
           for j in axes] for i in axes] for a in axes]
    ric = sp.Matrix(4, 4, lambda i, j: sp.simplify(sum(
        d(G[k][i][j], k)-d(G[k][i][k], j)
        + sum(G[k][l][k]*G[l][i][j]-G[k][l][j]*G[l][i][k] for l in axes)
        for k in axes)))
    scalar = sp.simplify((inv*ric).trace())
    H = sp.hessian(N, X[1:])
    assert sp.simplify(N*scalar/2-H.trace()) == 0
    E = (ric-g*scalar/2).applyfunc(sp.simplify)
    assert E[0, :] == sp.zeros(1, 4) and E[:, 0] == sp.zeros(4, 1)
    assert (N*E[1:, 1:]+H-H.trace()*sp.eye(3)).applyfunc(sp.simplify) == sp.zeros(3)
    Em = inv*E
    for j in axes:
        assert sp.simplify(sum(d(Em[i, j], i)
            + sum(G[i][i][l]*Em[l, j]-G[l][i][j]*Em[i, l] for l in axes)
            for i in axes)) == 0
    # Verify the tetrad postulate for the actual midpoint connection signs.
    e = sp.diag(N, 1, 1, 1)
    for mu in axes:
        w = sp.zeros(4)
        if mu == 0:
            for i in range(1, 4):
                w[0, i] = w[i, 0] = d(N, i)
        Gamma = sp.Matrix(4, 4, lambda i, j: G[i][mu][j])
        assert (d(e, mu)+w*e-e*Gamma).applyfunc(sp.simplify) == sp.zeros(4)
    print("Symbolic N(t,x,y,z): tetrad, N R/2, 4 normal equations, 6 spatial rows, 4 divergences.")


def core(H):
    # Every sampled node and midpoint lies in the plateau of the compact
    # cutoff. In this region all values are exact dyadics, including h*omega.
    def sample(X):
        assert np.max(abs(X)) <= .5
        v = np.zeros((len(X), 74))
        v[:, :16] = np.eye(4).ravel()
        x = X[:, 1:]
        v[:, 0] += .5*np.sum((x@H)*x, axis=1)
        for j in (16, 40):
            v[:, j:j+3] = x@H
        return v
    return sample


def paired(n, H, both, markers):
    # Use the owner again with a real signed change on e^1_1. Capture
    # K(base)-K(changed) in units q D2 BEFORE the floating-point division.
    raw = []
    for j, sign in enumerate((-1, 1)):
        u = np.zeros(74, dtype=int)
        u[5] = sign
        delta = original(n, core(H), markers, {(0,)*4: u})
        assert float(F(delta*sign*n**8, 32*(2*n**12)**4)) == both[5, j]
        raw.append(delta)
    step = 96*n**40
    diff = raw[1]-raw[0]
    assert diff > 0
    # Test the floor including negative arguments. The unknown common
    # contribution to both counters cancels before division.
    a = 256
    for d in (0, a//4, a-2):
        for c0 in (-step-1, -1, 0, step-1):
            gap = abs((c0-d*diff)//step-c0//step)
            assert abs(F(gap, a)-F(d*diff, a*step)) < F(1, a)
    # Two hidden golden letters: per-node unfloored response, NOT a cube sum.
    return F(diff, 4*step)


def fields():
    markers = c.literal_retention()
    eqs = list(combinations_with_replacement(range(3), 2))
    indices = [4*(i+1)+j+1 for i, j in eqs]
    # The first boost generators are symmetric 0i in this basis.
    for i, b in enumerate(c.scene.old.bases[:3]):
        check = np.zeros((4, 4))
        check[0, i+1] = check[i+1, 0] = 1
        assert np.array_equal(b, check)
    print("n, max node/link errors, least spatial margin, quartet unfloored per-node gap")
    for n in (8, 16, 32, 64):
        node, link, margin = 0., 0., 1.
        for i, j in eqs:
            Q = np.zeros((3, 3))
            Q[i, j] = Q[j, i] = 1/8
            H = Q-np.eye(3)*np.trace(Q)/2
            assert np.array_equal(H-np.trace(H)*np.eye(3), Q)
            target = np.zeros((74, 1))
            target[:16, 0].reshape(4, 4)[1:, 1:] = Q
            both = original(n, core(H), markers)
            if i == j == 0:
                gap = paired(n, H, both, markers)
                assert abs(gap-F(1, 3)) < F(1, n**2)
            err = abs(both-target)
            node = max(node, np.max(err[np.r_[0:16, 64:74]]))
            link = max(link, np.max(err[16:64]))
            diagonal = both[4*(i+1)+j+1, :]
            margin = min(margin, np.min(diagonal-abs(both[indices, :]).sum(axis=0)
                                         + abs(diagonal)))
        print(n, "%.10g %.10g %.10g %.12g" % (node, link, margin, float(gap)), flush=True)
        assert node < 1/n**2 and link < 1/n and margin > 1/10
    print("3552 signed integer comparisons from #334 (6 x 4 x 74 x 2).")
    print("A nonzero spatial residual survives full verification. GR_closed=false.")


if __name__ == "__main__":
    print("Python", sys.version.split()[0], "NumPy", np.__version__, "SymPy", sp.__version__)
    finite()
    geometry()
    fields()
