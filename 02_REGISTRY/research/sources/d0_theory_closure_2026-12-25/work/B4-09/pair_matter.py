"""К PAIR_RU.md. pair: плоский срез со следом кривизны L (дуга гиперболы на отрезок): лучшее отношение |среднее w| на |y| < 1/2 к норме на |y| < 1 по всем решениям D psi = 0;
matter: волна Phi на петлях при постоянном косом репере: частоты, где она решает линейные строки, и строка репера второго порядка вдоль xi; diag: вторые разности через диагонали."""
import sys
import numpy as np
from two_scales import matrix, energy
from review_b9 import ETA
rg = np.random.default_rng(8)
def pair():
    """p_y = -i q e^{-L y} r, r_y = i q e^{L y} p (параллельная рамка), |psi|^2 = e^{Ly}|p|^2 + e^{-Ly}|r|^2, период 2 по x."""
    out = []; print('pair: L: лучшее отношение, при q ='); y = np.linspace(-1, 1, 4001); h = y[1] - y[0]
    for L in (0., 1., 2., 4., 8.):
        best = (0, 0)
        for kq in range(9):
            q = np.pi * kq; A = lambda t: np.array([[-L / 2 * 0 + L / 2, -1j * q], [1j * q, -L / 2]])          # переменные P = e^{Ly/2} p, R = e^{-Ly/2} r: коэффициенты постоянны
            w_, V = np.linalg.eig(A(0) + 1e-12 * np.diag([1, 2])); M = np.einsum('ab,yb,bc->yac', V, np.exp(w_[None] * y[:, None]), np.linalg.inv(V)); W = np.full(len(y), h); W[[0, -1]] /= 2
            N = np.einsum('y,yab,yac->bc', W, M.conj(), M); I = abs(y) <= .5; J = np.array([[0, -1], [1, 0]]); B = np.einsum('y,yab,ac,ycd->bd', W * I, M.conj(), J, M); C = np.linalg.cholesky(np.linalg.inv(N)); s = np.linalg.svd(C.conj().T @ B @ C, compute_uv=False)[0]
            if s > best[0]: best = (s, kq)
        out.append(best[0]); print(f'   {L:.0f}: {best[0]:.2e}, {best[1]} pi')
    return all(a > b for a, b in zip(out, out[1:])) and out[-1] < .02
def matter():
    ok = True; I = [*range(16, 45)]; print('matter: частота вдоль среза: k0, наименьшее сингулярное число, строки репера; энергия при xi = нормаль рамки, наибольшая скорость xi, при которой знак ещё верен (1 есть световая)')
    E = np.eye(4); E[:3, :3] += .15 * rg.normal(size=(3, 3)); sg = []; cnt = bad = 0
    for kk in ((.1, .05), (.3, .15), (1., .4), (1.5, -1.), (.9, 2.)):
        t9 = 4 * np.pi * np.arange(9) / 9; Ms = np.array([matrix(E, np.array([t, *kk, 0.]))[np.ix_(I, I)] for t in t9]); m9 = np.arange(-4, 5); cf = np.einsum('nt,tab->nab', np.exp(-.5j * m9[:, None] * t9[None]) / 9, Ms)          # строки: многочлен от e^{i k0 / 2}
        f = lambda k0: np.linalg.svd(np.einsum('n,nab->ab', np.exp(.5j * m9 * k0), cf), compute_uv=False)[-1]
        g = np.linspace(-np.pi, np.pi, 401); v = [f(t) for t in g]; c = sorted((v[i], i) for i in range(1, 400) if v[i] <= min(v[i - 1], v[i + 1]))
        for _, i in c:
            a, b = g[i - 1], g[i + 1]
            for _ in range(36): m1, m2 = a + .382 * (b - a), a + .618 * (b - a); a, b = (a, m2) if f(m1) < f(m2) else (m1, b)
            k0 = (a + b) / 2; s = f(k0); k = np.array([k0, *kk, 0.])
            if s > 1e-5: bad += 1; continue
            cnt += 1; M = matrix(E, k); z = np.linalg.svd(M[np.ix_(I, I)])[2][-1].conj(); full = np.zeros(45, complex); full[16:] = z / (abs(z[0]) + 1e-12); lin = abs(M @ full)[:16].max(); r = energy(E, k, full); r0 = r[:3, 0]; val = [r0[0] / (np.sin(k) @ np.sin(k)), r0[0] / np.hypot(*r0[1:])]
            print(f'   {kk}: {k0:+.4f} {s:.0e} {lin:.0e}; ' + ' '.join(f'{q:+.4f}' for q in val)); sg.append(val)
    print(f'   решений {cnt}, минимумов без решения {bad}'); return min(q[0] for q in sg) > 0 and min(q[1] for q in sg) > .75 and cnt >= 6
def diag():
    b = rg.normal(size=(9, 9)); S = lambda q, r, d: np.roll(q, -d, r); D = [S(b, r, 1) + S(b, r, -1) - 2 * b for r in (0, 1)]; e = abs(D[0] - D[1] - ((S(b, 0, 1) - S(b, 1, 1)) + (S(b, 0, -1) - S(b, 1, -1)))).max(); print(f'diag: {e:.0e}'); return e < 1e-12
if __name__ == '__main__': r = [pair(), matter(), diag()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
