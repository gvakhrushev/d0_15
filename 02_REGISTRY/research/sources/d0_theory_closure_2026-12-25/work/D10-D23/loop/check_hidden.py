"""Д18. Подстановка в 48 петель по одной мерке, до второго порядка."""
import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import factorial, isqrt
from pathlib import Path

import sympy as s

owner = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18")
for root in Path(__file__).resolve().parents:
    if (root / owner / "check_gr_execution.py").is_file():
        sys.path.insert(0, str(root / owner))
        break
import check_gr_execution as recorder  # noqa: E402

I = range(4)
indices = (-1, 0, 1)
eye = s.eye(4)
e = [eye[:, j] for j in I]
eta = s.diag(0, 0, -1, -1)
eta[0, 1] = eta[1, 0] = 1
H = s.diag(1, -1, 0, 0)
b, dp, dd = s.symbols("b b1 b2")
E = s.diag(1, 1, b, b)
Ep = s.diag(0, 0, dp, dp)
de, dy, dk, d2, d3 = tests = s.symbols("de dy dk d2 d3")


def panel(name):
    return dict(zip(indices, s.symbols(f"{name}m {name}0 {name}p")))


V, Y, F = map(panel, "VYF")
a = dict(zip((-1, 0), s.symbols("am ap")))


def link(r, x, y, sign):
    # K = h L + h² M, sign included. Variation D in original K.
    M, D = s.zeros(4), s.zeros(4)
    if r == 0:
        L = sign * a[min(x, y)] * H
    elif r == 1:
        L = s.zeros(4)
        if x == 0:
            D = sign * dk * H
    else:
        N = e[r] * e[0].T + e[1] * e[r].T
        L = sign * (dp + b * V[x]) * N
        M = sign * x * (dd + dp * V[x]) * N
        if x == 0:
            D = -sign * b * (d2 if r == 2 else d3) * N.T
    return L, M, D


def loop(i, j, si, sj, start):
    # Through h², writing R = I + h A + h² B and dR = P + h Q + h² Z.
    x = start
    A, B, P, Q, Z = [s.zeros(4) for _ in range(5)]
    shift, first, second = [s.zeros(4, 1) for _ in range(3)]
    for r, sign in ((i, si), (j, sj), (i, -si), (j, -sj)):
        y = x + sign * int(r == 0)
        L, M, D = link(r, x, y, sign)
        C = M + L * L / 2
        d1 = (D * L + L * D) / 2
        d2_ = (D * M + M * D) / 2 + (D * L * L + L * D * L + L * L * D) / 4
        old = (x, A, P, Q)
        Z = Z + Q * L + P * C + B * D + A * d1 + d2_
        Q = Q + P * L + A * D + d1
        P = P + D
        B = B + A * L + C
        A = A + L
        x = y
        for w, R1, R0d, R1d in (old, (x, A, P, Q)):
            v = E[:, r]
            f = w * Ep[:, r] + (F[w] - F[start]) * v
            dv = de * e[0] if w == 0 and r == 1 else s.zeros(4, 1)
            shift += sign * (R1 * v + f) / 2
            first += sign * (R0d * v + dv) / 2
            second += sign * (R1d * v + R0d * f + R1 * dv + (F[w] - F[start]) * dv) / 2
    assert x == start
    y0 = 4 * Y[start] * e[1]
    dy0 = dy * e[0] if start == 0 else s.zeros(4, 1)
    R = -de * e[0] * e[1].T if start == 0 else s.zeros(4)
    U, V2 = A * eta, B * eta + shift * y0.T
    G = Q * eta + first * y0.T + R * U + U * R.T
    J = Z * eta + second * y0.T + shift * dy0.T + R * V2 + V2 * R.T
    m = 2 - int(i >= 2) - int(j >= 2)
    W = P * eta
    h0 = b**m * (W[i, j] - W[j, i])
    h1 = b**m * (G[i, j] - G[j, i])
    h2 = b**m * (J[i, j] - J[j, i])
    if m:
        h1 += start * m * dp * b**(m - 1) * (W[i, j] - W[j, i])
        h2 += start**2 * m * dd * b**(m - 1) * (W[i, j] - W[j, i]) / 2
        if m == 2:
            h2 += start**2 * dp**2 * (W[i, j] - W[j, i])
        h2 += start * m * dp * b**(m - 1) * (G[i, j] - G[j, i])
    return tuple(s.expand(z * si * sj / 32) for z in (h0, h1, h2))


def sums():
    pieces = {}
    for i, j in permutations(I, 2):
        for si, sj in product((-1, 1), repeat=2):
            total = [s.S.Zero] * 3
            for start in set((0, -si * int(i == 0) - sj * int(j == 0))):
                for n, term in enumerate(loop(i, j, si, sj, start)):
                    total[n] += term
            pieces[i, j, si, sj] = total
    assert len(pieces) == 48
    for (i, j, si, sj), total in pieces.items():
        rev = pieces[j, i, sj, si]
        assert all(s.expand(x - y) == 0 for x, y in zip(total, rev))
    out = [s.expand(sum(pair[r] for pair in pieces.values())) for r in (0, 1, 2)]
    assert out.pop(0) == 0
    return [s.Matrix([v.coeff(t) for t in tests]) / b**2 for v in out]


def zero(x):
    assert s.expand(x) == 0, s.factor(x)


def check():
    J, K = sums()
    am, ap = a[-1], a[0]
    W = (am + ap) / 2
    expected = [(V[1] - V[-1] - Y[1] + Y[-1]) / 2, 0,
                V[0] - (Y[-1] + Y[1]) / 2] + [(V[0] + W - 2 * Y[0]) / 2] * 2
    for x, y in zip(J, expected):
        zero(x - y)
    zero(4 * K[1] - V[-1] - V[1] - W + 3 * (F[1] - F[-1]) / 2)
    alpha = dp / b
    r = dd/b + 2*V[0]*Y[0] + 2*alpha*Y[0]
    k1 = s.S.Zero
    for j, aj in ((-1, am), (1, ap)):
        f = F[j] - F[0]
        r += (j*f*(2*Y[0] + Y[j]) - 2*V[j]*Y[0] + (Y[j] - V[j])*aj
              + alpha*(V[j] - 2*Y[j] - aj)) / 2
        k1 += Y[j]*(f + j*(aj - 4*alpha)) / 4
    zero(K[0] - r)
    zero(K[2] - k1)
    for term in K[3:]:
        zero(term - (am - ap)*(am + ap - 2*alpha)/8)
    print("48 loops per measure, 24 reversals, no h^-2 term")
    print("A01, y0, K1, K2, K3: signed h^-1 coefficients and y0 at h^0 exact")

    # t is epsilon, h is held independent until both expansion steps are done.
    t, z = s.symbols("t z")
    y, d1, d2y, d3y = s.symbols("y y1 y2 y3")
    data = {Y[0]: y, V[0]: y + t**2 * d2y / 2, F[0]: 0}
    for i in (-1, 1):
        data[Y[i]] = y + i*t*d1 + t**2*d2y/2 + i*t**3*d3y/6
        data[V[i]] = y + i*t*d1 + t**2*d2y + 2*i*t**3*d3y/3
        data[a[(i-1)//2]] = y + i*t*d1/2 - t**2*d2y/2 - 7*i*t**3*d3y/24
        data[F[i]] = i*y + t*d1/2 + i*t**2*d2y/2 + 5*t**3*d3y/24
    edge1 = t * d1 * (3*y - 4*alpha)/2 + t**3 * ((3*y - 8*alpha)*d3y + 6*d2y*d1)/24
    edge2 = -t * d1 * (y - alpha)/4 + t**3 * (7*(y - alpha)*d3y + 6*d2y*d1)/48
    rep = 3*y**2 + dd / b + t**2 * (y*d2y + d1**2 + alpha*d2y) / 2
    for expr, expected in zip(K, [rep, 0, edge1, edge2, edge2]):
        tmp = s.expand(expr.subs(data) - expected)
        for r in range(4):
            zero(tmp.coeff(t, r))
    print("Coefficients at h^0 through epsilon^3: all five rows exact")

    low = lambda p, n: s.series(p, z, 0, n).removeO().expand()
    cm = s.cosh(z/2)
    ch = s.cosh(z)
    long = low((2 - ch) / cm, 11)
    zero(low(long * cm + ch - 2, 12))
    zero(low(long * s.exp(z/2) - (1 + z/2 - z**2/2 - 7*z**3/24), 4))
    zero(low((s.exp(z) - 1) * (1/z + z/3)
             - (1 + z/2 + z**2/2 + 5*z**3/24), 4))
    zero(low(2*ch**2 + 2 - ch - 3*s.sinh(z)*(1/z + z/3), 4))
    zero(low(cm*(1 - z**2/8) - 1, 4))
    zero(low(s.sinh(z)*(ch-1)*(1-5*z**2/12) - (z**3/2 - z**5/12), 7))
    # Only fast differentiation here. The b'/b term varies on the slow scale.
    updated = rep - t**2*((3*y - 4*alpha)*d2y + 3*d1**2)/2
    zero(updated - (3*y**2 + dd/b + t**2*(-y*d2y - d1**2 + 5*alpha*d2y/2)))
    q0, q2 = s.symbols("q q2")
    zero(3*q0 - t**2*q2/2 - 6*(q0/2 - t**2*q2/12))
    print("Midpoint, primitive, angular correction and hidden third derivative exact")

    # m_i are second moments of two even, disjoint unit bumps.
    r0, r2, m1, m2 = s.symbols("r0 r2 m1 m2")
    c1 = (r0*m2 - r2) / (m2 - m1)
    c2 = (r0*m1 - r2) / (m2 - m1)
    assert s.cancel(c1 - c2 - r0) == s.cancel(c1*m1 - c2*m2 - r2) == 0
    print("Compact transition: zeroth and second moments vanish, first by parity")


def nearest(x):
    return (2*x.numerator + x.denominator) // (2*x.denominator)


def trial(r, center, correct=True, edges=True):
    # Linear part of a sign transition. These are local jets, not new data
    # at successive releases. Both signs of all 74 physical slots are paid.
    assert r in (4, 6)
    n = 2**(7*r)
    m, t = n**6, n**12*isqrt(n)
    h, eps = Q(1, n), Q(1, 2**r)
    c = Q(1, 32)
    rho = 3*c*c/2
    x, z = s.symbols("x z")
    U0 = -3*c*c*(x**5/60 - x**3/6)/2
    U = U0 - 5*eps**2*U0.diff(x, 2)/12
    if not correct:
        U = s.S.Zero
    mid = s.series((2-s.cosh(z))/s.cosh(z/2), z, 0, 6).removeO()
    J = [Q(mid.coeff(z, j)) for j in (0, 2, 4)]

    def slow(u):
        assert abs(u) <= 4*h/eps
        b0 = sum((-rho)**j*u**(2*j)/factorial(2*j) for j in range(6))
        b1 = sum((-rho)**j*u**(2*j-1)/factorial(2*j-1) for j in range(1, 6))
        return b0, b1

    @lru_cache(None)
    def sample(t):
        return tuple(Q(U.diff(x, j).subs(x, t)) for j in (0, 2, 4))

    @lru_cache(None)
    def read(pos):
        j = center + pos[0]//2
        u = h*j
        v, vm = eps*j, eps*(j+Q(1, 2))
        b0, b1 = slow(u)
        bm, dbm = slow(u+h/2)
        data = [0]*74
        data[0:2] = m, m//2
        data[4:6] = -m, m//2
        data[10] = data[15] = nearest(m*b0)
        for k, sign in enumerate((1, -1)):
            slope = sign*c/2
            y = c/2 + slope*v
            ym = c/2 + slope*vm
            Y = y + eps**4*sample(v)[0]
            phi = c*u/2 + h*slope*(v**2/(2*eps) + eps/3)
            assert abs(phi) <= 4*h/eps
            scalar = sum(phi**d/factorial(d) for d in range(12))
            data[64+k] = nearest(m*scalar)
            data[66+4*k] = data[67+4*k] = nearest(2*m*Y)
            V = y + eps**4*(sample(v-eps)[0]+sample(v+eps)[0])/2
            a = ym + eps**4*sum(eps**(2*i)*J[i]*sample(vm)[i] for i in range(3))
            if edges:
                V -= h*eps*slope*(3*y-4*b1/b0)/2
                a += h*eps*slope*(4*ym-5*dbm/bm)/2
            lo = 16 + 24*k
            data[lo] = nearest(-m*h*a)
            for i in (2, 3):
                p = lo + 6*i + i-1
                data[p] = nearest(m*h*(b1+b0*V)/2)
                data[p+2] = -data[p]
        assert all(type(v) is int and abs(v)+1 < 8*m for v in data)
        return tuple(data)

    rows = recorder.issued_differences(n, read, recorder.late_marker_table(), widths=(m, t))
    gain = 32*(2*t)**4//n**8
    slots = 16*192*3*(16*t)**3*(n//16)**4
    assert Q(slots, gain) == Q(9, 8*isqrt(n))
    assert len(rows) == 74 and all(len(row) == 2 for row in rows)
    flags = [{j for j, row in enumerate(rows) if 8*isqrt(n)*abs(row[i]) > 9*gain}
             for i in (0, 1)]
    return flags, max(Q(isqrt(n)*abs(r), gain) for row in rows for r in row)


if __name__ == "__main__":
    check()
    for r in (4, 6):
        flags, ratio = trial(r, 2**(r-1))
        assert flags == [set(), set()] and ratio < Q(1, 100000)
        print(f"n=2^{7*r}, x=1/2: 148 sides below sqrt(h)/100000")
    assert trial(6, 0, correct=False)[0] == [{1, 5}, {1, 5}]
    assert trial(6, 0, edges=False)[0] == [{22, 46}, {22, 46}]
    print("n=2^42, x=0: both signs reject 1,5 without U and 22,46 without edge corrections")
