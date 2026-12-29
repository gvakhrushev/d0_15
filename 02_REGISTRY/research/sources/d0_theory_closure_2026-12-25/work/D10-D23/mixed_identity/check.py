"""Точная проверка формул свободной строки y в стационарной задаче."""
from functools import lru_cache
from itertools import permutations, product

from sympy import Matrix, Rational as Q, eye, symbols, zeros, cancel

CYC = ((0, 1, 2), (1, 2, 0), (2, 0, 1))
Z = (0, 0, 0)
P = (
    Matrix([[1, 0, 0], [0, 1, 0]]),
    Matrix([[1, 0, 0], [0, 0, 1]]),
    Matrix([[0, 1, 1]]),
)


def shift(p, i, t):
    return tuple(x+t if k == i else x for k, x in enumerate(p))


def D(f, p, i, t=1):
    return (f(shift(p, i, t))-f(shift(p, i, -t)))/(2*t)


def C(f, p, i, t=1):
    return (2*f(p)+f(shift(p, i, t))+f(shift(p, i, -t)))/4


def trapezoid(u, p, i, j):
    return (D(lambda q: C(lambda r: u(r)[:, j], q, j), p, i)
            - D(lambda q: C(lambda r: u(r)[:, i], q, i), p, j))


def laurent():
    # Символы на дочерней сетке. У правой части нет делителей M.
    x, y, z = symbols("x y z")
    u, v = symbols("u v")  # i и j
    d = lambda a: (a-1/a)/2
    chi = lambda a: (a+1/a)/2
    c = lambda a: (1+chi(a))/2
    m = lambda a: (1+a)/2
    r = d(x)*v-d(y)*u
    r2 = (d(x**2)*v-d(y**2)*u)/2
    f = d(x)*c(y)*v-d(y)*c(x)*u
    a = m(z)*r
    a2 = m(z**2)*r2
    for w, q in [(x, d(y)*u), (y, d(x)*v)]:
        h = (c(y)-c(x))*q
        assert cancel(f-(c(x if w == y else y)*r+h)) == 0
        assert cancel(r2-(chi(w)*r-2*h)) == 0
        assert cancel(r2-(a2-(z-1)*chi(w)*a+(z**2-1)*h)) == 0
        assert cancel(2*f-(1+chi(x)+chi(y))*r+r2) == 0
    dets = [abs(P[i].col_join(P[j])[:3, :].det()) for i, j, k in CYC]
    # У пары 01 две совпадающие строки. Выбираем 3 независимые.
    dets[0] = abs(P[0].col_join(P[1][1, :]).det())
    assert dets == [1, 1, 1]
    print("Laurent identities: both columns, child to parent including z=-1")
    print("Five scalar fields: absolute determinants", *dets)


def loops(data, x):
    """Ск19,21–23,35. Пространство записано первым, время последним."""
    def inputs(point):
        u, rho, sigma, ell = data(point)
        e = (u/rho).row_join(zeros(3, 1)).col_join(sigma.T.row_join(Matrix([rho])))
        return e, ell

    e, _ = inputs(x)
    b, det = e.inv(), e.det()
    value = zeros(4, 1)
    for i, j in permutations(range(4), 2):
        for s, t in product((-1, 1), repeat=2):
            point, loop = x, eye(5)
            for k, sign in [(i, s), (j, t), (i, -s), (j, -t)]:
                new = shift(point, k, sign)
                left, l = inputs(point)
                right, r = inputs(new)
                edge = eye(5)
                edge[:4, :4] = (r/l)*eye(4)
                edge[:4, 4] = sign*(left[:, k]+(r/l)*right[:, k])/2
                loop = loop*edge
                point = new
            assert point == x and loop[:4, :4] == eye(4)
            J = zeros(4)
            J[j, i], J[i, j] = s*t, -s*t
            # Ddet_e[τ δy^t b^t J] = det(e) δy^t b^t J b τ.
            value += det*b.T*J*b*loop[:4, 4]/32
    return value


def mixed(data, x):
    u, rho, _, ell = data(x)
    w = ell/rho
    U = lambda q: data(q)[0]
    p = lambda q: data(q)[1]*data(q)[3]
    out = -u.det()*u.inv().T*Matrix([D(p, x, i) for i in range(3)])/rho**2
    remainder = lambda q: (data(q)[3]/data(q)[1]-w)*U(q)
    for i, j, k in CYC:
        out += u[:, k].cross(w*trapezoid(U, x, i, j)+trapezoid(remainder, x, i, j))
    return (out/(4*ell)).col_join(zeros(1, 1))


def test_full():
    @lru_cache(None)
    def data(p):
        a, b, c = p
        u = eye(3)+Matrix(3, 3, lambda i, j: Q(
            ((1+i+a)**2+(j-b)*(2+c)+2*i+3*a*b*j) % 13-6, 64))
        rho = 1+Q(2*a-b+c*c, 32)
        sigma = Matrix([1+b*c, a-2, a*c-b])/8
        ell = 1+Q(b*c+2*b+a*a, 48)
        return u, rho, sigma, ell
    for p in [Z, (1, 0, -1), (-1, 2, 0)]:
        assert mixed(data, p) == loops(data, p) != zeros(4, 1)
    print("48 oriented loops: three nonconstant stars, variable shift, rho, ell")


def field(l, alpha, beta):
    # h=1 at the root. Bilinear potential and piecewise linear third column.
    t = Q(1, 2**l)
    hat = lambda s: max(0, 1-abs(s))
    w = lambda p: hat(p[0]*t)*hat(p[1]*t)

    @lru_cache(None)
    def u(p):
        a = Matrix([D(w, p, i)/t for i in range(3)])
        b = hat(p[2]*t-1)
        return eye(3)+alpha*eye(3)[:, 2]*a.T+beta*b*eye(3)[:, 0]*eye(3)[2, :]

    return u


def verify_witness():
    p = (2, 1, 1)
    al, be = symbols("al be")
    u = field(0, al, be)
    data = lambda p: (u(p), Q(1), Matrix([2, -1, 3])/7, Q(1))
    assert loops(data, p).applyfunc(cancel) == Matrix([0, al*be/64, 0, 0])
    assert trapezoid(u, p, 0, 1) == Matrix([0, 0, -al/16])
    assert all(u(tuple(2*v for v in q)) == eye(3)
               for q in product(range(-1, 2), repeat=3))
    print("Root at (2,1,1): free y = (0, al*be/64, 0, 0) for h=1")
    for beta in [Q(0), Q(1, 8)]:
        previous = None
        for l in range(4):
            u = field(l, Q(1, 4), beta)

            @lru_cache(None)
            def cof(p):
                return u(p).adjugate().T

            for q in product(range(-2, 3), repeat=3):
                if previous:
                    assert u(tuple(2*v for v in q)) == previous(q)
                for i, j, k in CYC:
                    assert D(u, q, i)[:, j] == D(u, q, j)[:, i]
                assert sum((D(cof, q, i)[:, i] for i in range(3)),
                           zeros(3, 1)) == zeros(3, 1)
                if not beta:
                    for i, j, k in CYC:
                        assert u(q)[:, k].cross(trapezoid(u, q, i, j)) == zeros(3, 1)
            previous = u
    print("Root and 3 refinements: exact storage, all curls and cofactor divergences zero")
    print("Pure perturbation: full y zero, filtered differences nonzero")


if __name__ == "__main__":
    laurent()
    test_full()
    verify_witness()
