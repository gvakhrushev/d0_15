"""Exact independent controls for the C3 moving exterior estimates."""

from fractions import Fraction as Q
from itertools import product
import sympy as s


def stationary():
    # The mixed part of the Killing divergence in an arbitrary stationary
    # frame (2398) should have coefficient u^3. Work in diagonal q at a
    # point but keep all components of theta, du and dtheta independent.
    u = s.symbols("u", positive=True)
    k = s.symbols("k:3", positive=True)
    q = s.diag(*k)
    th = s.Matrix(s.symbols("a:3"))
    du = s.Matrix(s.symbols("d:3"))
    w = s.Matrix(s.symbols("w:3"))
    dth = s.Matrix([[0, w[0], w[1]], [-w[0], 0, w[2]], [-w[1], -w[2], 0]])
    xi = s.Matrix([1, *th])
    g = s.diag(0, *k)-u*u*xi*xi.T
    inv = s.diag(0, *q.inv().diagonal())
    inv[1:, 0] = -q.inv()*th
    inv[0, 1:] = inv[1:, 0].T
    inv[0, 0] = -1/u**2+(th.T*q.inv()*th)[0]
    assert (g*inv-s.eye(4)).applyfunc(s.cancel) == s.zeros(4)
    assert s.cancel(g.det()+u*u*q.det()) == 0
    d = s.Matrix([0, *du])
    dxi = -2*u*(d*xi.T-xi*d.T)-u**2*s.diag(0, dth)
    # D/sqrt(det q)=u. The gauge terms with du cancel.
    flux = (u*inv*dxi*inv)[1:, 1:]
    assert (flux+u**3*q.inv()*dth*q.inv()).applyfunc(s.cancel) == s.zeros(3)
    assert s.cancel((flux+u**4*q.inv()*dth*q.inv())[0, 1]) != 0
    print("stationary inverse and determinant OK. Spatial Killing flux power 3. Power 4 fails")


def shift():
    # Chain rule for general components, including acceleration of the
    # moving position. Compare the contraction on a general Hessian.
    t, x, y = s.symbols("t x y")
    q = s.Function("q")(t)
    a, b, c, m = s.symbols("a b c M")
    u = t**2 + 3*t*x**2 + 2*t**2*x + x**4
    G = s.Matrix([[a, b], [b, c]])
    J = s.Matrix([[1, 0], [s.diff(q, t), 1]])
    W = u.subs(x, y+q)
    op = lambda A, H: (A*H).trace()
    L = op(G, s.hessian(u, (t, x))).subs(x, y+q)+m*W.diff(t, 2)
    right = op(J.inv()*G*J.inv().T+s.diag(m, 0), s.hessian(W, (t, y)))
    term = a*q.diff(t, 2)*W.diff(y)
    assert s.expand(L-right+term) == 0
    assert s.expand(L-right) != 0
    print("moving operator residual = 0. Dropping q'' term fails")


def schwarzschild():
    r, m, z = s.symbols("r m z", positive=True)
    R = r+m
    V = (r-m)/(r+m)
    # Direct static Ricci in areal coordinates using the warped product.
    assert s.cancel(V.diff(r, 2)/2+V.diff(r)/R) == 0
    assert s.cancel(1-V-R*V.diff(r)) == 0
    assert s.cancel((R**2*V).diff(r)-2*r) == 0
    # Pull back t,x to t,y with a velocity v. Use the axis x>0.
    v, acc = s.symbols("v acc")
    g = s.diag(-V, 1/V, (R/r)**2, (R/r)**2)
    J = s.eye(4)
    J[1, 0] = -v
    G = J.T*g*J
    inv = J.inv()*g.inv()*J.inv().T
    D = (R/r)**2
    # In the time part of the divergence r_t=-v, v_t=acc. In the
    # spatial part the extra piece relative to unshifted axes is v^2 g^00.
    f = D*inv[0, 1]
    H = -(-v*f.diff(r)+acc*f.diff(v)+(D*(inv[1, 1]-V)).diff(r))/D
    assert s.cancel(H+inv[0, 0]*acc) == 0
    assert G[2, 2] == D
    a = (1-s.cos(z))**2
    assert [a.diff(z, j).subs(z, 0) for j in range(3)] == [0]*3
    J0 = 20
    g22 = (1+1/(J0-a))**2
    peak = s.cancel(g22.diff(z, 2).subs(z, s.pi))
    assert peak == -Q(17, 512)
    A, sig, j = s.symbols("A sigma j", positive=True)
    B = A**4*(1+sig/(A*j))**2
    assert s.simplify(B.diff(j)) < 0
    print("vacuum harmonic translation and H OK. d2/du2 G22(pi) =", peak,
          "B'(J)<0")


def summation():
    # Exact checks of (2419) with theta=1/4, saturated recurrence and
    # beta=1/2. At j=n the two physical radii differ by factor 8.
    runs = 0
    for n in range(1, 81):
        A, total = Q(1), Q(0)
        for j in range(n+1):
            total += A
            A = A/2+Q(1, 8**j)+Q(1, 2**(n-j))
        assert total <= 2*(1+Q(8, 7)+2)
        # b=2^(-2n), a=b^2, s/b=2^k. Compare both branches of
        # (2427), retaining the number of outer time scales.
        b, a = Q(1, 4**n), Q(1, 16**n)
        for k in range(1, 2*n+1):
            ratio, size = 2**k, b*2**k
            error = ratio**2*(a+Q(k+1, ratio*8**n))
            assert error == size**2+size*Q(k+1, 2**n)
            runs += 1
    assert (1+Q(1, 3))*3 == 4
    print("energy recurrence sum <= 58/7. Exact patch rescalings", runs)


def thresholds():
    # h=2^(-6n), mu=h^3. Measure the nonconstant part of (2437)
    # below/above mu. Test all the dyadic sizes with integral exponents.
    runs = 0
    for n, beta in product(range(1, 30), (Q(1, 6), Q(1, 3), Q(1, 2))):
        powers = []
        for k in range(6*n+1):
            # s=2^(-6k), normalize by s^(1+beta).
            p = 6*n+Q(18*n-6*k, 2) if k <= 3*n else 6*n-18*n+6*k
            p = Q(p)-6*k*beta
            assert p.denominator == 1
            powers.append(p)
        peak = min(powers)
        assert peak == powers[3*n] == 6*n*(1-3*beta)
        assert (peak < 0) == (beta > Q(1, 3))
        runs += len(powers)
    print("Morrey powers", runs, "fixed label threshold beta=1/3. Larger fails")


if __name__ == "__main__":
    stationary()
    shift()
    schwarzschild()
    summation()
    thresholds()
