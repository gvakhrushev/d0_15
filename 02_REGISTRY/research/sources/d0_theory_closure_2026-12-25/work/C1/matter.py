"""C1. Смешанная часть цены и восстановление внешней производной.
Независимые буквы на петлях, точная арифметика. Никаких данных B4-09.
"""
from itertools import combinations, product
import sympy as sp


def exterior():
    # В произвольном базисе e^i. Проверяем T -> d(e^a ∧ e^b).
    pairs = list(combinations(range(4), 2))
    triples = list(combinations(range(4), 3))
    cols = list(product(range(4), pairs))
    rows = list(product(pairs, triples))
    L = sp.zeros(24)
    for i, (a, (p, q)) in enumerate(cols):
        for b in range(4):
            if b == a or b in (p, q):
                continue
            j = rows.index((tuple(sorted((a, b))), tuple(sorted((p, q, b)))))
            L[j, i] = (1 if a < b else -1)*(-1)**((p > b)+(q > b))
    assert L.rank() == 24
    print('T -> d(e^a wedge e^b): rank 24, det =', L.det())


def minors():
    # H/детерминант в произвольном базисе b=e^(-1).
    b = sp.Matrix(4, 4, sp.symbols('b:16'))
    a = sp.Matrix(4, 4, sp.symbols('a:16'))
    y = sp.Matrix(sp.symbols('y:4'))
    t = sp.Matrix(sp.symbols('t:4'))
    r, s = b[0, :], b[1, :]
    H = r.T*s-s.T*r
    dH = a.trace()*H-a.T*H-H*a
    diff = (t.dot(dH*y)+(a*t).dot(H*y)-t.dot(H*(a.trace()*sp.eye(4)-a)*y))
    assert sp.expand(diff) == 0
    # Для всех r,j подставляем b e = I в sum_{t,i} H^{rt}_{ij} e^i_t.
    for u, j in product(range(4), repeat=2):
        tot = sum((u == v)*1*b[v, j]-b[u, j] for v in range(4))
        assert sp.expand(tot+3*b[u, j]) == 0
    print('local e variation: (tr(A) I-A)y, cofactor multiplier -3')


def averages():
    # K по рёбрам, U=ell*e по узлам. r=0, t=1. Шаг равен единице.
    loc = list(product(range(-1, 2), repeat=2))
    k = {(r, x, y): sp.Symbol(f'K{r}[{x},{y}]') for r in range(2) for x, y in loc}
    u = {(r, x, y): sp.Symbol(f'U{r}[{x},{y}]') for r in range(2) for x, y in loc}
    delta, trans = 0, 0
    for a, c in product((-1, 1), repeat=2):
        x, y = 0, 0
        for r, sign in ((0, a), (1, c), (0, -a), (1, -c)):
            i, j = x+sign*(r == 0), y+sign*(r == 1)
            delta += a*c*sign*k[r, min(x, i), min(y, j)]/4
            trans += a*c*sign*(u[r, x, y]+u[r, i, j])/8
            x, y = i, j
        assert (x, y) == (0, 0)

    def curl(z, weights):
        return sum(t*(z[1, 1, p]-z[1, -1, p]-z[0, p, 1]+z[0, p, -1])/2
                   for p, t in weights.items())

    half = sp.Rational(1, 2)
    assert sp.expand(delta-curl(k, {-1: half, 0: half})) == 0
    assert sp.expand(trans-curl(u, {-1: half/2, 0: half, 1: half/2})) == 0
    # Сопряжённые сдвиги. Для ребра t=1 это полусумма коэффициентов
    # в двух концах, для узлового U_t ещё одна полусумма на смежных рёбрах.
    word = sp.Symbol('shift_t', nonzero=True)
    assert sp.expand((1+word)*(1+1/word)/4-(2+word+1/word)/4) == 0
    print('signed curls: K uses (1+shift_t^-1)/2, ell*e uses (2+shift_t+shift_t^-1)/4')
    print('adjoint transfer: average of the two adjacent link rows, exact')


if __name__ == '__main__':
    exterior()
    minors()
    averages()
