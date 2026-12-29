import singres as L
from singres import B, D, U0, alpha, j, mb, n, sub, u
from sympy import Poly, degree, expand, factor, factor_list, rem, resultant, symbols

c, R, t = symbols("c R t")
A = 2 * c**2 + 12 * c + 18 - R * (c * c + 4 * c + 5)
B0 = 20 * c**2 + 48 * c - 4 - R * (7 * c**2 + 16 * c + 1)
F = 92 * c**2 + 24 * c - 4 - R * (27 * c**2 + 14 * c + 3)
P = (
    368 * c**4
    + 2304 * c**3
    + 3872 * c**2
    + 768 * c
    - 144
    - (300 * c**4 + 1392 * c**3 + 1992 * c**2 + 496 * c + 108) * R
    + (49 * c**4 + 224 * c**3 + 270 * c**2 + 32 * c + 1) * R * R
)
AL = 3 * (4 - R) + 2 * (1 + c) ** 2 * (2 - R)

T = mb(B)[1, 1] * mb(B - L.P * D * U0)[1, 1] + (2 * j * n) * alpha.subs(sub) * u * (13 * u - 5)
Z = factor(T.subs(j, 2 / (n * (4 - R))).subs(u, (1 + c) / 2)).as_numer_denom()[0]
if __name__ == "__main__":
    print("P derivation", factor(P * (4 - R)), factor(P))
    print("Z", Z)
    assert expand(P * (4 - R) - 8 * A * F + R * B0**2) == 0
    for G in [P.subs(c, -c), Z, Z.subs(c, -c), AL, AL.subs(c, -c)]:
        f0 = factor(resultant(P, G, R))
        print(f0)
        for z, k in factor_list(f0)[1]:
            w = factor(z.subs(c, (t + 1 / t) / 2)).as_numer_denom()[0]
            print([(degree(a, t), Poly(a, t).monic().is_cyclotomic) for a, d in factor_list(w)[1]])

            for poly0, d0 in factor_list(w)[1]:
                if Poly(poly0, t).monic().is_cyclotomic:
                    assert rem(1 - t**4, poly0, t) == 0
