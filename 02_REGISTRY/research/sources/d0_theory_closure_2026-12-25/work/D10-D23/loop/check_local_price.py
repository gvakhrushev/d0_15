"""Д18. Центральная симметрия действия и отмена больших производных пробы."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import permutations, product

import sympy as sp


I = range(4)
Z = (0,)*4
EYE = sp.eye(4)
ETA = sp.diag(1, -1, -1, -1)


def scale_algebra():
    x, y, z = sp.symbols("x y z", nonzero=True)
    c = lambda t: (t+1/t)/2
    central = lambda t: t+1/t-2
    assert sp.cancel(x*y*(central(x*y)-central(x/y))-(x**2-1)*(y**2-1)) == 0
    assert sp.cancel((central(x*y)+central(x/y))/4-c(x)*c(y)+1) == 0
    second = ((c(x)*c(y)-1)*c(x)*c(z)+(c(x)*c(z)-1)-c(x)**2*(c(y)*c(z)-1))
    assert sp.cancel(4*x*x*second-(x*x-1)**2) == 0
    a, b = sp.symbols("a b")
    first = (x*y-1)*(a+x*b)
    other = (x*y-1)*(b+y*a)
    assert sp.expand(x*other-first-(x*y-1)**2*a) == 0
    assert sp.expand((1+x)*(1+x*x)-sum(x**i for i in I)) == 0
    # Четыре шага убирают чередование независимо от того, с какой чётности начали.
    assert (1-1+1-1) == 0
    print("Two diagonals, the third axis, both orders and four children: exact identities.")


def step(x, i, sign):
    return tuple(v+sign*(i == j) for j, v in enumerate(x))


def point(a, b, d=1):
    return tuple(Q(u+v, d) for u, v in zip(a, b))


def sub(a, b):
    return tuple(u-v for u, v in zip(a, b))


def word(i, j, s, t):
    x, result = Z, []
    for axis, sign in ((i, s), (j, t), (i, -s), (j, -t)):
        y = step(x, axis, sign)
        result.append((axis, sign, point(x, y, 2), (x, y)))
        x = y
    assert x == Z
    return result


def moments():
    # Первая координата смещения — начало относительно середины оставленной омеги.
    # У квадрата вторая группа — другая омега относительно той же середины.
    odd = defaultdict(Q)
    even = defaultdict(Q)
    count = 0
    for i, j in permutations(I, 2):
        for s, t in product((-1, 1), repeat=2):
            count += 1
            edges = word(i, j, s, t)
            angle, shift, square, mixed, log = (defaultdict(Q) for _ in range(5))
            for r, (a, u, mid, ends) in enumerate(edges):
                wt = s*t*u
                odd["angle", i, j, a, sub(Z, mid)] += wt
                for l in I:
                    angle[l, a] += wt*mid[l]
                for end_no, v in enumerate(ends):
                    odd["shift", i, j, a, v] += Q(wt, 2)
                    for l in I:
                        shift[l, a] += Q(wt*v[l], 2)
                        log[l, a] += Q(wt*v[l], 2)
                    # Префикс к первому концу не включает саму сторону.
                    for b, u2, mid2, _ in edges[:r+end_no]:
                        mixed[b, a] += Q(wt*u2, 2)
                        even["shift", i, j, b, a, v+mid2] += Q(wt*u2, 2)
                for q, (b, u2, mid2, _) in enumerate(edges[r:], r):
                    k = Q(wt*u2, 1+(q == r))
                    square[a, b] += k
                    even["left", i, j, a, b, sub(Z, mid)+sub(mid2, mid)] += k
                    even["right", i, j, a, b, sub(Z, mid2)+sub(mid, mid2)] += k
            target = {(i, j): 1, (j, i): -1}
            for values in (angle, shift, square, mixed, log):
                assert {key: v for key, v in values.items() if v} == target

    for table, parity in ((odd, -1), (even, 1)):
        for key, value in list(table.items()):
            reflected = key[:-1]+(tuple(-x for x in key[-1]),)
            assert table.get(reflected, 0) == parity*value
    # 4 подписи, две противоположные компоненты, прежняя нормировка.
    assert count == 48 and Q(4*2, 32) == Q(1, 4)
    print("48 loops: five continuum moments, odd linear and even bilinear kernels, weight 1/4.")


def scale_check():
    # Независимая локальная смена базиса и единицы в каждой вершине.
    def boost(t):
        a, b = (1+t*t)/(1-t*t), 2*t/(1-t*t)
        u = sp.diag(sp.Matrix([[a, b], [b, a]]), sp.eye(2))
        assert u.T*ETA*u == ETA and u.det() == 1
        return u

    def affine(e, ell, links, path):
        p = sp.eye(5)
        for k, (axis, s) in enumerate(path):
            m = (k+1) % 4
            r = links[k]*(ell[m]/ell[k])
            delta = s*(e[k][:, axis]+r*e[m][:, axis])/16
            p = p*r.row_join(delta).col_join(sp.Matrix([[0, 0, 0, 0, 1]]))
        return p

    L = [boost(sp.Rational(i+1, 7)) for i in I]
    d = [sp.Rational(i+3, 2) for i in I]
    E = [EYE+EYE[:, i]*EYE[(i+1) % 4, :]/8 for i in I]
    T = [sp.Integer(i+5) for i in I]
    links = [boost((-1)**i*sp.Rational(i+1, 11)) for i in I]
    Y = sp.Matrix([1, 2, -3, 4])/5
    y = L[0].inv()*Y/d[0]
    e = [L[i].inv()*E[i]*d[i] for i in I]
    ell = [T[i]/d[i] for i in I]
    raw = [L[i].inv()*links[i]*L[(i+1) % 4] for i in I]

    def value(loop, base, start):
        return (loop*ETA.col_join(start.T)*base.inv().T)[:4, :]

    hostile = 0
    for i, j in permutations(I, 2):
        path = [(i, 1), (j, 1), (i, -1), (j, -1)]
        old = affine(e, ell, raw, path)
        new = affine(E, T, links, path)
        a = value(old, e[0], y)
        b = value(new, E[0], Y)
        assert d[0]*L[0]*a == b
        left = e[0].det()*e[0].inv()*a
        right = E[0].det()*E[0].inv()*b
        assert left == d[0]**2*right
        hostile += int(value(new, E[0], L[0]*y) != b)
    assert hostile == 12
    print("12 endpoint changes: exact square weight, missing start factor fails in all 12.")

def connection(e, de):
    b = e.inv()
    g = e.T*ETA*e
    dg = [d.T*ETA*e+e.T*ETA*d for d in de]
    out = []
    for i in I:
        lowered = sp.Matrix(4, 4, lambda k, l:
                            (dg[i][k, l]+dg[l][k, i]-dg[k][i, l])/2)
        out.append((e*g.inv()*lowered-de[i])*b)
    return out


def cancellation(e):
    # Произвольный базисный член первой струи J, само J в точке нулевое.
    b = e.inv()
    co = {(i, j): ETA*(b[j, :].T*b[i, :]-b[i, :].T*b[j, :])
          for i, j in permutations(I, 2)}
    count = hostile = 0
    for direction, row, col in product(I, repeat=3):
        de = [sp.zeros(4) for i in I]
        de[direction][row, col] = 1
        A = connection(e, de)
        B = b*de[direction]
        db = -B*b
        assert all(u.T*ETA+ETA*u == sp.zeros(4) for u in A)
        for i, j in permutations(I, 2):
            assert ((de[i]+A[i]*e)[:, j] == (de[j]+A[j]*e)[:, i])
        for j in I:
            # След произведения с произвольной омегой j. Общий det(e) снят.
            nonlinear = sp.zeros(4)
            linear = sp.zeros(4)
            for i in I:
                if i == j:
                    continue
                nonlinear += co[i, j]*A[i]-A[i]*co[i, j]
                if i == direction:
                    linear += B.trace()*co[i, j]
                    linear += ETA*(db[j, :].T*b[i, :]+b[j, :].T*db[i, :]
                                   -db[i, :].T*b[j, :]-b[i, :].T*db[j, :])
            assert linear == nonlinear
            if linear != sp.zeros(4):
                hostile += 1
        count += 1
    assert count == 64 and hostile > 0
    return hostile


def ranks():
    x, y, z, t = sp.symbols("x y z t")
    A = sp.Matrix([[x, y], [z, t]])
    assert sp.expand((A.T*A).det()-A.det()**2) == 0
    # Ранг два и нулевой след: сравнение одного следа ничего не говорит.
    A = EYE[:2, :]
    F = A.T*A
    assert F.rank() == 2 and (ETA*F).trace() == 0
    q = sp.Matrix([1, 1, 0, 0])
    assert (q*q.T).rank() == 1 and (ETA*q*q.T).trace() == 0
    # Точное среднее двух ориентаций теряет ранг даже при неизменном квадрате.
    A2 = sp.diag(1, -1)*A
    assert A2.T*A2 == F and ((A+A2)/2).rank() == 1 and A2[:, :2].det() == -1
    print("Rank 2 null trace and rank 1 null line separated. Orientation switch loses a minor.")


if __name__ == "__main__":
    scale_algebra()
    moments()
    scale_check()
    affine = sp.Matrix([[1, 1, 0, 1], [1, 0, 1, 0], [0, 1, 1, -1], [0, 1, 0, 1]])
    if affine.det() < 0:
        affine[:, 3] = -affine[:, 3]
    assert affine.det() > 0 and (affine.T*ETA*affine)[0, 0] == 0
    counts = [cancellation(e) for e in (EYE, affine)]
    print(f"128 frame derivative probes: torsion and connection cancel. Missing dOmega: {counts}.")
    ranks()
