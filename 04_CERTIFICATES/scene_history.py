"""Finite comparisons on the registered directed edges of K(9,11,13)."""
from fractions import Fraction as F
from functools import lru_cache

import numpy as np


def tripartite(sizes):
    zone = [a for a, n in enumerate(sizes) for _ in range(n)]
    adjacency = [[int(a != b) for b in zone] for a in zone]
    arcs = [(u, v) for u, row in enumerate(adjacency) for v, edge in enumerate(row) if edge]
    return adjacency, list(map(sum, adjacency)), zone, arcs


def hashimoto(dedges, backtracking=False):
    """Match head to tail. A reversal returns to the starting vertex."""
    u, v = np.asarray(dedges, dtype=int).T
    allowed = v[:, None] == u
    if not backtracking:
        allowed &= u[:, None] != v
    return allowed.astype(np.int64)


def backtrack_R(dedges):
    index = {e: i for i, e in enumerate(dedges)}
    return np.eye(len(index), dtype=np.int64)[[index[v, u] for u, v in dedges]]


def endpoints(dedges, n):
    """Incidence with columns indexed by directed edges."""
    u, v = np.asarray(dedges, dtype=int).T
    basis = np.eye(n, dtype=np.int64)
    return basis[:, u], basis[:, v]


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


A, degree, zone, edges = tripartite((9, 11, 13))
vertices = range(len(A))
incoming = [[i for i, (_, w) in enumerate(edges) if w == v] for v in vertices]


@lru_cache(maxsize=2)
def rows(returns):
    matrix = hashimoto(edges, backtracking=returns)
    return tuple(tuple(map(int, row.nonzero()[0])) for row in matrix)


def counts():
    """Reproduce the Lean count tests with actual edge pairs."""
    all_walks, no_return = rows(True), rows(False)
    for i, (u, v) in enumerate(edges):
        after = {edges[j] for j in all_walks[i]}
        restricted = {edges[j] for j in no_return[i]}
        check(after == {(v, w) for w in vertices if A[v][w]}, "wrong outgoing edges")
        check(restricted == after - {(v, u)}, "wrong reversal exclusion")
    totals = sum(map(len, all_walks)), sum(map(len, no_return))
    check(totals == (15708, 14990), "depth two")
    check(totals[0] - totals[1] == len(edges) == 718 and len(A) == 33, "carrier sizes")
    return totals


def lift(g):
    """J evaluates a vertex observable at the terminal vertex."""
    return [g[v] for _, v in edges]


def average(f, weights=None):
    """C conditions on the terminal vertex using a specified positive edge law."""
    check(len(f) == len(edges), "edge vector size")
    if weights is None:
        weights = [1] * len(edges)
    check(len(weights) == len(edges) and min(weights) > 0, "positive weights required")
    return [F(sum(weights[i]*f[i] for i in ix), sum(weights[i] for i in ix)) for ix in incoming]


def vertex_step(g):
    return [F(sum(g[w] for w in vertices if A[v][w]), degree[v]) for v in vertices]


def step(f, returns):
    """U acts on edge observables. Normalize each admissible row by its own size."""
    check(len(f) == len(edges), "edge vector size")
    return [F(sum(f[j] for j in ix), len(ix)) for ix in rows(returns)]


def indicator(v):
    return [int(w == v) for w in vertices]


def subtract(x, y):
    check(len(x) == len(y), "different vector sizes")
    return [a-b for a,b in zip(x,y)]


def one_step():
    """Check C U J = P on every vertex basis vector without assuming U J = J P."""
    for returns in (True, False):
        for v, ix in enumerate(incoming):
            mass = [F(0)] * len(A)
            for i in ix:
                targets = rows(returns)[i]
                wgt = F(1, len(ix) * len(targets))
                for j in targets:
                    mass[edges[j][1]] += wgt
            check(mass == [F(t, degree[v]) for t in A[v]], "wrong one-step compression")


def memory(returns, v=0):
    """Leading coefficient C U (I-JC) U J at a vertex probe."""
    g = indicator(v)
    f = step(lift(g), returns)
    hidden = subtract(f, lift(average(f)))
    check(not any(average(hidden)), "residual visible at current endpoint")
    coeff = average(step(hidden, returns))
    p2 = vertex_step(vertex_step(g))
    full = average(step(f, returns))
    check(subtract(full, p2) == coeff, "two-step decomposition")
    return full[v], p2[v], coeff[v]
