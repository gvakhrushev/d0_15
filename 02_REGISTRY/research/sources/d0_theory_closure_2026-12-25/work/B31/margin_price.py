"""Сколько букв стоит рост. Буквы ветви входят в невязку с весом eta, боковые бесплатны. Три уровня, строгие пороги."""
from margin_witness import *
if __name__ == '__main__':
    A = reper(5); B = I4+.15*np.random.default_rng(8).normal(size=(4, 4)); g = A.T@ETA@A
    for nm, E, act, d in (('без сдвига, три координаты (C2)', A, [0, 1, 2], np.array([-g[0, 1]*g[2, 1]+g[0, 2]*g[1, 1], g[0, 2]*g[2, 1]-g[0, 1]*g[2, 2], 0.])), ('общая метрика, четыре координаты', B, [0, 1, 2, 3], np.array([.1, .3, .95]))):
        F = Full(E); d = d/np.linalg.norm(d); print(nm)
        for eta in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6): r = [paid(F, (2*np.pi/3, *(dl*d)), 2, act, eta, 'all') for dl in (.1, .03, .01, .003, .001)]; print(f'   плата {eta:.0e}: усиление при отклонениях 0,1 0,03 0,01 0,003 0,001:', ' '.join('%.1f' % x for x in r), f'| наибольшее, умноженное на корень из платы: {max(r)*eta**.5:.2f}, на плату: {max(r)*eta:.1e}', flush=True)
