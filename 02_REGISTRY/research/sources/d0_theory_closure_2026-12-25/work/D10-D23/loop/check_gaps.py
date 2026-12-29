"""Д18. Пропуски выпусков и две различные подготовки на той же шкале."""
import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from pathlib import Path

import mpmath as mp
import sympy as sp

owner = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18")
for root in Path(__file__).resolve().parents:
    if (root / owner / "check_gr_execution.py").is_file():
        sys.path.insert(0, str(root / owner))
        break
import check_gr_execution as recorder  # noqa: E402


def schedule():
    # Конечные расписания с разной границей доступа, в том числе пустое.
    for read in (set(), {1, 2, 3}, {i*i for i in range(200)}):
        end = 0
        for r in range(1, 7):
            length = 2**r
            start = max(end+r+1, length+r, r**6)
            while not read.isdisjoint(range(start-r, start+2*length+r+1)):
                start += 1
            end = start+2*length+r
            assert end <= 3*start and start >= r**6
            height = [Q(min(i, 2*length-i), length) for i in range(2*length+1)]
            assert height[0] == height[-1] == 0 and height[length] == 1
            assert all(abs(a-b) == Q(1, length) for a, b in zip(height, height[1:]))
            assert all(start+i+d not in read for i, v in enumerate(height) if v
                       for d in range(-r, r+1))
    x, root = Q(3, 4), Q(5, 4)
    assert root**2 == 1+x*x
    m = 2/root-1
    u, v = m*(1-x*x)/(1+x*x), m*2*x/(1+x*x)
    assert (u, v) == (Q(21, 125), Q(72, 125))
    assert 2*v*(1-u) and 1/(u*u+v*v) == Q(25, 9)
    print("3 calendars, 6 blocks each. Apex means (21,+/-72)/125, kappa=25/9.")


def profile(n, factor, digits):
    # Пример на вершине первого блока, r=1. Численная подготовка,
    # затем только целочисленные выдачи и рациональная проверка центров.
    m, unit = n**6, 2*isqrt(n)
    c, d, center = mp.mpf(1)/16, mp.mpf(1)/128, mp.mpf(1)/32

    def b(u):
        if u <= d or not factor:
            return c
        t = u/d-1
        chi = 1 if t >= 1 else 1/(1+mp.exp(1/t-1/(1-t)))
        x = 3*chi*factor*mp.mpf(1)/4
        y = x*mp.sin(16*(u-center))
        return c*(1+1j*x)*(1+1j*y)/((1-1j*x)*(1-1j*y))

    def odd(v):
        return 2*int(mp.floor(v*m/2))+1

    with mp.workdps(digits):
        gamma = mp.sqrt(mp.mpf(3)/2)*c
        phi0 = mp.quad(b, [0, d, 2*d, center])

    @lru_cache(None)
    def sample(t):
        with mp.workdps(digits):
            u = center+mp.mpf(t)/(2*n)
            phi = phi0+mp.quad(b, [center, u])
            frame = 1/mp.cosh(gamma*u)
            q = -gamma*mp.tanh(gamma*u)
            data = [0]*74
            for i in (0, 5, 10, 15):
                data[i] = odd(frame)
            for a, coord in enumerate((mp.re, mp.im)):
                value = coord(b(u))
                data[64+a] = odd(mp.exp(coord(phi)))
                z = unit*int(mp.nint(4*m*value/(frame*unit)))
                data[66+4*a:68+4*a] = z, -z
                k = odd((q+value)/n)
                for pos in (0, 6, 13, 15, 20, 22):
                    data[16+24*a+pos] = k
            return tuple(data)
    return lambda x: sample(x[0]+x[1])


def price(n, data, a):
    # 48 подписанных слов (Ск21–23,35). Начало u=1/32, e пропорционален I.
    m, scale = n**6, n**12*isqrt(n)
    eye, eta = sp.eye(4), sp.diag(1, -1, -1, -1)
    gen = [sp.Matrix(t.astype(int).tolist()) for t in recorder.scene.old.bases]

    def node(t):
        return data((t, 0, 0, 0))

    r = node(0)[0]
    refs = sp.Matrix(node(0)[66+4*a:70+4*a])

    @lru_cache(None)
    def edge(t, i, sign):
        h = sign*int(i < 2)
        end = t+2*h
        k = 16+24*a+6*i
        raw = sum((v*g for v, g in zip(node(t+h)[k:k+6], gen)), sp.zeros(4))
        R = (2*m*eye-sign*raw).inv()*(2*m*eye+sign*raw)
        B = R*sp.Rational(node(end)[64+a], node(t)[64+a])
        shift = sign*(node(t)[0]*eye+node(end)[0]*B)[:, i]/(2*n*m)
        return end, B, shift

    words = []
    for i, j in permutations(range(4), 2):
        for s, t in product((-1, 1), repeat=2):
            p, P, y = 0, eye, sp.zeros(4, 1)
            for axis, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                p, B, v = edge(p, axis, sign)
                P, y = P*B, y+P*v
            assert p == 0
            V = scale*(m*P*eta+y*refs.T)/r
            x, z = V[i, j], V[j, i]
            if (i < 2) != (j < 2):
                assert x.q % 2 and z.q % 2
            words.append(s*t*(sp.floor(x+sp.S.Half)-sp.floor(z+sp.S.Half)))
    assert len(words) == 48 and sum(words) == 0 and any(words)


if __name__ == "__main__":
    schedule()
    n = 4**8  # s_1=6, L_1=2. Локальная проверка, без заявления порога j_*.
    slots = 16*192*3*(16*n**12*isqrt(n))**3*(n//16)**4
    pairs = []
    for factor in (0, 1):
        a, b = profile(n, factor, 58), profile(n, factor, 82)

        def read(x):
            result = a(x)
            assert result == b(x)
            return result

        for mark in (0, 1):
            price(n, read, mark)
        rows = recorder.issued_differences(n, read, recorder.late_marker_table(),
                                           widths=(n**6, n**12*isqrt(n)))
        assert len(rows) == 74 and all(len(row) == 2 for row in rows)
        assert max(abs(x) for row in rows for x in row) < slots
        pairs.append(rows)
        print(f"n={n}, height={factor}: 2 x 48 words sum to 0 separately, 148 sides pass.")
    assert pairs[0] != pairs[1]
    print("The signed integer increments distinguish these two profiles.")
