"""К MARGIN_RU.md. Запас около особых частот: по 6 случайных точек на каждом особом множестве, сдвиг на расстояние r в случайную сторону. Три уровня. Печатается наибольшее усиление. Запуск: strata.py FILE."""
import sys
import numpy as np, chain_gain as cg
z = np.load(sys.argv[1]); C, E = z['C'], z['E']; rg = np.random.default_rng(7); P = np.pi
S = {'k0 = 0': lambda a, b, c: (0, b, c), 'k2 = 0': lambda a, b, c: (a, b, 0), 'k0 = pi': lambda a, b, c: (P, b, c), 'k2 = pi': lambda a, b, c: (a, b, P), 'k0 = k1': lambda a, b, c: (a, a, c), 'k1 = -k2': lambda a, b, c: (a, b, -b), 'k1 = k2 + pi': lambda a, b, c: (a, b + P, b),
     '(0, 0, c)': lambda a, b, c: (0, 0, c), '(pi, 0, c)': lambda a, b, c: (P, 0, c), '(pi, pi, c)': lambda a, b, c: (P, P, c), '(a, a, a)': lambda a, b, c: (a, a, a), '(a, a, 0)': lambda a, b, c: (a, a, 0), '(a, a, pi)': lambda a, b, c: (a, a, P),
     '(pi, 0, 0)': lambda a, b, c: (P, 0, 0), '(0, 0, pi)': lambda a, b, c: (0, 0, P), '(pi, pi, 0)': lambda a, b, c: (P, P, 0), '(pi, pi, pi)': lambda a, b, c: (P, P, P), '(2pi/3, 2pi/3, 2pi/3)': lambda a, b, c: (2 * P / 3,) * 3}
top = 0; bad = []
for nm, f in S.items():
    k = np.array([f(*(rg.uniform(.6, 2.6, 3) * rg.choice([-1, 1], 3))) for _ in range(6)], float); d = rg.normal(size=(6, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; g = [[cg.gain(k + r * d, C, E, 2, h).max() for r in (.1, .01, .001, .0001)] for h in (0, 1)]
    print(f'{nm}: полусумма ' + ' '.join('%.0f' % x for x in g[0]) + '; полуразность ' + ' '.join('%.0f' % x for x in g[1]), flush=True); top = max(top, np.max(g))
    if max(g[0][3] / g[0][1], g[1][3] / g[1][1]) > 3: bad.append(nm)
print('наибольшее %.0f; растёт при r -> 0 на:' % top, bad or 'нигде')
