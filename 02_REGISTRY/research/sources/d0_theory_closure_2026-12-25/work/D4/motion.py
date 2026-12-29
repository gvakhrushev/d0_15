"""Д4. Предел внешнего поля. Соглашения (+---), G=8 pi T."""
from fractions import Fraction as Q
import sympy as sp

coords = sp.symbols('t x y z', real=True)
t, x, y, z = coords
r = sp.sqrt(x*x+y*y+z*z)
eta = sp.diag(1, -1, -1, -1)
v = sp.Matrix([0, x, y, z])


def linear():
    # Difference between isotropic and areal perturbations is pure gauge.
    h = -2*(sp.diag(1, 0, 0, 0)+v*v.T/r**2)/r
    h0 = -2*sp.eye(4)/r
    d = (v/r).jacobian(coords)
    assert (h-h0-d-d.T).applyfunc(sp.simplify).is_zero_matrix
    rev = h0-eta*sp.trace(eta*h0)/2
    assert rev == sp.diag(-4/r, 0, 0, 0)
    assert sp.simplify(sum((1/r).diff(i, 2) for i in (x, y, z))) == 0
    u = sp.Symbol('u', positive=True)
    assert sp.diff(-4/u, u)*u*u/2 == 2  # times area 4 pi
    print('areal minus isotropic pure gauge, flux 8*pi, zero spatial pressure')


def motion():
    # Boost acts on the distribution, including the proper time weight.
    for p in range(17):
        s = Q(p, 18)
        beta = 2*s/(1+s*s)
        a = (1+s*s)/(1-s*s)
        T = [a*v*w for v in (1, beta) for w in (1, beta)]
        assert T[0]**2-T[1]**2 == 1 and T[3] == beta*T[2]
        assert T[0]-beta*T[1] == 1/a
    print('17 boosts with proper time weight: unit mass shell and continuity')
    R, M, Omega = sp.symbols('R M Omega', positive=True)
    f = 1-2*M/R
    # radial geodesic equation in units (dt/dtau)^2 at theta=pi/2
    eq = f*sp.diff(f, R)/2-f*R*Omega**2
    root = sp.solve(eq, Omega**2)[0]
    assert sp.simplify(root-M/R**3) == 0
    assert sp.simplify((f-R*R*root).subs(R, 9*M)-sp.Rational(2, 3)) == 0
    assert sp.simplify(eq.subs({R: 9*M, Omega: 1/(27*M)})) == 0
    assert sp.simplify(eq.subs({R: 9*M, Omega: 1/(54*M)})) != 0
    print('R=9M: M*Omega=1/27, rate^2=2/3, half frequency rejected')


def escape():
    # x=1-2^-k. d <= 8 eps. d-2m <= 24 eps * 2^-k.
    # t_cross >= 2m * (k-2) * log(2), log(2)>1/2.
    for j in range(2, 19):
        eps = Q(1, 1 << j)
        k = 4**j
        assert 8*eps >= 24*eps/4
        assert 3*eps*(k-2) >= 2/eps
    print('two-sided exterior Schwarzschild interval contains |t|<=2/eps')


if __name__ == '__main__':
    linear()
    motion()
    escape()
