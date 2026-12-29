"""К B47. Вопрос g по одной букве от каждой из m доставок: когда счёт не имеет изломов, и что от него остаётся."""
import itertools, sys, os
from fractions import Fraction
import numpy as np
def count(g, u, N):   # число по всем порогам k = 1..N
    return sum(g[sum(1 << i for i, v in enumerate(u) if v >= k)] for k in range(1, N+1))
def smooth(g, m, N=9):   # счёт аффинен по целым u?
    base = [4]*m; c0 = count(g, base, N); d = [count(g, [4+(i == j) for j in range(m)], N)-c0 for i in range(m)]
    return all(count(g, u, N) == c0+sum(a*(x-4) for a, x in zip(d, u)) for u in itertools.product((3, 4, 5, 6), repeat=m)), d
if __name__ == '__main__':
    ok = True
    for m in (2, 3):
        tot = sm = bad = pairs = 0
        for vals in itertools.product((-1, 0, 1), repeat=2**m):
            tot += 1; mod = all(vals[T | 1 << i | 1 << j]-vals[T | 1 << i]-vals[T | 1 << j]+vals[T] == 0 for i, j in itertools.combinations(range(m), 2) for T in range(2**m) if not T >> i & 1 and not T >> j & 1)
            s, d = smooth(vals, m); bad += s != mod; sm += s
            if s and vals[-1] == vals[0]: pairs += sum(d) == 0
        print(f'доставок {m}: вопросов {tot}, без изломов {sm}, расхождений с условием аддитивности {bad}; с равным ответом при всех совпавших буквах {pairs}'); ok &= bad == 0
    # две буквы с порогами k и k + d: отклонение от одной буквы не растёт с f
    rng = np.random.default_rng(1); w = 0
    for _ in range(200):
        g = rng.integers(-1, 2, 16); g[0] = g[15] = 0; d = int(rng.integers(1, 4)); q = lambda u, v, N=400: sum(int(g[(u >= k)+2*(u >= k+d)+4*(v >= k)+8*(v >= k+d)]) for k in range(1, N))
        for f in (20, 80, 160): lead = int(g[3])*f; w = max(w, abs(q(200+f//2, 200-f//2)-lead)/d)
    print(f'две буквы от каждой доставки: наибольшее отклонение от счёта по одной букве, делённое на d: {w:.0f} при f до 160'); ok &= w <= 6
    print('все ожидания выполнены:', ok)
