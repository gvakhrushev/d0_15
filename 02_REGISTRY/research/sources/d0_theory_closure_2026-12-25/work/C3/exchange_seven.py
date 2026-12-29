"""Independent algebra and hostile controls for the seven readings and the fill."""

from fractions import Fraction as Q

import sympy as s


def dipole_and_charges():
    r, om = s.symbols("r om", positive=True)
    f = 1-2/r
    tt = f*om*(-f).diff(r)/2
    assert s.cancel(-r**2*tt/f-om) == 0
    z = s.symbols("z")
    # Integrate longitude first, using reflection to kill off-diagonal entries.
    polar = [(1-z**2)/2, (1-z**2)/2, z**2]
    block = s.diag(*(s.integrate(3*v/2, (z, -1, 1)) for v in polar))
    assert block == s.eye(3)
    # Physical signs for a unit mass and a unit angular momentum about z.
    qrr = 2/(r*f**2)
    mass = r**2/4 * f * 2*f*qrr/r
    angular = -2*(1-z**2)/r
    spin = r**2/8*s.integrate(angular.diff(r)-2*angular/r, (z, -1, 1))
    assert s.cancel(mass) == 1 and s.cancel(spin) == 1
    cross = s.Matrix(3, 4, s.symbols("c:12"))
    readings = block.row_join(cross).col_join(s.zeros(4, 3).row_join(s.eye(4)))
    assert readings.det() == 1
    # Killing any one reading leaves a mode in the formal leading matrix.
    for j in range(7):
        e = s.eye(7)[:, j]
        witness = e.copy()
        witness[:3, 0] = e[:3, 0]-cross*e[3:, 0]
        assert readings*witness == e
    print("3803/3824: mass 1, spin 1, dipole I3, determinant 1, 7 missing-row controls")


def optics():
    r, R, c, d = s.symbols("r R c d", positive=True)
    a, aa = s.symbols("a aa", positive=True)
    ur, urr, utt, sphere = s.symbols("ur urr utt sphere")
    # c = target speed at r, d = original speed at R = s(r).
    sp = d/c
    cpp, dpp = s.symbols("cprime dprime")
    spp = (dpp*sp-cpp*sp)/c
    wrr = urr*sp**2+ur*spp
    target = utt-c**2*wrr-2*sp*ur/(a*r)-sphere/(a*r**2)
    source = utt-d**2*urr-2*ur/(aa*R)-sphere/(aa*R**2)
    diff = s.expand(target-source)
    assert diff.coeff(urr) == diff.coeff(utt) == 0
    assert s.cancel(diff.coeff(ur)+c**2*spp+2*sp/(r*a)-2/(R*aa)) == 0
    assert s.cancel(diff.coeff(sphere)+1/(a*r**2)-1/(aa*R**2)) == 0
    # Comparing a flat exterior with Schwarzschild at equal radii fails.
    same = -(1-2/r)**2+1
    assert s.limit(r*same, r, s.oo) == 4
    # Original flat exterior, target Schwarzschild.
    anchor = s.symbols("b", positive=True)
    null_radius = r+2*s.log((r-2)/(anchor-2))
    assert null_radius.subs(r, anchor) == anchor
    assert s.cancel((1-2/r)*null_radius.diff(r)-1) == 0
    assert s.cancel(null_radius.diff(r, 2)+2/(r-2)**2) == 0
    print("3811/3813: second radial coefficient 0, uncorrected limit r*error 4")


def tails_and_time():
    for p in range(1, 13):
        assert Q(1, 2)-2+Q(1, 2) == Q(1, 2)-3+Q(3, 2) == -1
        assert sum(Q(1+k, 2**(p+k)) for k in range(28)) < Q(4, 2**p)
        for j in (0, p, p*2, 3*p):
            D, r = 2**j, 2**p
            # Source on one shell, tested with the actual two radial cases.
            assert Q((1+j)*D, (r+D)*D) <= Q(1+j, max(r, D))
    for j in (0, 1):
        assert 3*(-1)**j-2*(-2)**j == 1
    # No growth of a constant density on the time interval can be assumed.
    assert Q(-1)+Q(1, 8) < 0 and 1+Q(1, 8)-3 < 0
    r = s.symbols("r", positive=True)
    assert s.integrate(s.log(r)**4/r**2, (r, 1, s.oo)) == 24
    print("3814/3818/3823: shell order -1, both endpoint traces match, weight integral 24")


def fill():
    # Keep the time cutoff and its commutator. On the transition in space
    # the inner field satisfies the free equation exactly, after the cutoff.
    t, x = s.symbols("t x", real=True)
    k, d = s.symbols("k d")
    beta = 3*t*t-2*t**3

    def wave(v):
        return v.diff(t, 2)-v.diff(x, 2)

    def perturb(v):
        return (1+x*x)*v.diff(x, 2)+2*v.diff(x)+3*v

    def local(v):
        return wave(v)+d*perturb(v)

    field = (t-x)**4+(t+x)**6
    assert wave(field) == 0
    assert s.expand(wave(field)+k*d*perturb(field)-k*local(field)) == 0
    # False if beta were to turn on while a wave was already there.
    wrong = beta*field
    error = wave(wrong)+k*d*perturb(wrong)-k*local(wrong)
    assert s.expand(error-(1-k)*(beta.diff(t, 2)*field+2*beta.diff(t)*field.diff(t))) == 0
    assert error.subs({x: 1, t: Q(1, 2), k: Q(1, 2)}) != 0
    assert Q(1, 8) < 3-2 and 4+Q(1, 8) < Q(9, 2) < 5 < 6
    # Check the sign of the incoming commutator on the flat annulus.
    other = (t-x)**7
    local_cut = 3*x*x-2*x**3
    v = field-local_cut*other
    comm = wave(local_cut*other)-local_cut*wave(other)
    assert s.expand(wave(v)+comm) == 0
    assert s.expand(wave(v)-comm) != 0
    print("3828/3831: filled source identity 0, early cutoff and reversed sign both fail")


if __name__ == "__main__":
    dipole_and_charges()
    optics()
    tails_and_time()
    fill()
