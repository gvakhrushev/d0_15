"""Проверка класса (К) у всех точных записей на двух уровнях, ячейка 1x1x1x4: y = 0, поперечные повороты в одной
однопараметрической группе exp(R N), продольные с ней переставимы, строка b^3 лежит в плоскости, которую N обнуляет."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B23')); from saw_lift import *
def one_(a):
    fr, c, sd = a; e, v, f = two(fr, c, sd)
    if f > 1e-14: return a, None
    w = v[16:].reshape(4, 4, 6); U = rots(w); L = w[:, :3].reshape(12, 6); u, s, V = np.linalg.svd(L); N = np.einsum('p,pab->ab', V[0], GEN); b = np.linalg.inv(e); ev = np.linalg.eigvals(N)
    return a, np.sqrt(f), abs(v[:16]).max(), s[1]/s[0], max(abs(X@N-N@X).max() for X in U[:, 3]), abs(b[3]@N).max(), abs(ev.real).max(), abs(ev.imag).max(), abs(w[[0, 2], :3]).max(), s[0]
if __name__ == '__main__':
    J = [(fr, c, sd) for fr in (0, 1, 2) for c in (.1, .3, 1.) for sd in range(24)]
    with ProcessPoolExecutor(6) as ex: R = [r for r in ex.map(one_, J) if r[1] is not None]
    print('точных', len(R)); print('репер, размах, старт | остаток | y | второе/первое собств. число поперечных букв | [U, N] | b3 N | N: вещ. и мнимая часть | поперечные на чётных местах')
    for r in R: print(r[0], '|', ' | '.join(f'{x:.1e}' for x in r[1:6]), '|', f'{r[6]:.3f} {r[7]:.3f} | {r[8]:.0e} | {r[9]:.2f}')
