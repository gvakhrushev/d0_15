"""К POWER_RATE_RU.md. Точно плоская запись: репер e_r = E_r f_r(x_r), K = 0, y = 0, Phi = 0. f непрерывна, но не Гёльдера: f = 1 + 0,2 sum cos(2^n x) / (n + 1)^2.
Печатаются все строки одного места (наибольшая по местам) и наибольшая разность буквы за шаг в сравнении со степенями шага."""
import sys
import numpy as np
from rows import site_rows
from review_b9 import ETA
G = np.random.default_rng(8); E0 = np.eye(4); E0[:3, :3] += .15 * G.normal(size=(3, 3)); N = 60
def f(x, r): n = np.arange(N); return 1 + .2 * (np.cos(2. ** n * x[..., None] + r) / (n + 1.)**2).sum(-1)
class Axes:
    cross = 0.
    def e(s, p): F = np.stack([f(p[..., r] + s.cross * p[..., (r + 1) % 3], r) if r < 3 else 1 + 0 * p[..., 0] for r in range(4)], -1); return E0 * F[..., None, :]
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
    def phi(s, p, a): return np.zeros(p.shape[:-1])
    def y(s, p, a): return np.zeros(p.shape[:-1] + (4,))
def main():
    ok = True; x0 = G.uniform(0, 1, (6, 4)); osc = []
    for j in (4, 12, 20, 28, 36):
        h = 2.**-j; x = np.round(x0 / h) * h
        class Step(Axes):                                                # шаг 1 в номерах мест, буквы читаются в x h
            def e(s, p): return Axes.e(s, p * h)
        S = Step(); R = max(abs(v).max() for v in site_rows(S, x / h, 1., ETA)); S.cross = 1.; Rc = max(abs(v).max() for v in site_rows(S, x / h, 1., ETA))
        t = np.arange(4000) * h; d = abs(np.diff(f(t, 0.))).max(); osc.append(d); print(f'шаг 2^-{j}: наибольшая строка, имена вдоль осей {R:.1e}, скрещённые {Rc:.1e}; разность буквы {d:.4f}, разность / h^0,1 {d / h**.1:.3f}, / h^0,5 {d / h**.5:.2f}'); ok &= R < 1e-13
    q = np.log(np.array(osc[:-1]) / osc[1:]) / np.log(256); print('местный показатель разности:', np.round(q, 3)); ok &= q[-1] < .1 and (np.diff(q) < 0).all()
    print('все ожидания выполнены:', bool(ok)); return ok
if __name__ == '__main__': sys.exit(0 if main() else 1)
