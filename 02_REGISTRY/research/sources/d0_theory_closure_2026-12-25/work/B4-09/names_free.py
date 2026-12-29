"""Что в строках записи зависит от имён мест. Периодическая сетка 5^4, случайные поля, строки сняты с петель rows.py."""
import sys, itertools
import numpy as np
from rows import site_rows
n, N = 5, 4; rng = np.random.default_rng(7); eta = np.diag([1., -1, -1, -1]); ei = np.linalg.inv(eta)
X = np.array(list(itertools.product(range(n), repeat=N)), float); sh = (n,) * N

class Field:
    """h = 1, поля заданы в узлах; K[r] стоит на ребре x -> x + r."""
    def __init__(s, e, K, y): s.E, s.K_, s.Y = e, K, y
    def ix(s, p): return tuple(np.moveaxis(np.rint(p).astype(int) % n, -1, 0))
    def e(s, p): return s.E[s.ix(p)]
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); q = p - .5 * np.eye(N)[r]; return s.K_[s.ix(q) + (r,)]
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return s.Y[s.ix(p)]

def D(f, r): return (np.roll(f, -1, r) - np.roll(f, 1, r)) / 2          # центральная разность
def grad(xi): return np.stack([D(xi, r) for r in range(N)], -1)
def curl(e): return np.stack([np.stack([D(e[..., t], r) - D(e[..., r], t) for t in range(N)], -1) for r in range(N)], -1)
def skew(shape): A = rng.normal(size=shape + (N, N)); return ei @ (A - A.swapaxes(-1, -2))
def weak_e(e, K, y, psi): return (site_rows(Field(e, K, y), X, 1., eta)[0] * psi).sum()   # строка репера, сложенная с постоянной psi
def lin(e, K, y, psi, t=1e-3):                                              # часть, линейная по полю, нечётная разность с уточнением
    g = lambda s: (weak_e(e, s * K, s * y, psi) - weak_e(e, -s * K, -s * y, psi)) / (2 * s)
    return (4 * g(t / 2) - g(t)) / 3
E0 = np.eye(N) + .1 * rng.normal(size=(N, N)); K = .3 * skew(sh + (N,)); Y = .3 * rng.normal(size=sh + (N,)); O, o = 0 * K, 0 * Y
psi = rng.normal(size=(N, N)); e = E0 + .05 * rng.normal(size=sh + (N, N)); z = rng.normal(size=(N, N))
xi = .05 * rng.normal(size=sh); f = .05 * rng.normal(size=(40, n)); axes = [a for a in itertools.product((-1, 0, 1), repeat=N) if any(a) and next(v for v in a if v) > 0]
V = z[:, 0][:, None] * grad(xi)[..., None, :]                               # общая смена имён, один вектор
V2 = sum(z[:, i][:, None] * grad(.05 * rng.normal(size=sh))[..., None, :] for i in range(4))   # четыре вектора сразу
P = X.reshape(sh + (N,)).astype(int); J = sum(z[:, 0][:, None] * (f[i][(P @ np.array(l)) % n][..., None] * np.array(l))[..., None, :] for i, l in enumerate(axes))
R = .05 * rng.normal(size=V.shape); R *= np.linalg.norm(V) / np.linalg.norm(R)
ok = True
def show(name, v, small):
    global ok; good = (abs(v) < 1e-7) if small else (abs(v) > 1e-4); ok &= good; print(f'{name:66s} {v:10.2e} {"" if good else "НЕ ТО"}')
print('осей', len(axes), ' вихрь V', f'{abs(curl(V)).max():.1e}', ' V2', f'{abs(curl(V2)).max():.1e}', ' J', f'{abs(curl(J)).max():.1e}')
b = lin(e, K, o, psi); c = lin(e, O, Y, psi)
print('часть строки репера, линейная по связи:', f'{b:.4f}', ' по y:', f'{c:.4f}')
show('связь: добавлена смена имён, один вектор', lin(e + V, K, o, psi) - b, True)
show('связь: добавлена смена имён, четыре вектора', lin(e + V2, K, o, psi) - b, True)
show('связь: добавлено дрожание вдоль 40 осей', lin(e + J, K, o, psi) - b, True)
show('связь: добавка с вихрем той же величины', lin(e + R, K, o, psi) - b, False)
show('y: дрожание вдоль 40 осей на постоянном репере', lin(E0 + J, O, Y, psi) - lin(E0 + 0 * e, O, Y, psi), True)
show('y: общая смена имён на постоянном репере', lin(E0 + V, O, Y, psi) - lin(E0 + 0 * e, O, Y, psi), False)
gK = lambda e: site_rows(Field(e, O, o), X, 1., eta)[1]
print('строка связи при K = y = 0, наибольшая')
show('  один вектор, общая смена имён', abs(gK(E0 + V)).max(), True)
show('  четыре вектора', abs(gK(E0 + V2)).max(), False)
m = [abs(gK(E0 + t * V2)).max() / t for t in (1, .1, .01)]; print('  она же, делённая на размах, при размахе 1, 0.1, 0.01:', *(f'{v:.1e}' for v in m)); ok &= m[2] < m[0] / 50
print('все ожидания выполнены:', ok)
