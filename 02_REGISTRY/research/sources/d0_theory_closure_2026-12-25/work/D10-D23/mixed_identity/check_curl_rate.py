"""Exact checks for CURL_RATE and PLANE_LIFT. Python 3 with SymPy."""
from fractions import Fraction as Q
from itertools import combinations, product
import sympy as sp

x, y, z, a, b = sp.symbols("x y z a b", nonzero=True)


def c(u):
    return (u + 1/u)/2


def s(u):
    return (u - 1/u)/(2*sp.I)


def eq(u, v=0):
    assert sp.expand(u-v) == 0


def r(u, v):
    return s(v)*a-s(u)*b


def f(u, v):
    return ((1+c(u))*s(v)*a-(1+c(v))*s(u)*b)/2


def U(n, u):
    return sum(u**(n-1-2*k) for k in range(n))


def two_mesh():
    X, Y = x**2, y**2
    eq(2*f(X, Y), 4*c(x)*c(y)*(2*f(x, y)-r(x, y)))
    K = (3-c(X)-c(Y)-c(X*Y))/2
    eq(2*r(X, Y)-2*f(X, Y),
       K*r(X, Y) + s(X)*s(Y)*s(x*y)*(a-b)
       - 4*c(x)*c(y)*s(x*y)*(s(x)+s(y))*r(x, y))
    eq(r(X, Y), 2*((1+c(x)+c(y))*r(x, y)-2*f(x, y)))
    assert sp.expand(r(X, Y)-((1+c(x)+c(y))*r(x, y)-2*f(x, y))) != 0
    for n in (1, 2, 4, 8, 16):
        eq(U(n, x)*s(x), s(x**n))
        eq(U(2*n, x), 2*c(x)*U(n, x**2))
        eq(z**(2*n)-1, (1+z)*(z-1)*sum(z**(2*k) for k in range(n)))
    print("two scales: (2), (3), (7), including factor 2 in the curl")
    for length in (2, 4, 8):
        out = 2*U(length, x)*U(length, y)*f(x, y)
        n = 2
        while n <= length:
            u, v = x**(length//n), y**(length//n)
            out -= U(n, u)*U(n, v)*r(u, v)
            n *= 2
        eq(2*f(x**length, y**length), out)
    print("whole stencil: all Laurent coefficients for 2, 4, 8")


def row_contraction():
    indices = range(4)
    grad = sp.symbols("g:48")

    def d(i, j, k):
        return grad[16*i+4*j+k] if i < 3 else 0

    def delta(i, j):
        return int(i == j)

    vec = [sum(d(i, l, l)-d(l, l, i) for l in indices) for i in indices]

    def term(k, i, j):
        return vec[i]*delta(j, k)-vec[j]*delta(i, k)-d(i, k, j)+d(j, k, i)

    for i in indices:
        eq(sum(term(k, i, k) for k in indices), 2*vec[i])
    for k in indices:
        for i, j in combinations(indices, 2):
            value = 0
            for t in indices:
                value += sum(d(t, l, l) for l in indices)*(
                    delta(t, i)*delta(k, j)-delta(t, j)*delta(k, i))
                value += (-d(t, t, i)*delta(k, j)+d(t, t, j)*delta(k, i)
                          -delta(t, i)*d(t, k, j)+delta(t, j)*d(t, k, i))
            eq(value, term(k, i, j))
    print("24 angular coefficients, full stationary first jet, trace 2U")


def exponents():
    alpha, beta, eta = Q(61, 125), Q(39, 40), Q(241, 10000)
    sigma = alpha*(beta-alpha)/(3+alpha-beta)
    star = alpha*sigma/(2-sigma)
    assert alpha < beta < min(2*alpha, 1)
    assert 0 < eta < star < sigma < beta-alpha
    assert alpha+sigma == beta-(3-beta)*sigma/alpha
    assert alpha+star == alpha + sigma-(2-alpha-sigma)*star/alpha
    assert 2*alpha+eta == Q(10001, 10000)
    print("sigma", sigma, "eta*", star, "margin", 2*alpha+eta-1)


def plane_lift():
    v = x, y, z
    for i, j in combinations(range(3), 2):
        u, w = v[i], v[j]
        eq((c(u)-c(w))*s(u)*b, 2*f(u, w)-(1+c(u))*r(u, w))
    charts = 0
    for direction in product((-1, 0, 1), repeat=3):
        if not any(direction):
            continue
        for signs in product(*[(1,) if m else (1, -1) for m in direction]):
            chart = [sign*x**m for m, sign in zip(direction, signs)]
            for m, w in zip(direction, chart):
                eq(s(w), m*s(x))
                eq(w**2, x**(2*m))
            for i, j in combinations(range(3), 2):
                eq(s(chart[i])*s(chart[j])*(c(chart[i])-c(chart[j])))
            charts += 1
    assert s(-sp.S.One) == s(sp.S.One) == 0
    assert (1-c(-sp.S.One))*(c(-sp.S.One)-c(sp.S.One)) == -4
    print("signed charts", charts, "alternating mode without finer tests", -4)


if __name__ == "__main__":
    two_mesh()
    row_contraction()
    exponents()
    plane_lift()
