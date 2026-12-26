"""К REDUCED_RU.md. Плоская запись, где растяжение имён растёт: два блока дрожаний вдоль осей 0 и 1 с медленным множителем поперёк.
Места на уровне j: x = n 2^-j; точка x0 = (1/7, 3/7) не бывает местом. Все величины считаются от X = x - x0 без потери точности."""
import sys
import numpy as np
np.seterr(all='ignore')                                                                       # ложные предупреждения матричного умножения на macOS
rg = np.random.default_rng(3); c = 2 / 7
P5 = np.polynomial.Polynomial([1, 0, -1 / c**2])**5; Q5 = P5.integ()
b = lambda s: np.where(abs(s) < c, P5(s), 0.); B = lambda s: Q5(np.clip(s, -c, c))            # дрожание и его интеграл
g = lambda s: np.where(abs(s) < 1, (1 - s * s)**4, 0.); dg = lambda s: np.where(abs(s) < 1, -8 * s * (1 - s * s)**3, 0.)
base = np.array([[1., .62], [1., -.45]])                                                       # v0, u0: световые имена, g = du dv
def blocks(spec):
    """spec: список (sigma, eps). Возвращает (масштаб m, w, theta, L до шага)."""
    out, A, L = [], 0, 1.
    for sg, ep in spec:
        w = 2.**-A; th = ep * w; K = int(np.ceil(sg / th))
        for i in range(K): out.append((A + 1 + i, w, th, L)); L *= 1 + th
        A += K
    return out, A, L
def frame(X, bl):                                                                              # (..., 2) -> E[имя, направление]
    E = np.broadcast_to(base, X.shape[:-1] + (2, 2)).copy()
    for m, w, th, L in bl:
        for r in (0, 1):
            s = X[..., r] * 2.**m; t = X[..., 1 - r] / w
            for k, co in ((0, th * L), (1, -th / (1 + th) / L)):
                E[..., k, r] += co * base[k, r] * b(s) * g(t); E[..., k, 1 - r] += co * base[k, r] * B(s) * 2.**-m * dg(t) / w
    return E
def places(j, n):                                                                              # X для мест уровня j с номерами n (от ближайшего к x0)
    fr = np.array([pow(2, j, 7) % 7, 3 * pow(2, j, 7) % 7]) / 7.; return (n - fr) * 2.**-j
def rows(j, n, bl):
    """Строки связи (раздельно для v и u) и y при w = 0, x = 0, в единицах 1/длина, множитель рамки (v делится на местное растяжение, u умножается) ставится в test."""
    e = {(p, q): frame(places(j, n + np.array([p, q])), bl) for p in (-1, 0, 1) for q in (-1, 0, 1)}; h = 2.**-j
    C = (e[1, 0][..., 1] - e[-1, 0][..., 1] - e[0, 1][..., 0] + e[0, -1][..., 0]) / (2 * h); T = 0
    for a in (1, -1):
        for d in (1, -1):
            up = a * (e[0, 0][..., 0] + e[a, 0][..., 0]) + d * (e[a, 0][..., 1] + e[a, d][..., 1]); lo = d * (e[0, 0][..., 1] + e[0, d][..., 1]) + a * (e[0, d][..., 0] + e[a, d][..., 0]); T = T + a * d * (up - lo) / (8 * h)
    return C, T
def test(spec, name):
    bl, A, L = blocks(spec); near = np.stack(np.meshgrid(*[np.arange(-6, 8)] * 2), -1).reshape(-1, 2); res = met = step = 0; g0 = np.einsum('i,j->ij', base[0], base[1]); g0 = g0 + g0.T; amax = 0; per = []
    for j in range(2, A + 6):
        far = [near]
        for i in range(0, j + 1):                                                              # места на всех расстояниях, в том числе вдоль осей через x0
            q = rg.integers(-2**min(i, 50), 2**min(i, 50) + 1, size=(150, 2)); far += [q, q * [1, 0] + rg.integers(-2, 3, size=(150, 2)), q * [0, 1] + rg.integers(-2, 3, size=(150, 2))]
        n = np.concatenate(far); C, T = rows(j, n, bl); E = frame(places(j, n), bl); G = np.einsum('ni,nj->nij', E[:, 0], E[:, 1]); G = G + G.swapaxes(1, 2); E1 = frame(places(j, n + [1, 0]), bl)
        lo = np.einsum('ni,i->n', E[:, 0], np.linalg.inv(base)[:, 0]); r = max(abs(C[:, 0] / lo).max(), abs(C[:, 1] * lo).max(), abs(T[:, 0] / lo).max(), abs(T[:, 1] * lo).max()); per.append(r); res = max(res, r); met = max(met, abs(G - g0).max()); amax = max(amax, (E[:, 0] @ np.linalg.inv(base)[:, 0]).max()); step = max(step, abs(np.log(abs(E1[:, 0, 0] / E[:, 0, 0]))).max() if j > 4 else 0)
    x0 = frame(places(A + 5, np.array([[0, 0]])), bl)[0]; print(f'{name}: масштабов {A}, растяжение {L:.4f} (у ближайшего места {amax:.4f}), отличие метрики {met:.4f}, наибольшая строка {res:.4f}, первые уровни {per[0]:.3f} {per[2]:.3f}, последние {per[-1]:.1e}'); return L, met, res
if __name__ == '__main__':
    ok = True; R = []
    for ep in (.1, .05, .025, .0125): R.append(test([(.2, ep)], f'один блок, сумма 0.2, eps {ep}'))
    R2 = test([(.1, .1), (.1, .1), ], 'два блока'); R3 = [test([(.1, .1)] * k, f'{k} блока подряд') for k in (1, 3)]
    ok &= all(r[2] < 3.2 * ep for r, ep in zip(R, (.1, .05, .025, .0125))) and all(r[0] > 1.19 for r in R) and R3[1][0] > R2[0] > R3[0][0] and max(R3[1][2], R2[2]) < .32
    print('все ожидания выполнены:', bool(ok)); sys.exit(0 if ok else 1)
