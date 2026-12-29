"""Odd-torsion projection of a shifted 2-torus in eight singular metrics."""

from handed import Gs, E as edges
from oddgraph import candidates
from sympy import (
    Matrix,
    Poly,
    ZZ,
    diag,
    expand,
    eye,
    gcd,
    hessian,
    isprime,
    primitive_root,
    symbols,
    zeros,
)
from itertools import product, permutations, combinations
import math


def classes():
    active = set()
    for bits in product((0, 1, -1), repeat=6):
        G = -eye(4)
        for x, (a, b) in zip(bits, edges):
            G[a, b] = G[b, a] = x
        if G.det() >= 0:
            continue
        # Two strictly negative eigenvalues and det < 0 gives exactly three.
        assert any(x == 0 for x in bits) or (
            any(G.extract(e, e).det() > 0 for e in combinations(range(4), 3))
        )
        active.add(
            min(
                tuple(G[p[a], p[b]] * m[a] * m[b] for a, b in edges)
                for p in permutations(range(4))
                for m in product((-1, 1), repeat=4)
            )
        )
    return active


u, v, t, U, V = symbols("u v t U V")


def character_rows(n):
    ids = [(0, 1), (0, 1), (0, 1), (0, 1), (0, 2), (0, 3), (0, 3), (0, 1)][n]
    g = Gs[n]
    order = list(ids) + [k for k in range(4) if k not in ids]
    A = diag(1 / t, 1, 1, 1)
    G = A * g.extract(order, order) * A
    H = G.inv()
    D = G[:2, :2]
    P = H[:2, :2]
    x, y, r = D[0, 0], D[1, 1], D[0, 1]
    j, k, ell = P[0, 0], P[1, 1], P[0, 1]
    U0 = Matrix(
        [
            [
                -2 * u * (2 * k * r * v + ell * u * x + ell * v * y - 2 * u + 3),
                u * (2 * j * u * x + 2 * j * v * y + 4 * ell * r * v - 2 * u - 1),
            ],
            [
                v * (2 * k * u * x + 2 * k * v * y + 4 * ell * r * u - 2 * v - 1),
                -2 * v * (2 * j * r * u + ell * u * x + ell * v * y - 2 * v + 3),
            ],
        ]
    )
    W = Matrix(
        [
            [
                4 * k * r**2 * u * v
                - k * (u * x + v * y) ** 2
                + 4 * u**2 * x
                + 2 * u * v * x
                + v**2 * y,
                -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
            ],
            [
                -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
                4 * j * r**2 * u * v
                - j * (u * x + v * y) ** 2
                + u**2 * x
                + 2 * u * v * y
                + 4 * v**2 * y,
            ],
        ]
    )
    alpha = expand(3 - 4 * ((j * x - 1) * u**2 + (k * y - 1) * v**2 + 2 * ell * r * u * v))
    assert (hessian(alpha, (u, v))).is_positive_semidefinite
    Z = Matrix([3 - u, v - 3])
    if P.det() != 0:
        B = alpha * eye(2) + U0
        M = B.T * P.adjugate() * B + P.det() * (alpha * W - U0.T * D * U0)
        rows = M * Z
    else:
        T = (G * U0.col_join(zeros(2))).row_join(zeros(4, 2))
        Q = alpha * G + T + T.T
        Q[:2, :2] += W
        L = Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 1]])
        assert n == 7 and Q * Matrix([0, 0, 1, -1]) == -2 * alpha * Matrix([0, 0, 1, -1])
        Q = L.T * Q * L
        A0 = Q[:, :2] * Z
        A1 = Q[:, 2]
        assert A1[2] == 0
        rows = [A0[2], A0[0] * A1[1] - A0[1] * A1[0]]
    polys = []
    for expr in rows:
        p = Poly(expand(expr * t**12), t, u, v).clear_denoms(convert=True)[1]
        w = min(m[0] for m in p.monoms())
        polys.append(
            Poly.from_dict(
                {(a - w, b, c): z for (a, b, c), z in p.terms()}, t, u, v, domain=ZZ
            ).primitive()[1]
        )
    return polys, alpha


def norm(P):
    d = max(i + j for (i, j), c in P.terms())
    q = Poly.from_dict(
        {(i, j): int(c) * 4 ** (d - i - j) for (i, j), c in P.terms()}, U, V, domain=ZZ
    ).primitive()[1]
    return q.set_modulus(2)


def odd_equal(P):
    # Invariance under squaring of odd roots: u -> 4u(1-u).
    q = Poly(P.as_expr().subs(v, u), u, domain=ZZ)
    assert not q.is_zero
    while q.eval(0) == 0:
        q = q.exquo(Poly(u, u))
    # Keep any possible common roots with their square image.
    r = gcd(q, q.compose(Poly(4 * u * (1 - u), u)))
    assert r.degree() == 0, r


def check(n):
    polys, alpha = character_rows(n)
    p = polys[0].resultant(polys[1]).primitive()[1]
    # A positive factor with extra terms mod 2 in graph 1.
    p0 = Poly(alpha, u, v).clear_denoms(convert=True)[1].primitive()[1]
    while p.rem(p0).is_zero:
        p = p.exquo(p0)
    odd_equal(p)
    z = norm(p)
    d = [5, 1, 1, 3, 1, 3, 1, 1][n]
    b = int(n == 5)
    diff = Poly((U + b) ** d + (V + b) ** d, U, V, modulus=2)
    while z.total_degree() > 0:
        g = gcd(z, diff * Poly(U * V, U, V, modulus=2))
        assert g.total_degree() > 0, z
        z = z.exquo(g)
    omitted = []
    if d > 1:
        for m in [8, 12] if b else [8]:
            _, cycles = candidates(m, d, b)
            M = 2**m - 1
            for L in cycles:
                for a, c in combinations(L, 2):
                    den = math.gcd(M, a, c)
                    aa, cc, N = a // den, c // den, M // den

                    def excluded(x1, y1):
                        for k0 in range(2, 120, 2):
                            prime0 = k0 * N + 1
                            if not isprime(prime0):
                                continue
                            q0 = pow(int(primitive_root(prime0)), k0, prime0)

                            def val(j):
                                return (
                                    (2 - pow(q0, j, prime0) - pow(q0, -j, prime0))
                                    * pow(4, -1, prime0)
                                ) % prime0

                            ptr = Poly(p.as_expr(), u, v, modulus=prime0)
                            if any(
                                ptr.eval({u: val(x1 * j), v: val(y1 * j)}) != 0
                                for j in range(1, N)
                                if math.gcd(j, N) == 1
                            ):
                                return True
                        return False

                    for x1, y1 in [(aa, cc), (cc, aa)]:
                        assert excluded(x1, y1), (n, x1, y1, N)
                    omitted.append((aa, cc, N))
    print(n, "pair excluded", omitted, flush=True)


if __name__ == "__main__":
    # All ±1 complete patterns with det<0 are checked directly below.
    assert classes() == {tuple(G[a, b] for a, b in edges) for G in Gs}
    for idx in range(8):
        check(idx)
