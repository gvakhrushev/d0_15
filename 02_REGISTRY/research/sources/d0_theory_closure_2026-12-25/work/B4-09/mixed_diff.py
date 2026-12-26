"""К NO_DUST_RU.md. leibniz: C(E beta) - (E1 D0 beta - E0 D1 beta) выражается только через смешанные разности имён, точно, для любых Z и beta;
axes: для Z = f(x0) + g(x1) остаток нуль; bad: модель оценки с плохими линиями."""
import sys
import numpy as np
rg = np.random.default_rng(6); S = lambda q, r, d: np.roll(q, -d, r); D = lambda q, r: (S(q, r, 1) - S(q, r, -1)) / 2; L = lambda q, r: S(q, r, 1) + S(q, r, -1) - 2 * q
def rest(Z, be): E0, E1 = D(Z, 0), D(Z, 1); return D(E1 * be, 0) - D(E0 * be, 1) - (E1 * D(be, 0) - E0 * D(be, 1))
def leibniz():
    Z, be = rg.normal(size=(2, 14, 14)); f = L(D(Z, 1), 0) * D(be, 0) / 2 - L(D(Z, 0), 1) * D(be, 1) / 2 + D(D(Z, 0), 1) * (L(be, 0) - L(be, 1)) / 2; r = rest(Z, be); print(f'leibniz: остаток {abs(r).max():.2f}, отличие от формулы {abs(r - f).max():.0e}'); return abs(r - f).max() < 1e-13 and abs(r).max() > .1
def axes():
    Z = rg.normal(size=(14, 1)) + rg.normal(size=(1, 14)); r = rest(Z, rg.normal(size=(14, 14))); print(f'axes: остаток {abs(r).max():.0e}'); return abs(r).max() < 1e-13
def bad():
    """a^4 с тяжёлым хвостом по v, g(v)^2 собрано там же; min(1, t^2 a^4 g^2) по линиям: предел нуль, без границы на линиях нет."""
    n = 10**6; v = (np.arange(n) + .5) / n; A = v**-.75; g2 = v**-.75; out = []
    for t in (1e-1, 1e-2, 1e-3, 1e-4): out.append((np.mean(np.minimum(1, t**2 * A * g2)), t**2 * np.mean(A * g2))); print(f'bad: t = {t:.0e}: с границей на линиях {out[-1][0]:.2e}, без неё на этой сетке {out[-1][1]:.2e}')
    return out[-1][0] < 1e-3
if __name__ == '__main__': r = [leibniz(), axes(), bad()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
