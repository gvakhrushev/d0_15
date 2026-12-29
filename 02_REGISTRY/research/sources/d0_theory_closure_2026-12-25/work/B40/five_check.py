"""К B40. Лемма 1 из B4-09/FOUR_FULL_RU.md (0f2bcb837): Phi_-, hy_- при данной связи. Пять столбцов, 29 строк, четыре активные координаты.
Матрица снята с петель (B14, B31), столбец Phi делится на |2 sin(k/2)|. Ищется худшая цепь q, 2q, 4q, ... спуском, а не только выборкой."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B38')]; from lat import *
from margin_check import Full
import chain_check as cc
def sig5(R, q):
    q = q+1e-7*DIR   # точно в нуле направление не определено, сдвигаем
    n = np.linalg.norm(2*np.sin(q/2), axis=1); M = np.tensordot(np.exp(-1j*q@R[0].T), R[1], 1); M[:, :, 0] /= n[:, None]; return np.linalg.svd(M, compute_uv=False)[:, -1]
DIR = np.array([.5, -.3, .7, .4]); cc.many = sig5
if __name__ == '__main__':
    ok = True
    for nm, E in [(f'случайный {s}', I4+.2*np.random.default_rng(s).normal(size=(4, 4))) for s in (11, 12, 13)]+[('обычные оси', I4)]:
        F = Full(E); R = (F.X, F.M[:, 16:, 16:21]); rng = np.random.default_rng(5); v = rng.normal(size=(4000, 4)); v /= np.linalg.norm(v, axis=1)[:, None]
        K = np.tensordot(np.exp(-1j*v@F.X.T), F.M[:, 21:, 16:17], 1)
        print(f'{nm}: Phi в строках связи {abs(K).max():.0e}; |k| = 0,001; 0,03; 0,3: ' + '; '.join(f'{sig5(R, t*v).min():.3f}' for t in (.001, .03, .3)))
        for L in range(5):
            a, (b, x) = cc.search(R, L, rng, 8000, 16); print(f'   уровней {L+1}: старты {a:.1e}, найденный минимум {b:.1e} в q = {tuple(float(t) for t in x)}', flush=True)
        ok &= b > 1e-3
    print('на пяти уровнях минимум больше 1e-3:', bool(ok))
