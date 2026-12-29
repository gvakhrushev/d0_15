"""К KINK_RU.md. Плоская волна в форме Розена: ds^2 = 2 du dv - F^2 dX^2 - G^2 dY^2, F = 1 + a u_+, G = 1 + b u_+, (u, v, X, Y) = M x, первая строка M целая, u = 2 x0 - x1 + x2 - 1/3.
Излом на световой поверхности u = 0. R_uu = -(a + b) delta(u): при b = -a источника нет, при b = a он есть. Стена: ds^2 = N^2 dt^2 - dz^2 - ..., N = 1 + a z_+ даёт излом на времениподобной поверхности.
Связь есть точное среднее по ребру, y = 0, Phi постоянно; хранение старых букв точное. Меры: связь и y делятся на h, e на h^2 (мера контракта)."""
import sys, itertools
import numpy as np
from rows import site_rows
np.seterr(all='ignore')
eta = np.diag([1., -1, -1, -1]); I = np.eye(4); q2 = 2**-.5
C0 = 1 / 3; M = np.array([[2., -1, 1, 0], [.22, .91, -.33, .14], [-.17, .29, 1.07, .23], [.31, -.12, .18, .94]])
pos = lambda u: np.maximum(u, 0)
class Wave:
    def __init__(s, a, b, h, A=None, order=(0, 1, 2, 3)): s.a, s.b, s.h, s.A, s.o = a, b, h, I if A is None else np.array(A, float), order
    def field(s, X):                                                        # буквы в прежних именах x
        z = X @ M.T; u = z[..., 0] - C0; F, G = 1 + s.a * pos(u), 1 + s.b * pos(u); E = np.zeros(X.shape + (4,)); E[..., 0, :] = q2 * (M[0] + M[1]); E[..., 1, :] = q2 * (M[0] - M[1]); E[..., 2, :] = F[..., None] * M[2]; E[..., 3, :] = G[..., None] * M[3]; return E
    def mean(s, X, d):                                                      # среднее ступеньки u > 0 по отрезку от X до X + d
        u0 = X @ M[0] - C0; du = d @ M[0]; return np.where(abs(du) > 1e-14, (pos(u0 + du) - pos(u0)) / np.where(abs(du) > 1e-14, du, 1), (u0 > 0) + .5 * (u0 == 0))
    def link(s, X, d):
        t = s.mean(X, d); W = np.zeros(X.shape + (4,)); n = np.array([q2, q2, 0, 0])
        for i, c, m in ((2, s.a, M[2]), (3, s.b, M[3])): k = (c * t * (d @ m))[..., None]; W[..., i, :] += k * n; W[..., :, i] += k * n * np.array([1., -1, 0, 0])
        return W                                                            # световые повороты коммутируют, K^3 = 0: перенос вдоль пути складывается
    def e(s, p): return s.field(p @ s.A.T) @ s.A
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); X = (p - s.h * I[r] / 2) @ s.A.T; v = I[r] @ s.A.T; W = 0
        for c in s.o:
            for j in range(int(abs(s.A[c]).max())): on = (abs(v[..., c]) > j + .5) * np.sign(v[..., c]); d = s.h * on[..., None] * I[c]; W = W + s.link(X, d); X = X + d
        return W
class Wall(Wave):
    """N = 1 + a z_+, z = m.x; link: буст в плоскости (t, z), omega_t = N' dt."""
    def field(s, X): z = X @ M[0] - C0; N = 1 + s.a * pos(z); E = np.zeros(X.shape + (4,)); E[..., 0, :] = N[..., None] * M[1]; E[..., 1, :] = M[0]; E[..., 2, :] = M[2]; E[..., 3, :] = M[3]; return E
    def link(s, X, d): k = s.a * s.mean(X, d) * (d @ M[1]); W = np.zeros(X.shape + (4,)); W[..., 0, 1] = W[..., 1, 0] = 2 * np.tanh(k / 2); return W
bases = [I] + [I + s * np.outer(I[a], I[b]) for a, b in ((0, 1), (1, 2), (3, 0)) for s in (1, -1)] + [np.array([[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [0, 0, 0, 1]])]
def measure(C, a, b, n, L):
    """Строки зависят только от слоя l = u-номер узла, поэтому суммы по слоям точные. Наибольшая строка связи и y; среднее квадратичное по окну единичной ширины по u; наибольшая строка e; интеграл строки e поперёк излома; то же вдали."""
    h = 2.**-n; out = np.zeros(6)
    for A in L:
        R = C(a, b, h, A); w = 3 * int(abs(M[0] @ A).sum()) + 2; l0 = int(np.floor(C0 / h)); l = l0 + np.arange(-w, w + 2); Ai = np.round(np.linalg.inv(A)); x = np.zeros((len(l), 4)); x[:, 1] = -l
        g = site_rows(R, x @ Ai.T * h, h, eta); c = np.concatenate([(g[1] * h).reshape(-1, len(l), 64)[0], (g[3] * h)[0]], 1); f = np.array([[0, -(l0 + 9 * w), 0, 0], [0, -(l0 - 9 * w), 0, 0]], float); q = site_rows(R, f @ Ai.T * h, h, eta)
        out = np.maximum(out, [abs(c).max(), np.sqrt((c**2).sum() * h), abs(g[0]).max(), abs(g[0].sum(0) * h).max(), h * max(abs(q[1]).max(), abs(q[3]).max()), abs(q[0]).max()])
    return out
class FoldA:
    """Складка из fold.py в новых именах."""
    def __init__(s, A): from fold import Fold; s.f, s.A = Fold(I), np.array(A, float)
    def e(s, p): return s.f.e(p @ s.A.T) @ s.A
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
if __name__ == '__main__':
    print('запись, уровень | строка связи и y: наибольшая, средняя | строка e: наибольшая, интеграл поперёк | вдали: связь и y, e'); T = {}; N = (4, 6, 8, 10, 12)
    for name, C, a, b in (('волна без источника', Wave, .5, -.5), ('волна с источником', Wave, .5, .5), ('стена', Wall, .5, 0)):
        for n in N: T[name, n] = r = measure(C, a, b, n, bases); print('%-20s 2^-%d | %.2e %.2e | %.2e %.2e | %.1e %.1e' % (name, n, *r), flush=True)
    F = []
    for n in N[:4]:
        h = 2.**-n; g = np.array(list(itertools.product(range(-3, 4), repeat=2))); c = np.round(np.array([1 / 3, 1 / 5]) / h); P = np.concatenate([g + c, np.zeros((len(g), 2))], 1); m = 0
        for A in bases: q = site_rows(FoldA(A), P @ np.round(np.linalg.inv(A)).T * h, h, eta); m = max(m, abs(q[1]).max() * h, abs(q[3]).max() * h)
        F.append(m)
    print('складка, наибольшая строка связи и y на уровнях 4, 6, 8, 10:', ' '.join('%.0f' % m for m in F))
    # хранение: старый перенос равен произведению двух новых
    R1, R2 = Wave(.5, -.5, 2.**-6), Wave(.5, -.5, 2.**-7); X = np.round(np.random.default_rng(1).uniform(-20, 20, (400, 4))) * 2.**-6; d = I[0] * 2.**-7; s = abs(R1.link(X, 2 * d) - R2.link(X, d) - R2.link(X + d, d)).max(); print('хранение связи: %.0e' % s)
    v = [T['волна без источника', n] for n in N]; u = [T['волна с источником', n] for n in N]; z = [T['стена', n] for n in N]
    ok = max(r[0] for r in v) < 1 and all(v[i + 1][1] < .6 * v[i][1] for i in range(4)) and v[-1][3] < 1e-2 and min(r[3] for r in u + z) > .1 and F[-1] > 10 * F[0] and s < 1e-14
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
