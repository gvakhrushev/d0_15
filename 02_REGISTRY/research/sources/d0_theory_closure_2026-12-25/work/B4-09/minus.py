"""К MINUS_RU.md. Разность двух мерок при общем репере: 29 строк и 29 букв (Phi, K, y), коэффициенты постоянны.
low: дополнение Шура для Phi, делённое на g^{rs} k_r k_s, при малых k: знак и разброс по направлениям; время в осях репера.
short: три координаты, |k| >= 0.5: одного уровня мало (малые числа у k_r = pi); для сравнения число вдали от k_r = pi.
Запуск: minus.py"""
import sys
import numpy as np
from four_chain import Lin, REP, PI
from review_b9 import ETA
from rows import site_rows
g = np.random.default_rng(4); ok = True
for i in (0, 1, 2):
    E = REP[i](); A = Lin(E); G = np.linalg.inv(E.T @ ETA @ E)
    for size in (.02, .3):
        k = g.normal(size=(4000, 4)); k *= size / np.linalg.norm(k, axis=1)[:, None]; q = np.einsum('ni,ij,nj->n', k, G, k); M = A.mat(k)[:, 16:, 16:]
        s = M[:, 0, 0] - np.einsum('ni,nij,nj->n', M[:, 0, 1:], np.linalg.inv(M[:, 1:, 1:]), M[:, 1:, 0]); w = abs(q) > .2 * size**2; r = (s / q)[w]
        print('репер %d, |k| = %g: S(k) / g(k,k) от %.4f до %.4f, мнимая часть %.0e; наименьшее число внутреннего блока %.3f' % (i, size, r.real.min(), r.real.max(), abs(r.imag).max(), np.linalg.svd(M[:, 1:, 1:], compute_uv=False)[:, -1].min()))
        if size < .1: ok &= np.ptp(r.real) < .02 * abs(r.real.mean())
    # пространственные координаты: определённая часть обратной метрики
    Gs = G[1:, 1:]; ev = np.linalg.eigvalsh(Gs); print('   блок 1..3 обратной метрики:', np.round(ev, 3)); d = np.linalg.qr(g.normal(size=(4, 4)))[0]
    if ev.max() < 0 or ev.min() > 0:
        k = np.concatenate([np.zeros((6000, 1)), g.uniform(-PI, PI, (6000, 3))], 1); k = k[np.linalg.norm(k, axis=1) > .5]; t = np.linalg.svd(A.mat(k)[:, 16:, 16:], compute_uv=False)[:, -1]; print('   |k| > 0.5, три координаты: наименьшее число одного уровня %.1e, при всех |k_r| < 2: %.1e' % (t.min(), t[abs(k).max(1) < 2].min()))
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
