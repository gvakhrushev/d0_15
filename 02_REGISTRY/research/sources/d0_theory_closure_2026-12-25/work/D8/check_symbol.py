"""Д8. Тождество над Q(i)[q₀^±1,…,q₃^±1,g₀₀,…,g₃₃] для всех 48 петель.

Варьируем (Ск21–23) в рамке θ=const, R=I при свободных F,z.
Узлы в целых шагах. q_i = exp(-i k_i/2), середина имеет целые степени.
Строки A, φ, X. Столбцы F и четыре компоненты z для одной мерки.
"""

from itertools import combinations, permutations, product
from math import prod

import sympy as s

axes = range(4)
pairs = list(combinations(axes, 2))
eye = s.eye(4)
skew = [eye[:, i] * eye[:, j].T - eye[:, j] * eye[:, i].T for i, j in pairs]


def paths():
    for i, j in permutations(axes, 2):
        for a, b in product((-1, 1), repeat=2):
            yield i, j, a, b


def loop_matrix(g, q, drop_first=False):
    def phase(p):
        return prod(q[i] ** int(p[i]) for i in axes)

    out = s.zeros(41, 5)
    generators = [x * g for x in skew]
    for num, (i, j, a, b) in enumerate(paths()):
        if drop_first and num == 0:
            continue
        weight = s.Rational(a * b, 8)
        p = s.zeros(4, 1)
        for r, sign in [(i, a), (j, b), (i, -a), (j, -b)]:
            end = p + sign * eye[:, r]
            middle = p + end
            edge = weight * sign * phase(middle)
            node = weight * sign * (phase(2 * p) + phase(2 * end)) / 2
            for row, col, orient in [(i, j, 1), (j, i, -1)]:
                out[4 * row + r, col + 1] += orient * node
                if row == r:
                    out[16, col + 1] += orient * node
            for slot, gen in enumerate(generators):
                loc = 17 + 6 * r + slot
                out[loc, 0] += 2 * edge * skew[slot][i, j]
                # Поворот действует на полшага стороны и весь остаток.
                shift = gen * (sign * eye[:, r] / 2 - end)
                out[loc, j + 1] += edge * shift[i]
                out[loc, i + 1] -= edge * shift[j]
            p = end
        assert p == s.zeros(4, 1)
    return out


def formula(g, sine, cosine, half_cos, half_sin):
    out = s.zeros(41, 5)
    D = [(1 + a) / 2 for a in cosine]
    for i in axes:
        for j in axes:
            out[4 * i + j, j + 1] -= s.I * D[j] * sine[i]
            out[4 * i + i, j + 1] += s.I * D[i] * sine[j]
        out[16, i + 1] = -s.I * (D[i] - sum(D)) * sine[i]
    for slot, x in enumerate(skew):
        h = x * g
        for r in axes:
            loc = 17 + 6 * r + slot
            for i in axes:
                out[loc, 0] -= 2 * s.I * half_cos[r] * sine[i] * x[i, r]
                a = half_cos[r] * cosine[i]
                b = half_sin[r] * sine[i] / 2
                out[loc, i + 1] += a * h[r, i] - b * h[r, r]
                out[loc, r + 1] += b * h[i, r] - a * h[i, i]
    return out


def joined(a):
    # Общая вариация репера, обе отдельные φ, X. В строке y нуль.
    mat = s.zeros(74, 9)
    for index in (0, 1):
        for i in range(41):
            row = i if i < 16 else (64 + index if i == 16 else 16 + 24 * index + i - 17)
            mat[row, 0] += a[i, 0]
            mat[row, 1 + 4 * index : 5 + 4 * index] = a[i, 1:5]
    return mat


def check_laurent():
    q = s.symbols("q:4", nonzero=True)
    g = s.Matrix(4, 4, lambda i, j: s.Symbol("g%d%d" % (min(i, j), max(i, j))))
    a = loop_matrix(g, q)
    b = formula(
        g,
        [(x**-2 - x**2) / (2 * s.I) for x in q],
        [(x**-2 + x**2) / 2 for x in q],
        [(1 / x + x) / 2 for x in q],
        [(1 / x - x) / (2 * s.I) for x in q],
    )
    diff = (a - b).applyfunc(s.expand)
    assert diff == s.zeros(41, 5), [(i, x) for i, x in enumerate(diff) if x][:1]
    assert joined(a) - joined(b) == s.zeros(74, 9) or (joined(a) - joined(b)).applyfunc(
        s.expand
    ) == s.zeros(74, 9)
    print("loops=48 Laurent variables=4 metric entries=10 rows=41x5 joined=74x9 exact")


def check_controls():
    g = s.diag(s.Rational(1, 3), -1, -1, -1)
    one_third = s.Rational(1, 3)
    sn = 2 * s.sqrt(2) / 3
    mat = joined(
        formula(g, [sn] * 4, [one_third] * 4, [s.sqrt(2 * one_third)] * 4, [s.sqrt(one_third)] * 4)
    )
    mode = s.Matrix([0, 3, -1, -1, -1, -3, 1, 1, 1])
    assert (mat * mode).applyfunc(s.expand) == s.zeros(74, 1)
    assert mat.rank() == 8
    parent = s.chebyshevt(4, one_third)
    assert parent == s.Rational(17, 81)
    assert [s.chebyshevt(4, val) for val in (-1, 0, 1)] == [1, 1, 1]
    g = s.diag(1, -1, -1, -1)
    zero = joined(loop_matrix(g, [s.S.One] * 4))
    assert zero.rank() == 8 and zero[:, 0] == s.zeros(74, 1)
    odd = joined(loop_matrix(g, [s.I, 1, 1, 1]))
    assert odd[:, 0] == s.zeros(74, 1)
    q = [s.Rational(2), s.Rational(3), s.Rational(5), s.Rational(7)]
    assert joined(loop_matrix(g, q)).rank() == 9
    assert loop_matrix(g, q, True) != loop_matrix(g, q)
    print("controls: cos=1/3 rank=8 T4=17/81; zero rank=8; pi hides F; missing loop detected")


if __name__ == "__main__":
    check_laurent()
    check_controls()
