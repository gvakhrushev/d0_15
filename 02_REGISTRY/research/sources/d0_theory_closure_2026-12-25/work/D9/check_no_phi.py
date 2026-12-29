"""Independent local algebra tests for NO_PHI_RU.md.  Requires SymPy."""

from itertools import combinations, permutations, product
import sympy as s

axes = range(4)
unit = s.eye(4)
pairs = list(combinations(axes, 2))
E = [unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T for i, j in pairs]
one = s.S.One


def skew(seq):
    return sum((u * v for u, v in zip(seq, E)), s.zeros(4))


def quad(X, G):
    return sum((X[i] * G * X[j] - X[j] * G * X[i])[i, j] for i, j in permutations(axes, 2))


def kernel():
    p = s.Symbol("p")
    G = s.diag(s.Matrix([[0, 1], [1, p]]), -1, -1)
    a, b, c, d, e, v = s.symbols("a b c d e v")
    data = [(-c, a, b, 0, 0, v), (d, c, -v, 0, 0, -e), (e, v, c, 0, 0, d)]
    u = s.symbols("u:18")
    X = [s.zeros(4)] + [skew(u[6 * i : 6 * i + 6]) for i in range(3)]
    M = s.hessian(quad(X, G), u)
    idx = (0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 16)
    assert M.extract(idx, idx).det() == 4096
    rows = s.Matrix(data)
    assert rows.reshape(18, 1).jacobian([a, b, c, d, e, v]).rank() == 6
    assert (M * rows.reshape(18, 1)).expand().is_zero_matrix
    X = [s.zeros(4)] + [skew(w) for w in data]
    Z = [V * G for V in X]
    assert tuple(Z[j][0, 0] for j in range(1, 4)) == (-c, d, e)
    for j in range(1, 4):
        assert sum((1 if i else -1) * (Z[i][i, j] - Z[j][i, i]) for i in axes) == 3 * Z[j][0, 0]
    t = s.Symbol("t")
    assert quad([t * E[5]] + X[1:], G).diff(t) == 4 * v
    Z = [M.subs({c: 0, d: 0, e: 0, v: 0}) for M in Z]
    assert all((A * B - B * A).is_zero_matrix for A, B in permutations(Z, 2))
    print(
        "Null G, arbitrary p: minor 4096, full kernel dimension 6, "
        "L_j=3(Z_j)_00 and L_K=4v, zero commutators on the joint kernel."
    )


def path(i, j, a, b):
    x = s.zeros(4, 1)
    for m, sig in ((i, a), (j, b), (i, -a), (j, -b)):
        y = x + sig * unit[:, m]
        yield x, y, m, sig, x if sig > 0 else y
        x = y


def phase(t, x):
    return s.prod(t[i] ** int(x[i]) for i in axes)


def A(t):
    return (2 + t + 1 / t) / 4


def D(t):
    return (t - 1 / t) / 2


def displacements(leg, H, t, k, other=None):
    """Expand the affine loop directly to first order in a metric link.
    The increment at one oriented edge is its two endpoint half-steps,
    already including the first-order rotation on the second endpoint.
    """
    first, second = s.zeros(4, 1), s.zeros(4, 1)
    for (i, j), a, b in product(permutations(axes, 2), (-1, 1), (-1, 1)):
        if other is not None and {i, j} != {leg, other}:
            continue
        if leg not in (i, j):
            continue
        step = s.zeros(4, 1)
        delta = s.zeros(4, 1)
        prefix = s.zeros(4)
        for x, y, m, sig, base in path(i, j, a, b):
            edge = sig * phase(k, base) * H if leg == m else s.zeros(4)
            move = sig * unit[:, m] / 2
            disp = (phase(t, x) + phase(t, y)) * move
            delta += prefix * disp + phase(t, y) * edge * move
            step += disp
            prefix += edge
        for result, vec in ((first, step), (second, delta)):
            result[j] += a * b * vec[i] / 8
            result[i] -= a * b * vec[j] / 8
    return first, second


def shift():
    V = s.Matrix(4, 4, s.symbols("V:16"))
    x = s.Symbol("x", nonzero=True)
    n = 0
    for i, j in permutations(axes, 2):
        for a, b in product([one, -one], repeat=2):
            t, k = [one] * 4, [one] * 4
            t[i], t[j] = a, x
            k[j] = b / x
            baseline, result = displacements(i, V, t, k, j)
            expected = (
                (1 if a == b == 1 else -1) * A(t[j]) * (V[i, j] * unit[:, j] - V[j, j] * unit[:, i])
            )
            assert (result - expected).expand().is_zero_matrix
            expected = -D(t[j]) * A(t[i]) * unit[:, j] + D(t[i]) * A(t[j]) * unit[:, i]
            assert (baseline - expected).expand().is_zero_matrix
            n += 1
    print(
        "Transverse transfer, both orders and four orientations:",
        n,
        "arbitrary-matrix Laurent identities including the scalar sign.",
    )
    V[0, :], V[:, 0] = s.zeros(1, 4), s.zeros(4, 1)
    V[3, 3] = -V[1, 1] - V[2, 2]
    t = list(s.symbols("t:4", nonzero=True))
    k = list(s.symbols("k:4", nonzero=True))
    baseline, result = displacements(0, V, t, [-one, one, one, one])
    expected = -sum(V[j, j] * D(t[0]) * A(t[j]) for j in range(1, 4)) * unit[:, 0]
    assert (result - expected).expand().is_zero_matrix
    _, result = displacements(0, V, [one] * 4, k)
    expected = (
        -(1 + 1 / k[0]) / 2 * sum(V[j, j] * (k[j] + 1 / k[j]) / 2 for j in range(1, 4)) * unit[:, 0]
    )
    assert (result - expected).expand().is_zero_matrix
    print("K0 shift: (13), (14) at all Laurent frequencies, arbitrary trace-free spatial block.")


def angular():
    # U, X are arbitrary skew contravariant matrices.
    # Apply exp(h H) on the left of the old forward link,
    # including the reversed order on negative edges.
    U = skew(s.symbols("u:6"))
    X = skew(s.symbols("x:6"))
    G = s.Matrix(4, 4, lambda i, j: s.Symbol(f"g{min(i, j)}{max(i, j)}"))
    special = G[0, 1] * E[5] - G[0, 2] * E[4] + G[0, 3] * E[3]
    H = special * G
    assert H[:, 0].expand().is_zero_matrix and H[0, :].is_zero_matrix
    assert H.trace().expand() == 0
    assert (H.T * G + G * H).expand().is_zero_matrix
    t = list(s.symbols("t:4", nonzero=True))
    k = [1 / q for q in t]
    for other in range(1, 4):
        left = (U * G * X).expand()
        right = (X * G * U).expand()
        for leg in (0, other):
            out = 0
            for (i, j), a, b in product([(0, other), (other, 0)], (-1, 1), (-1, 1)):
                hi, xi = 0, 0
                d2 = s.zeros(4)
                for _, _, m, sig, base in path(i, j, a, b):
                    du = sig * phase(k, base) if m == 0 else 0
                    dx = sig * phase(t, base) if m == leg else 0
                    d2 += (hi * dx) * left + (xi * du) * right
                    d2 += (du * dx) * (left if sig > 0 else right)
                    hi += du
                    xi += dx
                out += a * b * (d2[i, j] - d2[j, i]) / 8
            expected = (
                2 * (1 + t[0]) / 2 * (1 + 1 / t[other]) / 2 * (left - right)[0, other]
                if leg == other
                else 0
            )
            assert s.expand(out - expected) == 0
        # Test-leg linear curl before any local metric variation.
        for i, j in [(0, other), (other, 0)]:
            out = sum(
                a * b * sig * phase(k, base) / 4
                for a, b in product((-1, 1), repeat=2)
                for _, _, m, sig, base in path(i, j, a, b)
                if m == 0
            )
            expected = (1 if j == 0 else -1) * D(k[other]) * (1 + t[0]) / 2
            assert s.expand(out - expected) == 0
    print(
        "Angular K0: full mixed derivative and curl including the factor "
        "(1+T0)/2, arbitrary symmetric G, both probe and background axes."
    )


if __name__ == "__main__":
    kernel()
    shift()
    angular()
