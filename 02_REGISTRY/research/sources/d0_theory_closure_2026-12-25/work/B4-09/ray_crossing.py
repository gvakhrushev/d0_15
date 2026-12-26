"""К RAYS_RU.md. Волна Эйнштейна-Розена: g = e^{2 psi}dz^2 + e^{-2 psi}(e^{2 gam}(-dt^2 + dr^2) + r^2 dphi^2), psi = c Re((1 + it)^2 + r^2)^(-1/2), ширина 1.
vacuum: символьно Ric = 0; cross: два светящихся луча на расстоянии +-b от оси пересекаются через время ~ const/eta, eta полная энергия gam."""
import sys
import numpy as np, sympy as sp
def vacuum():
    t, r, f, z = X = sp.symbols('t r f z', positive=True); P, G = sp.Function('P')(t, r), sp.Function('G')(t, r); g = sp.diag(-sp.exp(2 * G - 2 * P), sp.exp(2 * G - 2 * P), r**2 * sp.exp(-2 * P), sp.exp(2 * P)); gi = g.inv(); R4 = range(4)
    Ga = [[[sum(gi[a, d] * (g[d, b].diff(X[c]) + g[d, c].diff(X[b]) - g[b, c].diff(X[d])) for d in R4) / 2 for c in R4] for b in R4] for a in R4]
    pt, pr = P.diff(t), P.diff(r); ptt = P.diff(r, 2) + pr / r; Gr, Gt = r * (pt**2 + pr**2), 2 * r * pt * pr; ok = True
    for b in R4:
        for c in range(b, 4):
            R = sum(Ga[a][b][c].diff(X[a]) - Ga[a][b][a].diff(X[c]) + sum(Ga[a][a][d] * Ga[d][b][c] - Ga[a][c][d] * Ga[d][b][a] for d in R4) for a in R4).doit()
            sub = {G.diff(t, 2): Gt.diff(t), G.diff(r, 2): Gr.diff(r), G.diff(t, r): Gr.diff(t), G.diff(r, t): Gr.diff(t)}; R = R.subs(sub).doit().subs({G.diff(t): Gt, G.diff(r): Gr}).doit().subs(P.diff(t, 2), ptt).doit(); ok &= sp.simplify(R) == 0
    print('vacuum: все составляющие Ric равны нулю:', bool(ok)); return bool(ok)
def d(t, r, c):
    q = (1 + 1j * t)**2 + r * r; p = q**-1.5; return c * (-1j * (1 + 1j * t) * p).real, c * (-r * p).real
def gam(t, r, c): x = np.linspace(0, r, 200001); a, b = d(t, x, c); y = x * (a * a + b * b); return float((y.sum() - .5 * (y[0] + y[-1])) * (x[1] - x[0]))
def rhs(s, y, c, L):
    t, r, f, p, w, G = y; a, b = d(t, r, c); Gr, Gt = r * (a * a + b * b), 2 * r * a * b; e = np.exp(-2 * G); k = e * (p * p - w * w); tt, rr = w * e, p * e; return np.array([tt, rr, L / r**2, Gr * k + L * L / r**3, -Gt * k, Gt * tt + Gr * rr])
def ray(b, T, c, tmax):
    """Старт при t = -T, x = -T, y = b, скорость вдоль x. Возвращает время, когда y = 0 после оси, или inf."""
    r = np.hypot(T, b); G = gam(-T, r, c); L = -b; pr = -T / r * np.exp(G); w = np.exp(G) * np.sqrt(pr**2 * np.exp(-2 * G) + L * L / r**2); y = np.array([-T, r, np.pi - np.arctan2(b, T), pr, w, G]); s = 0
    while y[0] < tmax:
        h = .02 * np.sqrt(.25 + y[1]**2 * .05 + .02 * abs(abs(y[0]) - y[1])**2); h = min(h, .05 * y[1], .5); k1 = rhs(0, y, c, L); k2 = rhs(0, y + h / 2 * k1, c, L); k3 = rhs(0, y + h / 2 * k2, c, L); k4 = rhs(0, y + h * k3, c, L); n = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if n[2] < 0: return y[0] + (n[0] - y[0]) * y[2] / (y[2] - n[2])
        y = n
    return np.inf
def cross():
    print('cross: eta, наибольшее |psi|, лучшее b, время пересечения после оси T*, eta T*'); out = []
    for c in (.6, .42, .3, .21):
        eta = gam(0, 4000., c); T = 3 / eta; best = min((ray(b, T, c, 60 / eta), b) for b in (.7, 1., 1.5, 2., 3.)); out.append(eta * best[0]); print(f'   {eta:.4f} {c:.2f} {best[1]} {best[0]:.1f} {eta * best[0]:.2f}')
    return np.isfinite(out).all() and max(out) < 2 * min(out)
if __name__ == '__main__': r = [vacuum(), cross()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
