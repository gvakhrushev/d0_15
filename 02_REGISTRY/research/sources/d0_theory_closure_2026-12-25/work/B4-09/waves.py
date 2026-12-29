"""К WAVES_RU.md. exact: точные равенства строк для длинных волн; bound: оценка связи и y с добавками M0, M1 для любой сигнатуры;
dust: предел точных плоских волн; nut: формула для трёх пространственных координат на точном решении с кручением."""
import sys
import numpy as np, sympy as sp
from closed import closed
def exact():
    k0, k1, a, b, d, z0, z1, th = sp.symbols('k0 k1 G00 G01 G11 zeta0 zeta1 theta', real=True); G = [[a, b], [b, d]]; M = sp.Matrix(closed(G, (k0, k1), sp))
    s = [sp.sin(k0), sp.sin(k1)]; C = [sp.cos(k0 / 2)**2, sp.cos(k1 / 2)**2]; Z = [z0, z1]
    v = sp.zeros(15, 1)
    for n in (0, 1):
        for r in (0, 1): v[2 * n + r] = Z[n] * s[r]
    R = M * v; want = [0] * 6 + [None] * 0; ok = all(sp.simplify(R[i]) == 0 for i in range(7, 13))
    for q in (0, 1): ok &= sp.simplify(R[13 + q] - sp.I * (1 if q == 0 else -1) * s[0] * s[1] * (C[0] - C[1]) * Z[1 - q] / 4) == 0
    w = sp.zeros(15, 1); Gi = sp.Matrix(G); rot = sp.Matrix([[-b, -d], [a, b]])                     # G*rot кососимметрична: поворот рамки, делённый на корень det
    for n in (0, 1):
        for r in (0, 1): w[2 * n + r] = rot[n, r]
    x = sp.zeros(15, 1); x[7] = 2 * sp.I * sp.sin(k0 / 2); x[8] = 2 * sp.I * sp.sin(k1 / 2); dif = sp.lambdify((k0, k1, a, b, d), M * (w - x)); rg = np.random.default_rng(1)
    ok2 = max(abs(np.array(dif(*rg.uniform(-3, 3, 5)), complex)).max() for _ in range(50)) < 1e-12
    A = lambda q: [M[9 + q, j] - M[11 + q, j] for j in range(15)]; ok3 = all(sp.simplify(A(q)[j]) == 0 for q in (0, 1) for j in (0, 1, 2, 3, 6, 7, 8, 13, 14))
    print('exact: смена имён входит только в строки y с множителем s0 s1 (C0 - C1):', ok, '; поворот рамки не виден ни одной строке (50 случайных точек):', ok2, '; разность строк связи даёт x2 + x3 через h3 - h2:', ok3); return ok and ok2 and ok3
def bound():
    good = True
    for nm, G in (('пространство', [[1.3, .35], [.35, .8]]), ('время 1', [[1.1, .3], [.3, -.9]]), ('время 2', [[.2, 1.], [1., -.3]]), ('время 3', [[1., 0], [0, -1.]])):
        G = np.array(G); out = []; dead = 0; gi = np.linalg.inv(G); D = np.sqrt(complex(gi[0, 1]**2 - gi[0, 0] * gi[1, 1])); light = [np.arctan2(-gi[0, 0], gi[0, 1] + e * D.real) for e in (1, -1)] if abs(D.imag) < 1e-12 else []
        for n in (1, 2, 4, 6):
            r = []
            for t in list(np.linspace(0, np.pi, 61)) + light + [x + 1e-3 for x in light]:
                k = 1.3 / 2**n * np.array([np.cos(t), np.sin(t)]); s = np.sin(k); C = np.cos(k / 2)**2; m = np.linalg.norm(k); W = np.r_[np.full(7, 1 / m), np.ones(8)]; X = np.zeros((6, 15), complex); v = C[0] - C[1]
                X[0, [0, 2]] = v * s[1] * G[0]; X[1, [1, 3]] = v * s[0] * G[1]; X[2:5, 4:7] = m * np.eye(3); X[5, 7:9] = 2 * m * np.array([-np.sin(k[1] / 2), np.sin(k[0] / 2)])
                A = np.vstack([closed(G, k)[7:], X]) * W; O = np.zeros((6, 15)); O[:, 9:] = np.eye(6); U, S, V = np.linalg.svd(A); q = sum(S > 1e-9)
                dead = max(dead, np.linalg.norm(O @ V[q:].conj().T, 2)); r.append(np.linalg.norm(O @ V[:q].conj().T / S[:q], 2))
            out.append(max(r))
        print(f'bound, {nm}: наибольшее отношение при |k| = 0,65; 0,33; 0,08; 0,02:', ' '.join('%.1f' % v for v in out), f'; на ядре {dead:.0e}'); good &= max(out) < 200 and dead < 1e-4
    return good
def dust():
    a = 1.; r = []
    for N in (20, 80, 320):
        n = 40 * N; u = np.linspace(0, 1, n + 1); h = 1 / n; Q = lambda t: a * a * np.cos(N * t)**2; y = np.array([1., 0.])
        for t in u[:-1]:
            f = lambda t, y: np.array([y[1], -Q(t) * y[0]]); q1 = f(t, y); q2 = f(t + h / 2, y + h / 2 * q1); q3 = f(t + h / 2, y + h / 2 * q2); q4 = f(t + h, y + h * q3); y = y + h / 6 * (q1 + 2 * q2 + 2 * q3 + q4)
        r.append(y[0])
    lim = np.cos(a / np.sqrt(2)); print('dust: L(1) при N = 20, 80, 320:', ' '.join('%.5f' % v for v in r), f'; предел с источником {lim:.5f}, пустое пространство 1'); return abs(r[-1] - lim) < 3e-3
def ricci(g, x):
    n = len(x); gi = g.inv(); Ga = [[[sum(gi[i, l] * (sp.diff(g[l, j], x[k]) + sp.diff(g[l, k], x[j]) - sp.diff(g[j, k], x[l])) for l in range(n)) / 2 for k in range(n)] for j in range(n)] for i in range(n)]
    return sp.Matrix(n, n, lambda j, k: sum(sp.diff(Ga[i][j][k], x[i]) - sp.diff(Ga[i][j][i], x[k]) + sum(Ga[i][i][l] * Ga[l][j][k] - Ga[i][k][l] * Ga[l][j][i] for l in range(n)) for i in range(n)))
def nut():
    t, r, th, p = sp.symbols('t r theta phi', positive=True); m, l = sp.Rational(1, 3), sp.Rational(1, 2); D = r**2 - 2 * m * r - l**2; f = D / (r**2 + l**2); A = -2 * l * sp.cos(th)
    pt = {r: sp.Rational(5, 2), th: sp.Rational(9, 10)}; q = sp.diag(1, D, D * sp.sin(th)**2); g = sp.zeros(4); g[0, 0] = -f; g[0, 3] = g[3, 0] = -f * A; g[3, 3] = -f * A**2 + q[2, 2] / f; g[1, 1] = 1 / f; g[2, 2] = D / f
    v = max(abs(sp.N(e.subs(pt))) for e in ricci(g, (t, r, th, p))); dt = f**2 * sp.diff(A, th) / (D * sp.sin(th))    # d tau = f^2 * dA в метрике q
    T = sp.diag(sp.diff(f, r)**2 / (2 * f**2) + dt**2 / (2 * f**2), 0, 0); w = max(abs(sp.N(e.subs(pt))) for e in ricci(q, (r, th, p)) - T); c = sp.N(ricci(q, (r, th, p))[0, 0].subs(pt))
    print(f'nut: Риччи четырёх координат {float(v):.0e}; Ric(q) минус (df^2 + d tau^2)/(2 f^2): {float(w):.0e}, сама Ric(q) {float(c):.3f}'); return v < 1e-10 and w < 1e-10 and c > 1e-3
if __name__ == '__main__':
    r = [exact(), bound(), dust(), nut()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
