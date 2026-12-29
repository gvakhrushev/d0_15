"""К B56. Масса 1 при других выборах времени T = t + H(r) и отрицательная масса. Определения в flux_check.py.
Поток печатается со знаком для A = вдоль времени (A_00) и наибольший по всем A."""
import numpy as np
from flux_check import *
def neg(x):
    r = R(x, 3); n = x[..., 1:]/r[..., None]; f = 1+2/r; E = np.zeros(x.shape+(4,)); E[..., 0, 0] = np.sqrt(f)
    E[..., 1:, 1:] = np.eye(3)+(1/np.sqrt(f)-1)[..., None, None]*n[..., None]*n[..., None, :]; return Eg(E)
v = lambda r: np.sqrt(2/r)
C = [('H = 0', schw()), ("H' = -1/2", schw(lambda r: -.5+0*r)), ("H' = -v", schw(lambda r: -v(r))), ("H' = -v/2", schw(lambda r: -v(r)/2)), ("H' = -v^2", schw(lambda r: -v(r)**2)), ("H' = 2v", schw(lambda r: 2*v(r))), ('масса -1', neg)]
for name, e in C:
    try: o = [flux(e, 3, r) for r in (.1, .01, .001)]
    except AssertionError as a: print('  %-12s %s' % (name, a)); continue
    print('  %-12s A_00: %s | наибольший: %s | ошибка связи %.0e' % (name, ' '.join('%9.4g' % q[0][0, 0] for q in o), ' '.join('%9.4g' % abs(q[0]).max() for q in o), max(q[1] for q in o)))
