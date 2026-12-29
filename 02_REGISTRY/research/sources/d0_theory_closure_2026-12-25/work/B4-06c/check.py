#!/usr/bin/env python3
"""Веса историй при измельчении. Точные числа a + b*phi. Стандартная библиотека. Запуск: python3 -B check.py"""
import itertools, math
from fractions import Fraction as F
PHI = (1+math.sqrt(5))/2
def mul(x, y): return x[0]*y[0]+x[1]*y[1], x[0]*y[1]+x[1]*y[0]+x[1]*y[1]
def add(x, y): return x[0]+y[0], x[1]+y[1]
def val(x): return x[0]+x[1]*PHI
P, P2, ONE = (-1, 1), (2, -1), (1, 0)            # p = phi - 1, p^2 = 2 - phi
def power(x, n):
    r = ONE
    for _ in range(n): r = mul(r, x)
    return r
def prefixes():
    bad = 0; n = 0
    for k in range(1, 7):
        for w in itertools.product((1, 2), repeat=k):
            old = power(P, sum(w))
            for m in range(5):
                s = (0, 0)
                for v in itertools.product((1, 2), repeat=m): s = add(s, power(P, sum(w)+sum(v)))
                bad += s != old; n += 1
    print('1) вес старого слова равен сумме весов всех продолжений: проверено', n, ', нарушений', bad)
def isqrt(n): r = math.isqrt(n); return r if r*r == n else None
def root(x):
    """Корень из a + b*phi внутри целых чисел a + b*phi, если он есть."""
    v, c = val(x), x[0]+x[1]*(1-PHI)              # само число и сопряжённое
    if v < -1e-9 or c < -1e-9: return None
    for s in (1, -1):
        r, q = math.sqrt(max(v, 0)), s*math.sqrt(max(c, 0)); b = round((r-q)/math.sqrt(5)); a = round(r-b*PHI)
        for y in itertools.product((a-1, a, a+1), (b-1, b, b+1)):
            if val(y) >= -1e-9 and mul(y, y) == x: return y
    return None
def persistence():
    B = 300; hist = {}; best = {}
    for b in range(-B, B+1):
        lo = math.ceil(-b*PHI)
        for a in (lo, lo+1):
            x = (a, b)
            if not 1e-9 < val(x) < 1-1e-9 or abs(a) > B: continue
            n, y = 0, root(x)
            while y is not None and n < 60: n += 1; y = root(y)
            hist[n] = hist.get(n, 0)+1; best[n] = max(best.get(n, (0, x)), (val(x), x))
    print('2) числа a + b*phi в (0, 1), |a|, |b| <=', B, ': сколько раз подряд извлекается корень ->', dict(sorted(hist.items())))
    ex = [power(P, 2**k) for k in range(1, 5)]; print('   степени p^2, p^4, p^8, p^16:', [sum(1 for _ in iter_root(x)) for x in ex])
def iter_root(x):
    while (x := root(x)) is not None and val(x) < 1-1e-12: yield x
def scaling():
    print('3) множитель при действии в показателе веса, если S есть счёт (Ск35): (32/h^2) q D2 (2T)^4, T = n^12')
    for j in range(2, 6):
        n = 2**j; c = F(32*n*n)*(2*n**12)**4; c2 = F(32*4*n*n)*(2*(2*n)**12)**4; print(f'   n = {n:2} -> {2*n:2}: рост в 2^{math.log2(c2/c):.0f} раз, q и D2 считаем постоянными')
if __name__ == '__main__': prefixes(); persistence(); scaling()
