"""C3 (3268)–(3320). Exact checks of coefficients and powers, no GR evolution."""
from fractions import Fraction as Q

import sympy as sp


def check_initial_velocity():
    # Scalar component, variable stationary coefficients, nonzero mixed term.
    # At time zero the exact velocity field F has L F = -N.
    t, r = sp.symbols("t r")
    a, f, g, n = (sp.Function(name)(r) for name in "afgn")
    d = sp.diff
    a00 = 2 + r**2

    def L(u):
        return (a00*d(u, t, 2) + 2*r*d(u, r, t) - (r+1)*d(u, r, 2)
                + (r+2)*d(u, t) - 3*d(u, r) + (r-1)*u)

    w = f + t*g
    acc = (-n - L(w).subs(t, 0))/a00
    isolated = -L(a*w).subs(t, 0)/a00
    defect = sp.expand(a00*(a*acc-isolated))
    comm = (L(a*w)-a*L(w)).subs(t, 0).expand()
    assert sp.simplify(defect - (comm-a*n)) == 0
    assert sp.simplify(defect + a*n) != 0
    assert sp.simplify(defect + comm-a*n) != 0
    print("3286: initial defect = commutator - a*N; two false cancellations rejected")


def check_phase():
    t, r, u, b, z = sp.symbols("t r u b z")
    Qpath = lambda time, radius: 1+time**2*radius+time*radius**2
    cut = lambda radius: (radius-b)**3
    phi = -sp.integrate(cut(u)*Qpath(t-r+u, u), (u, b, r))/2
    q = cut(r)*Qpath(t, r)
    assert sp.expand(phi.subs(r, b)) == 0
    assert sp.expand(2*(sp.diff(phi, t)+sp.diff(phi, r))+q) == 0
    assert sp.expand(2*(sp.diff(phi, t)-sp.diff(phi, r))+q) != 0
    # Check the principal cancellation directly with a perturbed inverse metric.
    grad = sp.Matrix([1+z*sp.diff(phi, t), -1+z*sp.diff(phi, r)])
    perturb = sp.Matrix([[q+2*t-r, t], [t, r]])
    coeff = (grad.T*(sp.diag(1, -1)+z*perturb)*grad)[0].expand()
    assert coeff.coeff(z, 0) == coeff.coeff(z, 1) == 0
    assert coeff.coeff(z, 2) != 0
    print("3292: outgoing phase, radial time-dependent test, first variation = 0")


def check_powers():
    D, b, c, s = Q(1, 1000), Q(1, 500), Q(19, 20), Q(1, 250)
    cost = max([Q(3, 2)*b+l*(b+s) for l in range(3)] +
               [b/2+l*(b+s)+(j-1)*s for j in range(1, 4)
                for l in range(3) if l+j <= 3])
    assert cost == Q(3, 200)
    weak = cost+max(D-Q(1, 2), D-Q(1, 2)+4*(1-c),
                    2*D-Q(1, 2), D-(1-c)/2, -Q(1, 4))
    err = D+b/2-s
    assert (weak, err) == (Q(-9, 1000), Q(-1, 500))
    interior = Q(-3, 2000)
    assert max(weak, err)+Q(1, 4000) < interior
    assert max(D+3*(c-1), D-1, 2*D-Q(1, 6), -3+3*c/2, -c/2) < interior
    powers = [-c/2, -Q(1, 2), 2*D-Q(1, 2), -(1-c)/2,
              D-3+2*c, D-c, D+3*(c-1), D-b, interior, interior+2-3*c]
    assert max(powers) == -D
    print(f"3274–3302: test={cost} weak={weak} smoothing={err} sum={max(powers)}")
    for R in (Q(7, 10), Q(9, 10)):
        assert 2-3*R <= -Q(1, 10) and 2-2*R <= Q(3, 5)
        S = Q(13, 20)
        assert S < R and 16*S+2-18*R <= -Q(1, 5)
        assert D+Q(3, 5)-S == Q(-49, 1000)
        assert (R-1)/2 <= -Q(1, 20)
    # ell = Lambda^(-3/2), rho = Lambda^(-3/4).
    assert [Q(3, 2)-x/2 for x in [Q(8, 5), Q(6, 5)]] == [Q(7, 10), Q(9, 10)]
    assert 2*Q(3, 2)-3*Q(3, 4) == Q(3, 4)
    print("3304: worst high remainder exponent=-1/5; H^2/R^3 at fixed T=+3/4")


def check_annulus():
    # Direct shell integration in y of the flat test u(T,y)=F(T/ell-r)/r,
    # r = a*|y|/ell. The angular integral is 4*pi at every r.
    s, y, q, a, ell = sp.symbols("s y q a ell", positive=True)
    F = (1-s*s)**5
    norm = sp.integrate(sp.diff(F, s)**2, (s, -1, 1))
    full = sp.integrate(F**2, (s, -1, 1))
    assert norm > 0
    # Differentiate at fixed T before substituting s=T/ell-r.
    t = sp.Symbol("T")
    r = a*y/ell
    accel = F.subs(s, t/ell-r)/r

    def energy(var):
        derivative = sp.diff(accel, var).subs(t, ell*(s+r)).simplify()
        temporal = sp.integrate(sp.expand(derivative**2), (s, -1, 1))*ell
        ann = sp.integrate(sp.cancel(temporal*y**2), (y, q, 12*q))
        return sp.factor(q**2/ell*4*sp.pi*ann/q**3)

    spatial, time = energy(y), energy(t)
    leading = 11*4*sp.pi*norm
    finite = 4*sp.pi*full*ell**2/(a*q)**2*Q(11, 12)
    assert sp.simplify(spatial-leading-finite) == 0
    assert sp.simplify(a**2*time-leading) == 0
    assert sp.simplify(time-leading) != 0
    print("3320: flat outgoing shell, C_ann*space/(4*pi*norm) =",
          sp.simplify(spatial/(4*sp.pi*norm)))
    print("3320: C_ann*time/(4*pi*norm) =", sp.simplify(time/(4*sp.pi*norm)))


if __name__ == "__main__":
    check_initial_velocity()
    check_phase()
    check_powers()
    check_annulus()
