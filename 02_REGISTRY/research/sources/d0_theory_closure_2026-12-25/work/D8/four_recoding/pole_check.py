"""Exact replay for FOUR_POLE_RU.md. Run in this directory. No generated inputs."""

import null2 as eq
import null_eq
import null_fast as dif
import cpole
from sympy import (
    Matrix,
    Poly,
    Rational,
    S,
    cancel,
    degree,
    discriminant,
    expand,
    factor,
    factor_list,
    gcd,
    resultant,
    solve,
    sqrt,
    symbols,
)
from itertools import combinations


def xx(x):
    return x.as_numer_denom()[0]


# Equal cosines, full compatibility projection of the two first variations.
R, J = symbols("R J")
r, p, x, y, c = eq.r, eq.p, eq.x, eq.y, eq.c
lins = []
for i in range(5):
    f = factor(eq.poly.expand().coeff(x, i).subs(y, 1)).as_numer_denom()[0]
    f = factor(f.subs({p: 1, null_eq.e: J / r})).as_numer_denom()[0]
    k = Poly(f, r).terms()[-1][0][0]
    lins.append(factor(expand(f / r**k).subs(r * r, R)))
assert factor(lins[0] / ((2 * c - 1) * (2 * R - 1) * (c + 1) ** 3)).is_number
assert factor(lins[1].subs(R, S.Half) / ((c + 1) ** 2 * (c**2 + 3))).is_number
lin = [factor(v.subs(c, S.Half)) for v in lins]
assert degree(lin[1], R) == 2
assert gcd(lin[1], gcd(resultant(lin[2], lin[3], J), resultant(lin[2], lin[4], J))) == 1
print("Equal cosines excluded, exact", flush=True)
# Unequal cosines, derive all coefficients directly, no text snapshots.
L, g, n, t, z, h, k = symbols("L g n t z h k")
q0, q1, q2 = dif.qs
f = [
    factor(
        (q / p)
        .as_numer_denom()[0]
        .subs({p**4: (4 * z * z - 4 * k) / L**2, g: h / L, n: z / L})
        .expand()
        .subs({r**2: R})
    )
    for q in (q1, q2)
]
for ff, expected in zip(f, [-4 * h**2 - 8 * h - 3 * k + 4 * z + 20, 6 * h**2 + 18 * h + k - 30]):
    ratio = factor(ff.subs({R: Rational(3, 4), L: -6}) / expected)
    assert ratio.is_number and ratio.is_finite and ratio != 0, ratio
assert (
    factor(
        q0
        / (
            L
            * p
            * (4 * r**2 - 3)
            * (L * (4 * r**2 * (r**2 - 1) ** 2 - 1) + 8 * r**4 * (2 * r**2 - 1))
            / (4 * r * (2 * r**2 - 1) ** 2)
        )
    )
    == 1
)
assert factor(f[1].subs(R, Rational(3, 4)) / (L * (h - 9) - 6 * h * h - 12 * h - 24 - k)).is_number
b0 = 1 - 2 * R
lstar = 8 * R**2 * b0 / (4 * R * (1 - R) ** 2 - 1)
H0 = -2 * z - (3 - 4 * R) * L / (2 * R - 1)
F = [factor(g.subs({h: H0}).subs(L, lstar)) for g in f]
Q = cancel((F[0] - 3 * R * F[1]).as_numer_denom()[0] / (32 * R * (2 * R - 1) ** 2))
assert degree(Q, z) == 2
dsc = factor(discriminant(Q, z))
assert all(
    a < 0 for a in Poly(factor(dsc.subs(R, R / (9 * (1 + R)))).as_numer_denom()[0], R).all_coeffs()
)
print("Unequal cosines, slope and unique orientation, exact", flush=True)
V = [0, Rational(1, 2), -Rational(1, 2)] + [i * (sqrt(5) + j) / 4 for j in (1, -1) for i in (1, -1)]
B = 4 * R * (1 - R) ** 2 - 1
fr = [cancel(v.subs({L: lstar, h: t / B}) / (2 * R - 1) ** 2).as_numer_denom()[0] for v in f]
fs = factor_list(resultant(fr[0], fr[1], t))[1]
assert len(fs) == 3 and set(v for v, n in fs if not v.has(z, k)) == {R, R - 1}
RR = [v for v, n in fs if v.has(z, k)][0]
assert degree(RR, R) == 14


def signK(v):
    v = expand(v)
    a, b = map(Rational, (v.coeff(sqrt(5), 0), v.coeff(sqrt(5))))
    assert expand(a + b * sqrt(5) - v) == 0
    if a * b >= 0:
        return (a + b) > 0
    return a > 0 if a * a > 5 * b * b else b > 0


def bn(p, lo=Rational(0), hi=Rational(1), depth=0):
    q = Poly(p, R, extension=sqrt(5))
    lc = Poly(
        sum(a * (lo + hi * R) ** n * (1 + R) ** (q.degree() - n) for (n,), a in q.terms()),
        R,
        extension=sqrt(5),
    )
    sg = {bool(signK(v)) for (n,), v in lc.terms()}
    assert sg and depth <= 10
    if len(sg) == 1:
        return True
    assert expand(p.subs(R, (lo + hi) / 2)) != 0
    return bn(p, lo, (lo + hi) / 2, depth + 1) and bn(p, (lo + hi) / 2, hi, depth + 1)


for i, j in combinations(V, 2):
    val = Poly(
        RR.subs({z: 1 + (i + j) / S(2), k: (1 + i) * (1 + j)}), R, extension=sqrt(5)
    ).as_expr()
    assert bn(val)
print(
    "Every one of 21 possible cosine pairs excluded by exact signs on rational subintervals",
    flush=True,
)


def singular_F():
    a = cpole
    sol = solve(a.Ls, [a.A, a.B], dict=True)[0]
    m, n = a.U, a.V
    u = [m, n]
    sp = Matrix([m, n, a.P * m + a.T * n, 0])
    zz = Matrix([a.pi[0], a.pi[1], 1, 0])
    expr = sum(a.mix(zz, h) / u[h] for h in range(2))
    expr += sum(
        a.pi[i]
        / (u[i] * u[j])
        * (-a.M[i, j] * (a.I0 * sp)[j] - u[j] - a.G[i, j] * u[i] + int(i == j) * u[i])
        for i in range(2)
        for j in range(2)
    )
    full = Poly(factor((expr * m**2 * n**2).subs(sol)), m, n)
    assert factor(4 * full.coeff_monomial(m**3) + a.H * (a.P + 2)) == 0
    assert factor(4 * full.coeff_monomial(n**3) + a.H * (a.T + 2)) == 0
    assert (
        factor(
            (expr * m**2 * n**2).subs(sol).subs(a.H, 0) + m * n * (m + n) * a.Z * (a.c - a.d) / 4
        )
        == 0
    )


singular_F()
print("Non-null pole with singular complement, exact")
