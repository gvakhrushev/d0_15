"""C1. Точные тесты локальных тождеств, используемых в варианте исправления."""
from itertools import product
import sympy as sp


def doubled_step():
    x, y, d = sp.symbols('A0 A1 D1', commutative=False)
    # Коммутативность D1 и A1 не нужна после записи D1(2h)=2 A1 D1(h).
    b = (x-y)*d/2                   # h=1
    coarse = (x**2-y**2)*(2*y*d)/2
    candidate = 2*(x+y)*y*b
    comm = x*y-y*x
    delta = ((x+y)*comm+comm*y)*d
    assert sp.expand(coarse-candidate-delta) == 0
    assert sp.expand(coarse-candidate) != 0
    print('B(2h) - 2(A0+A1)A1 B(h) = ((A0+A1)[A0,A1]+[A0,A1]A1)D1/h')


def orbit():
    # Полный ориентированный сдвиг при единичных вращениях.
    e = {(r, i, j): sp.Symbol(f'e{r}_{i}_{j}') for r, i, j in product(range(2), range(-1, 2), range(-1, 2))}
    signed = 0
    for s, u in product((-1, 1), repeat=2):
        top = s*(e[0, 0, 0]+e[0, s, 0])+u*(e[1, s, 0]+e[1, s, u])
        bottom = u*(e[1, 0, 0]+e[1, 0, u])+s*(e[0, 0, u]+e[0, s, u])
        signed += s*u*(top-bottom)/8
    w = lambda i, j: (e[0, i, j+1]-e[0, i, j-1])/2
    q = lambda i, j: (e[1, i+1, j]-e[1, i-1, j])/2
    avg = (2*w(0, 0)+w(1, 0)+w(-1, 0)-2*q(0, 0)-q(0, 1)-q(0, -1))/4
    assert sp.expand(signed+avg) == 0
    interp = ((e[1, 1, 0]+e[1, 0, 0])-(e[1, 0, 0]+e[1, -1, 0])
              -(e[0, 0, 1]+e[0, 0, 0])+(e[0, 0, 0]+e[0, 0, -1]))/2
    assert sp.expand(interp-q(0, 0)+w(0, 0)) == 0
    print('4 signed translations: -C0 D1 e0+C1 D0 e1; edge interpolation: D0 e1-D1 e0')


def angular_coefficient():
    # Одна чистая петля. На плоскости eta=-I, det(P)=r.
    a, b, c, d, C, S, r = sp.symbols('a b c d C S r')
    E = sp.Matrix([[a, b], [c, d]])
    U = sp.Matrix([[C, -S], [S, C]])
    T = -E.inv()*U*E.inv().T
    value = sp.cancel(r*E.det()*(T[0, 1]-T[1, 0]))
    assert value == 2*r*S
    assert sp.cancel(2*2*4*value/32-r*S) == 0
    print('pure angle: 2r sin(F) per orientation, weight r after both measures and 1/32')


def square():
    # Квадраты двойственной сетки. Включаем все рёбра к нулевой границе.
    cells = list(product(range(4), range(5)))
    index = {v: i for i, v in enumerate(cells)}
    lap = sp.zeros(len(cells))
    edges = []
    for p, i in index.items():
        lap[i, i] = 4
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = p[0]+a, p[1]+b
            j = index.get(q, -1)
            if j >= 0:
                lap[i, j] = -1
            if j < 0 or j > i:
                edges.append((i, j))
    for factor in (1, 100):
        f = sp.Matrix([factor*(3 if i == 5 else -2 if i == 11 else 0) for i in range(len(cells))])
        v = list(lap.inv()*f)+[0]
        clip = [max(-3, min(3, x)) for x in v]
        change = max(abs(v[i]-v[j]) for i, j in edges)
        energy = sum((clip[i]-clip[j])**2 for i, j in edges)
        assert change <= sum(map(abs, f)) and energy <= 3*sum(map(abs, f))
        if factor == 100:
            assert v != clip
    print('Dirichlet 4x5: edge increment and truncation bounds, with and without clipping')


if __name__ == '__main__':
    doubled_step()
    orbit()
    angular_coefficient()
    square()
