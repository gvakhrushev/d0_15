"""C8. Checks of the two shifts, the transverse scalar equations and the missing term."""
from itertools import combinations, product

import numpy as np
import sympy as sp

from four_planes import S, normals

J = np.array([1, 0, 1])
P = np.array([0, 1, 0])


def lattice():
    dirs = [np.array(v) for v in product((-1, 0, 1), repeat=3)
            if sum(a*a for a in v) == 2 and next((a for a in v if a), 0) == 1]
    assert len(dirs) == 6
    counts = {1: 0, 2: 0}
    X, Y = sp.symbols("X Y")
    z = sp.Symbol("z")
    field = sp.QQ.algebraic_field(sp.exp(2*sp.pi*sp.I/3))
    for j, k in combinations(dirs, 2):
        m = np.cross(j, k)
        counts[np.max(np.abs(m))] += 1
        steps = {tuple((int(v@j), int(v@k)+r)) for r in (0, 1)
                 for v in map(np.array, product(range(-3, 4), repeat=3))}
        assert set(product(range(-2, 3), repeat=2)) <= steps
        if not np.all(m):
            continue
        pol = sum(int(w)*(X**int(a)*Y**int(b)-X**(-int(a))*Y**(-int(b)))
                  for a, b, w in zip(j, k, m))
        for n in normals.values():
            if abs(n@m) < 3:
                pol *= X**int(n@j)*Y**int(n@k)-1
        # (1523) after choosing one of the two harmonics.
        for sign in S:
            root = sp.exp(sign*2*sp.pi*sp.I/3)
            p = sp.Poly(sp.expand((X**3-1)*pol.subs(Y, root)*X**12), X, domain=field)
            assert not p.is_zero
            assert sp.Poly(X**14*(X**6-1)**8, X, domain=field).rem(p).is_zero
    assert counts == {1: 12, 2: 3}
    assert sp.rem((z**4-1)**3, (z**4-1)*(z**2-1)*(z-1), z) == 0
    b = np.array([0, 1, -1])
    n1 = np.array([-1, 1, -1])
    v = np.array([-1, 1, 1])
    assert b@n1 == 2 and J@v == 0 and np.array([0, 1, 1])@v == 2
    print("15 pairs: 12 with a unit minor, 3 need two parity classes.")
    print("Zeros of all 24 polynomials (1523) on the circle are sixth roots.")


def components():
    """Read the unexpanded linear-in-t,r part of (1058) on a 12-site line."""
    rng = np.random.default_rng(1529)
    j, p = J, P
    beta = rng.normal(size=(12, 3))/7
    beta[0] = 0
    F = np.eye(3)+beta[:, :, None]*j
    u, b = beta@j, beta@p
    det = np.linalg.det(F)
    assert np.max(abs(det-1-u)) < 1.e-14 and det.min() > .3
    inv = np.linalg.inv(F)
    cof = det[:, None, None]*inv.transpose(0, 2, 1)
    t, r = np.tile(rng.normal(size=(2, 3)), (1, 4))
    for sign in S:
        def deriv(a, f):
            return (f if a == 1 else (np.roll(f, -1, 0)-np.roll(f, 1, 0))
                    / (sign*np.sqrt(3)*1j))

        def half(a, f):
            return f/4 if a == 1 else (np.roll(f, -1, 0)+2*f+np.roll(f, 1, 0))/4

        def prime(f):
            return half(0, f)-f/4

        def L(f):
            return deriv(0, f)

        phi = 2*t-1.5*r
        N = sum(deriv(i, t[:, None]*cof[:, :, i]) for i in range(3))
        g = (det*t)[:, None]*p+(L(t)-b*t)[:, None]*j
        assert np.max(abs(N-g)) < 2.e-14
        scalar = []
        for s in range(3):
            total = -deriv(s, r-2*t)
            for i in range(3):
                if i != s:
                    wedge = (half(s, deriv(i, r[:, None]*F[:, :, s]))
                             -half(i, deriv(s, r[:, None]*F[:, :, i])))
                    total = total+np.sum(inv[:, i]*wedge, axis=1)
            scalar.append(total*det)
        extra = u*prime(b*r)-b*prime(u*r)
        along = det*L(phi)+prime(b*r)-b*prime(r)
        axial = det*(phi-2*prime(r))-prime(u*r)+u*prime(r)
        reference = (along+extra)[:, None]*j+axial[:, None]*p
        assert np.max(abs(np.stack(scalar, axis=1)-reference)) < 2.e-14
        assert np.max(abs(extra)) > 1.e-4
    print("Both signs of (1529) from (1058) on 12 sites with a nonperiodic triple.")
    print("Negative control without the quadratic term, maximum error: %.8f" % np.max(abs(extra)))


def tree():
    x, t, v, L, c, B, A, V, Z = sp.symbols("x t v L c B A V Z")
    C = (1+c)/2
    mixed0 = (C-sp.Rational(1, 4))*(4*B-Z)/3-3*Z/4+Z
    mixed1 = V/2-3*V/4-(C-sp.Rational(1, 4))*(4*A-V)/3
    assert sp.simplify(mixed0-(4*C-1)*B/3-(1-C)*Z/3) == 0
    assert sp.simplify(mixed1+(4*C-1)*A/3-(C-1)*V/3) == 0

    def solve(c, L, t, v):
        s = (t+(1-c)*v)/4
        return sp.Matrix([t, 4*(t-s)/3, -t, L*t, 4*t-8*s+6*v, -2*(7+2*c)/(1-c)*L*s])

    T, R, au, bu, dv, dz = solve(c, L, t, v)
    sub = {A: au, B: bu, V: dv, Z: dz}
    assert sp.cancel(L*(2*T-(sp.Rational(5, 4)+C)*R)+mixed0.subs(sub)) == 0
    assert sp.cancel(2*T-(1+2*C)*R+mixed1.subs(sub)) == 0
    c0 = 2*x**2-1
    err = solve(c0, L, t, v)
    for d in S:
        err -= solve(d*x, -d*L/(2*x), t*(1-2*d*x)/2, v*(1+d*c0/x)/2)
    assert err[:-1, :].applyfunc(sp.cancel) == sp.zeros(5, 1)
    target = -v*(2*x-1)*(2*x+1)*(2*x**2+7)/(2*x**2)
    assert sp.cancel(2*err[-1]/L-target) == 0
    assert err.subs(v, 0).applyfunc(sp.cancel) == sp.zeros(6, 1)
    assert sp.cancel((dz/dv).subs(v, 0)+(7+2*c)*L/(4*(1-c))) == 0
    print("Corrected transfer 2*delta Z/L:", sp.factor(target))
    print("One nonzero formal solution at v=0 for every t != 0.")


def measure():
    rng = np.random.default_rng(1534)
    n = 51
    W = rng.normal(size=(n, 2))+1j*rng.normal(size=(n, 2))
    W[np.arange(n) % 3 != 1] = 0

    def spectrum(w):
        z = np.fft.fft(w, axis=0)/n
        return z[:, :, None]*z[:, None, :].conj()

    M = spectrum(W)
    assert np.max(abs(M-np.roll(M, n//3, 0))) < 3.e-14
    W[3] = (1, 1)
    M = spectrum(W)
    assert np.max(abs(M-np.roll(M, n//3, 0))) > 1.e-4
    z = sp.symbols("z")
    # Substitute z=cot(theta/2). d/dz of (7+2 cos(theta))*cot(theta/2).
    d = sp.factor(sp.diff((7+2*(z*z-1)/(z*z+1))*z, z))
    assert sp.cancel(d-(9*z**4+22*z**2+5)/(z**2+1)**2) == 0
    print("Matrix invariance including cross terms. A second residue class breaks the test.")
    print("Slope derivative in cot(theta/2), up to a nonzero constant:", d)


if __name__ == "__main__":
    lattice()
    components()
    tree()
    measure()
