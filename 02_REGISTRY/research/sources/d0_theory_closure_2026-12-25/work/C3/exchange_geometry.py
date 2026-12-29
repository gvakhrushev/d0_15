"""Exact checks of the two-scale metric. Expand raw Christoffels and Ricci."""

from itertools import product

import sympy as s

D = range(4)
I = s.I


def tensor(rank, entry):
    return s.ImmutableDenseNDimArray([entry(*ix) for ix in product(D, repeat=rank)], (4,)*rank)


def matrix(entry):
    return s.Matrix(4, 4, lambda i, j: entry(int(i), int(j)))


def lower(d):
    return tensor(3, lambda a, b, c: (d[b][a, c]+d[c][a, b]-d[a][b, c])/2)


def raise_first(A, T):
    return tensor(3, lambda a, b, c: sum(A[a, d]*T[d, b, c] for d in D))


def trace2(A, T):
    return s.Matrix([sum(A[b, c]*T[a, b, c] for b, c in product(D, repeat=2)) for a in D])


def d_ricci(dg):
    return matrix(lambda b, c: sum(dg[a][a, b, c]-dg[c][a, b, a] for a in D))


def prod_ricci(g, w):
    return matrix(lambda b, c: sum(g[a, a, d]*w[d, b, c]-g[a, c, d]*w[d, b, a]
                                   for a, d in product(D, repeat=2)))


def correct(A, gamma, k, H, dH, contracted=True):
    """Construct K from (175), independent of the raw Ricci test."""
    q = A*k
    cov = [s.Matrix(4, 4, lambda a, b: gamma[a, i, b]) for i in D]
    mixed = 2*sum((q[i]*(dH[i]-cov[i].T*H-H*cov[i]) for i in D), s.zeros(4))
    if contracted:
        mixed -= k.dot(trace2(A, gamma))*H
    return I*mixed/k.dot(q)


def expanding():
    # Marginally bound LTB, M=2 r^3/9. Shifted bang time t_B=r.
    # This is a local dust jet test, not the at-rest preparation of B19.
    t, r, theta, phi = p = s.symbols("t r theta phi", positive=True)
    R = r*(t-r)**s.Rational(2, 3)
    metric = s.diag(-1, R.diff(r)**2, R**2, R**2*s.sin(theta)**2)
    S = (4*(2*r**3/9).diff(r)/(R**2*R.diff(r)))*(metric/2+s.diag(1, 0, 0, 0))
    point = {t: 9, r: 1, theta: s.atan(s.Rational(3, 4)), phi: 1}

    def ev(m):
        return m.subs(point).applyfunc(s.simplify)

    A = ev(metric).inv()
    d = [ev(metric.diff(i)) for i in p]
    dd = [[ev(metric.diff(i, j)) for j in p] for i in p]
    dA = [-A*m*A for m in d]
    base = lower(d)
    G = raise_first(A, base)
    dG = [raise_first(dA[a], base)+raise_first(A, lower(dd[a])) for a in D]
    S0 = ev(S)
    assert d_ricci(dG)+prod_ricci(G, G) == S0/2
    assert S.diff(r)[0, 0].subs(point) != 0
    print("inhomogeneous dust: 2 Ric(G)=S, S00 =", S0[0, 0])

    for v in [(1, 2, 3), (-1, 0, 2), (0, 3, 0)]:
        k = s.Matrix((0,)+v)
        lam = k.dot(A*k)
        H = S0/lam
        dH = [(ev(S.diff(i))-H*k.dot(dA[a]*k))/lam for a, i in enumerate(p)]
        K = correct(A, G, k, H, dH)
        # d(g) changes by h*i*k*H, dd(g) by -kkH at order zero.
        first = lower([I*k[a]*H for a in D])
        J = raise_first(A, first)
        raw0 = [raise_first(A, lower([-k[a]*k[b]*H for b in D])) for a in D]
        assert d_ricci(raw0) == S0/2
        assert trace2(A, J) == s.zeros(4, 1)
        invH = -A*H*A
        change = [raise_first(dA[a], first)+raise_first(I*k[a]*invH, base) for a in D]

        def residual(B):
            raw1 = [change[a]+raise_first(A, lower([
                I*(k[a]*dH[b]+k[b]*dH[a])-k[a]*k[b]*B for b in D])) for a in D]
            ric1 = d_ricci(raw1)+prod_ricci(J, G)+prod_ricci(G, J)
            j2 = raise_first(invH, base)+raise_first(A, lower([dH[a]+I*k[a]*B for a in D]))
            return ric1, trace2(A, j2)

        assert residual(K) == (s.zeros(4), s.zeros(4, 1))
        bad = residual(s.zeros(4))
        assert bad[0] != s.zeros(4) and bad[1] != s.zeros(4, 1)
        print(f"k={v}: Ric0=S/2, Ric1=C1=C2=0, omit K: nonzero Ric1 and C2")
        if v[0]:
            assert residual(correct(A, G, k, H, dH, False))[0] != s.zeros(4)
    print("omit contracted connection: nonzero Ric1 in both radial tests")


def resting():
    f, sigma = s.Rational(7, 5), s.Rational(1, 9)
    df, ds = (0, 2, -3, 5), (0, -1, 3, 7)
    A = s.diag(-1, f**-4, f**-4, f**-4)
    G = raise_first(A, lower([s.diag(0, *([4*f**3*df[i]]*3)) for i in D]))
    k = s.Matrix([0, 2, -1, 3])
    B = s.diag(1/f, f**3, f**3, f**3)
    lam = k.dot(k)
    H = B*sigma/lam  # suppress common 8*pi
    dH = [(ds[i]*B+sigma*s.diag(-1/f**2, *([3*f**2]*3))*df[i])/lam for i in D]
    expected = B*(2*I*k.dot(s.Matrix(ds))/lam**2)
    assert correct(A, G, k, H, dH) == expected
    assert correct(A, G, k, H, dH, False) != expected
    print("at rest: K/(8*pi)=B W1, omitting contracted connection breaks (184)")


def energy():
    t, r = s.symbols("t r")
    a, b, u = [s.Function(q)(t, r) for q in "abu"]
    v, w = u.diff(t), u.diff(r)
    rhs = v.diff(t)-a*w.diff(r)-2*b*v.diff(r)
    e = (v**2+a*w**2+u**2)/2
    j = -a*w*v-b*v**2
    balance = v*(rhs+u)+a.diff(t)*w**2/2-a.diff(r)*w*v-b.diff(r)*v**2
    assert s.expand(e.diff(t)+j.diff(r)-balance) == 0
    d = s.symbols("d", positive=True)
    P = a*w+b*v
    assert s.expand(((d*v-P)**2-(d*v+P)**2)/(4*d)-j) == 0
    assert s.expand(e.diff(t)+(j+b*v**2).diff(r)-balance) != 0
    print("variable speed and shift: (191), (193) exact in 1+1, wrong flux rejected")


if __name__ == "__main__":
    expanding()
    resting()
    energy()
