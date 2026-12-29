"""C3 (3086)–(3133). Exact local checks, without evolving the vacuum data."""
from fractions import Fraction as Q
from itertools import product

import sympy as s


def powers():
    # Use rho as base. h=rho^(2/3), ell=rho^2, #nodes=O(rho^-2).
    h = Q(2, 3)
    assert 3-2-1 == 0                 # coarea on one ring for all times
    assert 3-1-2 == 0                 # energy for the two adjacent radii
    assert -5+3+2 == 0                # L4 gradient after filling
    assert 2-2 == 0 and 3-2 == 1     # all areas, all volumes
    assert Q(3, 2)*h == 1             # centered cube error
    # A C^{0,1/2} field of height a incurs a^2*(a^2)^3 in squared L2.
    slope = Q(1, 8)
    value = slope+Q(1, 4)
    assert value == Q(1, 2)-Q(1, 8)
    # Local terms rho^a J^b in (3096) must be integrable over length c*rho.
    def times(P, R):
        return [(i+j, m+n) for i, m in P for j, n in R]

    unit, grad_u, second = [(0, 0)], [(0, 1)], [(-1, 0), (0, 1)]
    u6, gtop = unit+[(1, 1)], unit+[(2, 1)]
    priced = (times(u6, [(-1, 0), (1, 1)])+times(u6, u6)
              +times(gtop, second)+times(gtop, grad_u)
              +times(gtop, gtop)+times(gtop, u6))
    assert all(b <= 2 and a+1-Q(b, 2) >= 0 for a, b in priced)
    assert times(times(gtop, gtop), u6)[-1][1] == 3  # the incorrect extra L6
    print("rho exponents: squared error", 1, "uniform field", value,
          "uniform velocity", slope, "largest local J exponent", max(b for _, b in priced))


I = range(4)
pairs = list(product(I, I))


def gamma(inv, d):
    return [s.Matrix(4, 4, lambda a, j: sum(
        inv[a, k]*(d[i][k, j]+d[j][k, i]-d[k][i, j])/2 for k in I)) for i in I]


def variation(inv, volume, A, B):
    # Cross term in L(A+B)-L(A)-L(B). No Ricci formula used for this side.
    trA, trB = [s.Matrix([v.trace() for v in L]) for L in (A, B)]
    return volume*sum(inv[i, j]*(2*sum(A[i][k, m]*B[j][m, k] for k, m in pairs)
                                    -trA.dot(B[i][:, j])-trB.dot(A[i][:, j]))
                      for i, j in pairs)


def jets():
    # Background with nonzero shift. A rank-one direction gives quartic H=C*(l.x)^4.
    S = s.Matrix([[2, 0, 0, 0], [1, 2, 1, 0], [0, 1, 2, 0], [0, 0, 1, 3]])
    bad = S.copy()
    bad[0, 1] = bad[0, 3] = 1
    tilted = bad.T*s.diag(-1, 1, 1, 1)*bad
    assert tilted[0, 0] < 0 and tilted.inv()[0, 0] >= 0
    g = S.T*s.diag(-1, 1, 1, 1)*S
    a = g.inv()
    assert a[0, 0] < 0 and g[0, 0] < 0 and any(g[0, j] for j in range(1, 4))
    D = s.sqrt(-g.det())
    x0 = s.Matrix([1, 0, 0, 0])
    N2 = -g[0, 0]
    for trial, vec in enumerate([(1, 2, -1), (2, -3, 4), (0, 1, 2)]):
        l = s.Matrix([0, *vec])
        C = s.Matrix(4, 4, lambda i, j: (trial+2)*(i+j+1)**2-(i*j+1)**2)
        A = gamma(a, [v*C for v in l])
        R = s.Matrix(4, 4, lambda i, j: l.dot(A[i][:, j])-l[j]*A[i].trace())
        T = D*(a*R*a-a*(a*R).trace()/2)
        assert R == R.T and T*l == s.zeros(4, 1)
        # Unit sphere and ball integrals divided by 4 pi. For the identity on a
        # smooth annular cutoff, these sphere identities are integrated in radius.
        norm = l.dot(l)
        integrated = (12*norm/15)*T
        wrong = False
        for i in range(1, 4):
            for j in I:
                # <n_i n_b (l.n)^2>=(delta_ib |l|^2+2 l_i l_b)/15
                moment = 12*sum(T[b, j]*(norm*int(i == b)+2*l[i]*l[b])
                                for b in range(1, 4))/15
                assert integrated[i, j] == moment
                wrong |= integrated[i, j] != 0
        assert wrong
        for i in I:
            for j in range(i, 4):
                k = s.zeros(4)
                k[i, j] = k[j, i] = 1
                B = gamma(a, [v*k for v in l])
                # <n_i (l.n)^3>=l_i |l|^2/5
                assert 4*norm*variation(a, D, A, B)/5 == (integrated*k).trace()
        # Linearization of the Freud expression for 16 pi times the charge.
        da = -a*C*a
        def dH(i, j, k):
            t = (a*C).trace()
            return D**2*(t*(a[0, j]*a[i, k]-a[0, k]*a[i, j])
                         +da[0, j]*a[i, k]+a[0, j]*da[i, k]
                         -da[0, k]*a[i, j]-a[0, k]*da[i, j])
        charge = -4*norm/5*sum(l[i]*l[k]*g[0, j]*dH(i, j, k)/D
                               for i, j, k in product(I, repeat=3))
        assert charge == -2*(g*integrated)[0, 0]
        # The gauge term really is needed for the angular integral of a generic jet.
        F = C*a*l-l*(a*C).trace()/2
        assert 2*R == -l.dot(a*l)*C+l*F.T+F*l.T and F != s.zeros(4, 1)
        assert D*R == g*T*g-g*(g*T).trace()/2
    dust = x0*x0.T
    projected = g*dust*g-g*(g*dust).trace()/2
    assert projected == g[:, 0]*g[:, 0].T+N2*g/2
    assert projected != g[:, 0]*g[:, 0].T
    print("3 stationary quartics, 36 spatial moments, 30 variations, 3 charges and gauge terms exact")
    print("time projection: -G00", N2, "nonzero shift, trace reversal retained")


def density():
    # Polynomial regular part with nonconstant gradient and harmonic quadratic.
    x, y, z, r, a = s.symbols("x y z r a", positive=True)
    point = s.Matrix([x, y, z])
    val = 3+2*x-3*y+4*z+7*x*y+3*(x*x-z*z)+2*(x**3-3*x*y**2)
    assert s.expand(sum(s.diff(val, v, 2) for v in point)) == 0
    reg = sum(v*s.diff(val, v) for v in point).expand()
    avg = 0
    for exps, c in s.Poly(reg, x, y, z).terms():
        if any(j % 2 for j in exps):
            continue
        angular = s.prod(s.factorial2(j-1) for j in exps)/s.factorial2(sum(exps)+1)
        avg += c*r**sum(exps)*angular
    assert avg == 0
    q0 = -s.Integer(2)*3*r**2*(avg/r-a/(2*r*r))
    assert s.simplify(q0-3*a) == 0
    # Squared gradient of the singular part on the shell [4rho,8rho].
    rho = s.symbols("rho", positive=True)
    integral = s.integrate(4*s.pi*r**2*(a/(2*r*r))**2, (r, 4*rho, 8*rho))
    assert integral == s.pi*a**2/(8*rho)
    print("harmonic flux", avg, "mass", q0, "squared monopole gradient", integral)


if __name__ == "__main__":
    powers()
    jets()
    density()
