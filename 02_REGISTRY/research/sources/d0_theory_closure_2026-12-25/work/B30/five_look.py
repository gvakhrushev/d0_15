"""Где застряли пять стартов B29 с размахом 1: разбор сохранённых записей после 45-50 шагов."""
import sys; from member import *
np.set_printoptions(precision=2, suppress=True, linewidth=170)
for fr, sd in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1)):
    v = np.load(f'{sys.argv[1]}/five_{fr}_{sd}.npy'); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); s = Sys((2, 2, 4, 4), e, 1., 2); n = s.N; r = s.res(v[None])[0]; m = 45*n; a = r[:m]; b = r[m:-1]
    w = v[4*n:].reshape(n, 4, 6); K = np.einsum('nrp,pab->nrab', w, GEN); U = np.linalg.solve(I4-K/2, I4+K/2); T = Torus((2, 2, 4, 4)); q = np.array([[min(abs(np.linalg.eigvals(I4-g*K[i, j]/2)).min() for g in (1, -1)) for j in range(4)] for i in range(n)]); big = np.argwhere(abs(K).max((2, 3)) > 8); tr = [round(float(np.trace(U[i, j])), 1) for i, j in big[:8]]
    ks = a[-24*n:].reshape(n, -1); per = np.sqrt((ks**2).sum(1))
    print(f'репер {fr} старт {sd}: остаток {np.linalg.norm(r):.1e}, мелкий {np.linalg.norm(a):.1e}, старший {np.linalg.norm(b):.1e}, размах {abs(r[-1]):.0e} | доля в 6 худших местах {np.sort(per**2)[-6:].sum()/(per**2).sum():.2f} | рёбер с буквой > 8: {len(big)}, их след {tr}, наименьшее |1 +- K/2| {q.min():.1e}, наибольший элемент поворота {abs(U).max():.1f}')
    print('    старший вне семейства: чередование, период, y, буква', ['%.1e' % z for z in out_of(s, v)], flush=True)
