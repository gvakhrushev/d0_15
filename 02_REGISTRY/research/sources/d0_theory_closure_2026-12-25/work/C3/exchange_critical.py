"""C3. Division by the lapse, exact end adjustment and a hierarchy of annuli."""

from itertools import product
from math import log, log1p

import sympy as s


def weighted():
    # At a single Euclidean point. Use N''=R N, a''=alpha R a.
    N, a, R, alpha, dR, K, x = s.symbols("N a R alpha dR K x", positive=True)
    n, b, Y = s.symbols("n b Y")
    N0 = N*(1+n*x+R*x**2/2)
    a0 = a*(1+b*x+alpha*R*x**2/2)
    y = Y+3*x+5*x*x
    val = lambda f: f.subs(x, 0)
    lhs = val(((N0*a0*y).diff(x, 2)-alpha*R*N0*a0*y
               -2*K*(N0*a0.diff(x)).diff(x)-alpha*a0*dR)/(N*a))
    rhs = val(y.diff(x, 2)+2*(n+b)*y.diff(x)+(R+2*n*b)*y)-2*K*(alpha*R+n*b)-alpha*dR/N
    assert s.simplify(lhs-rhs) == 0
    assert s.expand(rhs).coeff(Y) == R+2*n*b
    print("1518  divided equation, coefficient of Y", s.expand(lhs).coeff(Y))


def pairing():
    # Spatially varying diagonal recording, point x=0, initial gamma flat.
    x, t = s.symbols("x t")
    n = 2+x+2*x*x + t*(3+5*x)
    w = 2*x-3*x*x+t*(3*x+7*x*x)
    k = [1, 2+x+4*x*x, -3-x-4*x*x]
    axes = range(3)
    put = lambda f: s.sympify(f).xreplace({x:s.Integer(0), t:s.Integer(0)})
    # Start at a trace-free div-free K, set gamma_dot=2*N*K and K_dot by evolution.
    v = [t*n.subs(t, 0)*a for a in k]
    kt = [a+t*(int(i == 0)*4+2*n.subs(t, 0)*a*a) for i, a in enumerate(k)]
    # Christoffel symbols directly for exp(2*V_i), V_i=v_i+2w
    coeff = [a+2*w for a in v]
    gamma = [s.exp(2*a) for a in coeff]
    def part(f, i):
        return f.diff(x) if i == 0 else s.Integer(0)
    C = {(a, i, j): (int(a == j)*part(gamma[a], i)
                      +int(a == i)*part(gamma[a], j)
                      -int(i == j)*part(gamma[i], a))/(2*gamma[a])
         for a, i, j in product(axes, repeat=3)}
    ric = [sum(part(C[a, j, j], a)-part(C[a, a, j], j)
               +sum(C[a, a, b]*C[b, j, j]-C[a, j, b]*C[b, a, j] for b in axes)
               for a in axes) for j in axes]
    Z = sum(s.exp(-4*v[i])*kt[i]*ric[i]/n for i in axes)
    lhs = put(Z.diff(t))
    Q = put(2*w.diff(x, 2)+4*w.diff(x)**2)
    # Scalar and tensor variation in (1521), (1522).
    terms = [0]*8
    for i in axes:
        K, P, N = put(k[i]), put(ric[i]), put(n)
        conn = (1 if i == 0 else -1)*put((n*k[i]).diff(x))
        ricdot = (1 if i == 0 else -1)*put((n*k[i]).diff(x, 2))
        terms[0] += K*ricdot/N
        terms[1] -= 2*int(i == 0)*K*put(w.diff(x, 2, t))/N
        terms[2] += 2*K*conn*put(w.diff(x))/N
        terms[3] += 8*int(i == 0)*K*put(w.diff(x))*put(w.diff(x, t))/N
        terms[4] -= 2*Q*K*K
        terms[5] += P*put(kt[i].diff(t))/N
        terms[6] -= 4*P*K**2
        terms[7] -= P*put(n.diff(t))*K/N**2
    assert lhs == sum(terms) and all(terms)
    print("1521/1522  spatial and time terms", *terms, "sum", lhs)


def periodic():
    # Exact means over x; Laurent variable represents exp(i*x).
    z = s.Symbol("z")
    deriv = lambda f: s.I*z*s.diff(f, z)
    avg = lambda f: s.expand(f).coeff(z, 0)
    n = 3+(z+1/z)/2
    k = (z-1/z)/(2*s.I)+(z*z+1/z**2)/3
    # K=diag(0,k,-k). Take spatial cutoff chi=N at this time only.
    # Dot Ric_gamma = -d_x^2(N*K), mixed derivative contraction vanishes.
    direct = -2*avg(n*k*deriv(deriv(n*k)))
    principal = 2*avg(n**2*deriv(k)**2)
    correction = 2*avg(2*n*deriv(k)*deriv(n)*k + deriv(n)**2*k**2)
    assert direct == principal+correction and correction != 0
    print("1524  periodic mean", direct, "principal", principal, "remainder", correction)


def ends():
    # Three poles with mutual distances 3,4,5.
    p = [s.Matrix(v) for v in ((0, 0, 0), (3, 0, 0), (0, 4, 0))]
    a = s.Matrix([s.Rational(1, 4), s.Rational(1, 8), s.Rational(1, 2)])
    r = range(3)
    B = s.Matrix(3, 3, lambda i, j: 1/(p[i]-p[j]).norm() if i != j else 0)
    b = s.Matrix(s.symbols("b0:3"))
    G = lambda x: x + s.diag(*x)*B*x
    J = G(b).jacobian(b).subs(dict(zip(b, a)))
    assert all(J[i, i]-sum(J[j, i] for j in r if j != i) == 1 for i in r)
    v = J.T.inv()*s.ones(3, 1)
    signs = []
    for point in (s.Matrix([0, 0, s.Rational(1, 32)]), s.Matrix([0, 0, 12])):
        sample = s.Matrix([1/(point-q).norm() for q in p])
        slope = -J.inv()*s.diag(*a)*sample
        u = s.symbols("u")
        changed = a+u*slope
        residual = G(changed)+u*s.diag(*changed)*sample-G(a)
        assert residual.diff(u).subs(u, 0).applyfunc(s.simplify).is_zero_matrix
        L = 1-v.dot(s.diag(*a)*sample)
        assert s.simplify(1+sum(slope)-L) == 0
        signs.append(float(L))
    assert signs[0] < -1 and signs[1] > 0.5
    print("1535/1536  det", J.det(), "outer signs", *(f"{x:.7f}" for x in signs))


def hierarchy():
    for n in [2, 4, 8, 32, 128]:
        eps, m = n**(-4), n**5
        length = m*log1p(eps)
        cost = m*eps**1.5
        lower = (log(eps)-4*length+m*log(8))/log(10)
        assert cost == 1/n and length >= n-1/n and lower > 0
        # These are explicit scale factors, not numerical solutions of (1529).
        print(f"n={n:3d}  log(h_J)={length:.6f}  J*e^(3/2)={cost:.7f}  "
              f"log10(e*h_J^-4*8^J)={lower:.4e}")


if __name__ == "__main__":
    weighted()
    pairing()
    periodic()
    ends()
    hierarchy()
