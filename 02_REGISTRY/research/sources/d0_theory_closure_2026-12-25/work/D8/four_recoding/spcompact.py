"""Finite characteristic certificate for the rank-one alternative. No sign or floating comparisons."""

from sympy import Poly, expand, gcd, primerange, symbols

p, c, r, t = symbols("p c r t")


def try_pair(c0, r0, ell):
    # Simultaneous exact embedding of c in real quadratic or rational, sqrt(3) in quadratic.
    def inv(v):
        return pow(int(v), -1, ell)

    a = (p + 1) * inv(2)
    b = (p - 1) * inv(2)
    x = (p + c0) * r0 * inv(2 * c0)
    y = (p - c0) * r0 * inv(2 * c0)
    A = (a - x) * inv(2)
    B = (b + y) * inv(2)

    def check(f, g, h, sub, var):
        n = a * a * h - 2 * a * b * g + b * b * f + (a * y - b * x) ** 2 * inv(4)
        J = (f - h) * inv(2)
        Q = (
            (8 * c0 * J + (4 * c0 - 2 * (c0 - 1)) * p) ** 2
            - 4 * (n * (11 * c0 * c0 + 14 * c0 + 3) + (c0 - 1) ** 2 * p * p)
            + 36 * n * (1 + c0) ** 2
        )

        def P(v):
            return Poly(expand(v).subs(sub), var, modulus=ell)

        constraint = P(g * (g * g - f * h))
        # Degree 6 or 3 means infinity over the reduction is impossible.
        if constraint.degree() != (6 if var == p else 3):
            return False
        L = gcd(constraint, P(Q))
        return L.degree() == 0

    f, h = -A * A, -B * B
    g = (f + h + 1) * inv(2)
    if not check(f, g, h, {}, p):
        return False
    pc = c0 * (r0 - 1) * inv(c0 - r0) % ell
    # A=0 (B=0 interchanges 1,2 and 3,4)
    return check(-1 + 2 * t - h, t, h, {p: pc}, t)


if __name__ == "__main__":
    for poly in [2 * c - 1, 2 * c + 1, 4 * c * c + 2 * c - 1, 4 * c * c - 2 * c - 1]:
        ok = False
        for ell in primerange(11, 160):
            rs = [k for k in range(1, ell) if (k * k - 3) % ell == 0]
            if not rs:
                continue
            cs = [k for k in range(1, ell) if int(poly.subs(c, k)) % ell == 0]
            for r0 in rs:
                for c0 in cs:
                    if (r0 - c0) % ell and try_pair(c0, r0, ell):
                        print(poly, ell, c0, r0)
                        ok = True
                        break
                if ok:
                    break
            if ok:
                break
        assert ok
