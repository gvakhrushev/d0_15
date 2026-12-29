"""К GOOD_NAMES_RU.md. conformal: срез t = 0 волны Эйнштейна-Розена в равноугольных именах, отклонение gamma и средние e^{+-4 gamma};
lapse: Delta N = rho N, N = 1 на краю, масса rho равна eta и собрана в круге s: 0 <= -log N <= G rho и среднее N^-4 ограничено при s -> 0."""
import sys
import numpy as np
cum = lambda y, x: np.concatenate([[0], np.cumsum((y[1:] + y[:-1]) / 2 * np.diff(x))])
def conformal():
    print('conformal: eta, ширина волны: размах gamma, средние e^{4 gamma}, e^{-4 gamma}'); ok = True
    for c in (.6, .3):
        for lam in (1e-1, 1e-3, 1e-5):
            q = np.linspace(np.log(1e-9), 0, 400001); r = np.exp(q); y = r / lam; G = cum(c * c * y**4 / (1 + y * y)**3, q); lR = cum(np.exp(G), q); lR -= lR[-1]; gm = q - lR; R = np.exp(lR); w = 2 * R**2 * np.gradient(lR, q); m = [np.sum((w * f)[1:] * np.diff(q)) for f in (np.exp(4 * gm), np.exp(-4 * gm))]; print(f'   {G[-1]:.4f} {lam:.0e}: {np.ptp(gm):.3f} {m[0]:.4f} {m[1]:.4f}'); ok &= max(m) < 1.5
    return ok
def lapse():
    print('lapse: eta, s: N в середине, Gрho в середине, среднее N^-4'); ok = True
    for eta in (.5, .1):
        for s in (1e-1, 1e-3, 1e-6):
            q = np.linspace(np.log(s * 1e-3), 0, 60001); h = q[1] - q[0]; r = np.exp(q); rho = 2 * eta / (2 * np.pi * s * s) * np.exp(-(r / s)**2); a = rho * r * r; N, d = 1., a[0] / 2; out = [1.]
            for i in range(len(q) - 1): k = d + h / 2 * a[i] * N; N1 = N + h * k; d = k + h / 2 * a[i + 1] * N1; N = N1; out.append(N)
            N = np.array(out) / out[-1]; Gr = cum(cum(a, q) + a[0] / 2, q); Gr = Gr[-1] - Gr; w = -np.log(N); m = np.sum((2 * r**2 * N**-4.)[1:] * h); print(f'   {eta} {s:.0e}: {N[0]:.4f} {Gr[0]:.4f} {m:.4f}'); ok &= (w > -1e-12).all() and (w <= Gr + 1e-6).all() and m < 2
    return ok
if __name__ == '__main__': r = [conformal(), lapse()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
