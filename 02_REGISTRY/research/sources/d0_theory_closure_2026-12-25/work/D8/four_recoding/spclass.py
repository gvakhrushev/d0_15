from sympy import cancel, expand, factor, resultant, sqrt, symbols

T, r, b, U, C, D, F, s, v, h, t = symbols("T r b U C D F s v h t")
h0 = 12 * b * b * r * v * v / (3 * b * b * r * r * s - 4 * v * v)
D = cancel(h0**2 / (2 * b * r * v))
C0 = -(
    36 * b**4 * r**2 * v**2
    + 3 * b**2 * h0**2 * r**2 * s
    + 24 * b**2 * h0 * r * v**2
    + 4 * h0**2 * v**2
) / (12 * b**2 * r**2 * v**2)
C1 = C0 - D * r / 3
beta = -6 * b**2 * r * v / (3 * b**2 * r**2 * s - 4 * v**2)
eta0 = 6 * b * (-(t - r / 3) * v + b * r * s) / (3 * b**2 * r**2 * s - 4 * v**2)
eq = expand((1 - t * t) * beta / 4 + t)
JY = -b * r / 4
JX = cancel((eq.diff(t).subs(t, 0) - JY * eta0.subs(t, 0)) / eta0.diff(t))
P1 = cancel(eq.subs(t, 0) - JX * eta0.subs(t, 0))
P2 = cancel(C1 + (b + 2) ** 2 + 4 * b * JX * D / (r * ((b - 1) ** 2 + 3)))
K = -(4 * s - r * r / 3 + 1) / 4
w, R = symbols("w R")


def norm(Z):
    X = factor(cancel(Z.subs(v, b * K)))
    return factor(X.as_numer_denom()[0].subs(r, sqrt(R)))


Q1, Q2 = [norm(p) for p in [P1, P2]]
if __name__ == "__main__":
    print("JX", factor(JX.subs(v, b * K)))
    print("eta", factor(eta0.subs(v, b * K)))
    print("P", Q1, Q2)
    print("R1", factor(resultant(Q1, Q2, s)))
