"""Проверки к MARK_RU. Независимая переборная часть и целая алгебра."""
from itertools import combinations, product, permutations

import sympy as sp


def count():
    tests = 0
    for n in range(1, 8):
        for m in range(n+1):
            # (old bit, correct answer) in the two lists before reordering
            for a, b in product(range(m+1), range(n-m+1)):
                for c, d in product(range(m+1), range(n-m+1)):
                    def table(k, l):
                        return ((1, 1),)*k+((1, 0),)*(m-k)+((0, 1),)*l+((0, 0),)*(n-m-l)
                    x, y = table(a, b), table(c, d)
                    sample = [(sum(e[1] != f[1] for e, f in zip(x, z)),
                               sum(e[0] != f[0] for e, f in zip(x, z)))
                              for z in set(permutations(y))]
                    p, q = a-c, b-d
                    for G in range(n+1):
                        ok = [r for h, r in sample if h <= G]
                        assert bool(ok) == (abs(p+q) <= G)
                        if ok:
                            assert min(ok) == 2*((max(0, abs(p)+abs(q)-G)+1)//2)
                        tests += 1
    print("two lists, cases", tests)


def mat(d, i, j):
    r = sp.zeros(d)
    r[i, j], r[j, i] = 1, -1
    return r


def inventory(d):
    a = range(d)
    triples = list(product(a, combinations(a, 2)))
    H = sp.MutableSparseMatrix(len(triples), len(triples), {})
    where = {key: u for u, key in enumerate(triples)}
    for u, (i, (r, t)) in enumerate(triples):
        def add(q, j, k, value):
            if k != j and value:
                H[u, where[q, (min(j, k), max(j, k))]] += value*(1 if j < k else -1)
        for j in a:
            add(j, j, t, -int(i == r))
            add(j, j, r, int(i == t))
        add(t, i, r, -1)
        add(r, i, t, 1)
    assert H == H.T and H.rank() == H.cols
    print("angular block d", d, "rank", H.cols)


def weights(s):
    roles = list(product(range(s), repeat=2))
    # Include the diagonal i=j artificially, as in the trace formula.
    I = [roles.index((0, 1)), roles.index((1, 0))]
    w = [sum(t < 2 for t in r) for r in roles]
    for i in I:
        for j, r in enumerate(roles):
            for reverse in (False, True):
                a, b = (r, roles[i]) if reverse else (roles[i], r)
                assert w[j] == sum(a[::u][1] == b[::v][0]
                                   for u, v in product((1, -1), repeat=2))
    assert sum(w) == 4*s
    z = [(s*s-1)*x-(4*s-2) for x in w]
    assert all((k == 0) == (s == 2) for k in z)
    return I, w


def check(s, g, w, I):
    # Direct commutator + affine term, as opposed to the diagonal formula.
    d = len(w)
    J = sp.eye(d)
    a = range(d)
    P = sp.diag(*w)
    Dlist = [mat(d, u, v) for u, v in combinations(a, 2)]
    tr = [(P*D*g).trace() for D in Dlist]
    assert g == g.T and g.det() != 0
    tests = []
    for u in a:
        z = J[:, u]
        y = 2*(d-2)*z
        C = [J[:, j]*z.T-z*J[:, j].T for j in a]
        t = sum(((C[j]*g)[j, :] for j in a), sp.zeros(1, d))
        assert t == (d-1)*z.T*g
        col = []
        for i in I:
            W = ((d-1)*P-(sum(w)-w[i])*J)*z
            for D, q in zip(Dlist, tr):
                b = D*g
                h = [2*(b*C[j]-C[j]*g*D)[i, j]+b[i, j]*y[j]-b[j, j]*y[i]
                     for j in a]
                assert sum(h) == 0
                val = sum(x*v for x, v in zip(w, h))
                assert val == 2*((b*W)[i]-(d-1)*q*z[i])
                col.append(val)
        tests.append(sp.Matrix(col))
    M = sp.Matrix.hstack(*tests)
    r = M.rank()
    assert r == (d if s > 2 else 0)
    first = M[:len(Dlist), :].rank()
    if g.is_diagonal() and s > 2:
        assert first == d-1 and M[:len(Dlist), I[0]].is_zero_matrix
    return first, r


if __name__ == "__main__":
    count()
    for d in (3, 4, 9):
        inventory(d)
    for s in range(2, 17):
        weights(s)
    print("composition, both orders, all signs, s = 2..16")
    for s in (2, 3):
        d = s*s
        I, w = weights(s)
        r = sp.eye(d)
        rt = sp.Matrix(d, d, lambda i, j: int(i == (j % s)*s+j//s))
        e = sp.Matrix(d, d, lambda i, j: int(i == j) if i >= j else (i+j)%5-2)
        for g in (r, rt, e.T*rt*e):
            print("s", s, "det", g.det(), "ranks one and both", *check(s, g, w, I))
        if s == 3:
            print("two names", *check(s, rt, [int(x == 2) for x in w], I))
