"""К LIGHT_NAMES_RU.md. dini: растяжение при суммируемых размахах ограничено, при постоянных растёт; sidon: редкие масштабы вдоль оси:
размах суммы равен сумме размахов; jitter: дрожание размаха h^s вдоль двух осей даёт источник порядка h^(2s-1)."""
import sys
import numpy as np
import frame
def jacv(p, m, ths):                              # как frame.jac, но свой размах на каждом масштабе
    q = frame.Q; J = np.zeros((len(p), 2, 2)); J[:] = np.eye(2); P, M = p.copy(), m.copy(); w = 2 * np.pi
    for n in range(len(ths), 0, -1):              # только линия p = 0
        l = q**-float(n); r = np.cos(w * M / l); S = np.sin(w * M / l) / w; D = np.zeros_like(J); D[:, 0, 0] = 1 / (1 - ths[n - 1] * r); D[:, 1, 1] = 1 - ths[n - 1] * r; M = M - ths[n - 1] * l * S; J = D @ J
    return J[:, 0, 0]
def dini():
    m = np.random.default_rng(0).random(400000); out = {}
    for nm, f in (('постоянный 0,15', lambda n: .15), ('0,3/корень(n)', lambda n: .3 / n**.5), ('0,3*2^(-n/2)', lambda n: .3 * 2**(-n / 2))):
        v = [jacv(0 * m, m, [f(n) for n in range(1, N + 1)]) for N in (2, 4, 8, 14)]; out[nm] = [x.max() for x in v]; b = np.prod([1 / (1 - f(n)) for n in range(1, 15)])
        print(f'dini, размах {nm}: наибольшее растяжение при 2, 4, 8, 14 масштабах:', ' '.join('%.2f' % x for x in out[nm]), '; среднее:', ' '.join('%.3f' % x.mean() for x in v), f'; граница произведением {b:.2f}')
    c = out['0,3*2^(-n/2)']; return c[-1] < 1.05 * c[-2] and out['постоянный 0,15'][-1] > 1.5 * out['постоянный 0,15'][1]
def sidon():
    x = np.random.default_rng(1).random(2000000); ok = True
    for N in (2, 4, 6):
        t = np.array([1 / (n + 1) for n in range(N)]); s = sum(t[n] * np.cos(2 * np.pi * 16**n * x) for n in range(N)); ok &= s.max() > .85 * t.sum(); print(f'sidon: {N} редких масштабов: наибольшее {s.max():.3f}, сумма размахов {t.sum():.3f}')
    return ok
def jitter():
    ok = True
    for s in (.25, .5, .75):
        r = []
        for n in (6, 10, 14):                     # e = 1 + z1 l1 f + z2 l2 g: разность e^0 ^ e^1 на шаг, смешанная часть
            h = 2.**-n; th = h**s; i = np.arange(64); X, Y = np.meshgrid(i, i, indexing='ij'); f = th * np.sin(2.1 * (X + Y)); g = th * np.cos(1.7 * (X - Y)); p = f * g; r.append(np.sqrt(np.mean((np.roll(p, -1, 0) - np.roll(p, 1, 0))[1:-1]**2)) / (2 * h))
        a = np.log2(r[2] / r[0]) / 8; ok &= abs(a - (1 - 2 * s)) < 1e-9; print(f'jitter: размах h^{s}: источник при h = 2^-6, 2^-10, 2^-14:', ' '.join('%.3g' % v for v in r))
    return ok
if __name__ == '__main__':
    r = [dini(), sidon(), jitter()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
