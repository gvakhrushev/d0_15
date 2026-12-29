"""С4. Формула (8) целиком, включая переход между уровнями и срезку.

Прямые разности от массивов значений. В качестве сопоставления берём
те же гладкие профили, записанные в узлы без коррекции двух чётностей.
"""
from fractions import Fraction
from functools import lru_cache
from math import comb

import numpy as np

from tents import hat, line

THETA = 1/32
DEPTH = 16
WIDTH = 64
# Кусочно-полиномиальный переход класса C^5 от 0 к 1 и его интеграл.
POLY = np.polynomial.Polynomial([0]*6+[2772*(-1)**i*comb(5, i)/(6+i) for i in range(6)])
PRIMITIVE = POLY.integ()
SLOPE = POLY.deriv()
assert abs(PRIMITIVE(1)-.5) < 1.e-10 and abs(POLY(1)-1) < 1.e-10


def smooth_step(x):
    return POLY(np.clip(x, 0, 1))


def f0(t):
    # На каждом интервале между отсчётами квадрат лежит между значениями
    # g на концах. Отступив на 1/32 от краёв, теряем не более 1/16.
    nodes = np.arange(97)/32
    vals = np.sqrt(np.minimum(1, np.minimum(nodes, 3-nodes)))
    vals[1] = vals[-2] = 0
    area = np.r_[0, np.cumsum((vals[1:]+vals[:-1])/64)]
    x = np.clip(32*t, 0, 96)
    k = np.minimum(95, x.astype(int))
    z = x-k
    diff = vals[k+1]-vals[k]
    return vals[k]+diff*smooth_step(z), area[k]+(vals[k]*z+diff*PRIMITIVE(z))/32


def primitive(y, h):
    assert len(y) % 2 == 0
    assert max(abs(y[::2].sum()), abs(y[1::2].sum())) < 1.e-10
    result = np.zeros_like(y)
    result[1::2] = 2*h*np.cumsum(y[::2])
    result[2::2] = 2*h*np.cumsum(y[1:-1:2])
    assert np.max(abs((np.roll(result, -1)-np.roll(result, 1))/(2*h)-y)) < 1.e-10
    return result


def H(x, h):
    t = np.arange(0, 32, h)
    first, area = f0(t-8)
    second, mass = f0(t-16)
    y = first-second
    if h >= 4:
        assert np.max(abs(y)) == 0
        data = np.zeros_like(y)
    else:
        data = primitive(y, h)
    ix = np.rint(x/h).astype(int) % len(y)
    return (area-mass)[ix], y[ix], data[ix]


def R(x, h):
    t = np.arange(0, 32, h)
    vals = np.zeros((len(t), 3))
    for shift in [8, 16]:
        vals += np.array([line(Fraction(float(a-shift)), DEPTH) for a in t], dtype=float)
    r, derivative, g = vals.T
    if h >= 2:
        data = np.zeros_like(t)
    else:
        target = derivative.copy()
        for p in (0, 1):
            chosen = (np.arange(len(t)) % 2 == p)
            active = chosen & (t >= 4) & (t < 24)
            target[active] -= derivative[chosen].sum()/active.sum()
        data = primitive(target, h)
    ix = np.rint(x/h).astype(int) % len(t)
    return r[ix], derivative[ix], g[ix], data[ix]


@lru_cache(None)
def hat_table(h):
    t = np.arange(-4, 4, h)
    b, derivative = np.array([hat(Fraction(float(a)), DEPTH) for a in t], dtype=float).T
    return b, derivative, primitive(derivative, h)


def B(x, h):
    d = min(1, h)
    entries = hat_table(d)
    ix = np.rint((np.clip(x, -3, 3)+4)/d).astype(int)
    return entries[0][ix], entries[1][ix], entries[2][ix] if h <= 1 else 0.


def tensor(x, y, h):
    value = np.zeros((x.size, y.size))
    dx, dy, grid = (np.zeros_like(value) for _ in range(3))
    for shift in (8, 16):
        for a, b, sign in ((1, 1, 1), (2, 0, -1)):
            U, Ux, Uh = B(x-shift-a, h)
            V, Vy, Vh = B(y-shift/4-b, h)
            value += sign*U*V
            dx += sign*Ux*V
            dy += sign*U*Vy
            grid += sign*Uh*Vh
    return value, dx, dy, grid


def central(values, h):
    return ((values[2:, 1:-1]-values[:-2, 1:-1])/(2*h),
            (values[1:-1, 2:]-values[1:-1, :-2])/(2*h))


def distance(a, b):
    return max(np.max(abs(u-v)) for u, v in zip(a, b))


def rectangle(h, start, end):
    # Коэффициенты mu=nu=I=1. c=0, lambda=1. Линейная часть
    # точно воспроизводится центральной разностью и вынесена из вычислений.
    x = np.arange(-h, 32+h, h)[:, None]
    y = np.arange(start-h, end+h, h)[None, :]
    z = y-x/4
    t = (abs(z)-WIDTH/2)/(WIDTH/2)
    chi = 1-smooth_step(t)
    dchi = -np.sign(z)*SLOPE(np.clip(t, 0, 1))/(WIDTH/2)
    X, f, Xh = H(x, h)
    Y, g, Yh = H(4*y, 4*h)
    r, dr, normal, rh = R(x, h)
    T, Tx, Ty, Th = tensor(x, y, h)
    a = THETA
    U = -a*(X+Y/2)
    V = a*(X-Y)/4-a*a*r
    exact = (chi*(-a*f)-dchi*U/4, chi*(-2*a*g)+dchi*U,
             chi*(a*f/4-a*a*dr)-dchi*V/4+a*a*Tx, chi*(-a*g)+dchi*V+a*a*Ty)
    if start == -4:
        select = np.nonzero(z == 0)
        j = select[0]
        bl = 1+a*f[j, 0]
        al = 1-a*f[j, 0]+a*a*normal[j, 0]
        assert np.max(abs(normal[j, 0]-f[j, 0]**2)) < .08
        assert np.max(abs((chi*V+a*a*T)[select])) < 1.e-12
        truth = (1-bl, 2-2*bl, (1-al)/4, al-1)
        assert distance([p[select] for p in exact], truth) < 1.e-12
    truth = [p[1:-1, 1:-1] for p in exact]
    raw = central(chi*U, h)+central(chi*V+a*a*T, h)
    grid = central(-chi*a*(Xh+Yh/2), h)+central(chi*(a*(Xh-Yh)/4-a*a*rh)+a*a*Th, h)
    assert np.min((-1/4+grid[2])*(-2+grid[1])-(1+grid[3])*(-1+grid[0])) > 1.35
    return grid, raw, distance(grid, truth)/h


def run():
    print('h in units of lambda. Old gradients divided by old h')
    print('    h    grad error/h   old corrected   old raw')
    previous = {}
    old_peak = raw_peak = 0
    for j in range(-2, 7):
        h = 2.**-j
        err = old = raw = 0
        for span in ((-4, 12), (40, 48)):
            grid, naive, error = rectangle(h, *span)
            err = max(err, error)
            if span in previous:
                before, uncorrected = previous[span]
                old = max(old, distance(before, [p[::2, ::2] for p in grid])/(2*h))
                raw = max(raw, distance(uncorrected, [p[::2, ::2] for p in naive])/(2*h))
            previous[span] = (grid, naive)
        old_peak, raw_peak = max(old_peak, old), max(raw_peak, raw)
        print(f'{h:7g}  {err:13.6g}  {old:13.6g}  {raw:12.6g}' if j > -2
              else f'{h:7g}  {err:13.6g}              -             -')
    assert old_peak < .01 and raw_peak > 10*old_peak
    print('raw/corrected peak ratio exceeds 10. All sampled J > 1.35')


if __name__ == '__main__':
    run()
