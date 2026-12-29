"""Independent checks for the collar transformation (3627)-(3657)."""

from fractions import Fraction as Q
from itertools import product

import sympy as s


def charges():
    # Use z = cos(theta) instead of polar angle. Work at a general point.
    r, z, phi, t = s.symbols("r z phi t", positive=True)
    m, a = s.symbols("m a")
    x = r, z, phi
    idx = range(3)
    N, L = s.sqrt(1-2/r), 1-z*z
    g = s.diag(1/N**2, r*r/L, r*r*L)
    inv = g.inv()
    gamma = {(i, j, k): s.factor(sum(
        inv[i, l]*(g[l, j].diff(x[k])+g[l, k].diff(x[j])-g[j, k].diff(x[l]))/2
        for l in idx)) for i, j, k in product(idx, repeat=3)}

    def lie(v):
        return s.Matrix(3, 3, lambda i, j: sum(
            v[k]*g[i, j].diff(x[k])+g[k, j]*v[k].diff(x[i])+g[i, k]*v[k].diff(x[j])
            for k in idx))

    def momentum(k):
        tr = (inv*k).trace()
        return s.Matrix([sum(inv[i, i]*(k[i, j].diff(x[i]) - sum(
            gamma[l, i, i]*k[l, j]+gamma[l, i, j]*k[i, l] for l in idx))
            for i in idx)-tr.diff(x[j]) for j in idx])

    def P(q):
        dn = s.Matrix([N.diff(u) for u in x])
        return N*momentum(q)+(inv*q).trace()*dn-q*inv*dn

    def mass(q):
        return s.simplify(N*P(q)[0]*r**2/4)

    def spin(q, w):
        k = (lie(inv*w)-q.diff(t))/(2*N)
        return s.integrate(s.factor(k[0, 2]*N*r**2/4), (z, -1, 1))

    dr = r**2-2*m*r+a**2
    sg = r**2+a**2*z*z
    kerr = s.diag(sg/dr, sg/L, (r**2+a**2+2*m*a**2*r*L/sg)*L)
    shift = s.Matrix([0, 0, -2*m*a*r*L/sg])
    out = []
    for p in (m, a):
        q, w = [obj.diff(p).subs({a: 0, m: 1}) for obj in (kerr, shift)]
        out.append([mass(q), spin(q, w)])
    assert out == [[1, 0], [0, 1]]
    # Time-dependent radial and axial relabelling; retain the shift in k.
    v = s.Matrix([t**3/r+t*r, 0, t**2*r**3])
    q, w = lie(v), g*v.diff(t)
    assert mass(q) == 0 and spin(q, w) == 0
    assert spin(q, s.zeros(3, 1)) != 0
    print("3631/3634: Kerr variations give identity, pure coordinate change gives zero, omitting shift fails")
    fields = s.symbols("k0:6")
    k = s.Matrix([[fields[0], fields[1], fields[2]], [fields[1], fields[3], fields[4]],
                  [fields[2], fields[4], fields[5]]])
    k = k.applyfunc(lambda u: s.Function(str(u))(*x))
    assert (P(-2*N*k)+2*N**2*momentum(k)).applyfunc(s.factor) == s.zeros(3, 1)
    odd = lie(s.Matrix([0, 0, s.Function("F")(r)]))
    assert odd[0, 2] == r**2*L*s.Function("F")(r).diff(r)
    assert len([c for c in odd if c != 0]) == 2
    print("3636/3637: mass current cancels for 6 arbitrary functions, axial spatial mode is a Lie derivative")


def causal():
    # Polynomial kernel on [1,2], used only to test moments and boundary signs.
    t, u = s.symbols("t u")
    bump = (u-1)**3*(2-u)**3
    mu = s.factor(bump*(1-54*(u-s.Rational(3, 2)))/s.integrate(bump, (u, 1, 2)))
    d = s.Matrix([[0, 3], [-2, 1]])
    K = mu*s.eye(2)-mu.diff(u)*d
    assert s.integrate(mu, (u, 1, 2)) == 1 and s.integrate(u*mu, (u, 1, 2)) == 0

    def conv(f, a, hi):
        return (f*a.subs(t, t-u)).applyfunc(lambda v: s.integrate(v.expand(), (u, 1, hi)))

    a = s.Matrix([2+t+4*t**3, 1-t-2*t**2])
    aff = a.subs(t, 0)+t*a.diff(t).subs(t, 0)
    g = a+d*a.diff(t)
    assert (conv(K, g, 2)-conv(mu, a-d*d*a.diff(t, 2), 2)).applyfunc(s.expand).is_zero_matrix
    assert (conv(K, aff+d*aff.diff(t), 2)-aff).applyfunc(s.expand).is_zero_matrix
    assert not (conv(mu, aff+d*aff.diff(t), 2)-aff).applyfunc(s.expand).is_zero_matrix
    b = conv(K, a, t)  # 1 < t < 2, causal truncation inside the support
    z1, z2 = K.subs(u, t)*a.diff(t).subs(t, 0), K.diff(u).subs(u, t)*a.subs(t, 0)
    delta = (b.diff(t, 2)-conv(K, a.diff(t, 2), t)).applyfunc(s.expand)
    assert (delta-z1-z2).applyfunc(s.expand).is_zero_matrix
    for trial in (z1, z2, z1-z2, z2-z1):
        assert not (delta-trial).applyfunc(s.expand).is_zero_matrix
    print("3644/3653: two moments, matrix filter exact, both positive endpoint terms required")


def pullback():
    # Independent two-dimensional static block, with space and time mixed.
    t, r, e = s.symbols("t r e")
    c = [t, r]
    X = s.Matrix(c)
    S = s.diag(-1+2/r, r/(r-2))
    P = s.Matrix([r*t**2, t*r**2])
    f = X-e*S.inv()*P/2
    D = f.jacobian(c)
    g = D.T*S.subs(r, f[1])*D
    lin = g.diff(e).subs(e, 0)
    inv = S.inv()
    correction = s.Matrix(2, 2, lambda i, j: (P[i].diff(c[j])+P[j].diff(c[i]))/2-
        sum(inv[k, k]*P[k]*(S[k, i].diff(c[j])+S[k, j].diff(c[i])
            - S[i, j].diff(c[k]))/2 for k in range(2)))
    assert (lin+correction).applyfunc(s.factor).is_zero_matrix and not lin.is_zero_matrix
    # Worst time length for epsilon <= 1/1000.
    gain = 2*(2-Q(1, 100))-(1+Q(1, 1000))/2-3
    assert gain > Q(2, 5)
    print(f"3652: full Jacobian gives -symgrad including factor 1/2, squared-error exponent gain >= {gain}")


def cutoff():
    t, r = s.symbols("t r")
    u = t**3*(r+t)**5
    chi = r**4-3*r

    def wave(z):
        return z.diff(t, 2)-z.diff(r, 2)-2*z.diff(r)/r

    comm = -(chi.diff(r, 2)+2*chi.diff(r)/r)*u-2*chi.diff(r)*u.diff(r)
    assert s.expand(wave(chi*u)-chi*wave(u)-comm) == 0
    assert u.subs(t, 0) == u.diff(t).subs(t, 0) == 0
    print("3657: radial wave commutator sign and vanishing initial pair exact")


if __name__ == "__main__":
    charges()
    causal()
    pullback()
    cutoff()
