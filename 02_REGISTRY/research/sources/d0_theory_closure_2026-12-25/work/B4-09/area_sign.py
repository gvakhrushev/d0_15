"""К AREA_SIGN_RU.md. sign: строка репера вдоль светового направления на 148 петлях: квадратичная часть по связи и y, знак и поправка длинных волн.
record: точная запись с негладким дрожанием вдоль четырёх осей, где сумма размахов по масштабам расходится; растяжение у неё ограничено."""
import sys
import numpy as np
from rows import site_rows
eta = np.diag([1., -1, -1, -1]); ei = np.linalg.inv(eta); LN = np.array([1., 1, 0, 0])            # световой вектор рамки, верхний
class F0:
    """Постоянный репер E; связь и y: v[i] cos(k x + ph[i]); i = 0..8: x2+, x2-, x3+, x3-, w+, w-, y+, y-, и s: общий множитель."""
    def __init__(s, E, v, k, ph, t): s.E, s.v, s.k, s.f, s.t = E, v, k, ph, t; b = np.linalg.inv(E); s.co = E.T @ eta   # ковектор имён рамки a: E[a]
    def e(s, p): return np.broadcast_to(s.E, p.shape + (4,)).copy()
    def c(s, p, i): return s.t * s.v[i] * np.cos(p @ s.k + s.f[i])
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); O = np.zeros(p.shape[:-1] + (4, 4)); P = np.array([1., 1, 0, 0]); M = np.array([1., -1, 0, 0])
        for A in (2, 3):                                              # K_A^{aA} = (x+ M + x- P)/2, x+ стоит при свёртке со световым l = P
            u = (s.c(p, 2 * A - 4)[..., None] * M + s.c(p, 2 * A - 3)[..., None] * P) / 2 * (r == A)[..., None]; O[..., :, A] += u; O[..., A, :] -= u
        w = 0
        for i, z in ((4, M), (5, P)): w = w + s.c(p, i) / 2 * (z @ eta @ s.E)[r]                    # ковектор связи w: составляющие вдоль l и n
        O[..., 0, 1] += w; O[..., 1, 0] -= w
        return O @ eta
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a):
        O = np.zeros(p.shape); O[..., :2] = (s.c(p, 6)[..., None] * np.array([1., -1]) + s.c(p, 7)[..., None] * np.array([1., 1])) / 2; return O
def form(E, k, ph, X):
    N = np.outer(LN, LN @ eta); psi = N @ E
    def g(v):
        f = lambda t: (site_rows(F0(E, v, k, ph, t), X, 1., eta)[0] * psi).sum((1, 2)).mean(); q = lambda t: (f(t) + f(-t) - 2 * f(0.)) / 2 / t**2; return (4 * q(5e-3) - q(1e-2)) / 3
    I = np.eye(8); d = [g(I[i]) for i in range(8)]; return np.array([[d[i] if i == j else (g(I[i] + I[j]) - d[i] - d[j]) / 2 for j in range(8)] for i in range(8)])
def linmap(E):
    """Матрица L: производная строки связи (K = y = 0) вдоль e -> N e есть L на саму строку, одна на все места."""
    rg = np.random.default_rng(7); T = rg.normal(size=(600, 81, 4, 4)) * .05; N = np.outer(LN, LN @ eta)
    class R:
        def __init__(s, t): s.t = t
        def e(s, p): o = np.rint(p - s.X.reshape((-1,) + (1,) * (p.ndim - 2) + (4,))).astype(int) + 1; ix = o @ np.array([27, 9, 3, 1]); a = np.arange(len(s.X)).reshape((-1,) + (1,) * (p.ndim - 2)); e = E + T[a, ix]; return np.einsum('ab,...bc->...ac', np.eye(4) + s.t * N, e)
        def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
        def phi(s, p, a): return 0 * p[..., 0]
        def y(s, p, a): return 0 * p
    X = np.zeros((600, 4)); R.X = X
    f = lambda t: site_rows(R(t), X, 1., eta)[1][0].reshape(600, 64); k = f(0.); dk = (f(1e-3) - f(-1e-3)) / 2e-3; L, *_ = np.linalg.lstsq(k, dk, rcond=1e-9); return L, abs(k @ L - dk).max() / abs(dk).max()
def via(E, L):
    """Линейная часть строки репера после замены разности e^e по строке связи: квадратичная форма по связи."""
    x = np.zeros((1, 4)); Z = np.zeros(4); P = np.zeros(8)
    def row(v): g = lambda t: site_rows(F0(E, v, Z, P, t), x, 1., eta)[1][0].reshape(64); return (g(1e-3) - g(-1e-3)) / 2e-3
    I = np.eye(8)[:6]; W = [np.stack([eta @ F0(E, v, Z, P, 1.).K(x, r, 0)[0] for r in range(4)]).reshape(64) for v in I]; k = [-row(v) for v in I]
    B = np.array([[(k[i] @ L) @ W[j] / 2 for j in range(6)] for i in range(6)]); return (B + B.T) / 2
def sign():
    E = np.eye(4); E[:2, :2] = [[1.05, .2], [.1, .9]]; ph0 = np.zeros(8); np.set_printoptions(precision=4, suppress=True, linewidth=150); nm = 'x2+ x2- x3+ x3- w+ w-'
    M = form(E, np.zeros(4), ph0, np.zeros((1, 4))); L, r = linmap(E); T = M[:6, :6] + via(E, L); print(f'sign: L есть одна матрица, остаток {r:.0e}'); print('sign: прямая квадратичная часть, порядок', nm); print(M[:6, :6]); print('sign: вместе с линейной частью через строку связи:'); print(T)
    rg = np.random.default_rng(2); ph = rg.uniform(0, 6.28, 8); d = []
    for m in (.8, .4, .2, .1):
        k = m * np.array([.6, .8, 0, 0]); n = 24; t = np.arange(n) / n; X = np.zeros((n, 4)); X[:, :2] = np.outer(t * 2 * np.pi / m, [.6, .8]); C = np.cos(np.subtract.outer(ph, ph)) / 2; d.append(abs(form(E, k, ph, X) - M * C).max())
    print('sign: прямая часть, отличие от постоянных полей при |k| = 0,8 0,4 0,2 0,1:', ' '.join('%.2e' % v for v in d)); return T, d
AX = [np.array(l, float) for l in ((1, 0), (0, 1), (1, 1), (1, -1))]
class Rough:
    def __init__(s, th, seed): rg = np.random.default_rng(seed); s.z = rg.normal(size=(4, 2)); s.z /= np.linalg.norm(s.z, axis=1)[:, None]; s.c = rg.uniform(-.3, .3, 4); s.th = th; s.E = np.eye(4); s.E[:2, :2] += [[.05, .2], [.1, -.1]]
    def e(s, p):
        O = np.broadcast_to(s.E, p.shape + (4,)).copy()
        for l, z, c in zip(AX, s.z, s.c):
            t = abs(p[..., :2] @ l - c); f = s.th / np.log(np.e**2 + 1 / np.maximum(t, 1e-300)); O[..., :2, :2] += f[..., None, None] * np.outer(z, l)
        return O
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
def record():
    R = Rough(.3, 1); rg = np.random.default_rng(4); w = 0; ok = True
    for j in (3, 6, 9, 12):
        h = 2.**-j; x = np.zeros((40, 4)); x[:, :2] = np.rint(rg.uniform(-.5, .5, (40, 2)) / h) * h; x[:8, 0] = np.rint(R.c[0] / h) * h
        r = max(abs(q).max() for q in site_rows(R, x, h, eta)); w = max(w, r * h)
        print(f'record: шаг 2^-{j}: наибольшая из строк, умноженная на шаг {r * h:.1e}')
    S = [sum(.3 / (n * np.log(2)) for n in range(1, N + 1)) for N in (10, 100, 1000, 10000)]; print('record: сумма размахов по 10, 100, 1000, 10000 масштабам, ведущий вид 0,3/(n ln 2):', ' '.join('%.2f' % v for v in S))
    x = np.zeros((200000, 4)); x[:, :2] = rg.uniform(-.5, .5, (200000, 2)); e = R.e(x)[:, :2, :2]; l = e[:, 0] + e[:, 1]; print(f'record: составляющие светового репера лежат между {abs(l).min():.2f} и {abs(l).max():.2f}'); return w < 1e-12
if __name__ == '__main__':
    M, d = sign(); r = [d[-1] < d[0] / 30, record()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
