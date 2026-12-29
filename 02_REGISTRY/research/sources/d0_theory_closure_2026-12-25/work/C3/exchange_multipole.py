"""Exact local checks for C3 (2962)–(3028). No integration of the Einstein evolution."""
from itertools import product
from random import Random

import sympy as s

I = range(4)
eta = s.diag(-1, 1, 1, 1)
zero = s.zeros(4)


def lower(d):
    # [i][k,j] = Gamma_{k i j}
    return [s.Matrix(4, 4, lambda k, j: (d[i][k, j]+d[j][k, i]-d[k][i, j])/2)
            for i in I]


def lagrangian(g, d):
    a = g.inv()
    gamma = [a*x for x in lower(d)]
    trace = s.Matrix([x.trace() for x in gamma])
    return s.sqrt(-g.det()) * sum(
        a[i, j]*((gamma[i]*gamma[j]).trace()-trace.dot(gamma[i][:, j]))
        for i, j in product(I, repeat=2))


def mixed_einstein(g, d, dd):
    a = g.inv()
    gamma = [a*x for x in lower(d)]
    dg = [[a*(x-d[k]*gamma[i]) for i, x in enumerate(lower(dd[k]))] for k in I]
    ric = s.Matrix(4, 4, lambda i, j:
                   sum(dg[k][i][k, j]-dg[j][k][k, i]+gamma[k].trace()*gamma[i][k, j]
                       for k in I)-(gamma[i]*gamma[j]).trace())
    assert ric == ric.T
    return a*ric - s.eye(4)*(a*ric).trace()/2


def minor(g, h, m, r, n, t):
    # Polarization of D^2 (a^{mn}a^{rt}-a^{mt}a^{rn}) by complementary minors.
    if m == r or n == t:
        return 0
    i, j = [k for k in I if k not in (m, r)]
    k, l = [p for p in I if p not in (n, t)]
    sign = -(-1)**(m+r+n+t+int(m > r)+int(n > t))
    return sign*(g[i, k]*h[j, l]-g[i, l]*h[j, k])


def dH(g, d, m, r, n):
    return sum(minor(d[t], g, m, r, n, t)+minor(g, d[t], m, r, n, t) for t in I)


def freud(g, d, dd):
    D, a = s.sqrt(-g.det()), g.inv()
    div, missing = s.zeros(4), s.zeros(4)
    for m, r, n in product(I, repeat=3):
        if m == r:
            continue
        U = dH(g, d, m, r, n)
        dU = dH(g, dd[r], m, r, n) + dH(d[r], d, m, r, n)
        div[m, :] += g[:, n].T*dU/D
        missing[m, :] += (d[r]-(a*d[r]).trace()*g/2)[:, n].T*U/D
    return div + missing, missing


def full_jets():
    rnd = Random(2967)
    def mat():
        a = s.Matrix(4, 4, [rnd.randrange(-5, 6) for _ in range(16)])
        return a+a.T

    entries = failures = 0
    for transform in [s.eye(4), s.Matrix([[3, 1, 0, -1], [1, 4, 1, 0],
                                        [0, -1, 3, 0], [0, 2, 1, 3]])]:
        g = transform.T*eta*transform
        d = [mat() for _ in I]
        second = {(i, j): mat() for i in I for j in range(i, 4)}
        dd = [[second[min(i, j), max(i, j)] for j in I] for i in I]
        assert g.inv()[0, 0] < 0
        expected = 2*abs(transform.det())*mixed_einstein(g, d, dd)
        expected += s.eye(4)*lagrangian(g, d)
        # The two-point difference is exact because L is quadratic in the jet.
        for m, k in product(I, repeat=2):
            def shifted(sign):
                return lagrangian(g, [x+sign*d[k] if j == m else x for j, x in enumerate(d)])
            expected[m, k] -= (shifted(1)-shifted(-1))/2
        got, missing = freud(g, d, dd)
        assert got == expected and got != -expected
        failures += sum(x != 0 for x in missing)
        entries += 16
    assert failures > 0
    print("full nonlinear jets, Freud vs Ricci and polarized L:", entries,
          "equalities. Dropping d(g/D) fails on", failures)


def powers():
    p, gam, tau = s.Rational(39, 20), s.Rational(99, 100), 2
    alpha, lam, small = s.Rational(1, 2), s.Rational(38, 25), s.Rational(39, 25)
    nu = p*tau/(p+gam)
    assert s.Rational(15, 8) < tau <= s.Rational(9, 4)
    assert 1 < nu < s.Rational(3, 2) < 3/(1+gam) < lam < small < p*tau/(p+s.Rational(1, 2)) < 2
    assert p*(tau-nu) == nu*gam
    margins = [3-nu*(1+gam), nu*(1+2*gam)-3, alpha+2*nu*gam-3,
               (1+gam)*lam-3, 2*lam-3, 3*lam-2*tau, s.Rational(3, 2)*nu+lam-3,
               nu*(2+gam)-3, p*(tau-small)-small/2]
    L = 17
    gain = small/2+(L+2)*(small-lam)-lam*gam
    assert min(*margins, gain) > 0
    # Loss s^{-theta} in (3013), paid by c^theta for both terms of V_h.
    theta = 1-gam
    assert 2+gam == theta+1+2*gam and s.Rational(3, 2) == theta+gam+s.Rational(1, 2)
    assert s.Rational(15, 8)*s.Rational(4, 5) == s.Rational(3, 2)
    assert 2*tau-3 < s.Rational(3, 2)
    print("tau, nu, lambda, lambda':", tau, nu, lam, small,
          "minimum strict margin", min(margins), "tail gain at L=17", gain)
    # Normalized mixed inner product of the radial powers on [1,2].
    cos2 = []
    for l in range(64):
        norm_a = s.Rational(2**(2*l+3)-1, 2*l+3)
        norm_b = (s.Integer(2)**(1-2*l)-1)/(1-2*l)
        cos2.append(s.Rational(9, 4)/(norm_a*norm_b))
    assert max(cos2) == s.Rational(27, 28)
    print("radial Gram, degrees 0..63, max squared cosine:", max(cos2))


def mean(expression, n):
    # Exact unit-sphere moment, divided by the area 4*pi.
    total = 0
    for ks, coeff in s.Poly(expression, *n).terms():
        if all(k % 2 == 0 for k in ks):
            total += coeff*s.prod(s.factorial2(k-1) for k in ks)/s.factorial2(sum(ks)+1)
    return total


def fluxes(g, u, n, d):
    # P with normal covector (-u.n,n), evaluated by the boundary variation (2964).
    # U by complementary minors, W directly by contraction.
    a, D = g.inv(), s.sqrt(-g.det())
    normal = s.Matrix([-u.dot(n), *n])
    gam = [a*x for x in lower(d)]
    tr = s.Matrix([x.trace() for x in gam])
    contracted = s.Matrix(4, 4, lambda i, j: normal.dot(gam[i][:, j]))
    K = contracted-(normal*tr.T+tr*normal.T)/2
    P = D*(a*K*a-a*(a*K).trace()/2)
    W = sum(((a*normal)[i]*d[i] for i in I), zero)
    U = s.Matrix([sum(n[j-1]*dH(g, d, 0, j, b) for j in range(1, 4)) for b in I])
    return tuple(x.applyfunc(s.expand) for x in (P, W, U))


def normalized_charge():
    # C acts on X=(1,u,0,0). The acceleration is arbitrary at the instant tested.
    c00, c01, c11, u, b, dc00, dc01, dc11, q = s.symbols(
        "c00 c01 c11 u b dc00 dc01 dc11 q")
    lapse = s.sqrt(-c00-2*u*c01-u*u*c11)
    d_lapse = sum(s.diff(lapse, x)*dx for x, dx in
                  [(u, b), (c00, dc00), (c01, dc01), (c11, dc11)])
    work = -q*(dc00+2*u*dc01+u**2*dc11)/(2*lapse**2)
    recoil = -q*(c01+u*c11)*b/lapse**2
    assert s.simplify((work+recoil)/lapse-q*d_lapse/lapse**2) == 0
    assert s.simplify(work/lapse-q*d_lapse/lapse**2) != 0


def angular():
    n = s.Matrix(s.symbols("n:3", real=True))
    u = s.Matrix([s.Rational(1, 3), 0, s.Rational(-1, 4)])
    X = s.Matrix([1, *u])
    J = s.eye(4)
    J[0, :] = s.Matrix([[2, 0, s.Rational(1, 2), 0]])
    J[1:, 0] = -u
    g = J.T*eta*J
    a = g.inv()
    N = s.sqrt(-X.dot(g*X))
    D = s.sqrt(-g.det())
    T = J[1:, :]
    assert D == N == 2 and T*a*T.T == s.eye(3)
    # Jets of 1/R and its spatial derivatives at R=1, in the rest frame.
    one = s.eye(3)
    hess = 3*n*n.T-one
    third = [3*(one[:, j]*n.T+n*one[j, :]+one*n[j])-15*n[j]*n*n.T for j in range(3)]
    def gauge(x):
        e = s.eye(4)[:, 1]
        z = s.Matrix([0, *x])
        return e*z.T+z*e.T
    base = s.eye(4)/2
    modes = [
        (base, [-x*base for x in n]),
        (-n[0]*base, [hess[i, 0]*base for i in range(3)]),
        (gauge(-n), [gauge(hess[:, i]) for i in range(3)]),
        (hess[0, 1]*base, [x[0, 1]*base for x in third]),
        (gauge(hess[:, 0]), [gauge(x[:, 0]) for x in third]),
    ]
    columns = []
    for j, (h, grad) in enumerate(modes):
        psi = J.T*h*J
        d = [J.T*sum((T[k, m]*grad[k] for k in range(3)), zero)*J for m in I]
        gauge_div = sum(((a*d[m]*a-a*(a*d[m]).trace()/2)[m, :] for m in I), s.zeros(1, 4))
        # The only polynomial relation used on the unit sphere is n.n=1.
        assert all(s.reduced(x, [n.dot(n)-1], *n)[1] == 0 for x in gauge_div)
        P, W, U = fluxes(g, u, n, d)
        pm, wm, um = [v.applyfunc(lambda x: mean(x, n)) for v in (P, W, U)]
        if j:
            assert pm == wm == zero and um == s.zeros(4, 1)
        else:
            # lambda_0 = 1/N^2 in these axes, r/ell factored out.
            f = N/4
            assert pm == 2*f*X*X.T/N**2 and wm == -psi
            assert um/4 == D*f*X/N**2
            assert -X.dot(g*um)/(4*D) == f
        columns.append((psi, P, W))
    pairings = []
    nonzero_gaps = 0
    for t in (1, 2):
        rows = []
        for a1 in columns:
            row = []
            for a2 in columns:
                val = (a1[t]*a2[0]).trace()
                rev = (a2[t]*a1[0]).trace()
                nonzero_gaps += int(s.reduced(val-rev, [n.dot(n)-1], *n)[1] != 0)
                row.append(mean(val, n))
            rows.append(row)
        B = s.Matrix(rows)
        assert B == B.T
        pairings.append(B)
    assert nonzero_gaps > 0 and pairings[1][1, 1] < 0
    t = s.symbols("t", real=True)
    amp = s.Matrix([1+t, 2*t-1, t**2, 2, t**3])
    for B in pairings:
        primitive = amp.dot(B*amp)/2
        work = amp.dot(B*amp.diff(t))
        assert s.expand(primitive.diff(t)-work) == 0
        assert s.expand(2*primitive.diff(t)-work) != 0
    print("moving shift, 5 modes, 3 fluxes. Mean of all higher fluxes is zero")
    print("dipole wave work per 4*pi:", pairings[1][1, 1],
          "pointwise asymmetric entries:", nonzero_gaps)
    print("both integrated forms symmetric. Factor 1/2 and momentum term retained")


if __name__ == "__main__":
    full_jets()
    normalized_charge()
    angular()
    powers()
