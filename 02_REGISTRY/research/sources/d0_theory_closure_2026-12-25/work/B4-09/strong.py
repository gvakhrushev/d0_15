"""К STRONG_RU.md. links: связь сверх поворота и y выражаются через разности h, Phi и две гаснущие добавки по одним линейным строкам связи и y.
curl: разность произведения e^e берётся из строки связи точно, строка репера с пробной формой A(x)e содержит только её."""
import sys, itertools
import numpy as np
from closed import closed
def links(G, nm):
    G = np.array(G); out = []; dead = 0
    for n in (0, 2, 4, 6, 8):
        r = []
        for d in [(1.3 * np.cos(t), 1.3 * np.sin(t)) for t in np.linspace(0, np.pi, 49)] + [(1.3, 1.301), (1.3, .001), (1.3, -1.301)]:
            k = np.array(d) / 2**n; s = np.sin(k); C = np.cos(k / 2)**2; m = np.linalg.norm(k); W = np.r_[np.full(7, 1 / m), np.ones(8)]; X = np.zeros((6, 15), complex); v = (C[0] - C[1]) / m
            X[0, [0, 3, 6]] = s[0] * s[1] * v; X[1, [0, 2]] = v * s[1]**2 * G[0]; X[1, [1, 3]] = -v * s[0]**2 * G[1]; X[2:5, 4:7] = m * np.eye(3); X[5, 7:9] = 2 * m * np.array([-np.sin(k[1] / 2), np.sin(k[0] / 2)])
            A = np.vstack([closed(G, k)[7:], X]) * W; O = np.zeros((6, 15)); O[:, 9:] = np.eye(6)
            U, S, V = np.linalg.svd(A); q = sum(S > 1e-8); dead = max(dead, np.linalg.norm(O @ V[q:].conj().T, 2)); r.append(np.linalg.norm(O @ V[:q].conj().T / S[:q], 2))
        out.append(max(r))
    print(f'links, {nm}: (x2, x3, y) через строки связи и y, |k|h, |k|Phi, две добавки и |k|*(поток), |k| = 1,3 / 2^n, n = 0..8 через 2:', ' '.join('%.2f' % v for v in out), f'; на ядре {dead:.0e}'); return max(out[1:]) < 30 and dead < 1e-6
def curl():
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()): import names_free as nf
    A = nf.rng.normal(size=(4, 4)); psi = np.einsum('ab,...bc->...ac', A, nf.e).reshape(-1, 4, 4)
    k = nf.site_rows(nf.Field(nf.e, nf.O, nf.o), nf.X, 1., nf.eta)[1][0].reshape(nf.sh + (4, 4, 4))           # строка связи при K = 0
    ge = lambda s: (nf.site_rows(nf.Field(nf.e, s * nf.K, nf.o), nf.X, 1., nf.eta)[0] * psi).sum()
    d = (4 * (ge(5e-4) - ge(-5e-4)) / 1e-3 - (ge(1e-3) - ge(-1e-3)) / 2e-3) / 3
    # производная счёта по связи равна k: сдвиг e -> (1 + tA)e меняет её на производную k вдоль Ae
    kk = lambda t: nf.site_rows(nf.Field(np.einsum('ab,...bc->...ac', np.eye(4) + t * A, nf.e), nf.O, nf.o), nf.X, 1., nf.eta)[1][0].reshape(nf.sh + (4, 4, 4))
    dk = (kk(1e-3) - kk(-1e-3)) / 2e-3
    pr = np.sum(dk * (nf.eta @ nf.K)) / 2; print(f'curl: линейная часть строки репера с пробной Ae: {d:.6f}; через производную строки связи: {pr:.6f}'); ok = abs(pr - d) < 1e-5
    # dk есть линейная функция строки связи: одна матрица на все места
    x = k.reshape(-1, 64); y = dk.reshape(-1, 64); L, *_ = np.linalg.lstsq(x, y, rcond=1e-9); r = abs(x @ L - y).max() / abs(y).max(); print(f'curl: производная строки связи вдоль Ae есть постоянная линейная функция самой строки, остаток {r:.0e}'); return ok and r < 1e-6
if __name__ == '__main__':
    r = [links([[1.3, .35], [.35, .8]], 'пространство'), links([[1., -.3], [-.3, 1.7]], 'пространство, вторая метрика'), links([[.9, .15], [.15, 1.1]], 'пространство, третья метрика')]
    links([[1.1, .3], [.3, -.9]], 'время, только наблюдение'); r.append(curl()); print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
