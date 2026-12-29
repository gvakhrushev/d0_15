"""Не создан ли рост порогом ранга: боковые волны с сильной компенсацией запрещаются (порог 1e-3 и 1e-5 вместо 1e-10). Это только уменьшает усиление."""
import margin_check as M
from margin_check import *
for seed, amp in ((8, .15), (1, .25)):
    E = I4+amp*np.random.default_rng(seed).normal(size=(4, 4)); F = Full(E); rng = np.random.default_rng(seed); act = [0, 1, 2, 3]
    for t in range(3):
        d = rng.normal(size=3); d /= np.linalg.norm(d); d = d if t else np.array([.1, .3, .95])
        for tol in (1e-10, 1e-5, 1e-3): M.TOL = tol; print('репер', seed, 'направление', np.round(d, 2), f'порог {tol:.0e}, уровней 3:', '; '.join('отклонение %.0e усиление %.1e' % (dl, gain(F, (2*np.pi/3, *(dl*d)), 2, act)[0]) for dl in (1e-1, 1e-2, 1e-3)), flush=True)
