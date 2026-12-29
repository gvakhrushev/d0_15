"""Exact linearization, physical screen, mixed subprincipal symbol, phase and beats."""
from itertools import combinations_with_replacement

import sympy as s


g = s.diag(1, -1, -1, -1)
eye = s.eye(4)
pairs = list(combinations_with_replacement(range(4), 2))


def column(m, a=(0, 0)):
    return s.Matrix([m[i, j] for i, j in pairs] + list(a))


def tensor(i):
    m = s.zeros(4)
    if i < 10:
        u, v = pairs[i]
        m[u, v] = m[v, u] = 1
    return m


def covector(m):
    return s.Matrix([(1 if i == j else 2) * m[i, j] for i, j in pairs] + [0, 0])


def dot(v, w):
    return v.dot(g * w)


def hessian(xi):
    # Direct linearized Ricci and trace reversal on the ten independent entries.
    p = dot(xi, xi)
    res = s.zeros(12)
    for i in range(10):
        m = tensor(i)
        t = (g * m).trace()
        v = m * g * xi
        ric = (p * m + t * xi * xi.T - xi * v.T - v * xi.T) / 2
        res[:, i] = covector(g * (ric - (g * ric).trace() * g / 2) * g)
    res[10, 10] = res[11, 11] = 6 * p
    return res


def compact(xi):
    tr = [(g * tensor(i)).trace() for i in range(12)]
    v = s.Matrix.hstack(*[tensor(i) * g * xi - tr[i] * xi / 2 for i in range(12)])
    W = s.Matrix(12, 12, lambda i, j: ((g * tensor(i) * g * tensor(j)).trace()
                                         - tr[i] * tr[j] / 2) / 4)
    W[10, 10] = W[11, 11] = 3
    return W, v, 2 * dot(xi, xi) * W - v.T * g * v


def screen():
    plus = s.sqrt(2) * s.diag(0, 0, 1, -1)
    cross = s.sqrt(2) * (eye[:, 2] * eye[:, 3].T + eye[:, 3] * eye[:, 2].T)
    return s.Matrix.hstack(column(plus), column(cross),
                           column(s.zeros(4), (1 / s.sqrt(3), 0)),
                           column(s.zeros(4), (0, 1 / s.sqrt(3))))


def gauge(xi):
    return s.Matrix.hstack(*[column(xi * e.T + e * xi.T) for e in eye.columnspace()])


def check():
    xi = s.Matrix(s.symbols("q0:4", real=True))
    assert (hessian(xi) - compact(xi)[2]).expand().is_zero_matrix
    assert (hessian(xi) * gauge(xi)).expand().is_zero_matrix
    print("Ricci Hessian = (7), pure coordinate kernel, polynomial in four momenta")

    E = screen()
    r, t = s.symbols("r t", real=True)
    W, _, P = compact(s.Matrix([t, r, 0, 0]))
    assert E.T * W * E == s.eye(4)
    B = s.Matrix([[1, 2*s.I, 3, -s.I], [-2*s.I, 4, s.I, 2],
                  [3, -s.I, -5, 7*s.I], [s.I, 2, -7*s.I, 0]])
    K = E * B * E.T * W
    assert (P * K - K.H * P).expand().is_zero_matrix
    assert not (P * K - K * P).expand().is_zero_matrix
    print("matrix probe (10) through the cone; replacing the adjoint fails")

    n = s.Matrix([1, 1, 0, 0])
    W, v, P = compact(n)
    G = gauge(n)
    N = E.row_join(G)
    assert N.rank() == 8 and P.rank() == 4 and P * N == s.zeros(12, 8)
    assert N.T * W * N == s.diag(s.eye(4), s.zeros(4))
    assert hessian(eye[:, 0]).rank() == hessian(eye[:, 1]).rank() == 8
    # Mixed first-order symbol, with arbitrary nonzero background gradients.
    C = s.Matrix(2, 4, s.symbols("c:8"))
    L = s.zeros(12)
    L[10:, :] = -6 * C * g * v
    L = s.I * (L - L.T)
    assert L != s.zeros(12) and (N.T * L * N).expand() == s.zeros(8)
    assert (N.T * (L * K - K.H * L) * N).expand().is_zero_matrix

    # Test gauge additions to the screen at the same time as the physical probe.
    # dE has arbitrary pure-gauge columns on tensors. A rotation of the
    # orthonormal polarization basis is also allowed.
    dE = G * s.diag(2, -1, 0, 0)
    O = s.zeros(4)
    O[0, 1], O[1, 0] = 2, -2
    dE += E * O
    dK = (dE * B * E.T + E * B * dE.T + E * B * E.T) * W
    dP = hessian(xi).diff(xi[0]).subs(dict(zip(xi, n)))
    assert N.T * dP * N == 4 * N.T * W * N
    J = (dP * dK + dK.H * dP) / 2
    assert (N.T * J * N - 4 * s.diag(B + O * B - B * O, s.zeros(4))).expand().is_zero_matrix
    assert (N.T * J * N - 4 * s.diag(B, s.zeros(4))).expand() != s.zeros(8)
    print("null kernel 4+4, mixed term cancels, frame rotation contributes its commutator")

    b, c, d = [s.Rational(k, 64) for k in (6, 1, 5)]
    mats = []
    for sign in (1, -1):
        w = s.Matrix([-s.sqrt(2)*b, 0, s.sqrt(3)*c, -sign*s.I*s.sqrt(3)*d])/2
        M = w * w.H
        assert 2*M.trace() == 3*d**2
        assert s.im(M[0, 3]) == -sign*s.sqrt(6)*b*d/4
        mats.append(M)
    assert mats[0] != mats[1] and mats[0].diagonal() == mats[1].diagonal()

    u, k = s.symbols("u k", real=True, nonzero=True)
    f = s.Function("f")(u)
    wave = s.exp(s.I * k * u)
    trial = wave * (f / k**2 + 2*s.I*f.diff(u)/k**3)
    rhs = -f - 3*f.diff(u, 2)/k**2 + 2*s.I*f.diff(u, 3)/k**3
    assert (trial.diff(u, 2) / wave - rhs).expand() == 0
    print("same Ric_uu =", 3*d**2, "opposite Im D14, beat correction (П6) exact")


if __name__ == "__main__":
    check()
