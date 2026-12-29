"""C3. Exact and numerical tests for the modified initial lapse."""

from fractions import Fraction as Q
from itertools import product
from math import fsum, sqrt
import sympy as s


def acceleration():
    # Use independent jets, not a special radial profile.
    f, D = s.symbols("f D", positive=True)
    x, y = s.Matrix(s.symbols("x:3")), s.Matrix(s.symbols("y:3"))
    B, C = (s.Matrix(3, 3, s.symbols(f"{c}:9")) for c in ("b", "c"))
    B, C = B+B.T, C+C.T
    B = B-s.eye(3)*B.trace()/3
    N = 2*D/f-1

    def quad(v):
        return 6*v*v.T-2*v.dot(v)*s.eye(3)

    def test(n):
        grad = n.diff(f)*x+n.diff(D)*y
        hess = (n.diff(f)*B+n.diff(D)*C+n.diff(f, 2)*x*x.T
                + n.diff(D, 2)*y*y.T+n.diff(D, f)*(x*y.T+y*x.T))
        geom = hess-2*(x*grad.T+grad*x.T-x.dot(grad)*s.eye(3))/f
        return geom-n*(-2*B/f+quad(x)/f**2)

    rhs = 2*C/f+(-quad(y)+quad(x-y)-2*(f-D)*B)/f**2
    assert (test(N)-rhs).applyfunc(s.cancel) == s.zeros(3)
    assert s.cancel((test(D/f)-rhs)[0, 1]) != 0
    a, b, c, m = s.symbols("a b c m", positive=True)
    r = s.sqrt(a*a+b*b+c*c)
    P = m/(2*r)
    grad = s.Matrix([P.diff(i) for i in (a, b, c)])
    Hp = s.hessian(P, (a, b, c))
    assert (quad(grad)-2*P*Hp).applyfunc(s.factor) == s.zeros(3)
    assert s.factor((quad(grad)-2*(P+1)*Hp)[0, 1]) != 0
    print("spatial acceleration 9/9. Single pole cancellation 9/9.",
          "Wrong lapse and mismatched constant fail")


def gauge():
    # Differentiate the densitized inverse to second order at rest
    # in independent nonspherical spatial data.
    N = s.Symbol("N", positive=True)
    T = s.Matrix([[2, 1, 1], [1, 3, -2], [1, -2, 5]])
    assert T.det() > 0
    inv = s.diag(-1/N**2, T.inv())
    u = s.Matrix(4, 4, s.symbols("v:16"))
    u += u.T
    dd = inv*(inv*u).trace()/2-inv*u*inv
    Hdot = -dd[:, 0]
    t0 = 2*N**4*Hdot[0]-N**2*(T.inv()*u[1:, 1:]).trace()
    assert s.cancel(t0-u[0, 0]) == 0
    assert (-N**2*T*Hdot[1:, :]-u[0, 1:].T).applyfunc(s.cancel) == s.zeros(3, 1)
    assert s.cancel(2*N**4*Hdot[0]-u[0, 0]) != 0
    print("time and shift identities 4/4. Omitting spatial trace fails")


def orders():
    # Force all complete cubic shells to have exact second moments.
    P = range(-10, 11)
    counts = {}
    for x in product(P, repeat=3):
        r2 = sum(z*z for z in x)
        if r2:
            M = counts.setdefault(r2, [0]*10)
            M[0] += 1
            for i, j in product(range(3), repeat=2):
                M[1+3*i+j] += x[i]*x[j]
    for r2, M in counts.items():
        for i, j in product(range(3), repeat=2):
            assert 3*M[1+3*i+j] == (i == j)*M[0]*r2
    r, A, alpha = s.symbols("r A alpha", positive=True)
    assert s.cancel(4*(alpha/(2*r)).diff(r, 3)/A+12*alpha/(A*r**4)) == 0
    for k in range(1, 33):
        h = Q(1, 4**k)
        ell = h**3
        for d in (ell, Q(1, 8**k), h):
            price = (d**3/ell)*(1+ell/d**2)**2
            assert price <= 2*(d**3/ell+ell/d)
            if d*d == ell:
                assert price == 4*d
        assert h**(-3)*h**3*(h**3/h**4)**2 == h**(-2)
    print("cubic shells", len(counts), "mean coefficient -12.",
          "Old energy power -2. Intermediate flux power 3/2")


def lattice(n):
    # sigma=(1-|p|^2)_+^8.  Compare two differentiated preparatory
    # sums at p=(1/4,0,0) and the actual value with the continuum.
    h = 1/n
    val, jets, deriv = [], [], []
    for i, j, k in product(range(-n+1, n), repeat=3):
        b = n*n-i*i-j*j-k*k
        d = i-n//4
        r2 = d*d+j*j+k*k
        if b > 0 and r2 > 0:
            p = b*h*h
            R = sqrt(r2)*h
            val.append(p**8/(2*R))
            jets.append(p**8*d*h/(2*R**3))
            deriv.append(-8*i*h*p**7/R)
    x = s.Symbol("x")
    r = s.Rational(1, 4)
    f = (1-x*x)**8
    exact = 2*s.pi*(s.integrate(x*x*f, (x, 0, r))/r+s.integrate(x*f, (x, r, 1)))
    dv = (fsum(val)*h**3-float(exact))/h**2
    dd = (fsum(jets)-fsum(deriv))*h
    assert abs(dv) < 2 and abs(dd) < 6
    print(f"n={n:2d} value error / h^2 = {dv:+.6f}, gradient mismatch / h^2 = {dd:+.6f}")


if __name__ == "__main__":
    acceleration()
    gauge()
    orders()
    for n in (8, 16, 24, 32):
        lattice(n)
