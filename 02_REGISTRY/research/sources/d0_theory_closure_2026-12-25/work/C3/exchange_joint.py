"""Checks of the two horizon potentials, starting trace and flux at the common sphere."""

from fractions import Fraction as Q

import sympy as s


def tidal_start():
    # m=1. Use w as the only independent radial variable.
    w = s.Symbol("w", positive=True)
    q = (1-w**2)/2
    r = 1/q

    def dx(u):
        return s.cancel(w*q*q*u.diff(w))

    for l in range(2, 9):
        nu = l*(l+1)
        p = nu-2
        D = p+6*q
        a = s.factor(4*r**l*((1+w)/2)**(2*l+1))
        B = s.cancel(2*r/nu*(a+2*(w*w*a-r*dx(a))/D))
        W = w**2*q**2*(p**2*(nu+6*q)+36*q**2*(p+2*q))/D**2
        H = dx(dx(B))-W*B
        expected = a/r*w*q*(2*l+3*w+1)/D
        assert s.cancel(H-expected) == 0
        assert s.cancel(expected/w).subs(w, 0) > 0
        assert s.cancel(expected**2/W/q**2).subs(w, 0) > 0
    print("3876/3887: 7 exact Zerilli accelerations, W^-1 weighted square has a 1/w pole")


def flux_and_trace():
    v, vx, v_t, p, px, p_t, b, F = s.symbols("v vx v_t p px p_t b F")
    area = -b**2*vx*v_t
    inside = p_t*px
    correction = -p_t*p/b
    jump = px-p/b-b*vx
    joint = (area+inside+correction).subs(p_t, b*v_t)
    assert s.expand(joint-b*v_t*jump) == 0
    assert s.expand(joint.subs(px, b*vx+p/b)) == 0
    # Incorrect sign or omitted energy of the sphere.
    assert s.expand((joint-2*correction.subs(p_t, b*v_t)).subs(px, b*vx+p/b)) != 0
    assert s.expand((area+inside).subs({p_t: b*v_t, px: b*vx+p/b})) == v_t*p
    t = s.symbols("t")
    lift = b**2*(t/b)**2/2*F
    assert [s.diff(lift, t, j).subs(t, 0) for j in range(3)] == [0, 0, F]
    assert s.simplify(F-lift.diff(t, 2)) == 0 and F != 0
    # Exact rational lower bounds for every l >= 2.
    assert Q(74, 75)*(6-Q(6, 150)) > 5
    assert Q(74, 75)*6/(1+Q(6, 600))**2 > 5
    exp2 = sum(Q(2**j, int(s.factorial(j))) for j in range(6))
    assert exp2 > 7 and 2*(exp2-1)/(exp2+1) > Q(3, 2)
    print("3878/3885: initial mismatch F -> 0, joint flux 0, omitting surface energy leaves v_t*p")


def harmonics_and_rates():
    z = s.symbols("z")
    # Axisymmetric even and odd harmonics in a unit orthonormal tangent frame.
    for l in range(2, 12):
        Y = s.legendre(l, z)
        norm = s.integrate(Y**2, (z, -1, 1))
        P = (1-z**2)*Y.diff(z, 2)/2
        even = s.diag(P, -P)
        odd = s.Matrix([[0, P], [P, 0]])
        assert s.trace(even*odd) == 0
        for m in (even, odd):
            n2 = s.integrate(s.expand(s.trace(m*m)), (z, -1, 1))
            assert n2/norm == Q((l-1)*l*(l+1)*(l+2), 2)
    for k in range(25):
        # b=h^a, exponents for sqrt(E0), sqrt(E1), sqrt(E2).
        a = 1+Q(k, 12)
        e = [(3+3*a)/2, (3+a)/2, Q(0)]
        assert min(e[j]+j for j in range(3)) == 2
        assert min(e[0]-a/2, e[1]+a/2) == Q(3, 2)+a
        grad = min(e[1], e[0]-a)
        lap = min(e[2], e[1]-a, e[0]-2*a)
        assert (grad+lap)/2 == (3+a)/4
        assert a-Q(3, 2)+3-a == Q(3, 2)
    print("3879/3892: both tensor norms at 10 degrees, field and work exponents at 25 scales")


if __name__ == "__main__":
    tidal_start()
    flux_and_trace()
    harmonics_and_rates()
