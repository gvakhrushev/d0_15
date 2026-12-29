"""То же для общей метрики со сдвигом: три активные координаты и четыре. Для найденной волны отдельно проверяются строки, хранение и обход."""
from margin_check import *
def verify(F, k, L, act):
    x, ks = gain(F, k, L, act, True); u = x.reshape(L+1, 45); c = np.linalg.norm(circuit(ks[0])@u[0]); rows = max(np.linalg.norm(F(ks[n])@u[n]) for n in range(L+1)); keep = 0.; side = 0.
    sh = [np.pi*np.array([n[act.index(a)] if a in act else 0 for a in range(4)]) for n in itertools.product((0, 1), repeat=len(act))]
    for n in range(L):
        Z = [(q, ker(F(q))) for q in (ks[n]/2+d for d in sh) if abs(np.exp(1j*q)-np.exp(1j*ks[n+1])).max() > 1e-9]; W = np.concatenate([down(q)[:, None]*z for q, z in Z], 1); m = u[n]-down(ks[n+1])*u[n+1]; a = np.linalg.lstsq(W, m, rcond=1e-13)[0]; keep = max(keep, np.linalg.norm(W@a-m)); i = 0
        for q, z in Z: side = max(side, np.linalg.norm(F(q)@(z@a[i:i+z.shape[1]]))); i += z.shape[1]
    return f'обход {c:.2e}, строки ветви {rows:.1e}, строки боковых {side:.0e}, ошибка хранения {keep:.0e}, наибольшая буква {abs(x).max():.0e}'
if __name__ == '__main__':
    for seed, amp in ((8, .15), (5, .15), (1, .25)):
        E = I4+amp*np.random.default_rng(seed).normal(size=(4, 4)); F = Full(E); g = E.T@ETA@E; rng = np.random.default_rng(seed); print('репер', seed, 'сдвиг g_i3', np.round(g[:3, 3], 3))
        for act in ([0, 1, 2], [0, 1, 2, 3]):
            d = rng.normal(size=3); d *= .1/np.linalg.norm(d); d[2] *= len(act) == 4
            for lev in (0, 1, 2): print(f'   активных координат {len(act)}, уровней {lev+1}:', '; '.join('отклонение %.0e усиление %.1e (на ядре %.0e)' % ((dl*.1,)+gain(F, (2*np.pi/3, *(dl*d)), lev, act)[:2]) for dl in (1., 1e-1, 1e-2)), flush=True)
            if len(act) == 4: print('      проверка волны на трёх уровнях, отклонение 0,01:', verify(F, (2*np.pi/3, *(.1*d)), 2, act), flush=True)
