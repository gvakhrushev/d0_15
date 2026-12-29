"""Д3. Независимые проверки к LINE_RU, арифметика над рациональными числами."""

from itertools import combinations
import sympy as s


def sym(a, b):
    return (a * b.T + b * a.T) / 2


def trace_flip(g, a, inverse=False):
    return a - g * s.trace(g.inv() * a) / (g.rows - 2 if inverse else 2)


def couple():
    # Local first-order amplitudes in (7), after principal null equation.
    g = s.diag(-1, 1, 1, 1)
    k = s.Matrix([1, 1, 0, 0])
    xi = g * k
    assert (xi.T * k)[0] == 0
    t = s.Matrix([1, 0, 0, 0])
    assert t.dot(k) == 1
    Pi = s.eye(4) - k * t.T
    z = s.Matrix(4, 4, range(16))
    A = Pi.T * (z + z.T) * Pi
    assert (A * k).is_zero_matrix and not A.is_zero_matrix
    assert trace_flip(g, trace_flip(g, A, True)) == A
    D = s.Matrix(s.symbols("d:4"))
    u, v = s.symbols("u v")
    p0 = s.Matrix(s.symbols("a:4"))
    p1 = s.Matrix(s.symbols("b:4"))
    p = u * p0 + v * p1
    w = -D - p
    B = 2 * sym(t, w) - w.dot(k) * t * t.T
    assert s.expand(B * k - w).is_zero_matrix
    metric = trace_flip(g, sym(xi, D + B * k + p))
    assert s.expand(metric).is_zero_matrix
    assert not s.expand(trace_flip(g, sym(xi, D + p))).is_zero_matrix
    for f in (p0, p1):
        assert s.expand((k.T * A * g.inv() * f)[0]) == 0
    print("two scalar amplitudes: cancellation; omitting correction: nonzero")


def directions(plus, minus, kind):
    assert plus + minus >= 4
    d = plus + minus
    eye = s.eye(d)
    if kind == "null":
        g = s.diag(0, 0, *([1] * (plus - 1) + [-1] * (minus - 1)))
        g[0, 1] = g[1, 0] = 1
        start = 2
    else:
        field = 1 if kind == "positive" else -1
        g = s.diag(
            field, *([1] * (plus - (field == 1)) + [-1] * (minus - (field == -1)))
        )
        start = 1
    directions = []
    for i, j in combinations(range(start, d), 2):
        if g[i, i] == g[j, j]:
            continue
        for a in (1, -1):
            for b in [0, 1] if kind == "null" else [0]:
                directions.append(eye[:, i] + a * eye[:, j] + b * eye[:, 1])
    return g, directions


def dipole(plus, minus, kind):
    g, qs = directions(plus, minus, kind)
    d = g.rows
    assert g * g == s.eye(d)
    U = s.eye(d)[:, 0]
    if not qs:
        print((plus, minus), kind, "no transverse regular nulls")
        return
    assert s.Matrix.hstack(*qs).rank() == d - 1
    # W maps transverse covectors to vectors. Its properties implement (4)-(5).
    pairs = list(combinations(range(1, d), 2))
    nv = d - 1 + len(pairs)
    eq = []
    for q in qs:
        K = g * q
        assert q.dot(U) == q.dot(K) == 0
        # W q is the following matrix applied to nv arbitrary coefficients
        w = s.zeros(d, nv)
        w[0, : d - 1] = q[1:, :].T
        for r, (i, j) in enumerate(pairs, d - 1):
            w[i, r] = q[j]
            w[j, r] = -q[i]
        assert (q.T * w).is_zero_matrix
        cov = s.Matrix.hstack(*K.T.nullspace())
        u = cov.T * U
        C = cov.T * w
        H = cov.T * g * cov
        T = U.T * g * w
        mono = u * u.T - (U.T * g * U)[0] * H / (d - 2)
        assert not mono.is_zero_matrix
        for i in range(d - 1):
            for j in range(i, d - 1):
                row = (u[i] * C[j, :] + u[j] * C[i, :]) / 2 - H[i, j] * T / (d - 2)
                if not row.is_zero_matrix:
                    eq.append(row)
    mat = s.Matrix.vstack(*eq)
    rk = mat.to_DM().rank()
    assert rk == nv
    print(
        (plus, minus),
        kind,
        "directions",
        len(qs),
        "scalar rank",
        d - 1,
        "metric rank",
        rk,
        "/",
        nv,
    )


def mass_and_front():
    m, r, R = s.symbols("m r R", positive=True)
    g = s.diag(1, -1, -1, -1)
    h = -2 * m * s.eye(4) / r
    tt = trace_flip(g, h)
    assert tt == s.diag(-4 * m / r, 0, 0, 0)
    flux = (4 * s.pi * r**2 * s.diff(tt[0, 0], r) / 2).simplify()
    assert flux == 8 * s.pi * m
    X = s.Matrix(s.symbols("x:3"))
    radial = s.sqrt(X.dot(X))
    assert s.simplify(
        s.hessian(radial, list(X)) - s.eye(3) / radial + X * X.T / radial**3
    ).is_zero_matrix
    # Retarded kernel integrated over a disk. Initial right derivative = 1.
    q = s.integrate(r / s.sqrt(R**2 - r**2), (r, 0, R))
    assert s.simplify(q - R) == 0
    print("line response", flux, "; transverse 2+1 front, disk integral", q)


if __name__ == "__main__":
    couple()
    for sign in ("positive", "negative", "null"):
        dipole(6, 3, sign)
    dipole(3, 3, "null")
    dipole(1, 3, "negative")
    dipole(1, 3, "positive")
    mass_and_front()
