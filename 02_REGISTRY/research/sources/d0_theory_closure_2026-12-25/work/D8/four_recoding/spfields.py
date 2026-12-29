"""Irreducible quartic exceptional case for q != 0, c=d."""

from spclass import Q1, Q2
from sympy import (
    Poly,
    cancel,
    degree,
    factor,
    factor_list,
    gcd,
    primerange,
    sqrt,
    subresultants,
    symbols,
)

R, s, b, r, p = symbols("R s b r p")
P, Q = cancel(Q1 / sqrt(R)), Q2
H = subresultants(P, Q, s)
h = factor_list(H[-1])[1][-1][0].subs(R, r * r)
s1, s0 = [H[-2].coeff(s, i).subs(R, r * r) for i in [1, 0]]
trops = [2 * b - 1, 2 * b - 3, 4 * b * b - 6 * b + 1, 4 * b * b - 10 * b + 5]


def test():
    assert degree(H[-2], s) == 1
    assert factor(P.subs(R, 3)) == 432 * s**2 * (-3 * b + 16 * s - 36)
    base = R**4 * (R - 3) ** 4 * b**4 * factor_list(H[-1])[1][-1][0]
    assert cancel(H[-1] / base).is_number

    for t in trops:
        print(t, "degree", degree(h, r))
        R3 = Q.subs({R: 3, s: (3 * b + 36) / 16})
        assert gcd(t, R3) == 1
        pf = False
        ff = False
        for prime in primerange(17, 300):
            for bv in range(2, prime):
                if int(t.subs(b, bv)) % prime:
                    continue
                f = Poly(h.subs(b, bv), r, modulus=prime)
                if not pf and f.degree() == 8 and f.is_irreducible:
                    print("irr", prime, bv)
                    pf = True
                if not ff:
                    for rv in range(1, prime):
                        if f.eval(rv):
                            continue
                        w = int(s1.subs({r: rv, b: bv})) % prime
                        if not w:
                            continue
                        sv = -int(s0.subs({r: rv, b: bv})) * pow(w, -1, prime) % prime
                        if small(prime, bv, rv, sv):
                            print("test", prime, bv, rv, sv)
                            ff = True
                            break
            if pf and ff:
                break
        assert pf and ff


def small(ell, j, t, s0):
    c = (j - 1) % ell

    def div(a, d):
        return int(a) * pow(int(d), -1, ell) % ell

    if (c * (c * c + 3) * (c - t) * (c + t) * (c - t * t) * (1 - j)) % ell == 0:
        return False
    S = (s0 - div(t * t, 3)) % ell
    v = -j * div(4 * S + t * t + 1, 4) % ell
    if v * (3 * j * j * t * t * s0 - 4 * v * v) % ell == 0:
        return False
    theta = div(12 * j * j * t * v * v, (3 * j * j * t * t * s0 - 4 * v * v))
    D = div(theta * theta, 2 * j * t * v)
    gamma = div(-t * (c * c + 3), 4 * D)
    A = (p + 1 - t - p * div(t, c)) * div(1, 4)
    B = (p - 1 - t + p * div(t, c)) * div(1, 4)
    a, b = (p + 1) * div(1, 2), (p - 1) * div(1, 2)
    x, y = (p + c) * div(t, 2 * c), (p - c) * div(t, 2 * c)
    N = gamma * (p * p - 1)

    def P(T):
        return Poly(T.expand(), p, modulus=ell)

    f = -A * A
    h = -B * B
    g = (f + h - S) * div(1, 2)
    pol = P(g * (g * g - f * h))
    pol1 = P(a * a * h + b * b * f - 2 * a * b * g + (a * y - b * x) ** 2 * div(1, 4) - N)
    if pol.degree() != 6 or gcd(pol, pol1).degree() > 0:
        return False
    # A or B zero. Flip the axes 1,2 and 3,4 together if necessary, or check both.
    for V in (A, B):
        pv = div(-V.subs(p, 0), V.diff(p))
        av, bv, xv, yv, nv, aa, bb = [int(z.subs(p, pv)) % ell for z in [a, b, x, y, N, A, B]]
        if pv * av * bv * nv % ell == 0:
            return False
        m = div((av * yv - bv * xv) ** 2, 4)
        if not aa:
            hh = -bb * bb
            gg = div(pv * hh + bv * bv * S + m - nv, 2 * bv)
            ff = S + 2 * gg - hh
        else:
            ff = -aa * aa
            gg = div(-pv * ff + av * av * S + m - nv, -2 * av)
            hh = S + 2 * gg - ff
        if gg * (gg * gg - ff * hh) % ell == 0:
            return False
    return True


if __name__ == "__main__":
    test()
