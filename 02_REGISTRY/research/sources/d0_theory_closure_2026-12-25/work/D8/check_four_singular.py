"""Exact pole identities in FOUR_TORUS_RU.md §§6–7. Run python3 -B check_four_singular.py, SymPy.
No input files, external libraries except SymPy, caches or expected witness files.
"""

import sympy as sy
from sympy import Matrix as Mat, diag, factor as fac, Rational as QQ, symbols

a, b, x, y, f, g, h, c, d, u, v, D, E, F, A, B, nu, t = symbols(
    "a b x y f g h c d u v D E F A B nu t"
)
p, r, S, J, L, X, Y, beta, N, h1, h2 = symbols("p r S J L X Y beta N h1 h2")
k = 1 + c
G = Mat(
    [
        [-1, 1, (a + x) / 2, (b + y) / 2],
        [1, -1, (a - x) / 2, (b - y) / 2],
        [(a + x) / 2, (a - x) / 2, f, g],
        [(b + y) / 2, (b - y) / 2, g, h],
    ]
)
H = G.inv().applyfunc(fac)
axes = sy.eye(4).columnspace()
i, j, s3, s4 = axes
w = s3 - s4
s = s3 + s4
ds = u * i + v * j + D * s3
Z = u * i - v * j
C = diag(-1, -1, c, d)
dC = diag(0, 0, E, F)
plane = G[:2, :2]


def wedge(x, y):
    return x * y.T - y * x.T


def regular(z):
    return [(z, G * C - C * G)] + [
        (axes[ell], (1 - C[ell, ell]) / 2 * wedge(z[ell] * s - s.dot(z) * axes[ell], G * axes[ell]))
        for ell in (2, 3)
    ]


def mixed(index, al, z, y0=None, items=None):
    h0 = axes[index]
    a0 = al[index]
    if y0 is None:
        y0 = C * z
    if items is None:
        items = regular(z)
    return y0.dot(a0 * G * h0 + al) + sum(
        -a0 * h0.dot(U * m) + m.dot(U * H * al) + 2 * h0.dot(G * m) * h0.dot(U * H * al)
        for m, U in items
    )


def diff(z):
    return fac(mixed(0, s, z) - mixed(1, s, z))


def reg(z, Y):
    fz, fy = regular(z), regular(Y)
    val = (
        3 * (C * z).dot(G * C * Y)
        - sum((C * z).dot(U * m) for m, U in fy)
        - sum((C * Y).dot(U * m) for m, U in fz)
    )
    return val + sum(
        (U * m).dot(H * T * n)
        - (U * n).dot(H * T * m)
        - m.dot(G * n) * (U.T * H * T * H).trace() / 2
        for m, U in fz
        for n, T in fy
    )


def pole():
    M = Mat([[u - B / u, v], [-u, -v - B / v]])
    o = A * s - B * (i / u + j / v)
    return -o.dot(H * o) + sum(
        G[ell, m] * (M[ell, ell] * M[m, m] + 2 * M[ell, m] * M[m, ell])
        + M[ell, ell] * M[m, ell]
        + M[m, m] * M[ell, m]
        for ell in (0, 1)
        for m in (0, 1)
    )


def cross(z, z2, b2):
    # In all calls s.z=0. Derivative of R=s.z is b2.
    rem = [(z, G * dC - dC * G), (z2, G * C - C * G)]
    for ell in (2, 3):
        coeff = (1 - C[ell, ell]) / 2
        dcoeff = -dC[ell, ell] / 2 - coeff * ds[ell]
        U = (dcoeff * z[ell] + coeff * z2[ell]) * s + coeff * (z[ell] * ds - b2 * axes[ell])
        rem.append((axes[ell], wedge(U, G * axes[ell])))

    def mid(ell, al):
        return mixed(ell, al, z) + (-1) ** ell * mixed(ell, s, z, dC * z + C * z2, rem)

    return mid(0, A * s + ds - B * i / u) + mid(1, -ds - B * j / v)


def pieces():
    return [
        fac(q)
        for q in (
            pole(),
            cross(Z, A * u * i + (B - u * u + v * v) * s4, B),
            cross(w, -D * s4, 0),
            reg(Z, Z),
            reg(Z, w),
            reg(w, w),
        )
    ]


def total(data, sub):
    ell, m, n, o, p0, q = [fac(x0.subs(sub)) for x0 in data]
    return ell + 2 * m + o + 2 * nu * (n + p0) + nu**2 * q


def affirm(q, name):
    assert fac(q) == 0, (name, fac(q))


def null(data):
    sub = {a: 1, b: 1, d: c}
    T = total(data, sub)
    affirm(T.diff(A) - 2 * B * (u + v) / (u * v), "null,A")
    T = fac(T.subs({A: 0, B: 0}))
    rr = (x - y) / 2
    n0 = f + h - 2 * g + rr**2
    affirm(T.subs(nu, 0) + (u + v) ** 2 * ((c + 3) ** 2 * n0 + k**2 * rr**2) / n0, "null,const")
    affirm(
        T.diff(nu).subs(nu, 0)
        - (u + v) * rr * ((5 * c**2 + 12 * c - 1) * n0 + 2 * k**2 * rr**2) / n0,
        "null,mixed",
    )
    print("singular pole, null q, two second order coefficients", flush=True)


def regular_reduced(data):
    step = {a: (p + 1) / 2, b: (p - 1) / 2, d: c}
    affirm(diff(w).subs(step) * G.det().subs(step) - c * (x + y) + p * (x - y), "L")
    sub = {
        **step,
        x: r * (p + c) / (2 * c),
        y: r * (p - c) / (2 * c),
        f: L + S / 4 + J,
        h: L + S / 4 - J,
        g: L - S / 4,
        E: F - (1 - c * c) * D / c,
    }
    T = total(data, sub)
    T = T.subs(B, beta * u * v).subs({u: (X + Y) / 2, v: (X - Y) / 2})
    quad = fac(T.diff(A, 2) / 2)
    lin = fac(T.diff(A).subs(A, 0))
    det = fac(G.det().subs(sub))
    affirm(quad + 1 / det, "A")
    affirm(det - (L - J * p + S * p * p / 4 + p * p * r * r * (c - 1) ** 2 / (16 * c * c)), "det")
    lambda0 = fac((N - det.subs(L, 0)) / det.diff(L))
    T = T.subs(A, 0) - lin**2 / (4 * quad)

    def convert(q):
        return fac(fac(q).subs({L: lambda0, D: c * (h1 * X + h2 * Y) / (c - 1)}))

    Q0 = convert(T.diff(nu, 2) / 2)
    U0 = convert(T.diff(nu).subs({nu: 0, beta: 0}) / 2)
    D0 = convert(T.diff(beta, 2) / 2)
    V0 = convert(T.diff(beta).diff(nu) / 2)
    R0 = convert(T.diff(beta).subs({nu: 0, beta: 0}) / 2)
    C0 = convert(T.subs({nu: 0, beta: 0}))
    a0 = 4 * S + r**2
    affirm(
        16 * N * Q0
        - (8 * c * J - 4 * c * S * p - (c - 1) * p * (r * r - 1)) ** 2
        - 4 * S * (N * k * (11 * c + 3) + (c - 1) ** 2 * p * p),
        "Q0",
    )
    affirm(D0 - ((a0 * X + 2 * r * Y) * X - 3 * Y**2) / 4, "D0")
    affirm(V0 + k * ((a0 + r**2 + 1) * X - 3 * r * Y) / 4, "V0")
    affirm(R0 - k * X * (r * X - 3 * Y) / 2, "R0")
    assert not (Q0.free_symbols & {X, Y, F})
    affirm(U0.diff(F) - r * p / (c * N), "common angle derivative")
    U0 = fac(U0 - F * r * p / (c * N))
    E0, F0 = fac(U0.diff(X)), fac(U0.diff(Y))
    affirm(U0 - X * E0 - Y * F0, "U")
    d0 = h1 * k * (p * p - 1) / N - (c + 3) ** 2
    e0 = (p * p - 1) * (2 * k * h2 + (c - 1) * r) / (2 * N)
    affirm(C0 - X * (X * d0 + Y * e0), "C0")
    print("singular pole, q<0, all six second order coefficients", flush=True)
    return Q0, E0, F0, d0, e0


def rem(q):
    return (
        sy.Poly(q.expand(), r, domain="EX")
        .rem(sy.Poly(r**2 - 3, r, domain="EX"))
        .as_expr()
        .expand()
    )


def norm(q):
    v = rem(q)
    return sy.Poly(v.subs(r, 0) ** 2 - 3 * v.diff(r) ** 2, c).primitive()[1]


def odd(P):
    assert P.LC() % 2 == 1
    print("cyclotomic test, degree %d, leading coefficient %d" % (P.degree(), P.LC()), flush=True)


def exceptional(values):
    Q0, E0, F0, d0, e0 = values
    h0 = (1 - c) * r / (2 * k)
    vals = {h1: h0, h2: h0, S: -1, N: r * (c - 1) * (p * p - 1) / (4 * (c * c - 3))}
    affirm((d0 + 3 * k * k).subs(vals), "d")
    affirm(e0.subs(vals), "e")
    n = vals[N]
    f3 = (p + 1 - r * (p + c) / c) / 4
    f4 = (p - 1 - r * (p - c) / c) / 4
    det = L - J * p + S * p * p / 4 + p * p * r * r * (c - 1) ** 2 / (16 * c * c)
    both1 = fac(
        det.subs({L: -(f3 * f3 + f4 * f4) / 2 + QQ(1, 4), J: (f4 * f4 - f3 * f3) / 2, S: -1}) - n
    )
    assert rem(both1.as_numer_denom()[0] + 2 * r * (p * p - 1) * (c * c + 2 * c - 5)) == 0
    print("contacts 1,1: det factor", fac(rem(both1.as_numer_denom()[0])), flush=True)
    qtest = fac((4 * Q0 + 9 * k * k).subs(vals))
    affirm(qtest.subs({p: 0, J: 0}) + 2 * (c - 3) * (c + 1), "both smaller contacts")
    pp = fac(c * (r - 1) / (r - c))
    affirm(f4.subs(p, pp), "p isol")
    JE = fac(det.subs({L: -f3 * f3 + QQ(1, 4) - J, S: -1}) - n)
    J1 = fac(-JE.subs(J, 0) / JE.diff(J))
    expr = fac(qtest.subs(J, J1).subs(p, pp))
    num, den = expr.as_numer_denom()
    print("denominator in 1,0 test", fac(den), flush=True)
    witness = (
        (8 * r - 15) * c**8
        + (42 - 18 * r) * c**7
        + (15 - 26 * r) * c**6
        + (54 * r - 120) * c**5
        + (54 * r + 243) * c**4
        - (6 * r + 630) * c**3
        + (549 - 126 * r) * c**2
        + (18 * r + 108) * c
        - 54 * r
    )
    assert rem(num - 4 * witness) == 0
    res = norm(num)
    odd(res)
    assert res.LC() == 11 and res.degree() == 16


def pencil():
    m, n, z, aa, gg, jj, cc, dd, ee = symbols("m n z aa gg jj cc dd ee")
    D0 = (aa + 2 * r * t - 3 * t * t) / 4
    V0 = -k * (aa + r * r + 1 - 3 * t * r) / 4
    R0 = k * (r - 3 * t) / 2
    sys = Mat(
        [
            [D0, V0, R0],
            [V0, gg, jj + cc * t],
            [R0, jj + cc * t, dd + ee * t],
            [(1 - t * t) / 4, -m - n * t, t],
        ]
    )
    pq = sy.Poly(sys[:3, :].det(), t)
    affirm(pq.nth(4) - 3 * cc**2 / 4, "cc")
    affirm(pq.nth(3).subs(cc, 0) + 3 * ee * (4 * gg + 3 * k * k * r * r) / 16, "gg")
    expr = sy.Poly(sys[[0, 2, 3], :].det().subs(cc, 0), t)
    affirm(expr.nth(4) + 3 * ee * (k * r + 4 * n) / 16, "quartic")
    affirm(4 * k * k * (D0 + R0**2 / (3 * k * k)) - k * k * (aa + r * r / 3), "D")
    print("pencil identities", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    pencil()
    data = pieces()
    null(data)
    exceptional(regular_reduced(data))
