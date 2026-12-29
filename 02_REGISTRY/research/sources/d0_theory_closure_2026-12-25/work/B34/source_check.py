"""К B34. Входы теорем 1 и 2, матрицы из ../B14/lat.py и ../B31.
1: чистые e, Phi при K = y = 0 дают нулевой счёт; средние строки y и связи второго порядка нулевые.
2: ядро линейных строк на каждой частоте есть 6 поворотов рамки и чистые волны e, Phi; где это не так.
3: приведённый счёт S_red четвёртой степени; средняя строка e есть его производная по реперу (полная производная вдоль семейства решений), кроме малого вклада строк волн."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
from collections import Counter
def ns(A, t=1e-9): u, s, V = np.linalg.svd(A); return V[int((s > t*s[0]).sum()):].conj().T
class Per:
    """Периодические записи n^act при среднем репере E."""
    def __init__(s, E, n, act):
        s.E, s.n, s.act = E, n, act; s.sh = (n,)*act+(1,)*(4-act); s.G = Torus(s.sh); F = Full(E); s.ks = [2*np.pi*x/n for x in s.G.X]; s.M = np.array([F(k) for k in s.ks]); s.P = [ns(M[:, :17]) if k.any() else None for M, k in zip(s.M, s.ks)]; s.ker = [ns(M).shape[1] for M in s.M]
        s.inv = np.array([np.linalg.pinv(M, 1e-9) for M in s.M])
    def f(s, z): return np.fft.fftn(z.reshape(s.sh+(45,)), axes=(0, 1, 2, 3)).reshape(-1, 45)
    def b(s, c): return np.fft.ifftn(c.reshape(s.sh+(45,)), axes=(0, 1, 2, 3)).reshape(-1, 45).real
    def rows(s, z): N = s.G.N; r = s.G.grad(s.E+z[:, :16].reshape(-1, 4, 4), z[:, 16], z[:, 17:21], z[:, 21:].reshape(-1, 4, 6)); return r[0]/N, np.concatenate([r[1].reshape(N, 16), r[2][:, None], r[3], r[4].reshape(N, 24)], 1)
    def wave(s, w):
        """Проекция поля w на чистые волны e, Phi."""
        c = s.f(w); o = np.zeros_like(c)
        for i, p in enumerate(s.P):
            if p is not None: o[i, :17] = p@(p.conj().T@c[i, :17])
        return s.b(o)
    def solve(s, v, it=8):
        z = v.copy()
        for _ in range(it): c = s.f(s.rows(z)[1]); c = np.einsum('kij,kj->ki', s.inv, c); c[0, :17] = 0; z = z-s.b(c)
        return z
if __name__ == '__main__':
    rng = np.random.default_rng(3); E = I4+.3*rng.normal(size=(4, 4)); ok = True
    for n, act in ((3, 3), (5, 3), (3, 4), (2, 3), (4, 3)):
        R = Per(E, n, act); s0 = np.linalg.svd(R.M[0][17:, 17:])[1]; c = Counter((R.ker[i]-6-R.P[i].shape[1], R.P[i].shape[1], int((abs(R.ks[i]-np.pi) < 1e-9).sum())) for i in range(1, len(R.ks)))
        w = R.wave(rng.normal(size=(R.G.N, 45))); w /= abs(w).max(); L = []
        for t in (1e-2, 1e-3): r = [R.rows(q*t*w) for q in (1, -1)]; ev = (r[0][1]+r[1][1])/2/t**2; L.append((abs(r[0][0]), abs(ev[:, 17:21]).max(), abs(ev[:, 21:]).max(), abs(ev.mean(0)[17:]).max()))
        print(f'координат {act}, период {n}: блок (K, y) при k = 0, наименьшее/наибольшее {s0[-1]/s0[0]:.2f}; (лишних в ядре, чистых волн, компонент pi): {dict(c)}'); print('    счёт на чистых e, Phi %.0e; второй порядок строк y %.3f, связи %.3f, их среднее %.0e' % L[0]); ok &= L[0][0] < 1e-15 and L[0][3] < 1e-6 and (n % 2 == 0 or all(k[0] == 0 for k in c))
    R = Per(E, 3, 3); w = R.wave(rng.normal(size=(R.G.N, 45))); w /= abs(w).max(); print('3. приведённый счёт, период 3')
    for t in (4e-3, 2e-3): z = R.solve(t*w); S, r = R.rows(z); print(f'   размах {t}: S / t^4 = {S/t**4:.6f}, остаток видимых строк / t^2 = {abs(R.b(np.einsum("kij,kj->ki", R.inv, R.f(r))-0)[:, 17:]).max()/t**2:.0e}, средняя строка e / t^4 = {abs(r.mean(0)[:16]).max()/t**4:.4f}, y / t^2 = {abs(z[:, 17:21]).max()/t**2:.3f}')
    dE = rng.normal(size=(4, 4)); out_ = []
    for q in (1, -1): Q = Per(E+q*1e-4*dE, 3, 3); v = Q.wave(t*w); z1 = Q.solve(v); out_.append((Q.rows(z1)[0], z1))
    num = (out_[0][0]-out_[1][0])/2e-4; dz = (out_[0][1]-out_[1][1])/2e-4; mean = (r.mean(0)[:16]*dE.ravel()).sum(); rest = (r*dz).sum()/R.G.N; print(f'   производная S_red по реперу / t^4: счётом {num/t**4:.5f}; средняя строка {mean/t**4:.5f} + строки волн {rest/t**4:.5f} = {(mean+rest)/t**4:.5f}'); ok &= abs(num-mean-rest) < 1e-3*abs(num)
    print('все ожидания выполнены:', bool(ok))
