"""К HIDDEN_RU.md, раздел 2. Своя сверка контрпримеров B56: стена s = 0 в именах y = y' + f(y')|s|, f = 2 tg(c y'); поток в рамке E(g) и в рамке по нормали к стене.
Метрика dt^2 - ds^2 - N^2 dy^2 - dz^2, N = 1 + m|s|, m = 0 плоская область. Место y' = 0,4."""
import numpy as np
from hidden_lib import flux, spd, I4
Y = .4
def rec(m, c, normal):
    def e(x):
        s, y = x[..., 1], x[..., 2] + Y; f, f1 = 2 * np.tan(c * y), 2 * c / np.cos(c * y)**2; N = 1 + m * abs(s); D = np.zeros(x.shape + (4,)); D[..., 0, 0] = 1; D[..., 1, 1] = 1; D[..., 2, 1] = N * f * np.sign(s); D[..., 2, 2] = N * (1 + f1 * abs(s)); D[..., 3, 3] = 1; return D if normal else spd(D)
    return e
ok = True
for name, m, c, want in (('плоская, сдвиг', 0., .25, 0.), ('излом, без сдвига', .5, 0., 1.), ('излом, сдвиг', .5, .25, 1.), ('излом, обратный сдвиг', .5, -.25, 1.), ('излом, сдвиг -1', .5, -.5, 1.)):
    r = [[abs(flux(rec(m, c, n), 1, q)).max() for q in (.1, .01, .001)] for n in (False, True)]; print('%-22s E(g): %s | по нормали: %s' % (name, *(' '.join('%.3f' % v for v in z) for z in r))); ok &= abs(r[1][-1] - want) < .01
print('выполнено:', bool(ok))
