"""Д4. Расчёты для PACKETS_RU.md. Целые числа и точные дроби."""
from math import comb
import sympy as sy

I = sy.eye(7)
E = sy.eye(3)
Q = sy.Rational


def gram(k, radius):
    """3/(8*pi) times one squared derivative integral on a C^(k-1) test ball."""
    # g=(1-r^2)^k on the unit ball, g=0 outside. Scale radius, derivative physical.
    radial = sum((-1)**j * Q(comb(2*k-2, j), 5+2*j) for j in range(2*k-1))
    D = 2*k*k*radius*radial
    # Cross-check by a Cartesian sliced integral over x and polar integral in y,z.
    check = 3*k*k*radius/(2*(2*k-1))*2*sum(
        (-1)**j * Q(comb(2*k-1, j), 3+2*j) for j in range(2*k))
    assert D == check and D > 0
    return D


def columns():
    radius = Q(1, 1024)
    D = gram(9, radius)
    centers = []
    for i in range(7):
        for sign in (-1, 1):
            for j in range(8):
                b = 1+Q(1+16*i+8*(sign > 0)+j, 128)
                w = E[:, (i+1) % 3]*b
                centers.append(w)
                if i == 6:
                    # h is a derivative with integral zero, f=(h,0), p=(0,h).
                    v, scale = I[:, 6]*D, sign/D
                else:
                    centers.append(-w)
                    u = E[:, i if i < 3 else (i+2) % 3]*D
                    def one(c, p):
                        return sy.Matrix([*p, *c.cross(p), 0])
                    v = one(w, u) + one(-w, u if i < 3 else -u)
                    scale = sign/(2*D*(1 if i < 3 else b))
                    if i >= 3:
                        assert one(w, u)+one(-w, u) != v
                assert scale*v == sign*I[:, i]
    centers.append((1+Q(113, 128))*E[:, 0])  # separate h_* support
    for i, x in enumerate(centers):
        assert (1+radius)**2 < x.dot(x) < (2-radius)**2
        for y in centers[:i]:
            assert (x-y).dot(x-y) > (2*radius)**2
    print('3/(8*pi) integral of one derivative squared', D)
    print('balls disjoint', len(centers), 'columns', 7*2*8, 'bad couple rejected')


def mixing():
    """Nonzero linear tails and perturbed columns: one exact finite example."""
    def col(i, sign):
        # Seven independent mixed forms, all signed copies needed in this test.
        H = sy.Matrix(7, 8, lambda k, l: (1+i+k+l)**k * sign**l)
        u, = H.nullspace()
        assert H*u == sy.zeros(7, 1) and all(x != 0 for x in u)
        assert H[:, :7].det() != 0
        squares = u.applyfunc(lambda x: x*x)/u.dot(u)
        V = sy.Matrix(7, 8, lambda k, l: Q((k+1)*(l+2)+sign*i, 8192))
        assert sum(squares) == 1
        return sign*I[:, i] + V*squares

    plus, minus = [sy.Matrix.hstack(*(col(i, s) for i in range(7))) for s in (1, -1)]
    B = sy.Matrix([1, 3, -1, -2, 4, 3, 5])/1024
    Z = sy.Matrix([0, 0, 0, 2, -7, 5, 1])
    A = sy.Matrix([8, -2])
    lm = sy.ones(7, 1)*10
    assert plus.det()
    for t, s in [(0, 1), (Q(3, 5), Q(4, 5)), (-Q(3, 5), Q(4, 5)),
                 (Q(5, 13), Q(12, 13))]:
        s = sy.sympify(s)
        lp = plus.inv()*(Z-s/(1+s)*B-minus*lm)
        assert min(lp) > 0
        assert s**2+t**2 == 1 and s*A+(1-s)*A == A
        full = s*s*Z+t*t*(plus*lp+minus*lm)+s*(1-s)*B
        assert full == Z
        if t:
            assert full-s*(1-s)*B != Z and s*A != A
            assert s*s*Z+t*t*(plus*lp+minus*lm)+s*(1-s)*B+s*t*B != Z
    print('8 copies, 7 mixed forms, 9 fixed numbers, signed changes: exact')
    print('omitted tail, lost scalar mean and uncancelled cross term: rejected')


def identities():
    # Symbol of the Euclidean longitudinal inverse away from zero frequency.
    x, y, z = sy.symbols('x y z')
    k = sy.Matrix([x, y, z])
    r2, H = k.dot(k), k*k.T
    assert ((r2*E+H/3)*(E/r2-H/(4*r2**2))).applyfunc(sy.cancel) == E
    assert ((r2*E+H/3)*(E/r2)).applyfunc(sy.cancel) != E
    t = sy.Symbol('t')
    s = sy.sqrt(1-t**2)
    K, K1, K2, Kh, P, D, dP, dD, A = sy.symbols('K K1 K2 Kh P D dP dD A')
    pi = s*P+t*dP+(1-s)*A
    der = s*D+t*dD
    kk = s*s*K+s*t*K1+t**2*K2+s*(1-s)*Kh
    expected = s*s*P*D+s*t*(P*dD+dP*D)+t**2*dP*dD+s*(1-s)*A*D
    assert sy.expand(pi*der-expected-(1-s)*t*A*dD) == 0  # A*dD=0 by supports
    B = kk**2+3*pi**2
    assert sy.expand(B.diff(t).subs(t, 0)-2*K*K1-6*P*dP) == 0
    B2 = 2*K*(K2-K)+K1**2+3*(dP**2-P**2)+K*Kh+3*P*A
    assert sy.expand(B.diff(t, 2).subs(t, 0)/2-B2) == 0
    assert sy.expand((1-s)*(1+s)-t**2) == 0
    # Integrability and scaled impulse estimate, including near-critical decay.
    for nu in (Q(501, 1000), Q(2, 3), Q(3, 4), Q(999, 1000)):
        d = (-1+min(-nu, 2*nu-2))/2
        assert -1 < d < -nu and d+2-2*nu < 0 and 1+d-nu < 0
        assert 1+(-2-d) < 0
    print('flat tensor inverse, both coefficients, decay powers: exact')


if __name__ == '__main__':
    columns()
    mixing()
    identities()
