"""Д18. Конечные тождества для DISSIPATION_RU.md. Python 3 + SymPy."""
import sympy as s

from check_hidden import F, V, Y, a, b, dd, sums, zero


def rows():
    # Raw independent rows assembled from the 48 signed loops.
    J, K = sums()
    am, ap = a[-1], a[0]
    zero(J[0] - (V[1] - Y[1] - V[-1] + Y[-1])/2)
    zero(J[1])
    zero(J[2] - V[0] + (Y[1] + Y[-1])/2)
    for slot in (3, 4):
        zero(2*J[slot] - V[0] - (am+ap)/2 + 2*Y[0])
    zero(4*K[1] - V[1] - V[-1] - (am+ap)/2 + 3*(F[1]-F[-1])/2)

    # Neither individual edge nor half-step amplitudes are assumed smooth.
    y, p, q = s.symbols("y p q")
    table = {**{x: y for x in Y.values()}, **{x: y for x in V.values()},
             F[0]: 0, F[1]: y+p, F[-1]: -y+p, am: y+q, ap: y-q}
    zero(K[0].subs(table) - 3*y**2 - dd/b)
    print("48 loops, five raw slots. Independent alternating edge parts cancel in R.")


def differences():
    t = s.Symbol("T", nonzero=True)
    C = (t + 1/t)/2
    D = (t - 1/t)/2
    M = (1 + 1/t)/2
    B = (2*C**2 - C + 2)/3
    zero(B - 1 - (t**2 + t**-2 - t - 1/t)/6)
    assert sum(abs(s.expand(B-1).coeff(t, j)) for j in (-2, -1, 1, 2)) == s.Rational(2, 3)
    zero(D*(C-1) - (t-1)**3*(t+1)/(4*t**2))
    assert M.subs(t, -1) == D.subs(t, -1) == 0
    assert (2-C).subs(t, -1) == 3
    print("Y equation: off-diagonal mass 2/3. Triple root at 1. Checker coefficient 3.")

    p, q, u, v, alpha, h = s.symbols("p q u v alpha h")
    # M_1=I. The two factors below are M_0 and the incoming inverse up to h^2.
    def trace(p, u):
        r = (1+h*u/2)/(1-h*u/2)
        return (1+h*p)*(r+1/r+2*(1+h*alpha))

    pair = trace(p, u) + trace(q, v).subs(h, -h) - 8
    zero(pair.subs(h, 0))
    zero(pair.diff(h).subs(h, 0) - 4*(p-q))
    print("Trace of the word 01 and its opposite: first coefficient 4(p_i-p_{i-1}).")


def dissipation():
    q, d, z, dz, ddz, dddz = s.symbols("q d z z1 z2 z3")
    E = q*dz*ddz + 2*z**3 - 6*d**2*z
    derivative = E.diff(z)*dz + E.diff(dz)*ddz + E.diff(ddz)*dddz
    zero(derivative - q*ddz**2 - dz*(q*dddz+6*(z**2-d**2)))
    for sign in (-1, 1):
        zero(E.subs({z: sign*d, dz: 0, ddz: 0}) + 4*sign*d**3)
    print("E' = q(z'')^2. With q>0 the end states have E(+d)=-4d^3 and E(-d)=4d^3.")


if __name__ == "__main__":
    rows()
    differences()
    dissipation()
