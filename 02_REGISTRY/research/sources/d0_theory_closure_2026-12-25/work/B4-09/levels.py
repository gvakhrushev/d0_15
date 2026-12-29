# -*- coding: utf-8 -*-
"""К LEVELS_RU.md. Две координаты, метрика без перемешивания пар (0,1) и (2,3): связь и y сверх поворота рамки на уровне 0
через строки уровней 0..L. Матрица строк снята с петель и записана точно как тригонометрический многочлен от k/2."""
import itertools, sys, time
import numpy as np
from two_scales import matrix, unpack, Wave
from rows import site_rows
from review_b9 import ETA, PR, GEN
MS = list(itertools.product((0, 1), repeat=2)); SP = np.eye(4)[:, [1, 2, 0, 3]]
def frame(rng, space, a=.25):
    B = np.eye(4); B[:2, :2] += a * rng.normal(size=(2, 2)); return (SP if space else np.eye(4)) @ B
def sector(space):
    """15 столбцов, куда входят плоские e, Phi, два растяжения и мешающее направление y."""
    f = [1, 2] if space else [0, 1]; o = [i for i in range(4) if i not in f]; K = [(r, tuple(sorted(f))) for r in (0, 1)] + [(2 + i, tuple(sorted((a, b)))) for i, b in enumerate(o) for a in f]
    # столбцы репера в matrix умножены слева на E: номер строки репера есть имя, а не рамка
    return [0, 1, 4, 5, 10, 15, 16] + [17 + 6 * r + PR.index(p) for r, p in K] + [41 + a for a in f]
class Rows:
    def __init__(s, E, idx, n=5):
        s.idx = idx; s.n = n; t = 4 * np.pi * np.arange(n) / n; A = np.zeros((n, n, 15, 15), complex); P = np.exp(2j * np.pi * np.arange(4) / 4)
        for i, a in enumerate(t):
            for j, b in enumerate(t): A[i, j] = s.block(E, np.array([a, b]))
        s.F = np.fft.fft2(A, axes=(0, 1)) / n**2; s.m = np.where(np.arange(n) > n // 2, np.arange(n) - n, np.arange(n))
    def block(s, E, k, d=1e-4):
        k = np.r_[k[:2], 0, 0]; M = np.zeros((15, 15), complex); x = np.zeros((1, 4))
        for c, j in enumerate(s.idx):
            v = np.zeros(45); v[j] = 1; out = []
            for ph in (1, -1j):
                r = [site_rows(Wave(E, k, *unpack(ph * v), t), x, 1., ETA) for t in (d, -d)]; ge, gK, gP, gy = [(a - b) / (2 * d) for a, b in zip(*r)]
                out.append(np.r_[(E.T @ ge[0]).ravel(), gP[0], [gK[0, 0, r][a, b] for r in range(4) for a, b in PR], gy[0, 0]][s.idx])
            M[:, c] = out[0] + 1j * out[1]
        return M
    def __call__(s, k): u = np.exp(.5j * k[0] * s.m); w = np.exp(.5j * k[1] * s.m); return np.einsum('i,j,ijab->ab', u, w, s.F)
def down(idx, m, q):
    v = np.ones(15)
    for c, j in enumerate(idx):
        if 17 <= j < 41: r = (j - 17) // 6; v[c] = 2 * np.cos(q[r] / 2) * (-1)**m[r] if r < 2 else 2
        if j >= 41: v[c] = 2
    return v
def build(M, k, L):
    if L == 0: return np.eye(15), [M(k)]
    Ts, R = [], []
    for m in MS: q = k / 2 + np.pi * np.array(m); T, r = build(M, q, L - 1); Ts.append(down(M.idx, m, q)[:, None] * T); R.append(r)
    n = Ts[0].shape[1]; T = np.hstack(Ts); out = [M(k) @ T]
    for i, r in enumerate(R):
        for a in r: B = np.zeros((a.shape[0], 4 * n), complex); B[:, n * i:n * i + n] = a; out.append(B)
    return T, out
def gain(M, k, L, mu=1e-7):
    """Наибольшая (связь, y) сверх поворота на уровне 0, если все строки уровней 0..L не больше 1, а последний уровень не больше 1/mu."""
    T, R = build(M, k, L); R = np.vstack(R + [mu * np.eye(T.shape[1])]); U, s, V = np.linalg.svd(R, full_matrices=False); X = (T @ (V.conj().T / s))[7:]
    g = np.zeros((8, 1), complex); g[0], g[1] = 2j * np.sin(k / 2); g /= np.linalg.norm(g); return np.linalg.norm(X - g @ (g.conj().T @ X), 2)

def plane(a, b, c):
    """Репер с метрикой ((a, b), (b, c)) на двух пространственных координатах (a, c < 0)."""
    E = SP.copy(); E[1:3, :2] = np.linalg.cholesky(-np.array([[a, b], [b, c]])).T; return E
def bad(M, E, space, k):
    """Мешающая волна: самое слабое ненулевое направление строк одного уровня."""
    v = np.linalg.svd(M(k))[2][12].conj(); f = [1, 2] if space else [0, 1]; return v, np.linalg.solve(E[np.ix_(f, [0, 1])], v[13:15])
def formula(mets):
    w = 0
    for nm, M, E, space in mets:
        g = E.T @ ETA @ E
        for x in (.4, 1.2, 2., 2.8):
            for k, i, r in ((np.array([x, x + 1e-4]), 0, -(g[0, 0] - g[1, 1]) / 8), (np.array([x, 1e-4]), 1, -g[0, 1] / 4)):
                v, z = bad(M, E, space, k); b = z[i]; w = max(w, abs(z[1 - i] / b + (1 if i == 0 else 0)), abs(v[4] / b - 1j * r * np.tan(x / 2)), abs(v[5] / b - 1j * r * np.tan(x / 2)), abs(abs(v[9:13] / np.r_[v[13:15], v[13:15]]) - np.cos(k[1 - i] / 2 if i == 0 else 0)**2 / 4).max())
    print(f'formula: направление y, связь C y / 4 и растяжение i rho tg(k/2) beta на {len(mets)} метриках, наибольшее отклонение {w:.1e}'); return w < 5e-3
def table(mets):
    ok = True; print('table: усиление на уровнях 0..L при расстоянии до линии 0,1; 0,01; 0,001'); w = 2 * np.pi / 3; r = {}
    for nm, M, E, space in mets:
        for ln, f in (('диагональ 1,3', lambda d: (1.3, 1.3 + d)), ('диагональ 2pi/3', lambda d: (w, w + d)), ('ось 1,3', lambda d: (1.3, d))):
            for L in (0, 1, 2): r[nm, ln, L] = [gain(M, np.array(f(d)), L, 1e-11) for d in (.1, .01, .001)]; print(f'   {nm} | {ln} | L = {L} | ' + ' '.join('%.4g' % v for v in r[nm, ln, L]), flush=True)
    grow = lambda v: v[2] > 5 * v[1]; a, b, c = (m[0] for m in mets[:3])
    for nm in (a, b): ok &= grow(r[nm, 'диагональ 1,3', 0]) and not grow(r[nm, 'диагональ 1,3', 1]) and not grow(r[nm, 'диагональ 2pi/3', 1]) and grow(r[nm, 'ось 1,3', 1]) and not grow(r[nm, 'ось 1,3', 2])
    return ok and grow(r[c, 'диагональ 2pi/3', 2]) and grow(r[c, 'ось 1,3', 2]) and not grow(r[c, 'диагональ 1,3', 1])
def scan(mets, n=300):
    rng = np.random.default_rng(11); ok = True
    for nm, M, E, space in mets[:2]:
        v = []
        while len(v) < n:
            k = rng.uniform(-np.pi, np.pi, 2); i = len(v) % 3
            if i == 1: k[1] = k[0] * rng.choice([-1, 1]) + rng.normal() * .01
            if i == 2: k[rng.integers(2)] = rng.normal() * .01
            if np.hypot(*k) >= 1: v.append(gain(M, k, 2, 1e-11))
        print(f'scan: {nm}: {n} частот с |k| >= 1, две трети около линий, три уровня: медиана {np.median(v):.0f}, наибольшее {max(v):.0f}', flush=True); ok &= max(v) < 1e3
    return ok
class Spiral:
    """Плоское пространство в именах X = z exp(i c ln(|z|^2 + r0^2) / 2) на двух пространственных координатах, шаг 1."""
    def __init__(s, c, r0): s.c, s.r = c, r0
    def e(s, p):
        z = p[..., 1] + 1j * p[..., 2]; q = abs(z)**2 + s.r**2; w = np.exp(.5j * s.c * np.log(q)); fz = w * (1 + .5j * s.c * abs(z)**2 / q); fb = w * .5j * s.c * z**2 / q; a, b = fz + fb, 1j * (fz - fb)
        O = np.zeros(p.shape + (4,)); O[..., 0, 0] = O[..., 3, 3] = 1; O[..., 1, 1], O[..., 2, 1], O[..., 1, 2], O[..., 2, 2] = a.real, a.imag, b.real, b.imag; return O
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
def spiral(c=.05):
    out = []
    for n in (4, 8, 16, 32):
        t = np.linspace(0, 4 * n, 41); a = .7; x = np.zeros((82, 4)); x[:41, 1] = np.round(t); x[41:, 1], x[41:, 2] = np.round(t * np.cos(a)), np.round(t * np.sin(a)); out.append(max(abs(q).max() for q in site_rows(Spiral(c, n), x, 1., ETA)) * n**2)
    p = np.zeros((400, 4)); p[:, 1] = np.geomspace(1e-9, 1, 400); d, rot = [], []
    for r0 in (1e-2, 1e-4, 1e-8, 1e-16): e = Spiral(c, r0).e(p); d.append(abs(np.swapaxes(e, 1, 2) @ ETA @ e - ETA).max()); rot.append(c * .5 * np.log((1 + r0**2) / r0**2))
    print(f'spiral: c = {c}; r0 = 1e-2, 1e-4, 1e-8, 1e-16: отличие метрики от постоянной ' + ' '.join('%.3f' % v for v in d) + '; поворот рамки ' + ' '.join('%.2f' % v for v in rot)); print('   строки, делённые на h^2, в единицах 1/r0^2 при h = r0/4, r0/8, r0/16, r0/32: ' + ' '.join('%.1e' % v for v in out)); return max(d) < 1.2 * c and out[-1] < out[0] / 6


# Used by window.py and one_coord.py. Preserved from 268ee1a19.
class Flat:
    """Плоская запись, Phi = const, y = 0. Рамка в узле повёрнута в плоскости 12 на угол th."""
    bad = 1.
    def __init__(s, J): s.J, s.h = J, 2.**-J
    def th(s, p): return 0 * p[..., 0]
    def f(s, p): return 0 * p[..., 0]
    def e(s, p): t = s.th(p); E = np.zeros(p.shape + (4,)); E[..., 0, 0] = 1; E[..., 3, 3] = 1 + s.f(p); E[..., 1, 1] = E[..., 2, 2] = np.cos(t); E[..., 1, 2] = -np.sin(t); E[..., 2, 1] = np.sin(t); return E
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        d = np.eye(4)[np.broadcast_to(r, p.shape[:-1])] * s.h / 2; q = s.bad * 2 * np.tan((s.th(p - d) - s.th(p + d)) / 2); K = np.zeros(p.shape + (4,)); K[..., 1, 2] = -q; K[..., 2, 1] = q; return K
class Frames(Flat):
    """Узел получает угол на уровне j, где он впервые появился, и больше его не меняет. Слой |x_3| < w_j, размах h_j / sqrt(w_j)."""
    def th(s, p):
        i = np.rint(p / s.h).astype(np.int64); j = np.zeros(i.shape[:-1], int)
        for l in range(1, s.J + 1): j[(j == 0) & (i % 2**(s.J - l) == 0).all(-1)] = l          # первый уровень узла
        w = 2.**(-j / 2); return (j >= 4) * (abs(i[..., 3] * s.h) < w) * 2.**-j / w**.5 * np.sin(p @ np.array([129.898, 782.33, 377.19, 45.81]) * 97)


def size(F, x): return max(abs(v).max() for v in site_rows(F, x, F.h, ETA))


if __name__ == '__main__':
    rng = np.random.default_rng(1); mets = [(nm, Rows(E, sector(sp)), E, sp) for nm, E, sp in (('две пространственные, общая метрика', plane(-1.3, -.35, -.8), 1), ('время и пространство, общая метрика', frame(rng, 0), 0), ('две пространственные, единичная метрика', SP.copy(), 1))]
    k = np.array([.7, -1.9]); err = max(abs(M(k) - M.block(E, k)).max() for _, M, E, _ in mets); print(f'запись строк многочленом: наибольшая ошибка {err:.1e}')
    r = [err < 1e-7, formula(mets), table(mets), scan(mets), spiral()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
