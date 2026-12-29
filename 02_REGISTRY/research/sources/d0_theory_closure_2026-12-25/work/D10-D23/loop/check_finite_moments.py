"""Д18. Стыки смен знака, локальный переход, исходные целые платы двух выпусков."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

import sympy as sp

from check_one_meter import IDENT, fixed, nearest, price, series, transport


C = Q(1, 4)
V = Q(3, 5), Q(4, 5)
W = -V[1], V[0]
FRACTION = Q(1, 4)
MEAN = 1 - 2 * FRACTION


def cancellation():
    x, a = sp.symbols("x a", real=True)
    quarters = x, 1 - x, -x, x - 1
    assert sp.simplify(sum(sp.sin(a * z) for z in quarters)) == 0
    for fun in (sp.sin, sp.cos):
        assert sp.simplify(sum(fun(sp.pi * z) for z in quarters)) == 0
    assert sum(z*z for z in V) == sum(z*z for z in W) == 1
    assert sum(u*v for u, v in zip(V, W)) == 0
    assert 3*C*C == (3*(MEAN*C)**2) * 4
    early = (Q(1, 256), Q(2, 256))
    late = (Q(6, 256), Q(7, 256))
    assert late[1] < Q(1, 32) and late[0]-early[1] == Q(4, 256)
    assert late[1]-late[0] == early[1]-early[0] == Q(1, 256)
    print("Quarter cancellation exact on all three legs. "
          f"Ric_uu={3*C*C}, T_uu={3*(MEAN*C)**2}, kappa={1/MEAN**2}.")


def interval(n, i):
    return (2*i + 1 - FRACTION)/(2*n), (2*i + 1 + FRACTION)/(2*n)


def clipped(u, left, right):
    return min(Q(1), max(Q(0), Q(u-left, right-left)))


def calendar():
    """Целые показатели двоек. Без построения мелкой сетки размера 4**J."""
    first, j = 512, 512
    state = {interval(4, i) for i in range(4)}
    previous = None
    stages = 0
    for r in range(2, 7):
        n, duration = 2**r, 6*(1+isqrt(r-1))
        assert state == {interval(n, i) for i in range(n)}
        for i in range(n):
            for scale, index, erase in ((n, i, True), (2*n, 2*i, False), (2*n, 2*i+1, False)):
                active = interval(scale, index)
                initial = {interval(2*n, u) for u in range(2*i)}
                initial.update(interval(n, u) for u in range(i+1, n))
                if erase:
                    initial.add(active)
                elif index == 2*i+1:
                    initial.add(interval(2*n, 2*i))
                assert state == initial and (active in state) == erase
                occupied = sorted(state | {active})
                assert len(occupied) <= 2*n
                assert occupied[0][0] >= Q(1, 8*n) and 1-occupied[-1][1] >= Q(1, 8*n)
                assert all(y[0]-x[1] >= Q(1, 8*n) for x, y in zip(occupied, occupied[1:]))
                b = isqrt(j)
                left, right = b//2-j, b-j
                assert b >= duration and 16*Q(1, 2**(-right)) < Q(1, 8*n)
                if previous:
                    # Супремум разности обрезанных прямых достигается в одном из узлов.
                    end, old_duration, a0, a1, old_state = previous
                    assert j == end+1 and state == old_state
                    diff = max(abs(clipped(z, a0, a1)-clipped(z, left, right))
                               for z in (a0, a1, left, right))
                    assert diff <= Q(old_duration+1, min(a1-a0, right-left))
                width = active[1] - active[0]
                q_out = Q(1, 2**(-right))
                scale0 = Q(1, 2**(j-duration))
                periods = 2**(j-duration-r)
                period = (width-2*q_out)/periods
                assert FRACTION*scale0/4 <= period <= FRACTION*scale0
                if erase:
                    # Для любой константы одна из двух полос даёт большую первообразную.
                    assert periods*period/256 >= FRACTION/(512*n)
                    assert period * 2**(j+duration//2) >= FRACTION*2**(3*duration//2)/2
                    state.remove(active)
                else:
                    state.add(active)
                previous = (j+duration, duration, left, right, state.copy())
                j += duration+1
                stages += 1
        assert state == {interval(2*n, i) for i in range(2*n)}
    print(f"J={first}..{j-1}: {stages} stages, {stages-1} joins including 4 changes of generation.")


def reader(n, k, beta, corrected=True):
    """Локальный линейный участок первого квадранта, theta = pi + beta + k*u."""
    m = n**6

    def trig(t):
        assert abs(t) <= Q(1, 2)
        return series(-t*t, 2), t*series(-t*t, 2, 1)

    cos0, sin0 = trig(beta)

    @lru_cache(None)
    def profile(j):
        u = Q(j, n)
        assert abs(k*u) <= Q(1, 4) and abs(u) <= Q(1, 8)
        cos, sin = trig(beta+k*u)
        slopes = [-C*(v*sin+w*cos) for v, w in zip(V, W)]
        phi = [C*(v*(cos-cos0)-w*(sin-sin0))/k for v, w in zip(V, W)]
        b = series(-3*C*C*u*u/2, 2)
        return slopes, phi, b

    def rounded(z):
        err = Q(1, 2**290)
        assert nearest(m*(z+err)) == nearest(m*(z-err))
        return nearest(m*z)

    @lru_cache(None)
    def read(x):
        j = x[0]//2
        slopes, phi, b = profile(j)
        row = [0]*74
        row[:2], row[4:6] = (m, m//2), (-m, m//2)
        row[10] = row[15] = rounded(b)
        for a in range(2):
            def slope(t):
                return profile(t)[0][a]

            def diff(t):
                return slope(t+1)+slope(t-1)-2*slope(t)

            row[64+a] = rounded(series(fixed(phi[a]), 1))
            row[66+4*a:68+4*a] = (rounded(2*slopes[a]),)*2
            start = 16+24*a
            long = (slope(j)+slope(j+1))/2
            if corrected:
                long -= 3*(diff(j)+diff(j+1))/8
            row[start] = rounded(-long/n)
            db = (profile(j+1)[2]-profile(j-1)[2])/2
            avg = (slope(j+1)+slope(j-1))/2 if corrected else slope(j)
            cross = (db+b*avg/n)/2
            for i in (2, 3):
                pos = start+6*i+i-1
                row[pos], row[pos+2] = rounded(cross), rounded(-cross)
        assert all(type(z) is int and abs(z)+1 < 8*m for z in row)
        return tuple(row)
    return read


def two_steps(n, step):
    largest = 0
    for a in range(2):
        for i, l in permutations(range(4), 2):
            for s, t in product((1, -1), repeat=2):
                z = step(a, ((i, s), (l, t)))+step(a, ((l, -t), (i, -s)))-2*IDENT
                largest = max(largest, max(map(abs, z)))
    assert 0 < largest*n*isqrt(n) < 1


def local_test(n, duration):
    k, beta = isqrt(n)//2, Q(3, duration)
    parent, child = reader(n, k, Q(0)), reader(4*n, k, beta)
    assert price(n, parent) == price(4*n, child) == [(), ()]
    first, next_grid = transport(n, parent), transport(4*n, child)
    two_steps(n, first)
    two_steps(4*n, next_grid)
    largest = 0
    for a in range(2):
        for i in range(4):
            path = ((i, 1),)
            z = first(a, path)-next_grid(a, 4*path)
            largest = max(largest, max(map(abs, z)))
    assert beta/8 < n*largest < beta
    print(f"n={n}, k={k}, angle change={beta}: 2x148 sides, 2x96 S, "
          "8 products of four children, beta/8 < max error/h < beta.")
    if n == 4**10:
        bad = price(n, reader(n, k, Q(0), False))
        assert bad == [(22, 29, 31, 36, 38, 46, 53, 55, 60, 62)]*2
        print("Without both corrections:", bad)


if __name__ == "__main__":
    cancellation()
    calendar()
    for data in ((4**6, 24), (4**8, 48), (4**10, 96)):
        local_test(*data)
