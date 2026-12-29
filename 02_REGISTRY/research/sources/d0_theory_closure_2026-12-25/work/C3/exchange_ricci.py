"""C3. Independent tests of the single Ricci criterion and its B19 start."""

from itertools import product
from math import factorial

import sympy as sy
from sympy.polys.domains import QQ
from sympy.polys.rings import ring


def lapse():
    # Direct substitution into log equations, no assumed sign of scalar R_q.
    f, l, R, a, df, dl = sy.symbols("f l R a df dl", positive=True)
    f2 = (R*f-f**(-7)*a)/8
    # Rewrite the physical lapse equation for N=l/f in q.
    lap_n = sy.Symbol("lap_n")
    lap_l = sy.solve(
        sy.Eq(f**(-4)*(lap_n/f-l*f2/f**2), f**(-12)*a*l/f),
        lap_n)[0]
    target = -R+7*df/f**2+dl/l**2
    actual = -lap_l/l + dl/l**2 - 7*(f2/f-df/f**2)
    assert sy.simplify(actual-target) == 0
    assert sy.simplify(actual+lap_l/l-7*f2/f-target) != 0
    print("1419  lapse cancellation exact, reversed coefficient rejected")


def forms():
    # Moving inner product M, elliptic form L, noncommuting derivatives.
    x = sy.Symbol("x")
    p = sy.Matrix([1+x+3*x*x, -2+x*x, 4-3*x-x*x])
    b = sy.Matrix([[1, 1+x, 0], [0, 1, 1-2*x], [0, 0, 1]])
    d = sy.Matrix([[1, 1, 0], [1, x, 1], [x, 0, 3]])
    M = b.T*b
    L = d.T*M*d
    def jet(a, j=0):
        return a.diff(x, j).subs(x, 0)
    def dot(a, g, c):
        return (a.T*g*c)[0]
    h, h1, h2, g, g1 = jet(p), jet(p, 1), jet(p, 2), jet(M), jet(M, 1)
    values = []
    for lam in (1, 3, 7):
        J = L+lam**2*M
        j, j1 = jet(J), jet(J, 1)
        assert j*g != g*j and j*g1 != g1*j
        y, z = j.inv()*g*h1, j.inv()*g*h
        terms = [dot(h1, g, y), dot(h2, g, z), dot(h1, g1, z),
                 dot(h, g1, y), -dot(z, j1, y)]
        # Differentiate the exact quotient using two univariate polynomials.
        numer = dot(p.diff(x), M*J.adjugate()*M, p)
        denom = J.det()
        lhs = (jet(numer, 1)*jet(denom)-jet(numer)*jet(denom, 1))/jet(denom)**2
        assert all(terms) and lhs == sum(terms)
        values.append((lam, terms[0], y))
        assert values[0][1]-terms[0] == (lam**2-1)*dot(values[0][2], g, y)
        print("1448/1450  lambda", lam, "B_lambda", terms[0], "dJ", lhs)
    assert values[0][1] > values[-1][1] > 0


def symbol():
    # Nonzero frequency. A in TT, v constant. Check pure gauge kernel as well.
    for k in map(sy.Matrix, ([1, 0, 0], [2, -3, 1], [1, 2, 4])):
        r = k.dot(k)
        P = sy.eye(3)-k*k.T/r
        T = sy.Matrix([[1, 2, -3], [2, 4, 1], [-3, 1, -3]])
        A = P*T*P-P*(P*T).trace()/2
        assert A.trace() == 0 and A*k == sy.zeros(3, 1) and A.norm() > 0
        u = P*sy.Matrix([2, 3, -5])
        S = k*u.T + u*k.T
        def ric(tensor):
            return r*tensor - k*(k.T*tensor)-(tensor*k)*k.T
        assert ric(A) == r*A and ric(S) == sy.zeros(3)
        assert S.trace() == 0 and (S*k).norm() > 0
    p = sy.Rational(9, 5)
    assert 2/p > 1 and 3*p/(3-p) == sy.Rational(9, 2) > 4
    print("1433/1443  TT and gauge modes separated, p*=9/2")


R, x, y, z = ring("x,y,z", QQ)
coords = (x, y, z)
ax = range(3)
pairs = list(product(ax, repeat=2))


def trim(f, n=4):
    return R.from_dict({k: v for k, v in f.items() if sum(k) <= n})


def at(f):
    return f.get((0, 0, 0), QQ.zero)


def mul(*args):
    a = R.one
    for b in args:
        a = trim(a*b)
    return a


def power(f, k):
    c = at(f)
    u, v, w = f/c-1, R.one, R.one
    for j in range(1, 5):
        w = mul(w, u)*(k-j+1)/j
        v += w
    return v if c == 1 else v*c**k


def jet_test(poles):
    # f=1+sum(alpha/(2r)) about 0, all selected radii are rational.
    f = R.one
    for p, distance, weight in poles:
        assert sum(i*i for i in p) == distance**2
        b = sum((xx-i)**2 for xx, i in zip(coords, p))/distance**2
        f += power(b, QQ(-1, 2))*QQ(weight, 2*distance)
    d = lambda a, i: a.diff(coords[i])
    dd = lambda a, i, j: d(d(a, i), j)
    assert sum(dd(f, i, i) for i in ax) == 0
    # Compute Ric_gamma and the initial Hessian of N from Christoffel symbols.
    g, gi, n = power(f, 4), power(f, -4), power(f, -1)
    G = {(k, i, j): mul(gi, int(i == k)*d(g, j)+int(j == k)*d(g, i)-int(i == j)*d(g, k))/2
         for k, i, j in product(ax, repeat=3)}
    V1 = {}
    for i, j in pairs:
        P = sum(d(G[k, i, j], k)-d(G[k, i, k], j)
                +sum(mul(G[k, k, a], G[a, i, j])-mul(G[k, j, a], G[a, i, k])
                     for a in ax) for k in ax)
        H = dd(n, i, j)-sum(mul(G[k, i, j], d(n, k)) for k in ax)
        V1[i, j] = trim(mul(gi, n, H-mul(n, P)), 2)
    assert sum(V1[i, i] for i in ax) == 0
    # Differentiate the flat spatial connection before Ricci contraction.
    L = {(k, i, j): d(V1[j, k], i)+d(V1[i, k], j)-d(V1[i, j], k)
         for k, i, j in product(ax, repeat=3)}
    result = sy.Matrix(3, 3, lambda i, j: at(sum(d(L[k, i, j], k)-d(L[k, i, k], j)
                                                   for k in ax)))
    h = sy.Matrix(3, 3, lambda i, j: at(dd(f, i, j)))
    v2 = sy.Matrix(3, 3, lambda i, j: at(dd(power(f, -7), i, j)))
    assert result == v2*h+h*v2-v2.trace()*h
    assert v2.trace() != 0 and h.norm() > 0
    print("1455  poles", len(poles), "trace", result.trace(), "off-diagonal", result[0, 1])
    return result


def radial():
    single = jet_test([((1, 0, 0), 1, 2)])
    assert single == sy.diag(0, sy.Rational(7, 128), sy.Rational(7, 128))
    two = jet_test([((1, 0, 0), 1, 2), ((1, 2, 2), 3, 3)])
    assert two[0, 1] != 0
    jet_test([((1, 2, 2), 3, 1), ((-2, 1, 2), 3, 2), ((0, 3, 4), 5, 4)])
    # Unit pole. Compute the integral from derivatives in radius, before
    # substituting the inverse radius u. Integrate each beta monomial exactly.
    r, u = sy.symbols("r u", positive=True)
    f = 1+1/(2*r)
    def hessian(a):
        return sy.diag(a.diff(r, 2), a.diff(r)/r, a.diff(r)/r)
    h, v = hessian(f), hessian(f**(-7))
    S = v*h+h*v-v.trace()*h
    density = 4*r**2*(S.T*S).trace()/f**2
    integrand = sy.cancel(density.subs(r, 1/(2*u))/(2*u**2))
    polynomial = sy.Poly(sy.cancel(integrand*(1+u)**20), u)
    val = sum(c*factorial(k)*factorial(18-k)/factorial(19)
              for (k,), c in polynomial.terms())
    assert val == sy.Rational(777728, 2078505)
    print("1458  integral/pi", val, "integral", f"{float(val*sy.pi):.12f}")


if __name__ == "__main__":
    lapse()
    forms()
    symbol()
    radial()
