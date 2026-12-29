"""Exact checks. (2681)–(2755) in C3, no numerical solution of Einstein's equations."""

from fractions import Fraction as Q
from itertools import product

import sympy as s

I = range(4)
H = s.Matrix([[1, 0, 0, 0], [1, 1, 0, 0], [0, 2, 1, 0], [1, 1, 0, 1]])
g = H.T*s.diag(-16, 1, 4, 1)*H
a = g.inv()
D = s.sqrt(-g.det())
N = s.sqrt(-g[0, 0])
assert a[0, 0] < 0 and g[0, 0] < 0 and a[0, 1] != 0


def dot(x, y):
    return sum(x[i, j]*y[i, j] for i, j in product(I, repeat=2))


def connection(first):
    # List of matrices Gamma_i with (k,j) entry Gamma^k_{ij}.
    return [a*s.Matrix(4, 4, lambda l, j: (
        first[i][l, j]+first[j][l, i]-first[l][i, j])/2) for i in I]


def gamma_product(x, y):
    # The two Gamma-Gamma contractions. Independent from the derivative terms.
    q = s.Matrix([m.trace() for m in y])
    return s.Matrix(4, 4, lambda i, j:
                    (x[i]*y[j]).trace()-(q.T*x[i])[j])


def derivative_part(x, y):
    return gamma_product(x, y)+gamma_product(y, x)


def density(k):
    return D*(dot(a, k)/2*a-a*k*a)


def action_check():
    # A nonsymmetric array of metric jets, respecting metric and derivative symmetry.
    f = [s.Matrix(4, 4, lambda i, j: ((k+2)*(i+j+2)+i*j) % 7 - 3)
         for k in I]
    ff = [[s.Matrix(4, 4, lambda i, j:
                     (i+j+1)*(k+l+3)+(i*j+3)*(k*l+1)) for l in I] for k in I]
    c = connection(f)
    dc = [[u-a*f[k]*v for u, v in zip(connection(ff[k]), c)] for k in I]
    b = gamma_product(c, c)
    ric = s.Matrix(4, 4, lambda i, j: sum(
        dc[k][i][k, j]-dc[j][i][k, k] for k in I))-b
    assert ric == ric.T
    ein = a*ric*a-dot(a, ric)*a/2
    assert ein != s.zeros(4)
    residuals = []
    for i in I:
        for j in range(i, 4):
            k = s.zeros(4)
            k[i, j] = k[j, i] = 1
            v = [-a*k*x for x in c]
            first = dot(density(k), b)+D*dot(a, derivative_part(v, c))
            div = 0
            for m in I:
                p = connection([k if m == l else s.zeros(4) for l in I])
                dp = [-a*f[m]*x for x in p]
                div += dot(density(f[m]), derivative_part(p, c))
                div += D*dot(a, derivative_part(dp, c)+derivative_part(p, dc[m]))
            residuals.append(first-div+D*dot(ein, k))
    assert residuals == [0]*10
    # Affine correction in (2716), arbitrary first jet and its time derivative.
    z = s.zeros(4)
    c0 = connection([z]+f[1:])
    c1 = connection([z]+ff[1][1:])
    assert dot(a, derivative_part(c1, c0)) == dot(a, derivative_part(c0, c1)) != 0
    print("Gamma-Gamma. 10 independent variations agree with -D*Einstein. Affine correction verified")


def pole():
    # Form H directly and vary it on a metric with shift.
    q = a[1:, 1:]
    assert s.simplify(q.det()-(N/D)**2) == 0
    b = g[:, 0]*g[:, 0].T-g[0, 0]*g/2
    tr = dot(a, b)
    da = -a*b*a
    assert a*b*a-a*tr/2 == s.diag(1, 0, 0, 0)

    def dh(i, j, k, l):
        return D**2*(tr*(a[i, k]*a[j, l]-a[i, l]*a[j, k])
                     + da[i, k]*a[j, l]+a[i, k]*da[j, l]
                     - da[i, l]*a[j, k]-a[i, l]*da[j, k])

    for i, k, j, l in product(I, I, range(1, 4), range(1, 4)):
        assert dh(i, j, k, l) == (-D**2*a[j, l] if i == k == 0 else 0)
    for x in (s.Matrix([1, 2, 2])/3, s.Matrix([2, -3, 6])/7):
        phi = (x.T*q.inv()*x)[0]**(-s.S.Half)
        grad = -phi**3*q.inv()*x
        assert s.simplify((x.T*q*grad)[0]+phi**3) == 0
    flux = -4*s.pi*s.sqrt(q.det())
    m = -g[0, 0]/D*(-D**2)*flux/(16*s.pi)
    assert s.simplify(m-N**3/4) == 0
    source = 16*s.pi*b/(D*N**2)
    assert (flux*b+m*source).applyfunc(s.simplify) == s.zeros(4)
    assert (flux*b-m*source).applyfunc(s.simplify) != s.zeros(4)
    print("144 LL variations. Charge N^3/4. Correct flux cancels the volume source, reversed sign fails")


def temporal():
    t = s.Symbol("t")
    n, lapse, j, q = [s.Function(x)(t) for x in ("n", "N", "B", "R")]
    # Bianchi time contraction including a possible error current.
    raw = s.diff(-lapse*n+j, t)+n*s.diff(lapse, t)-q
    div = s.diff(j/lapse, t)+j*s.diff(lapse, t)/lapse**2-q/lapse
    assert s.simplify(raw+lapse*(s.diff(n, t)-div)) == 0
    assert s.simplify(raw+lapse*(s.diff(n, t)-div+j*s.diff(lapse, t)/lapse**2)) != 0
    # Energy divergence at a point for arbitrary shift and arbitrary second jet.
    h = s.Matrix([1, -2, 3, 5])
    k = s.Matrix(4, 4, lambda i, j: i*j+2*(i+j)+1)
    f = [s.Matrix(4, 4, lambda i, j: (r+1)*(i+j+2)-i*j) for r in I]
    divop = sum((f[r]*h+a*k[:, r])[r] for r in I)
    de = -divop*h[0]-(k[0, :]*a*h)[0]+(h.T*f[0]*h+2*h.T*a*k[:, 0])[0]/2
    assert de+divop*h[0] == (h.T*f[0]*h)[0]/2
    print("time row and wave energy identities verified. Omitting the lapse derivative fails")


def scales():
    beta, r, b, ell = Q(3, 4), Q(2), Q(3, 2), Q(3)
    # Powers after division by ell in (2710), and powers in (2720).
    mass = [b*(1+2*beta)-ell, ell-r, 3*b-ell, r+2-ell]
    tangent = [r-ell+b*beta, r-b, 2*r-ell]
    assert min(mass) > 0 and min(tangent) > 0
    assert r-ell+b*Q(2, 3) == 0
    for q in range(1, 40):
        m, delta = Q(2)**q, Q(1, 16)
        z = Q(2)**(-3*q)
        dyadic = [Q(2)**j for j in range(-8*q, 4*q)]
        total = sum(t*min(delta**2, (m*z/t)**2) for t in dyadic)
        assert total <= 4*delta*m*z
    print("smallest positive powers, integrated core and blow-up", min(mass), min(tangent))
    print("dyadic absorption verified on 39 ranges. beta=2/3 loses a strict power at the chosen radius")


if __name__ == "__main__":
    action_check()
    pole()
    temporal()
    scales()
