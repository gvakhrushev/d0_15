"""Кривая запись в грубых именах: X = x + zeta F(x0 + x1), F' = f негладкая. Складываем строку репера с пробной формой и сравниваем с гладкими именами."""
import sys
import numpy as np
from rows import site_rows
N = 4; eta = np.diag([1., -1, -1, -1]); ks = 2.**np.arange(0, 16); al = float(sys.argv[1]) if len(sys.argv) > 1 else .7
rng = np.random.default_rng(3); ph = rng.uniform(0, 6.28, 16); a = .12 * ks**-al; w = 2 * np.pi * ks
f = lambda s: (a * np.sin(w * s[..., None] + ph)).sum(-1); F = lambda s: (-a / w * np.cos(w * s[..., None] + ph)).sum(-1)
zeta = np.array([.7, -.4, .5, .3]); l = np.array([1., 1, 0, 0]); M = rng.normal(size=(N, N))
class Rec:
    """Репер diag(1, t^p1, t^p2, t^p3), t = 1.5 + X0; rough = 0 или 1."""
    def __init__(s, h, p, rough): s.h, s.p, s.r = h, np.array(p), rough
    def X(s, x): return x + s.r * zeta * F(x @ l)[..., None]
    def dX(s, x): return np.eye(N) + s.r * f(x @ l)[..., None, None] * np.outer(zeta, l)
    def e(s, x):
        t = 1.5 + s.X(x)[..., 0]; E = np.zeros(x.shape + (N,)); E[..., 0, 0] = 1
        for i in (1, 2, 3): E[..., i, i] = t**s.p[i - 1]
        return E @ s.dX(x)
    def K(s, x, r, a):
        t = 1.5 + s.X(x)[..., 0]; r = np.broadcast_to(r, x.shape[:-1]); d = np.take_along_axis(s.dX(x), r[..., None, None] * np.ones(x.shape + (1,), int), -1)[..., 0]
        W = np.zeros(x.shape + (N,))
        for i in (1, 2, 3): v = s.p[i - 1] * t**(s.p[i - 1] - 1) * d[..., i]; W[..., i, 0] = v; W[..., 0, i] = v
        return s.h * W
    def phi(s, x, a): return 0 * x[..., 0]
    def y(s, x, a): return 0 * x
def run(n, p, rough):
    h = 1 / n; g = (np.arange(n) + .5) * h - .5; A, B = np.meshgrid(g, g, indexing='ij'); x = np.stack([A.ravel(), B.ravel(), 0 * A.ravel(), 0 * A.ravel()], -1)
    R = Rec(h, p, rough); Z = R.X(x); q = 1 - ((Z[:, 0]**2 + Z[:, 1]**2) / .16); bump = np.where(q > 0, np.maximum(q, 0)**4, 0); psi = bump[:, None, None] * (M @ R.dX(x))
    ge, gK, _, _ = site_rows(R, x, h, eta); De = (R.e(x + h * np.eye(N)[0]) - R.e(x - h * np.eye(N)[0])) / (2 * h); D2 = R.e(x + h * np.eye(N)[0]) + R.e(x - h * np.eye(N)[0]) - 2 * R.e(x)
    return (ge * psi).sum() * h * h, (De**2).sum((1, 2)).mean(), np.sqrt(((D2**2).sum((1, 2)) * (De**2).sum((1, 2))).mean()), abs(ge[bump > 0]).max()
for name, p in (('пустое пространство (Казнер)', (-1/3, 2/3, 2/3)), ('с веществом, p = (0.3, 0.5, 0.1)', (.3, .5, .1))):
    print(name)
    for n in (8, 16, 32, 64):
        u, v = run(n, p, 0), run(n, p, 1)
        print(f'  1/h {n:3d}  сумма: гладкие {u[0]:9.5f}  грубые {v[0]:9.5f} | кв. разностей {u[1]:6.2f} {v[1]:9.2f} | условие (К) {v[2]:.3f} | наиб. строка {u[3]:.3f} {v[3]:.2f}')
