#!/usr/bin/env python3
"""Проверка к B4-08в: счёт замкнутых историй на одной букве, общий порог, единица тяготения.
Точные числа, стандартная библиотека. Запуск: python3 -B check.py (около секунды)."""
import itertools, random
from fractions import Fraction as F
def mm(A, B): return tuple(tuple(sum(a*b for a, b in zip(r, c)) for c in zip(*B)) for r in A)
def tr(A): return sum(A[i][i] for i in range(len(A)))
def inertia(M):
    """Знаки симметричной матрицы над дробями (симметричное исключение)."""
    M = [list(map(F, r)) for r in M]; pos = neg = 0; n = len(M)
    while n:
        p = next((i for i in range(n) if M[i][i]), None)
        if p is None:
            q = next(((i, j) for i in range(n) for j in range(i) if M[i][j]), None)
            if q is None: break
            i, j = q
            for c in range(n): M[i][c] += M[j][c]
            for c in range(n): M[c][i] += M[c][j]
            p = i
        d = M[p][p]; pos += d > 0; neg += d < 0
        M = [[M[i][j]-M[i][p]*M[p][j]/d for j in range(n) if j != p] for i in range(n) if i != p]; n -= 1
    return pos, neg
def closure(gens):
    """Все слова как счёт переходов буквы; для форм хватает линейной оболочки, берём слова до стабилизации ранга."""
    q = len(gens[0]); basis, words, front = [], [], [tuple(tuple(int(i == j) for j in range(q)) for i in range(q))]
    def reduce(v):
        v = list(map(F, v))
        for b, p in basis:
            if v[p]: f = v[p]; v = [x-f*y for x, y in zip(v, b)]
        return v
    while front:
        new = []
        for w in front:
            v = reduce([x for r in w for x in r]); p = next((i for i, x in enumerate(v) if x), None)
            if p is None: continue
            basis.append(([x/v[p] for x in v], p)); words.append(w); new += [mm(w, g) for g in gens]
        front = new
    return words
def form(gens):
    W = closure(gens); G = [[tr(mm(a, b)) for b in W] for a in W]; p, n = inertia(G)
    seen = any(tr(mm(mm(x, y), w)) != tr(mm(mm(y, x), w)) for x in W for y in W for w in W)
    return len(W), p, n, seen
def E(q, i, j): return tuple(tuple(int((a, b) == (i, j)) for b in range(q)) for a in range(q))
def letters():
    rA, X = E(2, 0, 0), ((0, 1), (1, 0)); I = ((1, 0), (0, 1))
    print('1) прочитать A и обменять A с B: независимых %d, знаки (%d, %d), порядок виден: %s' % form([rA, X]))
    print('   только обмен:                 независимых %d, знаки (%d, %d), порядок виден: %s' % form([X]))
    print('   только чтения A и B:          независимых %d, знаки (%d, %d), порядок виден: %s' % form([rA, E(2, 1, 1)]))
    c = {}; mats = [((a, b), (d, e)) for a, b, d, e in itertools.product(range(3), repeat=4)]
    for x, y in itertools.combinations(mats, 2):
        n, p, m, s = form([x, y])
        if s: c[n, p, m] = c.get((n, p, m), 0)+1
    print('   все пары счётов с числами 0, 1, 2, где порядок виден: (число, плюсы, минусы) ->', c)
    J = [[tr(mm(a, b)) for b in (I, X, ((1, 0), (0, -1)), ((0, 1), (-1, 0)))] for a in (I, X, ((1, 0), (0, -1)), ((0, 1), (-1, 0)))]
    print('   форма на A+B, C+D, A-B, C-D:', [J[i][i] for i in range(4)], 'вне диагонали', sum(abs(J[i][j]) for i in range(4) for j in range(4) if i != j))
    for q in (2, 3, 4):
        shift = tuple(tuple(int(b == (a+1) % q) for b in range(q)) for a in range(q)); n, p, m, s = form([E(q, 0, 0), shift]); print(f'2) буква из {q} значений: независимых {n}, знаки ({p}, {m}), формула q(q+1)/2, q(q-1)/2 = ({q*(q+1)//2}, {q*(q-1)//2})')
def threshold():
    N = 9; bad = []
    for k, l in itertools.product(range(1, N), repeat=2):
        wrong = sum((u >= k) != (u >= l) for u in range(N)); bad.append((wrong == 0) == (k == l))
    print('3) разные пороги у двух доставок дают ложное различие при равных числах: проверено', len(bad), 'пар, исключений', bad.count(False))
def unit():
    rnd = random.Random(2); bad = 0
    for _ in range(2000):
        a, b, g = rnd.randint(0, 10**6), rnd.randint(0, 10**6), rnd.randint(0, 10**4); c = rnd.randint(1, 10**5)
        bad += (abs(a-b) <= 16*g) != (abs(c*a-c*b) <= 16*c*g)
    print('4) вердикт |K1 - K0| <= 16G при умножении всех счётов на общее число: изменений', bad)
if __name__ == '__main__': letters(); threshold(); unit()
