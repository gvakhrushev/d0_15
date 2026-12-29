# -*- coding: utf-8 -*-
"""К NAMES_CHOICE_RU.md. Показания зависят от одной координаты u. ricci: тождества раздела 3 на случайных рядах Тейлора;
modes: внутренняя оценка для h = h_0 exp(up) с большими корнями; reroute: две записи с одинаковыми старыми буквами."""
import sys
import numpy as np
rng = np.random.default_rng(3)

def ricci(g, d, dd):
    """Риччи метрики g(u): g, g', g'' в точке, u есть координата 0."""
    gi = np.linalg.inv(g); dgi = -gi @ d @ gi
    def low(D): L = np.zeros((4, 4, 4)); L[:, :, 0] += D; L[:, 0, :] += D; L[0, :, :] -= D; return L / 2      # L[a,b,c] = Gamma_{a,bc}
    G = np.einsum('ax,xbc->abc', gi, low(d)); dG = np.einsum('ax,xbc->abc', dgi, low(d)) + np.einsum('ax,xbc->abc', gi, low(dd))
    R = dG[0].copy(); R[:, 0] -= np.einsum('aab->b', dG); R += np.einsum('aax,xbc->bc', G, G) - np.einsum('acx,xab->bc', G, G); return R
def sym(n, s=1.): A = rng.normal(size=(n, n)) * s; return (A + A.T) / 2
def lorentz_volume(q):
    if not np.isfinite(q).all():
        raise ValueError("nonfinite metric")
    eigen = np.linalg.eigvalsh(q)
    d = np.linalg.det(q)
    if not (np.isfinite(eigen).all() and np.isfinite(d) and eigen[0] < 0 < eigen[1] and d < 0):
        raise ValueError("expected signature (-,+,+,+)")
    return np.sqrt(-d)


def finite_max(old, residual):
    if not np.isfinite(residual).all():
        raise ValueError("nonfinite Ricci residual")
    return max(old, np.max(np.abs(residual)))


def ricci_check():
    w1 = w2 = w3 = 0.
    valid = 0
    for trial in range(1, 202):
        P = [np.diag([-1., 1, 1, 1]) + sym(4, .3), sym(4), sym(4)]
        g = P[0]
        R = ricci(*P)
        gi = np.linalg.inv(g)
        if trial == 167:
            # Fixed seed 3. The old sqrt(-det g) was NaN here, hidden by max.
            eigen = np.linalg.eigvalsh(g)
            if not (np.isfinite(eigen).all() and eigen[1] < 0 < eigen[2]):
                raise ValueError("changed signature of negative control 167")
            try:
                lorentz_volume(g)
            except ValueError:
                pass
            else:
                raise ValueError("accepted split signature")
        else:
            def flux(u):
                q = g + u * P[1] + u * u / 2 * P[2]
                h = q[1:, 1:]
                dh = (P[1] + u * P[2])[1:, 1:]
                adj = np.linalg.det(h) * np.linalg.inv(h)
                return (adj @ dh) / -lorentz_volume(q)
            step = 1e-5
            dflux = (flux(step) - flux(-step)) / (2 * step)
            A = lorentz_volume(g) * (gi @ R)[1:, 1:]
            w1 = finite_max(w1, A + dflux / 2)
            valid += 1
        # Keep both remaining checks on every draw, including the control.
        k = np.linalg.inv(g[1:, 1:]) @ P[1][1:, 1:]; G = gi @ R - np.eye(4) * np.trace(gi @ R) / 2; w2 = finite_max(w2, G[0, 0] - gi[0, 0] / 8 * (np.trace(k)**2 - np.trace(k @ k)))
        h, h1, h2 = np.eye(2) + np.clip(sym(2, .1), -.3, .3), sym(2), sym(2); Z = lambda m, c: np.block([[np.array([[0, c], [c, 0.]]), np.zeros((2, 2))], [np.zeros((2, 2)), m]]); R = ricci(Z(h, 1.), Z(h1, 0.), Z(h2, 0.))
        L = lambda u: np.linalg.det(h + u * h1 + u * u / 2 * h2)**.25; e = 1e-3; LL = (-L(2 * e) + 16 * L(e) - 30 * L(0) + 16 * L(-e) - L(-2 * e)) / (12 * e * e) / L(0); m = np.linalg.inv(h) @ h1; t = m - np.eye(2) * np.trace(m) / 2
        w3 = finite_max(w3, -2 * LL - np.trace(t @ t) / 4 - R[0, 0])
    if valid != 200:
        raise ValueError("expected 200 Lorentzian jets")
    print("Риччи, seed 3. 200 лоренцевых рядов, №167 отклонён (2,2). Две другие проверки на 201 ряде.", file=sys.stderr)
    print(f'   200 случайных рядов: sqrt|g| R^a_b + (1/2) d/du(adj(h) h\' / -sqrt|g|): {w1:.1e}; G^u_u: {w2:.1e}; световой случай R_uu = -2L\'\'/L - tr(s^2)/4: {w3:.1e}')
def modes():
    u = np.linspace(0, 1, 4001); I = (u > .25) & (u < .75); worst = {}
    for e3 in (1., 1e2, 1e4, 1e6, -1e6):
        r = np.roots([1, -1.3, .8, -e3]); r = r[np.argsort(-r.real)]; B = np.array([np.exp(np.where(x.real > 0, x * (u - 1), x * u)) for x in r]); D = B * r[:, None]; m = 0.
        for _ in range(4000):
            c = rng.normal(size=3) + 1j * rng.normal(size=3); f = (c @ B).real; m = max(m, abs((c @ D).real[I]).max() / abs(f - f[0]).max())
        worst[e3] = m
    print('   наибольшее |h\'| внутри / размах h на окне, по det p: ' + ', '.join(f'{a:.0e}: {b:.2f}' for a, b in worst.items()))
def reroute():
    from levels import Flat, size
    class R(Flat):
        rough, J0 = True, 5
        def f(s, p):
            v = lambda x: .3 * sum(2.**(-.5 * n) * np.cos(2 * np.pi * 2**n * x + n * n) for n in range(1, 30)); x = p[..., 3]
            if s.rough: return v(x)
            a = x * 2**s.J0; i = np.floor(a); t = a - i; w = t * t * (3 - 2 * t); return (1 - w) * v(i / 2**s.J0) + w * v((i + 1) / 2**s.J0)
    for J in (5, 8, 11, 14):
        h = 2.**-J; x = np.zeros((4000, 4)); x[:, 3] = rng.integers(0, 2**J, 4000) * h; out = []
        for r in (True, False): F = R(J); F.rough = r; F.K = lambda p, a, b: np.zeros(p.shape + (4,)); q = F.f(x + h * np.eye(4)[3]) - F.f(x); out.append((np.mean((q / h)**2), size(F, x[:20])))
        old = np.zeros((33, 4)); old[:, 3] = np.arange(33) / 32; A, B = R(J), R(J); B.rough = False
        print(f'   J = {J:2}: средний квадрат разностей, прежние имена {out[0][0]:.1e}, гладкое продолжение с уровня 5 {out[1][0]:.1e}; строки {out[0][1]:.0e} и {out[1][1]:.0e}; старые буквы уровня 5 совпали до {abs(A.f(old) - B.f(old)).max():.0e}')
if __name__ == '__main__': {'ricci': ricci_check, 'modes': modes, 'reroute': reroute}[sys.argv[1]]()
