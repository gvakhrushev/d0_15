"""C1. Хранение рёбер, сингулярная полоса и нелинейные добавки.
Точная арифметика коэффициентов до вывода чисел и значений sin, cos.
"""
from collections import defaultdict
from fractions import Fraction as Q
from math import cos, pi, sin

from receipts import ORIGIN, cayley, change, mul, reading, skew, unpack


def node_and_wire(n, case):
    node, wire = reading(n, case)
    fine, halves = reading(2*n, case)
    u = change(ORIGIN, 0, 1)
    e, _, _ = unpack(node(ORIGIN))
    v, _, _ = unpack(node(u))
    k = skew(wire(ORIGIN, 0))
    sub = mul(cayley(skew(halves(ORIGIN, 0))), cayley(skew(halves(u, 0))))
    full = cayley(k)
    gap = max(abs(x-y) for x, y in zip(node(u), fine(change(u, 0, 1))))
    gap = max(gap, max(abs(x-y) for r1, r2 in zip(full, sub) for x, y in zip(r1, r2)))
    val = n*(v[3][2]-e[3][2])**2
    link = n*k[0][3]**2
    assert min(link, val) >= Q(2**(n.bit_length()//5), 16384)
    assert gap < Q(10, n**3)
    return val, link, gap*n


def add(x, y):
    out = defaultdict(Q, x)
    for k, a in y.items():
        out[k] += a
    return out


def times(x, y, n):
    out = defaultdict(Q)
    for (r, s), a in x.items():
        for (t, u), b in y.items():
            out[(r+t) % n, (s+u) % n] += a*b
    return out


def level(j):
    return 2**(8*j*j), Q(1, 2**(3*j*j+6))


def coeffs(j, diagonal):
    """Спектр в сеточных узлах, с точным сворачиванием хвоста в константу.

    Постоянную опускаем. В aliases проверяется, что её вклад равен нулю.
    """
    big, _ = level(j)
    n = 128*big
    out = defaultdict(Q)
    for i in range(1, j+1):
        k, amp = level(i)
        for sign in (-1, 1):
            out[(sign*k) % n, (sign*k*diagonal) % n] += amp/2
    assert level(j+1)[0] % n == 0
    return out


def aliases(j):
    k, amp = level(j)
    n = 128*k
    f, g = coeffs(j, 0), coeffs(j, 1)
    assert (2*k, k) not in f and (2*k, k) not in g and (2*k, 0) not in f
    one = {(0, 0): Q(1)}
    # G00=(1+f+g)^2. Смешанная мода у G11=(1+g)^2+1 отсутствует.
    e00 = add(add(one, f), g)
    sig = times(e00, e00, n)[2*k, k]
    assert sig == amp*amp/2
    assert times(add(one, g), add(one, g), n)[2*k, k] == 0
    # Другой пример. Линейная часть G11 в симметричной рамке равна -4 f^2.
    lin = -4*times(f, f, n)[2*k, 0]
    assert lin == -amp*amp
    t = 2*pi/128
    return (float(sig*n)*abs((cos(2*t)-cos(t))*sin(t)/2),
            float(-lin*n)*abs((cos(2*t)-1)*sin(2*t)/2))


if __name__ == '__main__':
    print('One edge u=0→h at v=0, node+composed R compared with next dyadic level')
    print('case       j      |Δe2_3|²/h       |K03|²/h      max(P error)/h')
    for case in ('boost', 'matter'):
        for j in (10, 20, 40, 80, 100):
            data = node_and_wire(2**j, case)
            print(f'{case:8} {j:3}   '+'   '.join(f'{float(x):.8e}' for x in data))
    print('Two different records. Absolute Fourier coefficients at n=128 N')
    print('log2(N)     M0/h (metric)      M1/h (linearized)')
    for j in (1, 2, 3, 4, 5):
        m0, m1 = aliases(j)
        print(f'{8*j*j:6}      {m0:.8e}      {m1:.8e}')
