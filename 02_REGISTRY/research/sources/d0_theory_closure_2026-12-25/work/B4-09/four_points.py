"""К FOUR_POINTS_RU.md. rate: плоские имена T = L(k log|x|)x, поле u(T) гладкое, буквы испорчены на h^{1+th}: наибольшая ошибка производной, найденной по узлам;
bumps: выбросы высоты h_i в новых узлах уровня i, квадрат разностей на уровне j при нулевой почти всюду производной предела; pot: int |k|^2 <= масса * наибольший потенциал для dbar k = f."""
import sys
import numpy as np
rg = np.random.default_rng(3)
def T(x, k):
    s = k * np.log(np.hypot(x[0], x[1]) + 1e-300); c, h = np.cosh(s), np.sinh(s); return np.array([c * x[0] + h * x[1], h * x[0] + c * x[1]])
u = lambda t: np.sin(t[0] + .3) + np.cos(2 * t[1] - t[0]); du = lambda t: np.array([np.cos(t[0] + .3) + np.sin(2 * t[1] - t[0]), -2 * np.sin(2 * t[1] - t[0])])
def rate():
    ok = True; th = .5; print('rate: k: h, наибольшее A, наибольшая ошибка производной без порчи букв и с порчей h^1.5')
    for k in (.05, .1):
        prev = None
        for j in (6, 10, 14, 18):
            h = 2.**-j; g = (np.arange(-40, 41) + .5) * h; x = np.array(np.meshgrid(g, g, indexing='ij')); E = [np.array([h, 0])[:, None, None], np.array([0, h])[:, None, None]]
            noise = rg.uniform(-1, 1, (4,) + x.shape[1:]) * h**(1 + th); J = np.array([(T(x + e, k) - T(x - e, k)) / (2 * h) for e in E]); A = abs(J).max() * max(1, 1 / abs(np.linalg.det(np.moveaxis(J, (0, 1), (2, 3)))).min()); er = []
            for q in (0, 1):
                d = np.array([(u(T(x + e, k)) - u(T(x - e, k)) + q * (noise[2 * r] - noise[2 * r + 1])) / (2 * h) for r, e in enumerate(E)]); X = np.linalg.solve(np.moveaxis(J, (0, 1), (2, 3)), np.moveaxis(d, 0, 2)[..., None])[..., 0]; er.append(abs(np.moveaxis(X, 2, 0) - du(T(x, k))).max())
            print(f'   {k}: 2^-{j} {A:.2f} {er[0]:.2e} {er[1]:.2e}'); ok &= prev is None or er[1] < prev; prev = er[1]
        ok &= prev < .02
    return ok
def bumps():
    out = []
    for j in (4, 5, 6):
        n = 2**j; v = np.zeros((n,) * 3); ix = np.indices(v.shape)
        for i in range(1, j + 1): m = (ix % 2**(j - i) == 0).all(0) & ~(ix % 2**(j - i + 1) == 0).all(0); v[m] = 2.**-i
        out.append(sum(np.mean(((np.roll(v, -1, a) - np.roll(v, 1, a)) * n / 2)**2) for a in range(3)))
    print('bumps: средний квадрат разностей на уровнях 4, 5, 6:', ' '.join(f'{q:.4f}' for q in out)); return min(out) > .05 and max(out) < 10
def pot():
    ok = True; print('pot: масса m, радиус s: int |k|^2, m * наибольший потенциал')
    for m, s in ((.1, 1e-2), (.1, 1e-6), (.01, 1e-6)):
        r = np.exp(np.linspace(np.log(s * 1e-4), 0, 200001)); M = m * np.minimum(r / s, 1)**2; k2 = np.sum(((M / r / np.pi)**2 * 2 * np.pi * r)[1:] * np.diff(r)); G = 4 / (2 * np.pi) * np.sum((M / r)[1:] * np.diff(r)); print(f'   {m} {s:.0e}: {k2:.3e} {m * G:.3e}'); ok &= k2 <= m * G * (1 + 1e-3)
    return ok
if __name__ == '__main__': r = [rate(), bumps(), pot()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
