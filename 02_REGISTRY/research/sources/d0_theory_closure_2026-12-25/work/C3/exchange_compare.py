"""Independent exact tests of the shift and the transported corrector.

Frozen coefficients are used only for the high-frequency algebra test.
Also check a variable-coefficient identity with noncommuting factors.
"""
from random import Random

import sympy as s


def shift(seed):
    # At a fixed point b=I.  Choose independent symmetric first
    # derivatives subject to d_i(sqrt(det b)*b^ij)=0 at that point.
    rng = Random(seed)
    d = range(3)
    val = lambda: s.Rational(rng.randint(-9, 9), 7)

    def sym():
        a = s.Matrix(3, 3, lambda i, j: val())
        return a+a.T

    def tf(a):
        return a-s.eye(3)*a.trace()/3

    k = tf(sym())
    n = s.Rational(5, 6)
    dn = s.Matrix([val() for i in d])
    da = [sym() for i in d]
    for j in d:
        da[j][j, j] -= sum(da[i][i, j] for i in d)
    db = [g.trace()*s.eye(3)-g for g in da]
    gamma = [s.Matrix(3, 3, lambda i, j: (db[i][j, a]+db[j][i, a]-db[a][i, j])/2)
             for a in d]
    assert all(m.trace() == 0 for m in gamma)
    dk = [tf(sym())+(g*k).trace()*s.eye(3)/3 for g in db]
    div_k = s.Matrix([sum(dk[i][i, j]-
                         sum(gamma[a][i, i]*k[a, j]+gamma[a][i, j]*k[i, a]
                             for a in d) for i in d) for j in d])
    # Differentiate sqrt(det b)*b^ij, holding the *old* x fixed,
    # using bdot=2 n k, trace_b k=0. beta=-Ydot.
    raw = s.zeros(3, 1)
    for i in d:
        g = db[i]
        raw += (-2*(dn[i]*k+n*(dk[i]-g*k-k*g+g.trace()*k/2)))[i, :].T
    conn = 2*n*s.Matrix([(m*k).trace() for m in gamma])
    corrected = conn-2*k*dn-2*n*div_k
    assert raw == corrected
    assert conn.norm() != 0 and div_k.norm() != 0


def frob(u):
    return s.sqrt(s.expand(sum(v*s.conjugate(v) for v in u)))


def frozen(j):
    q = s.Rational
    mu = s.Integer(5)
    b = s.diag(1, q(1, 2), 2)
    a = b.inv()
    n = q(3, 4)
    # Nonzero shift; W = v+beta, in coordinates with n>0.
    beta = s.Matrix([q(-1, 7), 0, q(1, 13)])
    vel = s.Matrix([q(1, 3), q(-1, 4), q(1, 6)])-beta
    h = vel+beta
    assert (h.T*b*h)[0] < n*n
    xi = j*s.Matrix([1, -2, 3])
    k2 = (xi.T*a*xi)[0]
    t = s.I*h.dot(xi)
    hess = -xi*xi.T
    scalar = q(7, 11)
    d = s.Matrix([1, 3, -2])
    f = s.diag(2, -1, 5)
    u = -scalar/(k2+mu)
    w = -d/(k2+mu)
    B = s.I*((b*w)*xi.T+xi*(b*w).T)
    F = hess*u+f
    positive = mu+n*k2/2+t*t/(2*n)
    assert positive > mu
    z = (F-t*B/(2*n))/positive
    p = -(t*z+B)/(2*n)
    assert -t*z == 2*n*p+B
    assert -t*p == -n*k2*z/2+F-mu*z
    weighted = s.sqrt(1+k2)*frob(z)+frob(p)
    missed = frob(hess*u)
    assert weighted < 15/j and missed > q(1, 4)
    assert t != s.I*vel.dot(xi)
    assert -s.I*vel.dot(xi)*z != 2*n*p+B
    print(f"{j} {float(positive):.6g} {float(weighted):.9f} {float(missed):.7f}")


def variable():
    x = s.symbols("x", real=True)
    n = 2+x*x
    speed = (1+x)/3
    mu = 13
    w = lambda fn: speed*s.diff(fn, x)
    z = x**5-x**3+3
    B = x**4+1
    lap = s.diff(z, x, 2)/(1+x*x)
    F = mu*z-n*lap/2+w(w(z)/(2*n))+w(B/(2*n))
    p = -(w(z)+B)/(2*n)
    assert s.cancel(-w(p)+mu*z-n*lap/2-F) == 0
    assert s.cancel(-w(p)-(w(w(z))+w(B))/(2*n)) != 0
    # timelike gap disappears at light speed along the covector
    t = s.symbols("t", real=True)
    symbol = n/2-(t*n)**2/(2*n)
    assert all(s.cancel(symbol.subs(t, v)) == 0 for v in (-1, 1))


if __name__ == "__main__":
    for seed in range(16):
        shift(seed)
    print("1285: 48 components in 16 exact jets, including the momentum constraint")
    variable()
    print("1296-1297: variable coefficients exact; dropped commutator fails")
    print("frequency, positive symbol with mu, H1(z0)+L2(P0), omitted lapse term")
    for j in (1, 4, 16, 64, 256, 1024):
        frozen(j)
    print("timelike symbol positive, principal symbol zero for aligned null transport")
