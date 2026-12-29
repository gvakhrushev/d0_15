"""Local checks for (640)-(662). No external numerical data or PDE solver."""

from fractions import Fraction as Fr
from itertools import product
import sympy as sp


def zero(expr):
    result = sp.factor(expr.doit())
    if result != 0:
        raise AssertionError(result)


def recover_and_shift():
    """Check the inverse and the removal of derivative terms for arbitrary nu."""
    t, r, n = sp.symbols("t r nu", positive=True)
    f = 1 - 2/r
    lam = n - 2 + 6/r
    k = n/2 - 6*f/(r*lam)
    c = k - lam/2
    d = c + 1/r
    zero(d - f*(n-2)/lam)
    a = f*(r*k.diff(r) - k + 3/r)

    def dx(h):
        return f*h.diff(r)

    z = sp.Function("z")(t, r)
    K = sp.Function("K")(t, r)
    hr = r*K.diff(r)/f + lam*(n*z/(2*r)-K)/(2*f**2)
    qtt = (-K.diff(r, 2) - (3*r-5)/(r**2*f)*K.diff(r)
           + f*hr.diff(r)/r + ((n+2)*r+4)/(2*r**3)*hr
           + (n-2)*K/(2*r**2*f))
    K0 = dx(z) + k*z/r
    zero(qtt + n*lam*(K-K0)/(4*r**2*f**2))
    qtr0 = (K.diff(t, r) + (r-3)*K.diff(t)/(r**2*f) - f*hr.diff(t)/r)
    hxx = r*dx(dx(z)) + c*dx(z) + a*z/r
    htx = r*dx(z.diff(t)) + c*z.diff(t)
    zero(f**2*hr.subs(K, K0) - hxx)
    zero(f*2*r**2/n*qtr0.subs(K, K0) - htx)
    print("even inverse (647)-(648): K, xx, tx exact for symbolic nu")

    i = sp.Function("I")(t, r)
    j = sp.Symbol("J")
    b = (d-f)/2
    w = 1/r**2
    st = r*z.diff(t)/2 + d*i/2
    sx = r*dx(z)/2 + b*z
    sa = -r*z/2
    hh = dx(dx(z)) - z.diff(t, 2)
    rules = {i.diff(t): dx(z), i.diff(r): (z.diff(t)+j)/f}
    targets = [
        (hxx - 2*dx(sx) + 2*w*sx, (a/r-2*dx(b)+2*w*b)*z),
        (hxx - 2*st.diff(t) + 2*w*sx, r*hh+(a/r+2*w*b)*z),
        (htx - sx.diff(t) - dx(st) + 2*w*st, -d*j/2+(w*d-dx(d)/2)*i),
        (-st - sa.diff(t), -d*i/2),
        (-sx - dx(sa) + 2*f*sa/r, -d*z/2),
        (K0 - 2*sx/r + n*sa/r**2, (k-2*b-n/2)*z/r),
        (-2*sa/r**2, z/r),
    ]
    for left, right in targets:
        zero(left.xreplace(rules)-right)
    without = htx - sx.diff(t) - dx(r*z.diff(t)/2) + w*r*z.diff(t)
    coeff = sp.factor(sp.expand(without).coeff(z.diff(t)))
    zero(coeff - d/2)
    test = coeff.subs({n: 6, r: 6})
    assert test == Fr(4, 15)
    print("shift (651): 7 identities; omitted time integral, tx residual (l=2,R=6):", test)


def advanced_components():
    """Vary the Einstein tensor itself in advanced coordinates for l=0,1."""
    v, r, u, phi = coords = sp.symbols("v r theta phi", real=True)
    f = 1 - 2/r
    s = sp.sin(u)
    g = sp.diag(-f, 0, r**2, r**2*s**2)
    g[0, 1] = g[1, 0] = 1
    gi = g.inv()
    ix = range(4)
    triples = list(product(ix, repeat=3))

    def delta(h, inv):
        return {(a, b, c): sum(inv[a, i]*(h[i, b].diff(coords[c])
                                            + h[i, c].diff(coords[b])
                                            - h[b, c].diff(coords[i]))/2
                               for i in ix if inv[a, i] != 0)
                for a, b, c in triples}

    gamma = delta(g, gi)
    A, D, J, Z = (sp.Function(k)(v, r) for k in "ADJZ")
    for l, y in ((0, sp.S.One), (1, sp.cos(u))):
        h = sp.zeros(4)
        h[0, 0] = A*y
        h[0, 1] = h[1, 0] = D*y
        h[0, 2] = h[2, 0] = J*y.diff(u)
        h[0, 3] = h[3, 0] = l*Z*s**2
        first, second = delta(h, gi), delta(g, -gi*h*gi)
        dg = {key: first[key]+second[key] for key in triples}

        def ric(a, b):
            return sum(dg[k, a, b].diff(coords[k])-dg[k, a, k].diff(coords[b])
                       + sum(dg[k, k, j]*gamma[j, a, b] + gamma[k, k, j]*dg[j, a, b]
                             - dg[k, b, j]*gamma[j, a, k] - gamma[k, b, j]*dg[j, a, k]
                             for j in ix) for k in ix)

        rr = ric(1, 1)
        vr = ric(0, 1)
        scalar = 2*vr+f*rr+(ric(2, 2)+ric(3, 3)/s**2)/r**2
        qvr = vr+f*rr-scalar/2
        n = l*(l+1)
        target = (-(r*A).diff(r)-(n+4)*D/2+n*J.diff(r)/2+n*J/r)*y
        zero(rr-2*D.diff(r)*y/r)
        zero(sp.trigsimp(r**2*qvr-target))
        if l:
            zero(2*ric(1, 2) - y.diff(u)*(J.diff(r, 2)-2*J/r**2-D.diff(r)+2*D/r))
            zero(sp.trigsimp(2*ric(1, 3)-s**2*(Z.diff(r, 2)-2*Z/r**2)))
    print("low modes (653) from metric variation: 2 monopole + 4 dipole identities")


def scales():
    beta = Fr(1, 16)
    power = 4-(2*Fr(51, 10)+21)*beta
    assert power > 2
    print("beta =", beta, "lambda^2 L^21 exponent =", power,
          "release exponent in h when m~h^3 =", 3*(1-beta))
    assert 3*(1-beta) == Fr(45, 16)
    for b in (Fr(0), beta):
        for p in (3, 6, 60):
            m, ell = p, p*(1-b)
            D = 2*m-Fr(3, 2)*p*b
            assert D-Fr(3, 2)*ell == Fr(m, 2)
            assert 2*ell >= m+1
            assert 2*m-Fr(3, 2)*ell >= Fr(m, 2)
            assert m-Fr(1, 2)*ell >= Fr(m, 2)
            assert Fr(3*m, 4)+Fr(1, 4) > 1
    print("D/ell^(3/2) = sqrt(m); samples m=h^3,h^6,h^60: scaling OK")
    assert 4-(2*Fr(51, 10)+21)*Fr(2, 3) < 0
    print("negative control L=h/m for m=h^3: small remainder test fails")


if __name__ == "__main__":
    recover_and_shift()
    advanced_components()
    scales()
