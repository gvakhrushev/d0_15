"""К TIME_THEOREM_RU.md. area: на записи WAVE_NAMES среднее a вдоль световой линии растёт, среднее a^2 по площади нет;
square: действие нечётной части через имена и beta равно постоянной минус 8 sum vol |s|^2 при любом размахе дрожания; loops: v определено на подрешётке точно."""
import sys
import numpy as np
rg = np.random.default_rng(4)
def area():
    """Модель: на расстоянии d от линии действуют только блоки масштабов крупнее d. Блок: K масштабов, log a меняется на +-sg и сдвиг, сохраняющий среднее 1/a."""
    print('area: блоков, среднее a вдоль линии, среднее a^2 по полосе ширины 1 около линии'); sg = .5; K = 3; c = np.cosh(sg); out = []
    for nb in (2, 6, 12, 24, 48):
        up = c**2 * np.cosh(2 * sg); tot = sum(2.**(-K * b) * (1 - 2.**-K) * up**(b + 1) for b in range(nb)) + 2.**(-K * nb) * up**nb; out.append((c**(2 * nb), tot)); print(f'   {nb:3d} {out[-1][0]:.3e} {out[-1][1]:.4f}')
    return out[-1][0] > 1e4 and abs(out[-1][1] / out[2][1] - 1) < .01
S = lambda q, r, d: np.roll(q, -d, r); D = lambda q, r: (S(q, r, 1) - S(q, r, -1)) / 2; g = np.array([1., -1])
def square():
    """E = E0 + D zeta, beta = B.x + psi на торе (фон добавлен точно). C = D0(E1 beta) - D1(E0 beta), s = C/vol - c0."""
    ok = True; n = 15; E0 = np.array([[1., .62], [.8, -.35]]); b = np.array([.7, -.4]); B = b @ E0; v0 = np.linalg.det(E0); c0 = np.array([-b[1], b[0]]); X = np.stack(np.meshgrid(*[np.arange(n) - n // 2] * 2, indexing='ij'), -1); m = np.zeros((n, n)); m[3:-3, 3:-3] = 1; G = np.array([-1., 1.])
    for t in (.01, .1, .3):
        z = t * rg.normal(size=(n, n, 2)) * m[..., None]; psi = t * rg.normal(size=(n, n)) * m; E = E0 + np.stack([D(z, 0), D(z, 1)], -1); be = X @ B + psi; vol = np.linalg.det(E); I = (slice(1, -1),) * 2
        C = (D(E[..., 1] * be[..., None], 0) - D(E[..., 0] * be[..., None], 1))[I]; vl = vol[I]; s = C / vl[..., None] - c0; full = (vl * ((C / vl[..., None])**2 @ G)).sum(); sq = (vl * (s**2 @ G)).sum(); cst = v0 * vl.size * (c0**2 @ G)
        print(f'square: размах {t}: сумма vol|C/vol|^2 = {full:.6f}, постоянная + сумма vol|s|^2 = {cst + sq:.6f}, разность {full - cst - sq:.0e}; сумма vol минус фон {vl.sum() - v0 * vl.size:.0e}'); ok &= abs(full - cst - sq) < 1e-10 and sq != 0
    return ok
def loops():
    """Двойные шаги: v(s + r) - v(s - r) = 2 E_r(s). Обход вокруг места s равен центральному вихрю, поэтому при E = D zeta v есть сама zeta на каждой подрешётке."""
    z = rg.normal(size=(12, 12)); E = [D(z, 0), D(z, 1)]; r = S(E[1], 0, 1) - S(E[1], 0, -1) - S(E[0], 1, 1) + S(E[0], 1, -1); print(f'loops: наибольший обход {abs(r).max():.0e}'); return abs(r).max() < 1e-13
if __name__ == '__main__': r = [area(), square(), loops()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
