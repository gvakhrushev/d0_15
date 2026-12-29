"""К SLICE_ENERGY_RU.md. Срез t = 0 волны Эйнштейна-Розена: e^{2 gam}dr^2 + r^2 dphi^2, внешней кривизны нет.
gauss: 2 pi - (dL/ds) = интеграл кривизны = интеграл энергии; area: энергия круга s <= R не больше 2(4 pi R^2 - A(2R))/R^2."""
import sys
import numpy as np
cum = lambda y, x: np.concatenate([[0], np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(x))])
def main():
    ok = True; print('eta, R/ширина: энергия по полю, по Гауссу-Бонне, граница по площади')
    for c in (.6, .3, .15):
        r = np.linspace(0, 400, 800001); pr = -c * r * (1 + r * r)**-1.5; G = cum(r * pr**2, r); s = cum(np.exp(G), r); L = 2 * np.pi * r; en = cum(np.exp(-2 * G) * pr**2 * L * np.exp(G), r); A = cum(L * np.exp(G), r)
        for R in (.5, 2., 20., 100.):
            e = np.interp(R, s, en); gb = 2 * np.pi * (1 - np.exp(-np.interp(R, s, G))); bd = 2 * (4 * np.pi * R**2 - np.interp(2 * R, s, A)) / R**2; print(f'   {G[-1]:.4f} {R:5.1f}: {e:.6f} {gb:.6f} {bd:.6f}'); ok &= abs(e - gb) < 1e-5 and e <= bd
    print('все ожидания выполнены:', bool(ok)); return ok
if __name__ == '__main__': sys.exit(0 if main() else 1)
