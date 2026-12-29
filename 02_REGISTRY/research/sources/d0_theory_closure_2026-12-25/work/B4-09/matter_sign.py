"""К REDUCED_RU.md. Вещество на петлях. speed: множитель phi у пробной формы, линейные члены с x и y дают одну комбинацию x2 + x3 + y/2;
wave: длинная волна на строках связи и y: скорость ln(e2 e3) равна -(x2 + x3 + y/2) вдоль l, y = 4 dPhi; square: разложение знака."""
import sys
import numpy as np, sympy as sp
from exact_sign import *
def speed():
    L, *_ = maps(1e-4, 0., 1.); e = pack(0 * O2, 0); f = rg.normal(size=sh); x = rg.normal(size=sh + (2, 2)); y = 0 * Oy; y[..., :2] = rg.normal(size=sh + (2,)); xp = x @ (LN @ eta)[:2]; yp = y @ (LN @ eta)
    def T(t, a, b):
        K = conn(a * t * x, 0 * O2); r = rows(e, K, b * t * y, OP); g = (f.reshape(-1, 1, 1) * r[0] * (N @ e).reshape(-1, 4, 4)).sum(); k = np.c_[r[1][0].reshape(-1, 64), r[3][0]] @ L; return g - (f.reshape(-1, 1) * k * np.c_[(eta @ K).reshape(-1, 64) / 2, (b * t * y).reshape(-1, 4)]).sum()
    lin = lambda a, b: (T(1e-4, a, b) - T(-1e-4, a, b)) / 2e-4; up = (LN @ eta)[:2] @ E[:2, :2]; u = np.array([up[1], -up[0]]); D = lambda q, r: (np.roll(q, -1, r) - np.roll(q, 1, r)) / 2; A = lambda q, r: (np.roll(q, -1, r) + np.roll(q, 1, r)) / 2
    X_ = sum(u[r] * (D(f, r) * (xp[..., 0] + xp[..., 1])).sum() for r in (0, 1)); Y = sum(u[r] * (D((f + A(f, 1 - r)) / 2, r) * yp).sum() for r in (0, 1)); a, b = lin(1, 0) / X_, lin(0, 1) / Y
    print(f'speed: коэффициент при x2 + x3: {a:.6f}, при y (среднее поперёк): {b:.6f}, отношение {b / a:.6f}'); return abs(b / a - .5) < 1e-5
def square():
    x2, x3, y = sp.symbols('x2 x3 y'); z = x2 + x3 + y / 2; r = sp.expand(-x2 * x3 - y * (x2 + x3) / 2 - ((x2 - x3)**2 / 4 + sp.Rational(3, 16) * y**2 - z * y / 4 - z**2 / 4)); print('square: остаток', r); return r == 0
if __name__ == '__main__': ok = [speed(), square()]; print('все ожидания выполнены:', all(ok)); sys.exit(0 if all(ok) else 1)
