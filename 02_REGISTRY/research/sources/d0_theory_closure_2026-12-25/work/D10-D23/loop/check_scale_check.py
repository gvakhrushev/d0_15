"""Д18. Точная проверка конечного устранения L и границы для прямого хода."""

from itertools import product

from sympy import Matrix, Rational as Q, eye, zeros
from sympy.polys.domains import QQ
from sympy.polys.rings import ring


def w(a):
    return a * (a - 4) * (a - 2)**2


def H(a):
    return a**4 * (a - 384) * (a - 1152) * (a - 9600)


def degree(poly):
    return max(map(lambda item: sum(item[0]), poly.terms()))


def identity():
    # Пространственные переменные стоят перед X, старшие члены G_j равны z_j^3.
    ring4, u, v, z, X = ring("u,v,z,X", QQ)
    coord = (u, v, z)
    e = X * (X - 4)
    s = sum(coord)
    g = [a * (a - 4) * (a - X) for a in coord]
    total = sum(w(a) for a in coord)
    roots = (0, 4, X)
    C = ring4.zero
    for labels in product(range(3), repeat=3):
        p, k = labels.count(1), labels.count(2)
        if k == 0:
            continue
        assert k*w(Q(-4*p, k)) in (0, 384, 1152, 9600)
        coeff, rem = H(k*w(X)).div(e**3 * (4*p + k*X))
        assert rem == 0
        for a, label in zip(coord, labels):
            # Индикатор одного корня, умноженный на e.
            f = ((X-4)*(a-4)*(a-X)/4,
                 -X*a*(a-X)/4, a*(a-4))[label]
            for j, value in enumerate(roots):
                assert f.compose(a, ring4(value)) == (e if j == label else 0)
            coeff *= f
        C += coeff
    quotients, remainder = (H(total) - s*C).div(g)
    assert remainder == 0
    assert H(total) == s*C + sum(a*b for a, b in zip(g, quotients))
    assert degree(C) <= 30
    assert all(degree(a) <= 28 for a in quotients)
    Q6, rem = (H(X) - H(-12)).div(X + 12)
    assert H(-12) != 0 and rem == 0 and degree(Q6) == 6

    # Независимая подстановка в оператор (знаки, точка -12, оба масштаба).
    def a(t):
        return t - 1/t

    def d(t):
        return 2 + t + 1/t

    def P(t, i):
        return a(t[i])*sum(d(x) for j, x in enumerate(t) if j != i)/8

    for t in ((Q(2), Q(3, 2), Q(4, 3), Q(5, 4)),
              (Q(-3), Q(-1), Q(2, 3), Q(-2, 5))):
        y = tuple(ti**4 for ti in t)
        point = tuple(map(d, t))
        assert all(d(yi) == 4+w(xi) for xi, yi in zip(point, y))
        B = [b(*point) for b in quotients]
        V = sum(w(xi) for xi in point[:3])
        fine = 8*(t[3]+t[3]**3+t[3]**5+t[3]**7)*P(t, 3)*(
            C(*point)+sum(a(t[j])**2 * B[j] for j in range(3)))
        fine -= 8*(t[3]**8-1)*sum(a(t[j])*P(t, j)*B[j] for j in range(3))
        coarse = 8*y[3]*P(y, 3)*Q6(0, 0, 0, V)
        assert H(-12)*(t[3]**8-1) == fine-coarse
    print("H(U)=sC+sum G_j C_j: exact, degrees", degree(C),
          tuple(map(degree, quotients)), "H(-12)", H(-12))


def transfer():
    # Матрицы S различны и не коммутируют с начальной разностью.
    I = eye(4)
    B = Matrix([[0, 1, 0, 0], [1, 0, -1, 0], [0, 0, 1, 1], [1, 1, 0, 0]])

    def S(m):
        return Q(1, 1000)*Matrix(
            4, 4, lambda i, j: int(j == (i+m) % 4)*(i-2))

    for sign in (-1, 1):
        C = [I, I if sign == 1 else I + S(0)]
        D = [zeros(4), sign*I]
        F = [I, I+B if sign == 1 else I-B+S(0)]
        for m in range(1, 8):
            for Z in (C, D, F):
                Z.append(2*Z[-1] - Z[-2] + Z[-1]*S(sign*m))
        for m in range(1, 9):
            A = (D[m]/(sign*m)).inv()
            assert F[m] == C[m] + B*D[m]
            assert F[m]*A == sign*m*B + C[m]*A
        assert A*F[m] != sign*m*B + A*C[m]
    print("right multiplication: both directions, 8 steps")


def normalization():
    # (Ск21) по двум путям и нормировка на произвольном общем масштабе.
    I = eye(4)
    eta = I.copy()
    for k in range(1, 4):
        eta[k, k] = -1
    h = Q(1, 64)
    nu = [Q(a, 16) for a in (17, 19, 21, 18)]
    E = [nu[j]*(I + Q(j+1, 32)*I[:, j]*I[:, (j+1) % 4].T)
         for j in range(4)]
    assert all(e.det() == c**4 for e, c in zip(E, nu))
    paths = ((0, 1, 3), (0, 2, 3))
    for scale in (Q(1), h**3):
        ell = [scale*Q(a, 16) for a in (23, 17, 18, 19)]
        L = [u*v for u, v in zip(nu, ell)]
        aff, D = {}, {}
        for num, edge in enumerate(((0, 1), (1, 3), (0, 2), (2, 3))):
            x, y = edge
            G = I[:, num]*I[:, (num + 1) % 4].T
            K = h*(G-G.T)*eta
            R = (I-K/2).inv()*(I+K/2)
            B = ell[y]*R/ell[x]
            direction = I[:, (0, 1, 1, 0)[num]]
            shift = h*(E[x] + B*E[y])*direction/2
            aff[edge] = B.row_join(shift).col_join(eye(5)[4, :])
            D[edge] = (nu[x]/nu[y])*E[x].inv()*R*E[y]
            D[y, x] = D[edge].inv()
        first, other = (aff[x, y]*aff[y, z] for x, y, z in paths)
        H0 = first*other.inv()
        P, b = I, zeros(4, 1)
        for x, y, v in ((0, 1, 0), (1, 3, 1), (3, 2, 0), (2, 0, 1)):
            P1 = P*D[x, y]
            b += (L[x]*P + L[y]*P1)*I[:, v]*(1 if x < y else -1)/2
            P = P1
        assert P == E[0].inv()*H0[:4, :4]*E[0]
        assert b/L[0] == E[0].inv()*H0[:4, 4]/h
        if scale == 1:
            ref = H0
        else:
            assert H0 == ref
    print("two paths: unequal det(e), same normalized shift at scales 1 and h^3")


def crossing():
    # Все величины зависят только от номера узла по нулевой оси.
    for n in (256, 1024, 4096, 16384):
        h = Q(1, n)
        m = n**6
        left = n//3

        def signed(c, j, rounded):
            s = Q(j, c)-Q(1, 3)
            if rounded:
                s = (1 if s > 0 else -1)*Q(int(abs(s)*c**6+Q(1, 2)), c**6)
            return s

        def edge(c, j, step, rounded):
            return signed(c, j+step, rounded)/signed(c, j, rounded)

        assert h**6*m == 1
        assert signed(n, left, False) == -h/3
        assert edge(n, left, 1, False) == -2 and edge(n, left, -1, False) == 4
        for rounded in (False, True):
            err = 20*h**5 if rounded else 0
            for j in range(left-8, left+9):
                parts = [edge(n, j, step, rounded) for step in (-1, 1)]
                assert abs(sum(parts) - 2) <= err
                assert all(Q(1, 5) <= abs(part) <= 5 for part in parts)
                assert abs(parts[1]-edge(4*n, 4*j, 4, rounded)) <= err
            assert sum(1 if edge(n, left, step, rounded) > 0 else -1
                       for step in (-1, 1)) - 2 == -2
            # Y_0(D,L)/L = 3*(s(x+h)-s(x-h))/(2s(x)).
            assert abs(Q(3, 2)*(edge(n, left, 1, rounded)
                                - edge(n, left, -1, rounded)) + 9) <= 40*h**5
    print("crossing: S(M)=0, S(D)=-2I, Y/L=-9 before rounding, errors O(h^5)")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    identity()
    transfer()
    normalization()
    crossing()
