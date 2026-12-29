"""К WAVE_NAMES_RU.md. line: один блок дрожаний вдоль осей 0 и 1, согласованный на световой линии: среднее a растёт как sigma^2, метрика отличается на O(sigma);
wave: плоская волна в таких именах на явных строках: связь по строкам, невязка строк; exact: символьно, волна при дрожании вдоль осей 0 и 1 без множителя."""
import sys
import numpy as np, sympy as sp
V0, U0 = np.array([1., .62]), np.array([1., -.45]); C0 = .2137                               # линия x1 = C0 - x0 / .62
def bump(s): d = abs(s - 2 * np.round(s / 2)); return np.clip(d, 0, 1)**2 * (3 - 2 * np.clip(d, 0, 1))      # 0 на чётных s, то есть на местах предыдущего уровня
def block(sig, K, m0):
    """A(t): растяжение вдоль линии как функция x0; масштабы m0+1..m0+K, все одного знака Psi(t)."""
    th = sig / K
    def A(t):
        Psi = np.sin(2 * np.pi * 2.**m0 * t); L = 0
        for m in range(m0 + 1, m0 + K + 1): L = L + th * Psi * bump(t * 2.**m) * bump((C0 - t / .62) * 2.**m)
        return np.exp(L)
    return A
def line():
    ok = True; print('line: sigma, масштабов, (среднее a)(среднее 1/a) - 1, делённое на sigma^2, отличие метрики / sigma на расстояниях от линии')
    rg = np.random.default_rng(1)
    for sig, K in ((.4, 8), (.2, 8), (.1, 8), (.2, 16), (.2, 4)):
        A = block(sig, K, 2); t = rg.random(400000); a = A(t); g = a.mean() * (1 / a).mean() - 1; dev = []
        for d in (2.**-3, 2.**-5, 2.**-7, 2.**-9, 2.**-14):
            x0 = t[:100000]; x1 = C0 - x0 / .62 + d * rg.uniform(-1, 1, 100000); a0, a1 = A(x0), A((C0 - x1) * .62); r = np.log(a0 / a1); dev.append(abs(np.expm1(abs(r))).max() / sig)
        print(f'   {sig} {K:3d} {g:.6f} {g / sig**2:.4f}   ' + ' '.join(f'{v:.3f}' for v in dev)); ok &= .02 < g / sig**2 < .5 and max(dev) < 2.5
    return ok
def exact():
    """E1 зависит только от x1, E0 только от x0: вихрь D0(E1 b) - D1(E0 b) = E1 D0 b - E0 D1 b при любой функции b."""
    f = {}; S = lambda n, i, j: f.setdefault((n, i, j), sp.Symbol(f'{n}_{i}_{j}'.replace('-', 'm'))); b = lambda i, j: S('b', i, j); E1 = lambda j: S('E1', 0, j); E0 = lambda i: S('E0', i, 0)
    d = (E1(0) * b(1, 0) - E1(0) * b(-1, 0)) - (E0(0) * b(0, 1) - E0(0) * b(0, -1)) - (E1(0) * (b(1, 0) - b(-1, 0)) - E0(0) * (b(0, 1) - b(0, -1))); print('exact: остаток', sp.expand(d)); return sp.expand(d) == 0
def wave():
    """beta = B(v), v = p-компонента zeta = Z0(x0) + Z1(x1), E = (Z0', Z1'); x = D beta в рамке. Строка для f: сумма разностей x. Волна из N слабых гармоник, дрожание theta на масштабе шага."""
    print('wave: шаг, размах дрожания theta, амплитуда eps гармоник, составляющая x вдоль u, делённая на X; невязка строки связи в единицах 1'); ok = True; out = []
    for th, ep in ((.04, .1), (.02, .1), (.01, .1), (.01, .05)):
        h = 2.**-10; n = np.arange(0, 1025); w = 2 * np.pi * 2.**9 * (1 / 3.); xs = n * h; J = lambda x: 1 + th * np.cos(w * x); Z = lambda x: x + th * np.sin(w * x) / w
        v = V0[0] * Z(xs)[:, None] + V0[1] * Z(xs)[None, :]; B = v + ep * sum(np.cos(2 * np.pi * 2.**i * v) / (2 * np.pi * 2.**i) for i in range(1, 10)); D0 = (B[2:, 1:-1] - B[:-2, 1:-1]) / (2 * h); D1 = (B[1:-1, 2:] - B[1:-1, :-2]) / (2 * h)
        e = np.zeros(D0.shape + (2, 2)); e[..., 0, 0] = V0[0] * J(xs)[1:-1, None]; e[..., 0, 1] = V0[1] * J(xs)[None, 1:-1]; e[..., 1, 0] = U0[0] / J(xs)[1:-1, None]; e[..., 1, 1] = U0[1] / J(xs)[None, 1:-1]
        dt = e[..., 0, 0] * e[..., 1, 1] - e[..., 0, 1] * e[..., 1, 0]; xv = (D0 * e[..., 1, 1] - D1 * e[..., 1, 0]) / dt; xu = (D1 * e[..., 0, 0] - D0 * e[..., 0, 1]) / dt; X = abs(xv).max(); out.append(abs(xu).max() / X)
        print(f'   {h:.6f} {th} {ep}: {out[-1]:.5f}, X = {X:.3f}, отношение к theta + eps {out[-1] / (th + ep):.4f}'); ok &= out[-1] < th + ep
    return ok
if __name__ == '__main__': r = [line(), exact(), wave()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
