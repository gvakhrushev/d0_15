"""Д4. Точные проверки для стационарной теоремы и её предельного варианта."""

from itertools import product
import sympy as sp


def ricci(metric, coords, find=lambda i, j: True):
    D = range(len(coords))
    inverse = metric.inv()
    derivative = [metric.diff(x) for x in coords]
    G = [sp.zeros(len(coords)) for i in D]
    for i, j, k in product(D, repeat=3):
        G[k][i, j] = sp.cancel(
            sum(
                inverse[k, r]
                * (derivative[i][j, r] + derivative[j][i, r] - derivative[r][i, j])
                for r in D
            )
            / 2
        )
    return sp.Matrix(
        len(coords),
        len(coords),
        lambda i, j: sp.cancel(
            sum(
                G[k][i, j].diff(coords[k])
                - G[k][i, k].diff(coords[j])
                + sum(G[k][k, r] * G[r][i, j] - G[k][j, r] * G[r][i, k] for r in D)
                for k in D
            )
        )
        if find(i, j)
        else 0,
    )


def pp():
    u, v, x, y = coords = sp.symbols("u v x y", real=True)
    h = sp.Rational(3, 2) * (x**2 + y**2)
    metric = sp.Matrix([[h, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    eps = sp.Symbol("eps", positive=True)
    pair = eps * sp.Matrix([sp.cos(u / eps), sp.sin(u / eps)])
    gram = pair.jacobian(coords)
    gram = sp.simplify(gram.T * gram)
    R = ricci(metric, coords)
    assert R == 3 * gram == sp.diag(3, 0, 0, 0)
    for z in pair:
        assert sp.trace(metric.inv() * sp.hessian(z, coords)) == 0
    assert sp.trace(gram * metric.inv()) == 0
    print("exact local wave: Ric=3 du^2, trace 0, both scalar equations, weak loss")


def complex_mode():
    # Hamiltonian sign and compact modification on a patch where Z=partial_phi.
    coords = sp.symbols("t r z f", real=True)
    t, r, z, f = coords
    w, m = sp.symbols("omega m", real=True)
    funcs = [
        r * r + 2,
        r + z**2,
        z - 2 * r,
        r**2 * z,
        r * z - 1,
        z**2 + 5,
        r**3 + z,
        z**2 * r,
        z - r,
        r * z * z,
    ]
    F = sp.zeros(4)
    for i, j in product(range(4), repeat=2):
        if j >= i:
            F[i, j] = F[j, i] = funcs.pop()
    k = sp.I * w
    phase = sp.exp(k * t + sp.I * m * f)
    profile = sp.Function("U")(r, z)
    u = phase * profile
    div = sum(
        (F[i, j] * u.diff(coords[j])).diff(coords[i])
        for i, j in product(range(4), repeat=2)
    )
    weight = (2 + r**2) * (1 + z**2)
    b = w * F[1:, 0]
    a = -F[1:, 1:] + sp.diag(0, 0, weight)
    c = w * w * (1 - F[0, 0]) - weight * m * m
    x = coords[1:]
    P = -sum(
        (a[i, j] * u.diff(x[j])).diff(x[i]) for i, j in product(range(3), repeat=2)
    )
    P += (
        sp.I * sum(b[i] * u.diff(x[i]) + (b[i] * u).diff(x[i]) for i in range(3))
        + c * u
    )
    assert sp.expand(P - w**2 * u - div) == 0
    assert sp.expand(P - w**2 * u - div + 2 * weight * m**2 * u) != 0
    print(
        "mode: real magnetic divergence form, eigenvalue +omega^2, angular sign caught"
    )


def komar():
    x = sp.symbols("x:3")
    h = sp.Matrix(
        [
            [x[0] * x[1] * x[2], x[1] ** 2 + x[0], x[1] * x[2]],
            [x[1] ** 2 + x[0], x[0] ** 3 + x[1], x[0] * x[2] ** 2],
            [x[1] * x[2], x[0] * x[2] ** 2, x[2] ** 3],
        ]
    )
    u = x[0] * x[1] ** 2 + x[2] ** 4
    L = sp.symbols("lambda")
    g = sp.diag(1 + L * u, -(sp.eye(3) + L * h))
    t = sp.Symbol("t")
    v = sp.eye(4)[:, 0]
    q = sp.Matrix([0, x[0] * x[2], x[1] ** 3, 2 * x[0] * x[2]])
    g += L * (v * q.T + q * v.T)
    axes = range(4)
    y = (t, *x)
    U = sp.diag(1, -1, -1, -1)
    f = g.diff(L)
    G = [
        sp.Matrix(
            4,
            4,
            lambda i, j: U[k, k]
            * (f[i, k].diff(y[j]) + f[k, j].diff(y[i]) - f[i, j].diff(y[k]))
            / 2,
        )
        for k in axes
    ]
    R = sp.Matrix(
        4,
        4,
        lambda i, j: sum(G[k][i, j].diff(y[k]) - G[k][i, k].diff(y[j]) for k in axes),
    )
    B = R[1:, 1:] + sp.hessian(u, x) / 2
    E = B - sp.eye(3) * sp.trace(B) / 2

    def div(p):
        return sum(p[i].diff(x[i]) for i in range(3))

    flux = sp.Matrix([div(h[:, i]) - sp.trace(h).diff(x[i]) for i in range(3)])
    assert sp.simplify(div(E * sp.Matrix(x)) + div(flux) / 2) == 0
    assert (
        sp.simplify(
            div(
                (R[1:, 1:] + (R[0, 0] - sp.trace(R[1:, 1:])) * sp.eye(3) / 2)
                * sp.Matrix(x)
            )
            + div(flux) / 2
            - sp.trace(sp.hessian(u, x))
        )
        == 0
    )
    print("ADM: linear stationary Ricci flux, sign and trace verified")


def vacuum():
    t, f, r, z = coords = sp.symbols("t f r z", real=True)
    G = sp.Matrix([[1 + r**2 + z, r * z + z**2], [r * z + z**2, -2 + z - r**2]])
    g = sp.diag(G, -(r + z * z + 1) * sp.eye(2))
    # General orbit Gram matrix with a conformal quotient. No vacuum simplifications.
    Q = sp.zeros(2)
    for x in (r, z):
        H = G.diff(x)
        Q += H.diff(x) + sp.trace(G.inv() * H) * H / 2 - H * G.inv() * H
    R = ricci(g, coords, lambda i, j: i < 2 and j < 2)[:2, :2]
    assert (2 * (r + z * z + 1) * R - Q).applyfunc(sp.cancel).is_zero_matrix
    # Differentiate the null identity along one base coordinate.
    s = sp.Symbol("s")
    w = sp.Function("w")(s)
    b = sp.Function("b")(s)
    c = sp.Function("c")(s)
    P = sp.Matrix([[-2 * b * w + c * w * w, b - c * w], [b - c * w, c]])
    k = sp.Matrix([1, w])
    assert (k.T * P * k)[0].expand() == 0
    Q = P.diff(s, 2) + b.diff(s) * P.diff(s) / b - P.diff(s) * P.inv() * P.diff(s)
    expected = -b * w.diff(s, 2) - b.diff(s) * w.diff(s) + c * w.diff(s) ** 2
    assert sp.cancel((k.T * Q * k)[0] / 2 - expected) == 0
    print("two Killing fields: quotient Ricci identity and both null roots")


def recurrence():
    # Adapted null coordinates for the nonexpanding congruence.
    u, v, x, y = coords = sp.symbols("u v x y", real=True)
    H = sp.Function("H")(v, x, y)
    p = sp.Function("P")(v, x, y)
    q = sp.Function("Q")(v, x, y)
    g = sp.Matrix(
        [[H, 1, p, q], [1, 0, 0, 0], [p, 0, -1 - x * x, 0], [q, 0, 0, -1 - y * y]]
    )
    R = ricci(g, coords, lambda i, j: i == 1)
    assert R[1, 1] == 0
    for i, F in enumerate([p, q]):
        assert (R[1, i + 2] - F.diff(v, 2) / 2).expand() == 0
    error = sp.expand(R[1, 0].diff(v) - H.diff(v, 3) / 2)
    for deriv in error.atoms(sp.Derivative):
        if deriv.expr in {p, q} and deriv.variables.count(v) >= 2:
            error = error.xreplace({deriv: sp.S.Zero})
    assert sp.cancel(error) == 0
    print("null chart: Ric(v,a)=W''/2, derivative of Ric(v,u)=H'''/2 after W''=0")


if __name__ == "__main__":
    pp()
    complex_mode()
    komar()
    vacuum()
    recurrence()
