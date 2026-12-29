"""К ONE_SCALE_RU.md. Входы довода B34 при четырёх активных координатах, своим счётом.
1. Средние строки второго порядка при K = y = 0: чистые волны ядра и, для сравнения, любые e, Phi. Период 3..5.
2. Условие (Я): на ядре линейных строк обход и y нулевые; все частоты данного периода, три репера.
3. Частоты с pi, где (Я) неверно: наибольший обход при невязке цепи уровней не больше 1, при двух порогах.
Запуск: one_scale.py"""
import itertools, sys
import numpy as np
from rows import site_rows
from four_chain import Lin, REP, ETA
ok = True; g = np.random.default_rng(5)
A = [Lin(REP[r]()) for r in (0, 1, 2)]
def pure(L, k):
    """Чистые волны ядра (K = y = 0): столбцы по 16 буквам e и Phi."""
    u, s, v = np.linalg.svd(L.mat(k[None])[0][:, :17]); return v[(np.r_[s, np.zeros(17 - len(s))] < 1e-7 * s[0]).nonzero()[0]].conj().T
def mean(L, n, m, d, ker=True):
    """Средние строки второго порядка для волн частот m*2pi/n; ker: из ядра, иначе случайные e, Phi, у двух мерок разные."""
    E = L.E; X = np.array(list(itertools.product(range(n), repeat=4)), float); w = np.array([n**3, n**2, n, 1]); f = 0; p = 0; ix = lambda q: (np.rint(q).astype(int) % n) @ w; out = []
    for q in m:
        k = 2 * np.pi * np.array(q) / n; N = pure(L, k) if ker else np.eye(17); c = N @ (g.normal(size=N.shape[1]) + 1j * g.normal(size=N.shape[1])); W = (np.exp(1j * X @ k)[:, None] * c).real; f = f + E @ W[:, :16].reshape(-1, 4, 4); p = p + W[:, 16]
    for s in (d, -d):
        class F:
            e = lambda _, q: E + s * f[ix(q)]; phi = lambda _, q, a: s * p[ix(q)]; y = lambda _, q, a: np.zeros(q.shape[:-1] + (4,)); K = lambda _, q, r, a: np.zeros(q.shape[:-1] + (4, 4))
        ge, gK, gP, gy = site_rows(F(), X, 1., ETA); out.append([gK, gy, ge])
    K, y = [(a + b) / 2 / d**2 for a, b in zip(*(o[:2] for o in out))]; return abs(K.mean(1)).max(), abs(K).max(), abs(y.mean(1)).max(), abs(y).max(), max(abs(o[2]).max() for o in out)
for n in (3, 4, 5):
    for ker in (True, False):
        a = np.max([mean(L, n, [q for q in g.integers(0, n, (4, 4)) if q.any()], 1e-3, ker) for L in A], 0); ok &= a[0] < 1e-6 * (1 + a[1]) and a[4] < 1e-20 and (not ker or a[2] < 1e-5); print('период %d, %s: строка связи средняя %.0e при наибольшей %.1f; строка y средняя %.0e при наибольшей %.1f; строка e %.0e' % ((n, 'волны ядра' if ker else 'любые e, Phi') + tuple(a)))
def freq(n):
    S = {}
    for m in itertools.product(range(n), repeat=4):
        if any(m): S.setdefault(min(m, tuple(-x % n for x in m)), m)
    return 2 * np.pi * np.array(list(S)) / n
def extra(L, k, half):
    M = L.mat(k); O = np.concatenate([L.seen(k, 0, 'H'), L.seen(k, 0, 'y')], 1); r = []
    if half: M = M[:, 16:, 16:]; O = O[:, :, 16:]
    for m, o in zip(M, O):
        u, s, v = np.linalg.svd(m); N = v[(s < 1e-7 * s[0]).nonzero()[0]].conj().T; r.append((N.shape[1], np.linalg.norm(o @ N, 2) if N.size else 0., s[s >= 1e-7 * s[0]][-1]))
    return np.array(r)
BAD = {}
for n in (3, 5, 2, 4):
    k = freq(n); pi = (abs(k - np.pi) < 1e-9).any(1)
    for i, L in enumerate(A):
        t = []
        for half in (0, 1):
            r = extra(L, k, half); b = r[:, 1] > 1e-6; t.append((int(b.sum()), int((b & ~pi).sum()), r[:, 2].min())); BAD.setdefault(n, []).append(k[b]); ok &= not (b & ~pi).any()
        print('период %d, репер %d, частот %d: с лишней волной полусумма %d, полуразность %d; из них без pi %d и %d; наименьшее ненулевое число %.0e' % (n, i, len(k), t[0][0], t[1][0], t[0][1], t[1][1], min(t[0][2], t[1][2])))
for n, i in ((2, 0), (2, 1), (2, 2), (4, 0)):
    for half in (0, 1):
        k = BAD[n][2 * i + half]; G = {l: [A[i].gain(k, l, half, 'H', eta).max() for eta in (1e-10, 1e-12)] for l in ((0, 1, 2) if n == 2 else (0, 2))}; ok &= G[0][1] > 5 * G[0][0] and abs(G[2][0] / G[2][1] - 1) < .05
        print('период %d, репер %d, %s, наибольший обход на частотах с pi: ' % (n, i, 'полуразность' if half else 'полусумма') + '; '.join('цепь %d: %.3g / %.3g' % (l, *v) for l, v in G.items()), flush=True)
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
