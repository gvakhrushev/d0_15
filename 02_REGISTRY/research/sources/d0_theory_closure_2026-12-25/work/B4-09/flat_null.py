"""К LARGE_STEP_RU.md, плоский случай с постоянными переносами: T(q) = R_0^q0 ... R_3^q3, R_r коммутируют. Ячейка из одного узла, y постоянно.
Два вида: световой, R_r = exp(l^m_r), l световой, m_r ортогональны l; и тор, R_r = exp(a_r B + b_r J), буст и поворот в дополнительных плоскостях.
Действие линейно по y, коэффициенты от места не зависят. Поэтому ограниченное y(x) можно заменить средним по сдвигам: отказ при всех постоянных y есть отказ при всех ограниченных."""
import sys, itertools
import numpy as np
from scipy.optimize import least_squares
from large_step import Cell, S1, S2, ETA, I4, GEN
C = Cell((1, 1, 1, 1)); L = [(A, (0, 1, 2, 3)) for A in S2[:1] + S2[1:25:4] + S2[25:49:3]]      # переносы коммутируют, порядок пути не важен
low = lambda N: np.array([N[a, b] * ETA[b, b] for a, b in itertools.combinations(range(4), 2)])      # N -> коэффициенты при GEN
wedge = lambda l, m: np.outer(l, ETA @ m) - np.outer(m, ETA @ l)
def null(p):
    """p: 2 угла направления l и 8 чисел m_r в поперечной плоскости."""
    n = np.array([np.sin(p[0]) * np.cos(p[1]), np.sin(p[0]) * np.sin(p[1]), np.cos(p[0])]); u = np.array([np.cos(p[0]) * np.cos(p[1]), np.cos(p[0]) * np.sin(p[1]), -np.sin(p[0])]); v = np.cross(n, u)
    return np.array([low(wedge(np.r_[1, n], np.r_[0, p[2 + 2 * r] * u + p[3 + 2 * r] * v])) for r in range(4)])   # K^3 = 0: перенос Кэли равен exp
def torus(p):
    """p: 5 чисел рамки (поворот направления и буст) и 8 чисел a_r, b_r; Кэли на торе."""
    from large_step import rot
    g = rot(np.r_[p[:5], 0]); B, J = np.zeros((4, 4)), np.zeros((4, 4)); B[0, 3] = B[3, 0] = 1; J[1, 2], J[2, 1] = -1, 1; gi = ETA @ g.T @ ETA
    return np.array([low(g @ (p[5 + 2 * r] * B + p[6 + 2 * r] * J) @ gi) for r in range(4)])
def rows(e, w, part, LL=L):
    """Строки как A0 + A1 y, y в пяти копиях."""
    y = np.concatenate([np.zeros((1, 4)), I4])[:, None]; W = np.broadcast_to(w, (5, 1, 4, 6)); q = np.concatenate([np.concatenate([r[i].reshape(5, -1) for i in part], 1) for r in (C.rows(e, y, W, A, o) for A, o in LL)], 1) / 32
    return q[0], (q[1:] - q[0]).T
def best(e, w, part, LL=L):
    a, B = rows(e, w, part, LL); y = -np.linalg.lstsq(B, a, rcond=1e-10)[0]; return a + B @ y, y
def hunt(kind, e, size, part, rng, k=2):
    """Наименьший остаток, делённый на размах w, при |m| = size, y любое."""
    f, n0 = (null, 2) if kind == 'null' else (torus, 5); b = (np.inf,)
    for _ in range(k):
        def norm(p): q = p.copy(); q[n0:] *= size / np.linalg.norm(q[n0:]); return f(q)
        s = least_squares(lambda p: best(e, norm(p), part)[0] / size, rng.normal(size=n0 + 8), max_nfev=25); w = norm(s.x); r, y = best(e, w, part)
        if (v := np.linalg.norm(r) / size) < b[0]: b = (v, abs(y).max(), abs(w).max())
    return b
def task(a):
    kind, fr, size = a; rng = np.random.default_rng([kind == 'null', fr, int(10 * size)]); e = I4 if fr == 0 else I4 + .25 * np.random.default_rng(100 + fr).normal(size=(4, 4)); return a, [hunt(kind, e, size, part, rng)[0] for part in ((1,), (0,), (0, 1))]
def weights():
    """Вес нуль строки связи по независимым масштабам шагов t (шаг r делится на их произведение) есть линейная часть. Отбор: среднее по фазам s_t = exp(i phi_t)."""
    rng = np.random.default_rng(7); e = I4 + .25 * rng.normal(size=(4, 4)); w = null(rng.normal(size=10)); y = rng.normal(size=4); M = 12; m = 0; f = lambda e, w, y: C.rows(e.astype(complex), y[None, None] + 0j, w[None, None] + 0j)[0][0, 0] / 32
    ph = np.exp(2j * np.pi * np.arange(M) / M)
    for r in range(4):
        z = 0; o = [t for t in range(4) if t != r]
        for s in itertools.product(ph, repeat=3): S = np.ones(4, complex); S[o] = s; S[r] = 1 / np.prod(s); z = z + f(e * S, w * S[:, None], y)[r] * S[r]
        h = 1e-4; lin = sum(c * f(e, k * h * w, k * h * y)[r] for k, c in ((1, 2 / 3), (-1, -2 / 3), (2, -1 / 12), (-2, 1 / 12))) / h; m = max(m, abs(z / M**3 - lin).max() / abs(lin).max())
    return m
def linear():
    """Линейная система строк связи и y при E = 1: 24 числа w и 4 числа y."""
    h = 1e-5; J = []
    for i in range(28): v = np.zeros(28); v[i] = h; q = [np.concatenate([a.ravel() for a in C.rows(I4, (s * v[24:])[None, None], (s * v[:24]).reshape(1, 1, 4, 6))[:2]]) / 32 for s in (1, -1)]; J.append((q[0] - q[1]) / 2 / h)
    return np.linalg.svd(np.array(J), compute_uv=False)
def odd_part(rng):
    """Строка y при постоянных коммутирующих переносах против суммы b^i.Z(v_i, t), Z через D(q) = T(q) - T(-q); берётся тор, базис после трёх замен."""
    e = I4 + .25 * rng.normal(size=(4, 4)); w = torus(.3 * rng.normal(size=13)); A = np.round(S1[3] @ S1[9] @ S1[14]).astype(int); from large_step import rot
    R = [rot(w[r]) for r in range(4)]
    def D(q): P = I4; [P := P @ np.linalg.matrix_power(R[r], int(q[r])) for r in range(4)]; return P - np.linalg.inv(P)
    b = np.linalg.inv(e @ A); g = C.rows(e, np.zeros((1, 1, 4)), w[None, None], A)[1][0, 0]; z = np.zeros(4)
    for t in range(4):
        for i in range(4):
            if i != t: v, u = A[:, i], A[:, t]; z += (b[i] @ (2 * D(v) @ e @ u - 2 * D(u) @ e @ v + D(v + u) @ e @ (u - v) + D(v - u) @ e @ (u + v))) * b[t]
    z *= abs(np.linalg.det(e)) * np.sign(np.linalg.det(e @ A)); k = (g @ z) / (z @ z); return k, abs(g - k * z).max() / abs(g).max()
def exact_y(rng):
    """Строка y при всех 25 заменах для следов нуль и для случайных m."""
    p = rng.normal(size=10); out = []
    LL = [(A, (0, 1, 2, 3)) for A in S1]; g = lambda p: rows(I4, null(p), (1,), LL)[0]
    J = np.array([g(np.r_[p[:2], I8]) for I8 in np.eye(8)]).T; u, s, vt = np.linalg.svd(J); k = int((s > 1e-9 * s[0]).sum()); q = np.r_[p[:2], 3 * vt[k:].T @ rng.normal(size=8 - k)]; return 8 - k, abs(g(q)).max(), abs(g(p)).max()
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    s = linear(); print('линейная система при E = 1: ранг %d из 28, наименьшее число %.2f' % ((s > 1e-6 * s[0]).sum(), s[-1])); print('вес нуль строки связи против линейной части: %.0e' % weights())
    print('строка y, световой вид: решений %d из 8; остаток на них %.0e, на случайном %.1e' % exact_y(np.random.default_rng(3)), flush=True)
    print('строка y против нечётной части переноса: множитель %.4f, расхождение %.0e' % odd_part(np.random.default_rng(4)), flush=True)
    print('вид, репер, размах | наименьший остаток к размаху: строка y | связь | связь и y', flush=True)
    with ProcessPoolExecutor(5) as ex:
        for a, r in ex.map(task, [(k, fr, z) for k in ('null', 'torus') for fr in (0, 1) for z in (.3, 1., 3.)]): print('%-5s %d %4.1f | ' % a + ' | '.join('%.2e' % q for q in r), flush=True)
