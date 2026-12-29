"""Д4. Метрика орбит, низкая полоса и возврат чётности. Точная алгебра."""

from itertools import combinations, product
import sympy as sp
from two_curls import H, ns

unit = sp.eye(3)
eta = sp.diag(-1, -1, -1, 1)
pairs = list(combinations(range(4), 2))
assert list(ns["pairs"]) == pairs


def zero(obj):
    assert obj.applyfunc(sp.expand).is_zero_matrix, obj


def boost(i):
    return pairs.index((i, 3))


def test_free():
    # In the time-aligned gauge, A[:3,3] vanishes. Use a=variation of U,
    # not that of S. Central derivative d and C are left independent.
    d = sp.Matrix([*sp.symbols("d0:3"), 0])
    C = [*sp.symbols("C0:3"), 1]
    a = sp.Matrix(3, 3, sp.symbols("a0:9"))
    m, r, f = sp.symbols("M rho phi")
    A = sp.zeros(4)
    A[:3, :3] = a - r * unit
    A[3, 3] = r
    A[3, :3] = sp.Matrix([sp.symbols("b0:3")])
    mat = H(eta, d, C, [0] * 4)
    det = mat[17:35, 17:35].det()
    assert det == -(2**20)
    ins = mat[:, :17] * sp.Matrix([*A, f])
    G = sp.Matrix(
        [sum(d[i] * a[j, j] - d[j] * a[j, i] for j in range(3)) for i in range(3)]
    )
    for i in range(3):
        # The two tests i wedge e_j in the active rows.
        Ai = 0
        for j in range(3):
            if j == i:
                continue
            n = pairs.index(tuple(sorted((i, j))))
            Ai -= m * (1 if i < j else -1) * ins[17 + 6 * j + n] / 2
        Bi = -ins[35 + boost(i)] / 2
        Yi = ins[41 + i]
        Vi = (Ai - m * Bi) / 2
        Li = Yi + C[i] * Bi + Vi
        J = a.trace() + f - 3 * r
        Dstar = (
            m * r
            - (f + r)
            - a.trace()
            - sum((C[j] - 1) * a[j, j] + C[j] * (f - r) for j in range(3))
        )
        free = -d[i] * (f + r) - sum(
            d[i] * C[j] * (a[j, j] + f - r) - d[j] * C[i] * a[j, i]
            for j in range(3)
            if i != j
        )
        zero(
            sp.Matrix(
                [
                    Ai - m * G[i],
                    Bi - G[i] + 2 * d[i] * r,
                    Yi - free,
                    Vi - m * d[i] * r,
                    Li - d[i] * (C[i] * J + Dstar),
                ]
            )
        )
        assert sp.expand(Li - d[i] * (C[i] * J + Dstar + (C[0] - 1) * a[0, 0])) != 0
    print(
        "active det",
        det,
        "; 15 identities at independent d,C,M; dropping the column differences fails",
    )


def test_double():
    x, y, z, w = sp.symbols("x y z w")
    a, b = sp.symbols("a b")
    F = 4 * x * y * (x + y)
    # Same physical length, step sizes 2 and 1, child central differences a,b.
    assert (
        sp.expand(
            (2 * x * a) * (2 * y * b) * (y * y - x * x) / 2 - F * a * b * (y - x) / 2
        )
        == 0
    )
    assert F.subs({x: 1, y: 1}) / 2 == 4
    assert F.subs({x: 1, y: -1}) == 0
    assert (
        sp.expand(F.subs({x: z * w, y: z * (1 - w)})) == 4 * z**3 * w - 4 * z**3 * w**2
    )
    counts = [0] * 4
    for i, j in combinations(range(3), 2):
        for p in product([1, -1], repeat=3):
            c = int(p[i] < 0) + int(p[j] < 0)
            if all(a == 1 for a in p):
                counts[0] += 1
            elif c == 1:
                counts[1] += 1
                assert F.subs({x: p[i], y: p[j]}) == 0
            elif c == 2:
                counts[2] += 1
                assert F.subs({x: p[i], y: p[j]}) == -8
                # The next two cosines are both zero.
                assert F.subs({x: 0, y: 0}) == 0
            else:
                counts[3] += 1
                assert p[i] == p[j] == 1
    assert counts == [3, 12, 6, 3]
    print(
        "all 24 pair and branch choices",
        counts,
        "; long factor 4; second transfer has order 3",
    )


def pack(W):
    v = sp.zeros(45, 1)
    for i, A in enumerate(W):
        for a, (r, s) in enumerate(pairs):
            v[17 + 6 * i + a] = A[r, s]
    return v


def mixed(P, v):
    X = sp.zeros(4)
    X[:3, :3] = P
    X[:3, 3] = v
    X[3, :3] = -v.T
    return X


def test_single():
    # Axis 0, orientation (1,2,0), arbitrary positive orbit metric times G=1.
    beta = sp.Matrix(sp.symbols("u0:3"))
    A = sp.Matrix(3, 3, lambda i, j: sp.Symbol(f"a{min(i, j)}{max(i, j)}"))
    g = sp.zeros(4)
    g[:3, :3] = beta * beta.T - A
    g[:3, 3] = beta
    g[3, :3] = beta.T
    g[3, 3] = 1
    P = unit[:, 1] * unit[:, 2].T - unit[:, 2] * unit[:, 1].T
    X = mixed(P, -P * beta)
    W = [sp.zeros(4)]
    for j in (1, 2):
        W.append(mixed(beta[j] * P, -P * A[:, j] - beta[j] * P * beta))
    W.append(X)
    zero((X * g)[:, 3])
    zero(sum((w[:, j] for j, w in enumerate(W)), sp.zeros(4, 1)))
    for j in (0, 1, 2):
        zero(W[j][:, 0])
        if j:
            zero((W[j] * g)[:3, 3] - (X * g)[:3, j])
    m = H(g, [0] * 4, [0, 1, 1, 1], [0] * 4)
    out = m * pack(W)
    zero(out[41:45, :])
    zero(out[[35 + boost(j) for j in (1, 2)], :])
    assert not out[23:35, :].applyfunc(sp.expand).is_zero_matrix
    bad = m * pack([*W[:2], sp.zeros(4), X])
    assert not bad[41:45, :].applyfunc(sp.expand).is_zero_matrix
    print(
        "single pi, arbitrary shift and spatial block: Y=0, two required B components zero; active rows can be nonzero"
    )


def shear():
    g = sp.Matrix([[-3, 1, 1, 1], [1, -4, 1, 2], [1, 1, -3, 2], [1, 2, 2, 4]])
    x = sp.Symbol("x")
    C = sp.eye(4)
    C[3, 0] = x

    def Q(M):
        return M[:3, 3] * M[3, :3] - M[3, 3] * M[:3, :3]

    a = C.T * g * C
    zero(Q(a) - Q(g))
    assert sp.expand(a[0, 0] - g[0, 0]) != 0
    print("non-orthogonal shear: Q fixed, spatial g changes")
    # One old endpoint and its neighbour on the dyadic mesh.
    for j in [8, 16, 32, 64]:
        # squared lower bound, sinusoids orthogonal to the last cosine
        val = sp.Rational(4 * 2**j, (j - 1) ** 4)
        print("j", j, "mean square step / h / epsilon^2 >=", val)


if __name__ == "__main__":
    test_free()
    test_double()
    test_single()
    shear()
