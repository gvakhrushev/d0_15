"""Finite identities in (2641)–(2680). No numerical Einstein evolution."""

from fractions import Fraction as Q
from math import comb
import sympy as s


def vacuum_test():
    # Arbitrary shift and arbitrary first jets, all divisions rational.
    g = s.Matrix([[-6, 1, -1, 2], [1, 3, 1, 0], [-1, 1, 4, 1], [2, 0, 1, 3]])
    a = g.inv()
    ids = range(4)
    x = [s.Matrix(4, 4, lambda i, j: (r+1)**(1+abs(i-j)) + (i+1)*(j+1))
         for r in ids]
    b = [-a*p*a for p in x]
    c = [(a*p).trace() for p in x]
    H = lambda i, r, j, k: a[i, j]*a[r, k]-a[i, k]*a[r, j]
    u = s.MutableDenseNDimArray.zeros(4, 4, 4)
    for i in ids:
        for r in ids:
            for j in ids:
                u[i, r, j] = -g.det()*sum(
                    c[k]*H(i, r, j, k)
                    + b[k][i, j]*a[r, k]+a[i, j]*b[k][r, k]
                    - b[k][i, k]*a[r, j]-a[i, k]*b[k][r, j] for k in ids)
    p = s.Matrix(4, 4, lambda i, j: (i+2)*(j+2) if i*j else 0)
    assert all(u[i, r, j]+u[r, i, j] == 0 for i in ids for r in ids for j in ids)
    test = lambda j: sum(p[i, r]*u[i, r, j] for i in ids for r in ids)
    assert [test(j) for j in ids] == [0]*4
    p[1, 2] += 1
    assert any(test(j) for j in ids)
    # H^{i0b0} must not see lapse or shift.
    h = s.Matrix(3, 3, lambda i, j: -g.det()*H(i+1, 0, j+1, 0))
    assert h == -g[1:, 1:].adjugate()
    # Test the trace operator on all six independent entries.
    pairs = [(i, j) for i in range(3) for j in range(i, 3)]
    y = s.symbols("x:6")
    e = s.Matrix(3, 3, lambda i, j: y[pairs.index((min(i, j), max(i, j)))])
    t = e.trace()*s.eye(3)-e
    determinant = s.Matrix([t[i, j] for i, j in pairs]).jacobian(y).det()
    assert determinant == -2
    print("LL. Symmetric Hessian cancels in all 4 columns. Non-gradient control fails.")
    print("shift-independent initial block verified. Trace determinant", determinant)


def balance():
    # Two modes of the 1D wave equation cut by a compact polynomial.
    # This checks signs, the time weight and the endpoint without a time cutoff.
    t, x = s.symbols("t x")
    v = (t-x)**3+(t+x)**3
    assert s.diff(v, t, 2) == s.diff(v, x, 2)
    # v(0)=0 but v_t(0) != 0. Keep that term in the energy identity.
    assert v.subs(t, 0) == 0
    cut = (1-x*x)**3
    w = cut*v
    f = -2*s.diff(cut, x)*s.diff(v, x)-s.diff(cut, x, 2)*v
    assert s.expand(s.diff(w, t, 2)-s.diff(w, x, 2)-f) == 0

    def integral(q):
        return s.integrate(s.expand(q), (x, -1, 1), (t, 0, 1))

    density = (s.diff(w, t)**2+s.diff(w, x)**2)/2
    e = integral(density)-integral(density.subs(t, 0))
    j = integral((1-t)*f*s.diff(w, t))
    assert e == j and e != 0
    assert e != integral(f*s.diff(w, t))
    end = s.integrate(w.subs(t, 1)**2, (x, -1, 1))/2
    diff = integral((1-t)*(cut**2*(s.diff(v, t)**2-s.diff(v, x)**2)
                            -2*cut*v*s.diff(cut, x)*s.diff(v, x)))
    assert diff == end and end > 0
    print("weighted energy minus initial", e, "positive endpoint", end)


def averaging():
    # Derivative of a normalized box = difference of two point masses.
    coefficients = [Q(1)]
    variation = Q(0)
    for j in range(65):
        assert coefficients == [Q((-1)**i*comb(j, i), 8**j) for i in range(j+1)]
        assert sum(map(abs, coefficients)) == Q(1, 4)**j
        variation += sum(map(abs, coefficients))
        # Difference, rho=8 in normalized units, relative cost 1/4.
        coefficients = [(a-b)/8 for a, b in
                        zip(coefficients+[Q(0)], [Q(0)]+coefficients)]
    assert variation < 2
    eps, eta = Q(1, 300), Q(1, 100)
    early = (1-2*eps)+(4-eta)+(5-eta-3)
    assert early >= 7-3*eta
    assert 3+6+3 == 12
    print("64 box derivatives. Early work exponents", early, 12)


def clocks():
    t = s.Symbol("t")
    g = s.Function("g")
    f = s.Function("f")(t)
    p = s.diff(f, t)
    a = s.diff(p, t)
    b = s.diff(a, t)
    z = s.Symbol("z")
    d = s.diff(g(z), z).subs(z, f)
    dd = s.diff(g(z), z, 2).subs(z, f)
    assert s.expand(s.diff(g(f)*p**2, t, 2)
                    - ((2*a**2+2*p*b)*g(f)+5*p**2*a*d+p**4*dd)) == 0
    u = s.Matrix([1, -4, 2])
    v = s.Matrix([[6, 1, 1], [1, 5, -1], [1, -1, 2]])
    assert (v-(p*u)*(p*u).T/(-3*p**2)-(v+u*u.T/3)).applyfunc(s.cancel) == s.zeros(3)
    print("proper clock. Rest metric unchanged, third time derivative coefficient 2*f'*g00")


if __name__ == "__main__":
    vacuum_test()
    balance()
    averaging()
    clocks()
