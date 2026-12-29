"""К HIDDEN_RU.md, счёт. Определения в hidden_lib.py. Запуск: hidden.py"""
import sys, itertools
import numpy as np
from hidden_lib import *
from rows import site_rows
ok = True
tests = [('линия во времени, плохие имена', names(3), 3, 0), ('линия, масса 1 (Шварцшильд)', mass(1.), 3, 1), ('поверхность, плохие имена', names(2), 2, 0), ('поверхность, угол 0,8 от полного', cone(.8), 2, 1), ('то же в вырожденных именах', cone(.8, 2), 2, 1),
         ('поверхность, угол двойной', cone(2.), 2, 1), ('стена, гладкая, имя x^3', wall(0., 2), 1, 0), ('стена с источником', wall(.5), 1, 1), ('то же, имя x^3', wall(.5, 2), 1, 1)]
print('1. Поток J_r, наибольшая составляющая'); R = (.1, .01, .001)
for name, e, k, src in tests:
    J = [abs(flux(e, k, r)).max() for r in R]; good = (J[-1] > .1) if src else (J[-1] < 1e-2 and J[-1] < .5 * J[0] + 1e-6); ok &= good; print('   %-36s r = 0,1; 0,01; 0,001: %.3g  %.3g  %.3g  %s' % (name, *J, '' if good else '<-- не то'))
print('2. Шаги 2^-4, 2^-7, 2^-10. Наибольшие строки в мере контракта в узлах у особого места, свои шаги')
PC = np.array([.3, .3137, .3719, .4093])                             # особое место, не узел; числа без симметрии, чтобы ребро не поворачивало рамку ровно на пол-оборота
class Rec:
    def __init__(s, e, h): s.f, s.h = e, h
    def e(s, p): return s.f(p - PC)
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):                                              # точный перенос: произведение по 32 частям ребра
        r = np.broadcast_to(r, p.shape[:-1]); n = I4[r]; x0 = p - PC - n * s.h / 2; R = np.broadcast_to(I4, r.shape + (4, 4)); M = 32
        for m in range(M): o = omega(s.f, x0 + n * (s.h * (m + .5) / M)[..., None] if np.ndim(s.h) else x0 + n * (s.h * (m + .5) / M), s.h * 1e-4 * np.ones(r.shape)); k = s.h / M * np.take_along_axis(o, r[..., None, None, None], -3)[..., 0, :, :] / 2; R = R @ np.linalg.solve(I4 - k, I4 + k)
        return 2 * np.linalg.solve(T(R + I4), T(R - I4)).swapaxes(-1, -2)
class Flat(Rec):
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
for name, e, k, src in tests:
    out = []
    if 'масса' in name: continue                                    # буст за шаг слишком велик для точности чисел, см. вакуум Казнера в road.py
    flat = 'плохие' in name; e = names(k, True) if flat else e       # плоская область: рамка, где переносы точно единичные
    for j in (4, 7, 10):
        h = 2.**-j; c = np.floor(PC / h); g = [range(0, 2) if k == 3 else range(-1, 3)] * k; n = np.array([(0,) + q + (0,) * (3 - k) for q in itertools.product(*g)], float); q = site_rows((Flat if flat else Rec)(e, h), (c + n) * h, h, eta); out.append([abs(v).max() * w for v, w in zip(q, (1, h, 1, h))])
    o = np.array(out); print('   %-36s e: %s | связь: %s | y: %s' % (name, ' '.join('%.0e' % v for v in o[:, 0]), ' '.join('%.0e' % v for v in o[:, 1]), ' '.join('%.0e' % v for v in o[:, 3])))
    m = o.max(1); ok &= (m[-1] > 1 and m[-1] > m[0] / 2) if src else (m[-1] < .3 * m[0] or m[-1] < 1e-6)
print('выполнено:', bool(ok)); sys.exit(not ok)
