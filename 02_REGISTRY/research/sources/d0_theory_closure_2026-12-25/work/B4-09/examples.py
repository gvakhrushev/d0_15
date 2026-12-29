"""К RECODE_BOUND_RU.md: плоские примеры при других названиях шагов. Все взяты в рамке, где K = 0 (строки от рамки не зависят), Phi = y = 0.
bars: полоса C6 и C10: пара (beta H, P d^c H) в столбцах 0, 1 с вектором theta a; в примерах theta/w -> 0, а масштаб s много меньше w.
stretch: растяжение REDUCED, 2: дрожание масштаба шага вдоль осей 0 и 1 с медленным множителем.
central: e = E + центральные разности случайной функции имён. axis: дрожание имён вдоль одной оси.
Мера: строки в мере контракта, допуск o(1). Запуск: examples.py"""
import sys
import numpy as np
from review_b9 import ETA
from rows import site_rows
from recode import Re, S2, B, two
from record_conditions import names, rnd
eta = np.array(ETA, float); I = np.eye(4)
def chi(x): t = np.clip(2 * abs(x) - 1, 0, 1); return 1 - 126 * t**5 + 420 * t**6 - 540 * t**7 + 315 * t**8 - 70 * t**9
b = lambda x: chi(8 * x)
def bar(h, s, w, th):
    n = int(round(s / h)); Hf = lambda v: chi(v / w); a = th * np.array([0, .6, .5, .3])
    def e(p):
        x, v = p[..., 0] - 1 / 3, p[..., 1] - 1 / 3; be = b(x / s) - b((x - 2 * s) / s); P = 2 * h * sum(b((x - (2 * j + 1) * h) / s) for j in range(n)); D = np.zeros(p.shape + (4,)); D[...] = B
        D[..., :, 0] += (be * Hf(v))[..., None] * a; D[..., :, 1] += (P * (Hf(v + h) - Hf(v - h)) / 2 / h)[..., None] * a; return D
    return e
def stretch(h, m, w, th):
    def e(p):
        x, v = p[..., 0] - 1 / 7, p[..., 1] - 3 / 7; f = lambda t: chi(t / m); D = np.zeros(p.shape + (4,)); D[...] = B; q = th * chi(x / w) * chi(v / w); D[..., :, 0] += (q * f(x))[..., None] * B[:, 0]; D[..., :, 1] -= (q * f(v))[..., None] * B[:, 1]; return D
    return e
def central(h, amp):
    X = lambda p: np.stack([rnd(np.floor(p / h + .5) / 1024, s, [0, 1]) for s in range(4)], -1)
    def e(p):
        D = np.zeros(p.shape + (4,)); D[...] = B
        for r in (0, 1): D[..., :, r] += amp * (X(p + h * I[r]) - X(p - h * I[r])) / 2
        return D
    return e
if __name__ == '__main__':
    ok = True; w = 2.**-2
    for name, mk, c, old in (('полоса C6, C10', lambda h: bar(h, 2.**-6, w, .01), (1 / 3, 1 / 3), 1), ('растяжение REDUCED', lambda h: stretch(h, 2.**-9, w, .01), (1 / 7, 3 / 7), 1), ('неравные отрезки', lambda h: names, (1 / 3, 1 / 3), 0), ('дрожание имён, центральные разности', lambda h: central(h, .05), (1 / 3, 1 / 3), 9)):
        for j in (9, 10):
            h = 2.**-j; n = np.array([(a, d, 0, 0) for a in range(-6, 7) for d in range(-6, 7)], float); k = np.rint(np.array(c + (0, 0)) / h); out = []
            for A in S2: x = np.rint((k + n) @ np.linalg.inv(A).T) * h; q = site_rows(Re(mk(h), A, h), x, h, eta); out.append(max(abs(v).max() * u for v, u in zip(q, (1, h, 1, h))))
            print('%-36s шаг 2^-%-2d: одна сетка %.1e; другие шаги: %s' % (name, j, out[0], ' '.join('%.1e' % v for v in out[1:])))
        ok &= max(out[1:]) > .5 and (old == 9 or out[0] < .2 * max(out[1:]))
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
