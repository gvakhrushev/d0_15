"""К SPINOR_RU.md. Вещественный двухкомпонентный спинор на срезе, w(p, q) = p^T J q не меняется при SL(2, R). square: обход края квадрата = форма от разностей по диагоналям + обходы петель;
algebra: 2 w(d1, d2) = (|D psi|^2 - |nabla psi|^2) vol; example: плоская волна на сильно наклонённом срезе, решение Dpsi = 0, обе энергии."""
import sys
import numpy as np
rg = np.random.default_rng(4); a1 = np.array([[0., 1], [1, 0]]); a2 = np.array([[1., 0], [0, -1]]); J = a1 @ a2; w = lambda p, q: p @ J @ q
def ex(X):                                                     # exp для матриц следа нуль
    d = np.sqrt(complex(-np.linalg.det(X))); return (np.cosh(d) * np.eye(2) + (np.sinh(d) / d if abs(d) > 1e-12 else 1) * X).real
def square():
    G = rg.normal(size=(4, 3)); P0 = rg.normal(size=2); dP = rg.normal(size=(4, 2)); out = []; ex1 = 0.
    for t in (.04, .02, .01):
        E = [ex(t * (g[0] * a1 + g[1] * a2 + g[2] * J)) for g in G]; psi = [P0 + t * d for d in dP]; tr = lambda c: E[c % 4]                       # перенос c+1 -> c вдоль обхода
        circ = sum(w(psi[c], tr(c) @ psi[(c + 1) % 4]) for c in range(4)); val = 0.; lp = 0.
        for c in range(4):
            p = [psi[(c + i) % 4] for i in range(4)]; U0, U1, U2, U3 = (tr(c + i) for i in range(4)); inv = np.linalg.inv; p1 = U0 @ p[1]; p2 = U0 @ U1 @ p[2]; q3 = inv(U3) @ p[3]; q2 = inv(U3) @ inv(U2) @ p[2]
            ex1 = max(ex1, abs(circ - w(p[0] - (p2 + q2) / 2, p1 - q3) - w(p1 + q3, (p2 - q2) / 2))); H = U0 @ U1 @ U2 @ U3; val += w(p[0] - (p2 + q2) / 2, p1 - q3) / 4; lp += w(p[0], H @ p[0]) / 4
        out.append(circ - val - lp)
    print(f'square: точное равенство с диагоналями: {ex1:.0e}; остаток после замены на петли при t, t/2, t/4: ' + ' '.join(f'{q:.2e}' for q in out) + f'; отношения {out[0] / out[1]:.2f} {out[1] / out[2]:.2f}'); return ex1 < 1e-12 and min(out[0] / out[1], out[1] / out[2]) > 7
def algebra():
    r = []
    for _ in range(50):
        d = rg.normal(size=(2, 2)); e = rg.normal(size=(2, 2)); ei = np.linalg.inv(e); s = [sum(ei[r_, a] * (a1, a2)[a] for a in (0, 1)) for r_ in (0, 1)]; D = s[0] @ d[0] + s[1] @ d[1]; g = ei @ ei.T; n2 = sum(g[i, j] * d[i] @ d[j] for i in (0, 1) for j in (0, 1)); r.append((D @ D - n2) / (2 * w(d[0], d[1]) / np.linalg.det(e)))
    print(f'algebra: отношение от {min(r):.6f} до {max(r):.6f}'); return np.ptp(r) < 1e-9 and abs(abs(r[0]) - 1) < 1e-9
def example():
    """ds^2 = 2 du dz - H(z)^2 dx^2, H'' = -q H, q >= 0 энергия волны. Рамка (u, z) параллельна вдоль y, на ребре x связь переводит psi = (p, r) в (H_z r / sqrt 2, 0).
    Срез: длина y, z' = -A(y), u' = 1 / 2A. В рамке нормали psi умножается на diag(s, 1/s), s^2 = sqrt 2 A. Решение D psi = 0: p = const, r = 1/H."""
    ok = True; k = np.arcsinh(1e5); y = np.sinh(np.linspace(-k, k, 400001)) / 1e5; dy = np.diff(y); print('example: A у волны: остаток D psi, остаток равенства; |nabla psi|^2, энергия вдоль psi, край; энергия вдоль нормали')
    for A in (1., 10., 100., 1000.):
        zp = -(1 + (A - 1) * np.exp(-(y * A / .1)**2)); z = np.concatenate([[0], np.cumsum((zp[1:] + zp[:-1]) / 2 * dy)]); z -= z[len(y) // 2]; wd = .02; q = .05 / wd / np.sqrt(np.pi) * np.exp(-(z / wd)**2)          # волна шириной 0.02 в месте наклона, int q dz = 0.05
        H, Hz = np.ones_like(y), 0 * y; I = lambda f: np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(z))])
        for _ in range(12): Hz = -I(q * H); H = 1 + I(Hz)
        s = np.sqrt(np.sqrt(2) * -zp); p, r = np.ones_like(y), 1 / H; Dy = np.stack([s * np.gradient(p, y), np.gradient(r, y) / s]); Dx = np.stack([s * Hz * r / np.sqrt(2) / H, 0 * y]); m = np.sqrt((Dy**2 + Dx**2).sum(0)); D = np.stack([Dy[0], Dx[0] - Dy[1]]); res = abs(D[:, 9:-9]).max() / m.max()
        S = lambda f: ((f[1:] + f[:-1]) / 2 * dy).sum(); nab = S(m**2 * H); Tp = S(q * -zp * r**2 / np.sqrt(2) * H); TN = S(q * zp**2 * H); e = Hz * r**2 / np.sqrt(2); edge = e[-1] - e[0]; er = abs(nab + Tp - abs(edge)) / abs(edge); mean = S(p**2 * s**2 + r**2 / s**2) / 2
        print(f'   {A:6.0f}: {res:.0e} {er:.0e}; {nab:.4f} {Tp:.4f} {abs(edge):.4f}; {TN:.3f}; среднее |psi|^2 {mean:.2f}'); ok &= res < 1e-4 and er < 1e-4 and Tp < .06
    return ok and TN > 10
if __name__ == '__main__': r = [square(), algebra(), example()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
