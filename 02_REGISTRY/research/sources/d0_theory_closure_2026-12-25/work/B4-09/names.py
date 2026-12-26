# -*- coding: utf-8 -*-
"""К NAMES_RU.md. curvature: R >= 0 у примера, кривизна из точной метрики; drift: гармонические имена на том же слое.
g = w^4 r^2 [a^2 dt^2 + (dq - b dt)^2 + sin^2 q dp^2], t = ln(1/r), f = eps/t; M = diag(1, 1, -2)."""
import sys
import numpy as np, sympy as sp

def curvature():
    t, q, e, kap = sp.symbols('t q e kappa', positive=True); f = e / t; c, s = sp.cos(q), sp.sin(q); Mnn = 1 - 3 * c**2
    w = 1 + f * (Mnn / 24 - kap)
    a = 1 - f * Mnn / 2; b = -sp.Rational(3, 2) * f * s * c; X = (t, q, sp.Symbol('p'))
    # g = Om^4 g0, Om = w exp(-t/2), R = Om^-5 (R0 Om - 8 Lap0 Om); r^2 R = w^-5 (R0 w - 8 exp(t/2) Lap0 (w exp(-t/2)))
    g = sp.Matrix([[a**2 + b**2, -b, 0], [-b, 1, 0], [0, 0, s**2]]); G = sp.Matrix([[1 / a**2, b / a**2, 0], [b / a**2, (a**2 + b**2) / a**2, 0], [0, 0, 1 / s**2]])
    C = [[[sum(G[l, k] * (sp.diff(g[k, m], X[n]) + sp.diff(g[k, n], X[m]) - sp.diff(g[m, n], X[k])) for k in range(3)) / 2 for n in range(3)] for m in range(3)] for l in range(3)]
    R = 0
    for m in range(3):
        for n in range(3):
            if G[m, n] != 0: R += G[m, n] * sum(sp.diff(C[l][m][n], X[l]) - sp.diff(C[l][m][l], X[n]) + sum(C[l][l][k] * C[k][m][n] - C[l][n][k] * C[k][m][l] for k in range(3)) for l in range(3))
    d = [sp.diff(w, t) - w / 2, sp.diff(w, q)]; v = a * s; J = [v * sum(G[i, j] * d[j] for j in range(2)) for i in range(2)]; Lap = (sp.diff(J[0], t) - J[0] / 2 + sp.diff(J[1], q)) / v; R = (R * w - 8 * Lap) / w**5
    F = sp.lambdify((t, q, e, kap), R * t / f, 'numpy', cse=True); Q = np.linspace(.02, np.pi - .02, 181); T = np.geomspace(3, 1e4, 60)
    for k in (0., .5):
        for ep in (.2, .05):
            v = np.array([F(x, Q, ep, k) for x in T]); print(f'   eps = {ep}, kappa = {k:g}: r^2 R / (f/t) при t от 3 до 10^4 лежит в [{v.min():.3f}, {v.max():.3f}]', flush=True)

def drift():
    """Гармоническая функция u ~ z: u = r * sum_l U_l(t) P_l(cos q); энергия int w^2 r [ (u_t + b u_q)^2 / a + a u_q^2 ] sin q."""
    from numpy.polynomial import legendre as Lg
    x, wx = Lg.leggauss(60); s = np.sqrt(1 - x**2); ls = (1, 3, 5, 7); P = np.array([Lg.legval(x, [0] * l + [1]) for l in ls]); dP = np.array([-s * Lg.legval(x, Lg.legder([0] * l + [1])) for l in ls])
    M = 1 - 3 * x**2; m = len(ls)
    for ep in (.2, .05):
        for T in (30., 300., 3000.):
            dt = .05 if T < 1000 else .2; t = np.arange(3, T + 40, dt); n = len(t); K = np.zeros((n, 3, m, m))
            # сильная форма: (A U' + B U)' - 3 (A U' + B U) = B^T U' + E U, постоянная U_1 при f = 0 решает её точно
            def mats(v):
                f = ep / v if v < T else 0.; S = -f / 2; a = 1 - f * M / 2; b = -1.5 * f * s * x; w2 = (1 + f * M / 24 + S)**2 * wx; D = -P + b * dP
                return (w2 / a * P) @ P.T, (w2 / a * P) @ D.T, (w2 / a * D) @ D.T + (w2 * a * dP) @ dP.T
            for i in range(1, n - 1):
                A, B, E = mats(t[i]); Am, Bm, _ = mats(t[i] - dt / 2); Ap, Bp, _ = mats(t[i] + dt / 2); C1 = -3 * A + B - B.T
                K[i, 0] = Am / dt**2 - C1 / (2 * dt); K[i, 2] = Ap / dt**2 + C1 / (2 * dt); K[i, 1] = -(Am + Ap) / dt**2 + (Bp - Bm) / dt - 3 * B - E
            K[-1, 1] = np.eye(m); K[-1, 0] = -np.eye(m)
            rhs = np.zeros((n, m)); K[0] = 0; K[0, 1] = np.eye(m); rhs[0, 0] = 1
            cs = np.zeros((n, m, m)); ds = np.zeros((n, m)); cs[0] = 0; ds[0] = rhs[0]
            for i in range(1, n): Z = np.linalg.inv(K[i, 1] - K[i, 0] @ cs[i - 1]); cs[i] = Z @ K[i, 2]; ds[i] = Z @ (rhs[i] - K[i, 0] @ ds[i - 1])
            U = ds.copy()
            for i in range(n - 2, -1, -1): U[i] -= cs[i] @ U[i + 1]
            j = int((T - 3) / dt); print(f'   eps = {ep}, центр сглажен при t = {T:g}: ln(U_1 в центре / U_1 снаружи) = {np.log(U[j + 100, 0]):.4f}, оценка -0,4 * eps * ln(T/3) = {-.4 * ep * np.log(T / 3):.4f}', flush=True)
if __name__ == '__main__': globals()[sys.argv[1]]()
