"""Independent checks for (1339), (1342), (1352), and (1361)-(1364)."""

from itertools import product
from random import Random

import numpy as np
from scipy.special import roots_legendre
import sympy as s


def shell_moments():
    # The uniform moments of the unit two-sphere, using monomial exponents.
    def moment(idx):
        n = [idx.count(i) for i in range(3)]
        if any(t%2 for t in n):
            return 0
        return s.prod(s.factorial2(t-1) for t in n)/s.factorial2(len(idx)+1)

    for a, b, c, d in product(range(3), repeat=4):
        lead = 3*(int(a == b)*moment([c, d])+int(b == c)*moment([a, d])
                  +int(c == a)*moment([b, d]))
        assert lead-15*moment([a, b, c, d]) == 0
    print("1339: 81 angular means zero, including four equal indices")


def two_ends(c):
    # Inside r=1, g=(1+c/r)^4 I. u=(1+c) r^2/(r+c) cos(theta).
    # Angular average over z=cos(theta). All integrals divided by 4 pi.
    z, wt = roots_legendre(80)
    z2, wt = z*z, wt/2

    def polar(r):
        p = (1+c)*r*(r+2*c)/(r+c)**2
        pr = 2*(1+c)*c*c/(r+c)**3
        q = (1+c)*r/(r+c)
        d = (p-q)/r
        a = np.sqrt(p*p*z2+q*q*(1-z2))
        return p, pr, q, d, a, -2*c/(r*(r+c))

    p, pr, q, d, a, logder = polar(1.)
    flux = 2*np.sum(wt*((p*pr*z2+q*d*(1-z2))/a-logder*a))
    boundary = 2*np.sum(wt*(a*(1+logder)-p*z2/a*(d+logder*p)))
    rhs = flux+2-boundary
    left = 0.
    for low, high in [(0., c), (c, 1.)]:
        v, weights = roots_legendre(240)
        r = (low+(v+1)*(high-low)/2)[:, None]
        p, pr, q, d, a, logder = polar(r)
        hess = ((pr-logder*p)**2+2*(d+logder*p)**2)*z2
        hess += 2*(d-logder*q)**2*(1-z2)
        left += (high-low)/2*np.sum(weights[:, None]*r*r*wt*hess/a)
    assert abs(left-rhs) < 5e-11 and 0 < left < 9*c
    assert abs(flux-left) > c and abs(2-boundary) > c
    print(f"1342 c={c:.6f} bulk={left:.8f} normal={flux:.8f}"
          f" GB={2-boundary:.8f} |difference|<5e-11")


def moving_window():
    # A one-dimensional polynomial test with moving transport, nonconstant
    # spatial and temporal weights and nonvanishing means of both derivatives.
    x, t = s.symbols("x t")
    cut = (1-x*x)**2
    time = (t*(1-t))**2
    weight = cut*time
    beta = (1+2*x+x*x)*(t+1)
    n = 3+x*t
    u = x*(1+t)-x*x*t+3*x**3*t**2+x**4
    v = x*t**3-2*x**2*t+x**3*(1+t)
    adv = lambda a: a.diff(t)-beta*a.diff(x)
    avg = lambda a: s.integrate(cut*a, (x, -1, 1))/s.integrate(cut, (x, -1, 1))
    X, Y = v.diff(x), u.diff(x)
    a, b = X-avg(X), Y-avg(Y)
    f, w = adv(v), adv(u)-2*n*v
    g = 2*v*n.diff(x)+w.diff(x)+beta.diff(x)*Y
    terms = (2*weight*n*a*a, weight*f.diff(x)*b, weight*beta.diff(x)*X*b,
             weight*a*g, 2*weight*a*(n-3)*avg(X), weight.diff(t)*a*b,
             -(weight*beta).diff(x)*a*b)

    def integrate(p):
        return sum(c*s.Rational(2, (i+1)*(j+1)) for (i, j), c in
                   s.Poly(p, x, t).terms() if i%2 == 0)

    values = [integrate(term) for term in terms]
    assert sum(values) == 0 and all(value != 0 for value in values)
    print("1352: exact integrated terms", *values, "sum=0")


def tensor(seed, fast, *, keep_k_rate=True):
    # Compare two evaluations at a point, first by the spacetime Ricci
    # tensor and then by differentiation of density, normal and lapse.
    rng = Random(seed)
    d = range(4)
    a = range(3)
    num = lambda: s.Rational(rng.randrange(-4, 5), 8)
    t, x, y, z = s.symbols("t x y z")
    coords = (t, x, y, z)
    origin = {q: 0 for q in coords}

    def quadratic(c, spike=0):
        return c+spike*t+sum(num()*q for q in coords)+sum(
            num()*coords[i]*coords[j] for i in d for j in range(i, 4))

    def val(poly):
        return poly.subs(origin)

    def grad(poly, i):
        return poly.diff(coords[i]).subs(origin)

    def jets(base):
        return val(base), [grad(base, i) for i in d]

    lapse = quadratic(s.Rational(7, 6), fast)
    shift = s.Matrix([quadratic(s.Rational(j+1, 9), (j-1)*fast) for j in a])
    # Symmetric coframe, positive at the point. Avoid a symbolic inverse.
    co = s.Matrix(3, 3, lambda i, j: quadratic(0))
    co = (co+co.T)/2+s.Matrix([[2, 0, s.Rational(1, 5)], [0, 1, 0],
                               [s.Rational(1, 5), 0, 1]])
    # Take products using second-order jets to avoid polynomial expansion.
    def jet(poly):
        f, df = jets(poly)
        return f, df, [[grad(poly.diff(coords[i]), j) for j in d] for i in d]

    def mul(A, B):
        f, df, ddf = A
        g, dg, ddg = B
        return (f*g, [df[i]*g+f*dg[i] for i in d], [
            [ddf[i][j]*g+df[i]*dg[j]+df[j]*dg[i]+f*ddg[i][j]
             for j in d] for i in d])

    def transpose(A):
        return A[0].T, [q.T for q in A[1]], [[q.T for q in row] for row in A[2]]

    def block(m, l, v):
        return s.Matrix.vstack(s.Matrix([[l, 0, 0, 0]]), v.row_join(m))

    cj, bj, nj = jet(co), jet(shift), jet(lapse)
    C, dc, ddc = cj
    b, db, ddb = bj
    n, dn, ddn = nj
    if fast and keep_k_rate:
        # Keep d_t k fixed by changing d_tt B as required by
        # 2 n k = d_t B - Lie_shift(B). Mixed d_t d_i shift is unchanged.
        B0, H, _ = mul(transpose(cj), cj)
        J0 = s.Matrix.hstack(*db[1:])
        K0 = (H[0]-sum((b[j]*H[j+1] for j in a), s.zeros(3))-J0.T*B0-B0*J0)/(2*n)
        delta = 2*fast*K0+fast*(H[3]-H[1])
        # Solve the Sylvester equation for d_tt C, keeping C symmetric.
        M = s.kronecker_product(s.eye(3), C)+s.kronecker_product(C, s.eye(3))
        addition = (M.inv()*delta.vec()).reshape(3, 3)
        assert addition == addition.T and C*addition+addition*C == delta
        ddc[0][0] += addition
    w, dw, ddw = mul(cj, bj)
    th = block(C, n, w)
    basis = (th, [block(dc[i], dn[i], dw[i]) for i in d],
             [[block(ddc[i][j], ddn[i][j], ddw[i][j]) for j in d] for i in d])
    eta = s.diag(-1, 1, 1, 1)
    const = (eta, [s.zeros(4) for _ in d], [[s.zeros(4) for _ in d] for _ in d])
    g, dg, ddg = mul(transpose(basis), mul(const, basis))
    inv = g.inv()
    dinv = [-inv*h*inv for h in dg]

    def lower(i, j, derivatives):
        return s.Matrix([(derivatives[i][j, k]+derivatives[j][i, k]
                          -derivatives[k][i, j])/2 for k in d])

    low = {(i, j): lower(i, j, dg) for i in d for j in d}
    gamma = {k: inv*r for k, r in low.items()}
    deriv = {(i, j, l): dinv[l]*low[i, j]+inv*lower(i, j, ddg[l])
             for i in d for j in d for l in d}
    ric = s.Matrix(4, 4, lambda i, j: sum(
        deriv[i, j, l][l]-deriv[i, l, j][l]+sum(
            gamma[i, j][k]*gamma[l, k][l]-gamma[i, l][k]*gamma[j, k][l]
            for k in d) for l in d))
    B, dB, ddB = mul(transpose(cj), cj)
    u = B.inv()
    J = s.Matrix.hstack(*db[1:])
    k = (dB[0]-sum((b[j]*dB[j+1] for j in a), s.zeros(3))-J.T*B-B*J)/(2*n)
    density = C.det()
    logvol = [(u*q).trace()/2 for q in dB]
    ddlog = [[(u*ddB[i][j]-u*dB[i]*u*dB[j]).trace()/2 for j in d] for i in d]
    theta = (u*k).trace()
    normal = s.Matrix([1, *(-b)])/n
    dt = []
    for i in d:
        dt.append((ddlog[0][i]-sum(
            db[i][j]*logvol[j+1]+b[j]*ddlog[j+1][i]+ddb[j+1][i][j]
            for j in a)-theta*dn[i])/n)
    lap = sum(u[i, j]*(ddn[i+1][j+1]+logvol[i+1]*dn[j+1])
              -(u*dB[i+1]*u)[i, j]*dn[j+1] for i in a for j in a)
    adv = dt[0]-sum(b[j]*dt[j+1] for j in a)
    nn = (normal.T*ric*normal)[0]
    assert lap == adv+n*((u*k*u*k).trace()+nn)
    carrier = sum(b[j]*(dt[j+1]+theta*logvol[j+1])+theta*db[j+1][j] for j in a)
    assert lap == dt[0]+theta*logvol[0]-carrier-n*theta**2+n*((u*k*u*k).trace()+nn)
    assert carrier != 0
    stress = ric-(inv*ric).trace()*g/2
    r = (normal.T*stress*normal)[0]
    current = -(stress*normal)[1:, :]
    S = stress[1:, 1:]
    actual = n*inv*stress*inv*th.T  # J divided by volume density
    want = s.Matrix([[r]]).row_join(current.T*C.inv())
    bottom = (n*u*current).row_join(n*u*S*u*C.T)-b*want
    assert actual == s.Matrix.vstack(want, bottom)
    momentum = s.Matrix([2, -1, 3])
    p = u*momentum
    energy = s.sqrt(1+(p.T*momentum)[0])
    V = energy*normal+s.Matrix([0, *p])
    for j in a:
        expected = -energy*dn[j+1]+n*(p.T*dB[j+1]*p)[0]/(2*energy)
        expected += (momentum.T*db[j+1])[0]
        assert s.expand(n*(V.T*dg[j+1]*V)[0]/(2*energy)-expected) == 0
    return density, k, nn, carrier, actual


if __name__ == "__main__":
    shell_moments()
    for scale in (0.25, 0.0625, 0.015625, 0.00390625):
        two_ends(scale)
    moving_window()
    for seed in (2, 8, 27):
        reference = tensor(seed, 0)
        wrong = tensor(seed, 1, keep_k_rate=False)
        assert wrong[2] != reference[2] and wrong[4][1:, 1:] != reference[4][1:, 1:]
        assert wrong[4][0, :] == reference[4][0, :]
        for spike in (-10**6, 10**6):
            assert tensor(seed, spike) == reference
    print("1361,1363,1364: 12 exact jets, nonzero divergence term."
          " Spikes +/-10^6 cancel at fixed d_t k.")
    print("Negative control: fixing d_tt B instead changes Ric(normal,normal)"
          " and spatial current for all 3 seeds.")
