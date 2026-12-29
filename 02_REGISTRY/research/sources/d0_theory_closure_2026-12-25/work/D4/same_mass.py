"""D4. Direct spherical transport for a dilute copy at the same ADM mass."""
from fractions import Fraction as F
from itertools import product
import sympy as sp


def zero(z):
    assert sp.cancel(z) == 0, z


def transport():
    r, A, B, f, b, u_t = sp.symbols('r A B f b U', positive=True)
    p, s, p_r, s_r, phi = sp.symbols('p s p_r s_r phi')
    p2, s2 = sp.symbols('p2 s2')
    energy = p*p+s*s+p2*p2+s2*s2
    cross = p*s+p2*s2
    A_r = (1-A)/r-sp.Rational(3, 2)*r*A*energy
    A_t = -3*r*A*B*cross
    B_r = B*(1-A)/(r*A)
    p_t = B_r*s+B*s_r+2*B*s/r
    s_t = B_r*p+B*p_r
    hr = p+s+r*(p_r+s_r)+s
    ht = B*p+r*(p_t+s_t)
    D = b*(ht/B-hr)/2
    G = (b/A-b)/(2*r)
    zero(D-G*r*(p+s))
    # Outgoing derivative at constant u.  The gradient of u is U(dt-dr/B),
    # so (d_r+1/B d_t) log U = B_t / B^2.
    br = b*B_r/B
    Ar = A_r+A_t/B
    zero(br-(b/A-b)/r)
    zero(br/b-Ar/A-sp.Rational(3, 2)*r*((p+s)**2+(p2+s2)**2))
    zero((1-A-r*Ar)/2-sp.Rational(3, 4)*A*r*r*((p+s)**2+(p2+s2)**2))
    # Identity for the cross component and the incoming operator.
    du, dr = sp.symbols('du dr')
    dt = du/u_t+dr/B
    zero((B**2*dt**2-dr**2)/A-B/(A*u_t)*(B/u_t*du**2+2*du*dr))
    # Differentiate D H=G J in the radial direction at constant u.
    Hr, J = sp.symbols('H_r J')
    gr, gb = sp.symbols('G_r G')
    commuted = gb*Hr+gr*J+gb*(Hr-J/r)
    zero(commuted-(2*gb*Hr+(gr-gb/r)*J))
    # Lapse gradient in polar time, and the norm of the radial second form.
    N = B/sp.sqrt(A)
    zero(B_r/B-A_r/(2*A)-(1-A)/(2*r*A)-sp.Rational(3, 4)*r*energy)
    zero(-A_t/(2*A*N)-sp.Rational(3, 2)*r*sp.sqrt(A)*cross)
    # Radial power integrals used in the estimates.
    a = sp.Symbol('a', positive=True)
    w = a+2*r
    for antiderivative, derivative in [
        (r**2/(2*a*w**2), r/w**3),
        (r**3/(3*a*w**3), r**2/w**4),
        (r*(a+r)/(a**2*w**2), 1/w**3),
    ]:
        zero(sp.diff(antiderivative, r)-derivative)
    print('both fields: flux, null transport and its derivative, lapse, integrals OK')


def bounds():
    E = F(1, 2**10)
    for k in (4, 8, 12, 20, 40):
        l = k+32
        d = F(1, 2**l)
        # Small Cauchy data after measuring lengths in units of 2**(2*l).
        assert d*d < F(1, 4)
        assert 17**3*d*d/32 <= E*E and 16*F(17, 8)**3*d*d <= E*E
        assert d/2*17**3 <= E/4
        # pi norm <=1/4, pi' norm <=2**(k-2), |A'_0|<=d^2.
        grad = d*(2*(F(1, 4)+8*2**(k-2))+4*d*d)
        assert grad < 2**(k+3)*d
        assert 2*grad+2*d**3 <= 2**(k+5)*d
        assert 2**(k+5)*d*17**3 <= E/4
        # The control of (f-b) in two different exponent ranges.
        assert 1+F(3,2)/24 < 2 and 1/(1-2*E**2) < 2
        assert E/4+33*E**3 < E/2
        assert F(3,2)*25*E**2/2+16*d*d < 35*E**2
        assert (1-35*E**2)/2 > F(1, 3)
        assert 6*20*E**2 < 1
        # One raw normal reading in the common clock, no floating point.
        j = (3*l+1+11)//12
        M = 4**(6*j)
        raw = M//2**(3*l+1)
        assert raw*2**(3*l+1) == M
        print('k', k, 'dilation exponent', 2*l, 'j', j, 'dilute center integer', raw)
    # Compare both amplitudes and both quadratic terms independently.
    for l, z, v in product((3, 44), (F(1, 2), F(3, 4)), (F(1, 8), F(1, 4))):
        L = 2**(2*l)
        for y in (z, v):
            assert (y/2**(3*l))**2*L**3 == y*y
            assert (y/L)**2*L**3 == L*y*y  # length rescaling is different
    print('strict estimates, affine completeness, both interior numerators OK')


if __name__ == '__main__':
    transport()
    bounds()
    print('D4 equal ADM and dispersion OK')
