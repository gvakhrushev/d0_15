"""Д19. Проверки блока малых частот, передачи, срезки и критерия по уровням и вариации."""
from fractions import Fraction as Q
from itertools import combinations

import sympy as sp


def low():
    # В базисе столбцов E ось 0 световая. Поперечная форма определена.
    e = sp.Matrix([[1, 1, 0, 0], [0, 1, -1, 0], [0, 0, 2, 0], [1, -1, 1, 1]])
    g = e.T*sp.diag(-1, -1, -1, 1)*e
    assert g[0, 0] == 0 and g[3, 3] > 0 and e.det() > 0
    neg = -g.inv()[:3, :3]
    assert all(neg[:k, :k].det() > 0 for k in (1, 2, 3))
    labels = []
    for r in range(4):
        for i, j in combinations(range(4), 2):
            b = sp.zeros(4)
            b[i, j], b[j, i] = 1, -1
            labels.append((r, b))
    h = sp.zeros(28)
    for u, (r, b) in enumerate(labels):
        for v, (q, d) in enumerate(labels):
            h[u, v] = 2*(b*g*d-d*g*b)[r, q]
        for i in range(4):
            h[u, 24+i] = h[24+i, u] = (b*g)[r, i]
    assert h.det() == 81*(2**24)*g.det()**7
    xi = sp.Matrix([*sp.symbols("x:3"), 0])
    z = 3*h.inv()[24:, 24:]*xi
    assert z == 4*g.inv()*xi
    assert sp.expand(-3*(xi.T*z)[0] - 12*(xi[:3, :].T*neg*xi[:3, :])[0]) == 0
    print("shifted frame, g00=0: 28 invertible, scalar Schur complement positive")
    # Высокая частота (pi, 0, 0) на одной сетке. Проверяем столбец p.
    k = (sp.pi, 0, 0, 0)
    c2 = [sp.cos(t/2)**2 for t in k]
    sine = [sp.sin(t) for t in k]
    assert all(s*(c-sum(c2)) == 0 for s, c in zip(sine, c2))
    assert abs(sp.exp(sp.I*k[0])-1) == 2
    print("single grid: scalar checkerboard invisible, forward difference nonzero")


def transfer():
    # На звезде уровней h/2^i нормировка одна по h корня.
    for i in range(7):
        h = Q(1, 64)
        t = h/2**i
        factor = Q(1, 2**i)
        assert factor/t == 1/h
        assert 2*factor/2 == factor
        # Переход для двух половин угла и пассивного ребра.
        left, right = Q(2, 5), Q(-1, 7)
        assert factor*(left+right)/2 == (factor/2)*left+(factor/2)*right
        assert factor*left == 2*(factor/2)*left
    # Перенос срезки под дискретную дивергенцию.
    chi, back, j0, j1, h = sp.symbols("chi back j0 j1 h")
    left = chi*(j0-j1)/h
    right = (chi*j0-back*j1)/h - (chi-back)*j1/h
    assert sp.cancel(left-right) == 0
    print("common root scale, passive rotation and flux cutoff: exact")


def quadratic():
    # Вторая степень одной петли. Сначала дифференцируем полную
    # исходную плотность через значения многочлена степени ≤5.
    from math import comb
    eta = sp.diag(-1, -1, -1, 1)
    e = sp.Matrix([[1, 1, 0, 0], [0, 1, -1, 0], [0, 0, 2, 0], [1, -1, 1, 1]])
    a = sp.Matrix([[1, 1, 1, 0], [0, 0, 1, 1], [0, 0, 2, 1], [0, 0, 0, 1]])
    y = sp.Matrix([1, -1, 2, 5])
    r, t = 0, 1
    edges = [(r, 1), (t, -1), (r, -1), (t, 1)]
    basis = sp.eye(4)
    def wedge(i, j):
        return basis[:, i]*basis[:, j].T - basis[:, j]*basis[:, i].T
    k = [wedge(i, j)*eta*s for (i, j), (_, s) in
         zip([(0, 2), (1, 2), (0, 3), (1, 3)], edges)]
    def minor(E):
        return E.det()*E.inv().T*wedge(r, t)*E.inv()
    def L(u):
        return a*u+u*eta*a.T*eta-a.trace()*u
    def pair(b, q):
        return (b.T*q).trace()
    def direct(v):
        E = (basis+v*a)*e
        Y = (basis+v*(a-a.trace()*basis))*y
        p, q, u = sp.zeros(4), sp.zeros(4), sp.zeros(4, 1)
        for (d, sign), ki in zip(edges, k):
            w = ki+v*L(ki)
            u += sign*(2*p+w)*E[:, d]/2
            q += p*w+w*w/2
            p += w
        return sp.Matrix([pair(minor(E), x) for x in (q*eta, u*Y.T)])
    values = [direct(v) for v in range(6)]
    derivative = sp.zeros(2, 1)
    for n in range(1, 6):
        forward = sum(((-1)**(n-i)*comb(n, i)*values[i] for i in range(n+1)),
                      sp.zeros(2, 1))
        derivative += (-1)**(n-1)*forward/n
    # Независимо подставляем полную формулу C6, сохранив порядок сдвигов.
    dq, q, du = sp.zeros(4), sp.zeros(4), sp.zeros(4, 1)
    for i, ((d, sign), w) in enumerate(zip(edges, k)):
        for j in range(i+1):
            f = sp.Rational(1, 2) if i == j else 1
            q += f*k[j]*w
            dq += f*(L(k[j])*w+k[j]*L(w))
        for endpoint in (i, i+1):
            p = sum(k[:endpoint], sp.zeros(4))
            du += sign*(L(p)+p*a-a*p)*e[:, d]/2
    expected = sp.Matrix([pair(minor(e), x) for x in ((dq-L(q))*eta, du*y.T)])
    assert derivative == expected == sp.Matrix([-2, -3])
    print("signed variation before orientation weight:", *derivative)


def projected_inverse():
    # Ранг всей системы может прыгнуть при ограниченной строке выхода.
    row = sp.Matrix([[1, 0]])
    for t in (0, sp.Rational(1, 10**6), -2):
        d = sp.Matrix([[1, t], [0, t*t], [0, t]])
        b = sp.Matrix([[1, 0, -1]])
        assert b*d == row
        g = row*d.pinv()
        assert g*d == row and (g*g.T)[0] <= (b*b.T)[0]
    print("projected inverse across rank drop: exact and bounded")


def packet():
    # Скалярные тесты на сеточных массивах. На каждом уровне 0 или
    # нормированное чередование. Это не утверждения о решениях.
    def mass(j, a):
        return sum(Q(a(j+i), 8**i) for i in range(3*j+1))
    for j in range(2, 32, 2):
        assert mass(j, lambda u: u % 2) == Q(8, 63)*(1-Q(1, 8**(3*j)))
        assert mass(j, lambda u: 1) == Q(8, 7)*(1-Q(1, 8**(3*j+1)))
        # Геометрический хвост при грубой границе 2^(j+i).
        assert Q(4**j, 2**(3*j)) == Q(1, 2**j)
    def spike(k):
        return int(k & (k-1) == 0)
    for j in (5, 9, 17, 33):
        assert mass(j, spike) <= Q(8, 7*8**(j-2))
        assert spike(2*j-2) == 1
    print("alternating levels: root liminf 0, weighted liminf 8/63")
    print("sparse spikes: weighted liminf 0, full compactness absent")


if __name__ == "__main__":
    low()
    transfer()
    quadratic()
    projected_inverse()
    packet()
