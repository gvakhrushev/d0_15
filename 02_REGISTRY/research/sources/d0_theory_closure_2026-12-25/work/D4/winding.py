"""Д4. Целая кратность, масса и перенос заряда. Без чисел с плавающей точкой."""
from fractions import Fraction as Q
from math import factorial
import sympy as s
from one_order import decimal, deriv, exact_integral, mult, later, number, retained_order


def moments(n=1024, k=10):
    half = Q(1, 2*n)
    v, d = Q(0), Q(0)
    for i in range(n):
        c = (2*i+1)*half
        w = [c**4, 4*c**3, 6*c*c, 4*c, Q(1)]
        f = [-deriv(j, c)/factorial(j) for j in range(k+1)]
        f[0] += 1
        fp = [j*f[j] for j in range(1, k+1)]
        v += exact_integral(mult(w, mult(f[:-1], f[:-1])), half)
        d += exact_integral(mult(w, mult(fp, fp)), half)
    errs = [Q(2**(m*(m+1)//2), factorial(k))*half**k for m in (k, k+1)]
    assert max(errs) < Q(1, 100)
    return (v-3*errs[0], v+3*errs[0]), (d-5*errs[1], d+5*errs[1])


def direct(q=13):
    # Direct count of triangular addresses; P is decreasing.
    cells = 256
    err = Q(2*(q+1), 2**q)
    ys = [Q(later(Q(i, cells), q), number(q)) for i in range(cells+1)]
    lo, hi = Q(), Q()
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        w = Q((i+1)**5-i**5, 5*cells**5)
        lo += w*b*b
        hi += w*min(Q(1), a+err)**2
    return lo, hi


def show(name, pair, digits=17):
    a, b = pair
    assert 0 < a < b
    print(name, decimal(a, digits=digits), decimal(b, True, digits))


def numerical():
    retained_order()
    (q, z), (i, j) = moments()
    lo, hi = direct()
    assert lo < q < z < hi
    show('independent count on 78 bits', (lo, hi), 6)
    show('|J| = |Q|', (q, z))
    show('gradient I', (i, j))
    show('limit R M', ((q+i)/2, (z+j)/2))
    show('limit |J| / (R M)', (2*q/(z+j), 2*z/(q+i)))
    prev = None
    for r in (4, 16, 256, 1024):
        a = Q(1, r)
        u = 1+3*a*a
        assert a*a*(Q(9, 4)*u + Q(3, 16)) + Q(3, 80)*a**4 <= 3*a*a
        assert Q(9, 4)+Q(21, 16)+Q(21, 80)*a*a < 4
        m = ((i+q/u**7)/2/r, ((j*u+z)/2+Q(2, 35)*a*a)/r)
        h = z/m[0]**2
        show('M at R='+str(r), m, 12)
        show('|J| / M^2', (q/m[1]**2, h), 6)
        if prev is not None:
            assert prev > m[1]
        prev = m[0]


def initial_identities():
    x, y, z = X = s.symbols('x y z', real=True)
    R = s.sqrt(x*x+y*y+z*z)
    a, b = s.symbols('a b', real=True)
    r = s.symbols('r', positive=True)
    n = s.Matrix(X)/R
    Y = s.Matrix([-y, x, 0])
    f = s.Function('f')(r)
    w = s.Function('b')(r)
    B = w.subs(r, R)*(n*Y.T+Y*n.T)
    assert B.trace().expand() == 0
    U = s.Matrix([x, y])*f.subs(r, R)
    J = s.Matrix([[0, -1], [1, 0]])
    assert (J*J).equals(-s.eye(2))
    rho2 = x*x+y*y
    for j in range(3):
        d = sum(B[i, j].diff(X[i]) for i in range(3))
        assert s.simplify(d-Y[j]*(w.diff(r)+4*w/r).subs(r, R)) == 0
        assert s.simplify((J*U).dot(U.diff(X[j]))-Y[j]*f.subs(r, R)**2) == 0
    assert s.simplify((B.T*B).trace()-2*rho2*w.subs(r, R)**2) == 0
    g = sum(U.diff(q).dot(U.diff(q)) for q in X)
    assert s.simplify(g-(2*f*f+2*rho2*f*f.diff(r)/r+rho2*f.diff(r)**2).subs(r, R)) == 0
    u = s.Function('u')(r)
    B0 = 3*u/r**4
    assert s.simplify(B0.diff(r)+4*B0/r-3*u.diff(r)/r**4) == 0
    for m in (1, 2, 3, 8, 9):
        G = (x+s.I*y)**m
        assert s.expand(x*G.diff(y)-y*G.diff(x)-s.I*m*G) == 0
    assert s.simplify((r**3*f**2).diff(r)-(3*r*r*f**2+2*r**3*f*f.diff(r))) == 0
    print('axial current, trace, all momentum rows, gradient, tensor norm, winding: exact')


def shell():
    # s2, s1, sr: k, its cross correction, and the added divergence solution
    t, R, u, v = s.symbols('t R u v', real=True)
    s0, s1, sr, p0, pr, d0, dr = s.symbols('s0 s1 sr p0 pr d0 dr')
    old = s.sqrt(1-t*t)
    pp, dd = old*p0+t*pr, old*d0+t*dr
    kk = old**2*s0+old*t*s1+t*t*sr
    assert s.expand(pp*dd-(old**2*p0*d0+old*t*(p0*dr+pr*d0)+t*t*pr*dr)) == 0
    # Linearization at the old solution. Laplacian terms are -8 Delta u and -8 Delta v.
    B = s0*s0+3*p0*p0
    D = 1+t*u+t*t*v
    C = (B+3*d0*d0)*D-3*dd**2*D-(kk**2+3*pp**2)*D**(-7)
    F1 = 6*d0*dr+2*s0*s1+6*p0*pr
    F2 = 3*(dr**2-d0**2)+2*s0*(sr-s0)+s1**2+3*(pr**2-p0**2)
    F2 += (6*d0*dr-7*(2*s0*s1+6*p0*pr))*u+28*B*u**2
    assert s.expand(C.diff(t).subs(t, 0)-8*B*u+F1) == 0
    assert s.expand(C.diff(t, 2).subs(t, 0)/2-8*B*v+F2) == 0
    fail = s.expand((old**2*s0+t*t*sr)**2-kk**2)
    assert s.expand(fail.diff(t).subs(t, 0)+2*s0*s1) == 0
    assert s.expand(F2.subs({dr:0, pr:0, sr:0, u:0, s1:0})+
                    3*d0*d0+3*p0*p0+2*s0*s0) == 0
    print('charge-preserving perturbation: two exact coefficients, missing cross term detected')


if __name__ == '__main__':
    initial_identities()
    shell()
    numerical()
