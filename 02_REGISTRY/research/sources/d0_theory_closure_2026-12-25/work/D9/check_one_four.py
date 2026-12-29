"""Д9. Нечётный порядок при четырёхкратном делении."""

from itertools import product
import sympy as sp
from check_one_side import internal


def wed(x, y):
    return x * y.T - y * x.T


def zeros(A):
    assert all(sp.cancel(x) == 0 for x in A), A


def mod2():
    A, B, ell, m, n = sp.symbols("A B ell m n")
    R, T = sp.symbols("R T")
    a, b = A / 2, B / 2
    s, t = R / 2, T / 2
    u, v = (10 + A) * T, -(10 + B) * R
    M = sp.Matrix([[ell, m], [m, n]])
    D = sp.diag(a, b)
    z = sp.Matrix([u, v])
    w = -M * D * z
    assert sp.expand((5 + b) * s * u + (5 + a) * t * v) == 0
    # From the exterior equation before reduction.
    K = []
    for i in range(2):
        p = sp.eye(2).col(i)
        X = sp.Matrix([s, t])
        a1 = X[i] / (2 * (1 + D[i, i]))
        J = z[i] * X - X.dot(z) * p
        F = wed(p, w) - z[i] * (D * M - M * D) + a1 * wed(J, M.col(i))
        K.append(F[0, 1] * 4 * (2 + 2 * D[i, i]))
    K.append(4 * z.dot(D * w))
    W = 2 * w
    k1 = 2 * (2 + A) * (W[1] - u * (A - B) * m) - R * T * (m * v + ell * u)
    k2 = 2 * (2 + B) * (-W[0] - v * (A - B) * m) + R * T * (m * u + n * v)
    k3 = A * u * W[0] + B * v * W[1]
    zeros(sp.Matrix(K) - sp.Matrix([k1, k2, k3]))
    det = sp.linear_eq_to_matrix(K, [ell, m, n])[0].det()
    r = sp.Poly(sp.cancel(det.subs({R: A, T: B})), A, B, modulus=2)
    assert r == sp.Poly((A * B) ** 6 * (A + B) ** 2, A, B, modulus=2)
    print("m=2 zero B: determinant =", r.as_expr(), "mod 2")
    L, N = sp.symbols("L N")
    F, H = -(2 - B) * N / A, -(2 - A) * L / B
    q1 = A * ((2 + A) * F - 2 * (2 - A) * L) * (10 + A) - B * ((2 + B) * H - 2 * (2 - B) * N) * (
        10 + B
    )
    q2 = ((2 - A) * H * (F - 2 * L) + (2 - B) * F * (H - 2 * N)) * A * B
    eps = sp.expand(q1).coeff(L)
    sig = sp.expand(q1).coeff(N)
    rr = sp.Poly(sp.cancel(q2.subs({L: sig, N: -eps}, simultaneous=True)), A, B, modulus=2)
    assert rr == sp.Poly((A * B) ** 4 * (A + B), A, B, modulus=2)
    print("m=2 nonzero B: resultant =", rr.as_expr(), "mod 2")
    rr = sp.Poly(4 * ((1 - b) * (4 + a + 2 * b) - 2 * b * (4 + 2 * b)), A, B, modulus=2)
    assert rr == sp.Poly(A * B, A, B, modulus=2)
    print("m=3 last case =", rr.as_expr(), "mod 2")


def trig():
    # Mixed block identities before any use of the y equation.
    a, b, r, t, u, v, ell, m, n, w1, w2, E, F, P, Q, B1, B2, S = sp.symbols(
        "a b r t u v ell m n w1 w2 E F P Q B1 B2 S"
    )
    M = sp.Matrix([[ell, m], [m, n]])
    C = sp.diag(a, b)
    x = sp.Matrix([r, t])
    z = sp.Matrix([u, v])
    U = sp.Matrix([P, Q])
    beta = sp.Matrix([B1, B2])
    w = sp.Matrix([w1, w2])
    alpha = sp.Matrix([E, F])
    # For i!=j, diagonal M, w_j=M_ii a_i s_j z_i
    Vec = sp.eye(2)
    for i in (0, 1):
        j = 1 - i
        rhs = M.col(i) * S + 2 * w * U[i] + beta * (C[i, i] - 1) * U[i] + beta[i] * (C - Vec) * U
        for k in (0, 1):
            Jk = z[k] * x - x.dot(z) * Vec.col(k)
            rhs -= 2 * M[i, k] * alpha[k] * Jk * U[k]
        direct = rhs[j].subs({m: 0, w[j]: M[i, i] * alpha[i] * x[j] * z[i]})
        target = (C[i, i] - 1) * beta[j] * U[i] + beta[i] * (C[j, j] - 1) * U[j]
        assert sp.expand(direct - target) == 0
        # Equal cosines, L=N, z1=-z2, w=pL, beta=-pL/a
        p = (1 - a) / 2
        K = sp.Symbol("K")
        chosen = {b: a, t: r, v: -u, w1: p * K, w2: p * K, B1: -p * K / a, B2: -p * K / a}
        value = z.dot(rhs - M.col(i) * S).subs(chosen)
        assert sp.cancel(value - 2 * p * p * K * (P - Q) * u / a) == 0
    print("m=2 both mixed blocks for equal and distinct cosines")
    # The divided difference in the two-element support case for m=3.
    j, k, W = sp.symbols("j k W")
    qj, qk = [W - r / 2 for r in (j, k)]
    assert sp.cancel((j / qj - k / qk) / (j - k) - W / (qj * qk)) == 0


def active_symbols():
    light = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    U = sp.Matrix([[2, 1, 3, -1], [0, 2, 1, -1], [0, 0, 1, 2], [0, 0, 0, 3]])
    R = sp.diag(1, -7, -1, -1)
    R[1, 2] = R[2, 1] = 2
    cases = [light, U.T * light * U, R, sp.diag(1, -1, -1, -1)]
    n = 0
    for G in cases:
        for f in product((0, 1), repeat=4):
            A = [i for i, r in enumerate(f) if r]
            if not A:
                continue
            s = [sp.sqrt(3) * (-1) ** i / 2 if i in A else sp.S.Zero for i in range(4)]
            c = [-sp.S.Half if i in A else sp.S.One for i in range(4)]
            H = internal(G, s, c)
            keep = [6 * i + j for i in range(4) if i not in A for j in range(6)] + list(
                range(24, 29)
            )
            L = H.extract(range(29), keep)
            assert L.rank() == len(keep)
            n += 1
    print(n, "order three signatures with free scalar, full column rank")


if __name__ == "__main__":
    mod2()
    trig()
    active_symbols()
