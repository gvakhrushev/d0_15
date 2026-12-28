"""D3. Local spreading of a metric error, all original tetrad rows present."""

from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product
import sympy as sp

n = 4
axes = range(n)
bases = list(combinations_with_replacement(axes, 2))
weights = list(product(axes, repeat=2))


def unit(i, j):
    E = sp.zeros(n)
    E[i, j] = 1
    return E


def sym(i, j):
    b = unit(i, j)
    b[j, i] = 1
    return b


def eps(p):
    return (-1) ** sum(x > y for i, x in enumerate(p) for y in p[i + 1 :])


perm = {p: eps(p) for p in permutations(axes)}


def wedge_form(G, b, c, s):
    return sum(
        sign * val * G[i, ell] * b[j, m] * c[k, r] * s[z] * s[w]
        for (i, j, k, z), sign in perm.items()
        if s[z]
        for (ell, m, r, w), val in perm.items()
        if s[w] and c[k, r] and b[j, m] and G[i, ell]
    )


def connection(H, c, s):
    return [-H * (c[:, i] * s.T - s * c[:, i].T) * H / 2 for i in axes]


def half(B, X, s):
    return 2 * sum(
        s[i] * (B.trace() * X[j] - B * X[j] - X[j] * B.T)[i, j] for i, j in weights
    )


def polar(G, X, Y):
    V = [G * y for y in Y]
    # P(X+Y)-P(X)-P(Y), with skew X,Y.
    return 2 * sum((X[i] * V[j])[i, j] - (X[j] * V[i])[i, j] for i, j in weights)


def algebra():
    matrices = [
        sp.diag(1, -1, -1, -1),
        sp.ones(4) - sp.eye(4),
        sp.diag(sp.Matrix([[0, 1], [1, 0]]), -1, -1),
        sp.Matrix([[0, 2, 1, -1], [2, -1, 1, 0], [1, 1, -3, 0], [-1, 0, 0, -3]]),
    ]
    # Evaluate the homogeneous quadratic polynomial at the ten polarizing points.
    covectors = [sp.eye(4)[:, i] + int(i != j) * sp.eye(4)[:, j] for i, j in bases]
    for G in matrices:
        H = G.inv()
        assert G.det() < 0
        # Check inertia directly with a rational negative subspace.
        if G == matrices[1]:
            Q = sp.Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, -1, -1]])
        elif G == matrices[2]:
            Q = sp.Matrix([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, 0, 1]])
        else:
            Q = sp.eye(4)[:, 1:]
        neg = Q.T * G * Q
        assert all((-1) ** d * neg[:d, :d].det() > 0 for d in (1, 2, 3))
        # Do angular elimination for an arbitrary simultaneous test.
        b = sp.Matrix([[2, 3, -1, 5], [3, 4, 5, 1], [-1, 5, 3, 7], [5, 1, 7, 0]])
        c = sp.Matrix([[1, -1, 0, -3], [-1, 2, 3, 0], [0, 3, 2, -1], [-3, 0, -1, 1]])
        cnt = 0
        for s in covectors[:4]:
            X = connection(H, c, s)
            for i in axes:
                for a, d in combinations_with_replacement(axes, 2):
                    if a == d:
                        continue
                    Y = [sp.zeros(4) for k in axes]
                    Y[i] = unit(a, d) - unit(d, a)
                    assert polar(G, X, Y) + half(H * c / 2, Y, s) == 0
                    cnt += 1
        for s in covectors:
            X = connection(H, c, s)
            ans = half(H * b / 2, X, s)
            assert 2 * G.det() * ans == wedge_form(G, b, c, s)
            Z = H * (unit(0, 3) - unit(3, 0))
            assert half(Z, X, s) == 0
        mat = sp.Matrix(
            [
                [wedge_form(G, sym(i, j), sym(k, ell), s) for i, j in bases]
                for k, ell in bases
                for s in covectors
            ]
        )
        diag = sp.Matrix.vstack(
            *[mat[r * 10 : r * 10 + 10, :] for r, (i, j) in enumerate(bases) if i == j]
        )
        assert mat.rank() == 10
        if G == matrices[2]:
            assert diag.rank() == 9 and diag[:, bases.index((2, 3))].is_zero_matrix
        print(
            "G det",
            G.det(),
            "angular signs",
            cnt,
            "diagonal/full ranks",
            diag.rank(),
            mat.rank(),
        )


def support():
    counts = {}
    for i, j in bases:
        terms = set()
        for k, r in weights:
            if k == i or r == j:
                continue
            if i != j and (len({i, j, k, r}) != 4):
                continue
            for p, q in product([-1, 1], repeat=2):
                for a in product([0, 1], repeat=1 + (i != j)):
                    x = [0] * 4
                    x[i] += a[0]
                    if i != j:
                        x[j] += a[1]
                    x[k] += p
                    x[r] += q
                    terms.add(tuple(x))
        assert len(terms) == (38 if i == j else 16)
        maxdiam = max(
            max(abs(x - y) for x, y in zip(u, v)) for u, v in product(terms, repeat=2)
        )

        # The map (w,v) -> (w-v mod N, v) must be injective for old sites.
        def pairs(N):
            return {
                (tuple((x - y) % N for x, y in zip(u, v)), v)
                for u, v in product(terms, repeat=2)
                if u != v
            }

        assert len(pairs(16)) == len(terms) * (len(terms) - 1)
        if i == j:
            assert len(pairs(4)) != len(pairs(16))
        counts[i == j] = (len(terms), maxdiam)
    print("support and diameter", counts, "N=4 collision, N=16 disjoint")
    # log(16) < 14/5, log(1+u) >= u/(1+u).
    assert sum(F(7, 10) ** k / sp.factorial(k) for k in range(5)) > 2
    p = F(3999993, 10**6)
    for r in [37, 15]:
        margin = F(1, r**3 + 1) - (4 - p) * F(14, 5)
        assert margin > 0
        print("log gain", r, ">", margin)


if __name__ == "__main__":
    support()
    algebra()
