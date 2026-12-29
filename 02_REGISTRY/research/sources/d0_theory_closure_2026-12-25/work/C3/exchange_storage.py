"""Exact local tests for (4413)-(4473). No evolution of the Brill-Lindquist spacetime."""

from fractions import Fraction as F

import sympy as sp


def integrate(p, x, lo=0, hi=1):
    total = 0
    for term in sp.expand(p).as_ordered_terms():
        coeff, degree = term.as_coeff_exponent(x)
        assert not coeff.has(x) and degree != -1
        n = degree+1
        total += coeff*(sp.sympify(hi)**n-sp.sympify(lo)**n)/n
    return sp.cancel(total)


def cut():
    # Spherical harmonic l. Evaluate the Green integral of the commutator
    # using the two radial solutions and their Wronskian -2*l-1.
    x = sp.Symbol("x")
    tested = 0
    for l in range(8):
        c, d = l+2, 3-l
        f = c*x**(-l-1)+d*x**l
        for lo, step, growing in ((3, F(1, 2), False), (11, 5, True)):
            z = (x-lo)/step
            chi = 3*z**2-2*z**3
            if growing:
                chi = 1-chi
            # Formula in divergence form in (4421).
            src = (2*(x**2*chi.diff(x)*f).diff(x)
                   -(x**2*chi.diff(x)).diff(x)*f)
            assert sp.cancel(src-((x*x*(chi*f).diff(x)).diff(x)-l*(l+1)*chi*f)) == 0
            multiplier = x**(-l-1) if growing else x**l
            ans = -integrate(src*multiplier, x, lo, lo+step)/(2*l+1)
            assert ans == (d if growing else c)
            tested += 1
    print("4421/4430:", tested, "radial inversions split growing and decaying parts")


def mixed():
    # The first-order fields are not constant, so replacing a mixed
    # derivative by its spatial divergence costs both product-rule terms.
    u, x, y = sp.symbols("u x y")
    g = u*x**2+x*y**2+u**3*y
    A = sp.Matrix([[-2-u*x, u-y, x+u], [u-y, 1+u, x*y], [x+u, x*y, 2+x]])
    q = sp.Matrix([[3, 1], [1, 2]])
    coords = (u, x, y)
    d = sp.Matrix([g.diff(z) for z in coords])
    source = sum((A*d)[i].diff(z) for i, z in enumerate(coords))
    pr = q*d[1:, 0]-A[1:, 1:]*d[1:, 0]-2*A[1:, 0]*d[0]
    P = sp.Matrix([-A[0, 0]*d[0]]).col_join(pr)
    fix = sum(A[0, i].diff(coords[i])*d[0]-A[0, i].diff(u)*d[i]
              for i in (1, 2))
    lhs = sum((q*d[1:, 0])[i].diff(z) for i, z in enumerate((x, y)))
    divp = sum(P[i].diff(z) for i, z in enumerate(coords))
    assert sp.expand(lhs-source-divp-fix) == 0 and sp.expand(fix) != 0
    assert sp.expand(lhs-source-divp+fix) != 0
    print("4427: two mixed coefficients, time product and spatial divergence signs")


def gauge():
    # A is the four-dimensional inverse matrix. Its spatial block is I.
    # At a unit vector n, H is the Hessian of 1/|Z| with stationary time.
    A = sp.Matrix([[-2, 1, -1, 1], [1, 1, 0, 0], [-1, 0, 1, 0], [1, 0, 0, 1]])
    G = A.inv()
    assert A[0, 0] < 0 and G[0, 0] < 0
    n = sp.Matrix([0, 2, 3, 6])/7
    H = 3*n*n.T-sp.diag(0, 1, 1, 1)
    assert (A*H).trace() == 0
    basis = []
    for a in range(4):
        for b in range(a, 4):
            k = sp.zeros(4)
            k[a, b] = k[b, a] = 1
            basis.append(k)
    # Direct second variation of (2708) at constant G. Divide by sqrt(-det G).
    # The fixed metric and all directions have integer entries on the inverse side.
    def twice_gamma(k, d):
        return [[[sum(int(A[i, l]) * ((a == d)*int(k[b, l])+(b == d)*int(k[a, l])
                                     -(l == d)*int(k[a, b])) for l in range(4))
                  for b in range(4)] for a in range(4)] for i in range(4)]
    active = [(i, j, int(A[i, j])) for i in range(4) for j in range(4) if A[i, j]]
    def prod(C, D):
        return sum(w*(C[a][i][b]*D[b][j][a]-C[a][i][j]*D[b][a][b])
                   for i, j, w in active for a in range(4) for b in range(4))
    jets = [[None]+[twice_gamma(k, d) for d in (1, 2, 3)] for k in basis]
    answer = sp.zeros(10)
    for p, k in enumerate(basis):
        dH = H*A*k-H*(A*k).trace()/2
        ric = (dH+dH.T)/2
        ein = ric-G*(A*ric).trace()/2
        for q, test in enumerate(basis):
            div = sum(H[i, j]*(prod(jets[p][i], jets[q][j])+prod(jets[q][j], jets[p][i]))/4
                      for i in (1, 2, 3) for j in (1, 2, 3))
            assert div == (test*A*ein*A).trace()
            answer[q, p] = div
    assert answer == answer.T and answer.rank() > 0
    # The stationary harmonic mass direction has zero linearized gauge.
    e = sp.eye(4)[:, 0]
    mass = G*(e*e.T)*G-G*G[0, 0]/2
    assert H*A*mass-H*(A*mass).trace()/2 == sp.zeros(4)
    assert answer*sp.Matrix([mass[i, j] for i in range(4) for j in range(i, 4)]) == sp.zeros(10, 1)
    print("4437-4440: 100 direct L variations, nonzero shift, divergence rank", answer.rank())


def work():
    # Compute the signed flux, the energy integral to infinity and a nonzero
    # divergence term independently. The chosen transition has omega=c R^16.
    t = sp.Symbol("t")
    c = F(17, 8**17-4**17)
    checked = 0
    for l in range(7):
        n = l+1
        integral_w = c*F(8**(18-2*n)-4**(18-2*n), 18-2*n)
        prim = F(1, 4**(2*n-1)*(2*n-1))
        tail = F(1, 8**(2*n-1)*(2*n-1))
        integral_xi = c/17*(F(8**(18-2*n)-4**(18-2*n), 18-2*n)-4**17*(prim-tail))+tail
        assert (2*n-1)*integral_xi == integral_w and prim > tail > 0
        a = sp.Matrix([2+t*t, t**3-t+3])
        C = sp.Matrix([[1+t, 1-t], [1-t, -2-t*t]])
        d = a.diff(t)
        flux = -n*integral_w*a.dot(C*d)
        for defect in (0, 3):
            angular = l*(l+1)+defect
            D = integral_xi*(n*n+angular)*a.dot(C*a)/2
            varying = integral_xi*(n*n+angular)*a.dot(C.diff(t)*a)/2
            div = integral_xi*(n*(n-1)-angular)*d.dot(C*a)
            assert sp.expand(flux+D.diff(t)-varying+div) == 0
            assert sp.expand(varying) != 0 and sp.expand(D.diff(t)) != 0
            assert (sp.expand(div) != 0) == bool(defect)
            assert sp.expand(-flux+D.diff(t)-varying+div) != 0
            checked += 1
    print("4442:", checked, "signed exterior integrals, derivative of C and divergence required")


def scales():
    for j in (2, 5, 17, 31):
        s = F(1, j**60)
        ell = s*s
        N, M, a2 = j**6, j**9, s/j**4
        assert N*M*s < F(1, j**40)
        assert N*a2*j**4/(s*M) == F(1, j**3)
        assert (s/j)*a2*j**4/ell == F(1, j)
        assert N*M*a2/s == j**11
        for k in range(1, j+1):
            q = F(k, j)
            assert q*s*N*a2/(ell*q**4) == j*j/q**3
            assert q*s*N*N*a2/(ell*q**4) == j**8/q**3
    print("4471-4473: speed j^-3, slice j^-1, two accumulations j^2/q^3 and j^8/q^3, X^2 j^11")


if __name__ == "__main__":
    cut()
    mixed()
    gauge()
    work()
    scales()
