"""К B56. Стена и нить в именах, где место плохое (обратный репер растёт), и поток в рамке, приложенной к стене.
Определения в flux_check.py. Стена: s = u|u|^p/(p+1). Место y = 0,4."""
import numpy as np
import flux_check as fc
from flux_check import *
def deg(e0, p):
    """те же 1-формы в имени u вместо s; e0 даёт 1-формы без выбора рамки"""
    def th(x):
        u = x[..., 1]; z = x.copy(); z[..., 1] = u*abs(u)**p/(p+1); E = e0(z).copy(); E[..., :, 1] *= (abs(u)**p)[..., None]; return E
    return th
def rawwall(k, c, y0):
    def th(x):
        s, yp = x[..., 1], x[..., 2]+y0; f, df = 2*np.tan(c*yp/2), c/np.cos(c*yp/2)**2; E = np.zeros(x.shape+(4,)); E[...] = I4; F = 1+k*abs(s)
        E[..., 2, 2] = F*(1+df*abs(s)); E[..., 2, 1] = F*f*np.sign(s); return E
    return th
def adapted(t):
    """рамка, у которой первая ось есть нормаль к слоям s = const: E верхнетреугольная по (y, z, t)"""
    def e(x):
        th = t(x); g = np.einsum('...ai,ab,...bj->...ij', th, eta, th); gi = np.linalg.inv(g); E = np.zeros_like(g); E[..., 1, 1] = 1/np.sqrt(-gi[..., 1, 1]); E[..., 0, 0] = 1; E[..., 3, 3] = 1
        q = np.sqrt(-g[..., 2, 2]); E[..., 2, 2] = q; E[..., 2, 1] = -g[..., 2, 1]/q; return E
    return e
for k, c in ((0., .5), (.5, 0.), (.5, .5), (.5, -1.)):
    print('наклон %.1f, сдвиг имён %.1f%s' % (k, c, ', источника нет' if k == 0 else ''))
    for label, e in (('рамка E(g), имя s', lambda x: Eg(rawwall(k, c, .4)(x))), ('рамка E(g), имя u, s = u|u|^2/3', lambda x: Eg(deg(rawwall(k, c, .4), 2)(x))), ('рамка по нормали, имя s', adapted(rawwall(k, c, .4))), ('рамка по нормали, имя u', adapted(deg(rawwall(k, c, .4), 2)))):
        o = [flux(e, 1, r) for r in (.1, .01, .001)]; print('   %-34s %s  ошибка связи %.0e' % (label, ' '.join('%9.3g' % abs(q[0]).max() for q in o), max(q[1] for q in o)))
