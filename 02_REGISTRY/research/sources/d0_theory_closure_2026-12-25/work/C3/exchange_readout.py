"""C3. Tests for (2587)–(2611). Coefficient checks, not vacuum evolution."""

from fractions import Fraction as Q
from itertools import product
import sympy as s


def shift():
    x = s.symbols("x y z")
    ids = range(3)
    g = s.Matrix([[2, 1, -1], [1, 4, 0], [-1, 0, 3]])
    # Arbitrary first spatial derivatives of the metric at one point.
    dg = [s.Matrix(3, 3, lambda i, j: s.Symbol(f"d{k}{min(i,j)}{max(i,j)}"))
          for k in ids]
    N = s.Symbol("N")
    d = s.Matrix(x)
    dd = s.Matrix(3, 3, lambda i, j: s.Symbol(f"N{min(i,j)}{max(i,j)}"))
    A = g.inv()
    a = N*A*d
    J = s.Matrix.hstack(*[d[k]*A*d+N*A*dd[:, k]-A*dg[k]*a for k in ids])
    Lie = J.T*g+g*J+sum((a[k]*dg[k] for k in ids), s.zeros(3))

    def gamma_d(i, j):
        return sum((A*d)[k]*(dg[i][k, j]+dg[j][k, i]-dg[k][i, j])/2 for k in ids)

    Hess = dd-s.Matrix(3, 3, gamma_d)
    assert (g*a-N*d).applyfunc(s.expand) == s.zeros(3, 1)
    assert (Lie/2-d*d.T-N*Hess).applyfunc(s.expand) == s.zeros(3)
    assert (Lie/2-N*Hess).applyfunc(s.expand) != s.zeros(3)
    print("clock map. Shift and all nine metric jet identities verified")


def tides():
    # Compare an independent 3D Ricci formula and the harmonic nodal mean.
    p, sig, r, q = s.symbols("psi sigma r psi_r", positive=True)
    rho = sig/p**5
    H = s.diag(-2*s.pi*sig-2*q/r, q/r, q/r)
    C = s.diag(4*q*q, -2*q*q, -2*q*q)
    I = s.eye(3)
    smooth = -2*(H+H.trace()*I)/p+C/p**2
    k = -2*smooth+8*s.pi*rho*p**4*I
    mean = -2*(H+2*s.pi*sig*I/3)/p**5+C/p**6
    assert s.simplify(mean.trace()) == 0
    assert (mean+4*s.pi*rho*I/3+k/(2*p**4)).applyfunc(s.simplify) == s.zeros(3)
    assert s.simplify((mean+k/(2*p**4)).trace()) == -4*s.pi*rho
    M = r*p**2*(1-(1+2*r*q/p)**2)/2
    assert s.simplify(k[1, 1]/(2*p**4)+M/(r*p*p)**3) == 0
    print("Weyl mean trace 0, missing trace without flux = -4*pi*rho.",
          "Radial acceleration residual 0")


def monopole():
    # Round sphere in normal axes, with a trace-free tidal perturbation.
    # Test the exact nonlinear flux and its first correction.
    h, d, m, v, z = s.symbols("h d m v z", positive=True)
    R = s.Symbol("R", positive=True)
    f = 1+h**3*m/(2*R)+v*R**2*(3*z*z-1)
    potential = s.diff(f**8, R).subs(R, h*d)
    # -1/(16*pi) times the azimuthal integral.
    flux = -d*d*h*h*s.integrate(
        s.series(potential, h, 0, 4).removeO().expand(), (z, -1, 1))/8
    poly = s.expand(flux)
    assert poly.coeff(h, 3) == m and poly.coeff(h, 4) == 0
    assert poly.coeff(h, 5) != 0
    assert s.simplify(poly.coeff(h, 5).subs(v, 0)-7*m*m/(2*d)) == 0
    print("nonlinear flux expansion. h^3 =", poly.coeff(h, 3),
          "h^4 = 0, h^5 =", poly.coeff(h, 5))


def scalings():
    # Convert ell-scale derivatives in (1992) using 3 spatial dimensions.
    e = [Q(1, 2), Q(3, 2), Q(5, 2), Q(3), Q(3)]
    cost = [3*(Q(3, 2)-j)+2*p for j, p in enumerate(e)]
    assert cost == [Q(x, 2) for x in (11, 9, 7, 3, -3)]
    for j in range(3):
        assert cost[j+1]+3 > cost[j]
    assert cost[4]+3 == cost[3]
    loss, D = Q(1, 200), Q(2, 1000)
    for k, m in product(range(1, 101), range(1, 28)):
        eps = Q(k, 400000)
        assert D+2*eps < loss and 8*eps < loss
        assert 1-2*eps-2*loss > 0
        h = Q(1, 2**m)
        assert (h**7/h**3) == h**4
        assert h**3/h**2*h**4 == h**5
    # Worst Morrey exponent using the split at the lattice spacing.
    print("L2 powers", *(str(x) for x in cost), "Morrey gain", Q(1, 100)-loss)


if __name__ == "__main__":
    shift()
    tides()
    monopole()
    scalings()
