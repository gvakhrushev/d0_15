"""Положение плюса, исходные места и одна внутренняя вариация (Ск35)."""
from fractions import Fraction as Q
from itertools import product, permutations
from math import isqrt, prod

AXES = range(4)
NAMES = (1, 2, 3, 4, -1, -2, -3, -4)  # 1, p, q, pq и партнёры
SIGNS = (-1, 1)


def mul(x, y):
    a, b = abs(x), abs(y)
    if min(a, b) == 1:
        return x * y
    c = -1 if a == b else (9 - a - b) * (1 if (b - a) % 3 == 1 else -1)
    return c if x * y > 0 else -c


def inv(x):
    return x if abs(x) == 1 else -x


def ternary(a, c, d):
    return mul(mul(c, inv(a)), d)


def lost(a, c, d):
    r = ternary(a, c, d)
    return r if r != ternary(a, d, c) else 0


def move_to_b(xs, i):
    return tuple(xs[j ^ i ^ 3] for j in AXES)


def signed_match(xs):
    a, c, d, b = xs
    f = lost(a, c, d)
    return int(b == f) - int(-b == f)


def early(mode, r, side, g):
    if r == 0 or mode == "D":
        sign = (-1) ** side
    else:
        sign = 1
    return side ^ (r == 0 or mode == "X"), sign * mul(r + 1, g)


def check_early():
    def word(start, axes):
        side, g = start
        for axis in reversed(axes):
            side, g = early(mode, axis, side, g)
        return side, g

    for mode, side, g in product(("X", "D"), (0, 1), NAMES):
        start = side, g
        for i, r, t in product(AXES, repeat=3):
            x = word(start, (r, t, i))
            y = word(start, (i, r, t))
            if r == t or i not in (r, t):
                assert x == y
            else:
                j, sign = (t, 1) if i == r else (r, -1)
                b, h = early(mode, j, side, g)
                assert x == (b, sign*h) and y == (b, -sign*h)


def check_origins():
    for t in NAMES:
        def star(x, y):
            return ternary(t, x, y)

        for x in NAMES:
            assert star(x, t) == star(t, x) == x
            assert star(-t, x) == -x
            assert (star(x, x) == t) == (abs(x) == abs(t))
            for g in NAMES:
                assert star(g, star(x, x)) == (g if abs(x) == abs(t) else -g)
                assert star(x, mul(t, g)) == mul(x, g)
        for a, c, d in product(NAMES, repeat=3):
            a_inv = ternary(a, t, t)
            assert star(star(c, a_inv), d) == ternary(a, c, d)
            o = lost(a, c, d)
            if not o:
                continue
            xs = (a, c, d, o)
            assert len(set(map(abs, xs))) == 4
            signs = [1 if star(x, x) == t else -1 for x in xs]
            assert sum(signs[:-1]) - signs[3] == (-4 if abs(t) == abs(o) else 0)
        for mode, side, g in product(("X", "D"), (0, 1), NAMES):
            names = [early(mode, r, side, g)[1] for r in AXES]
            assert [abs(y) == abs(g) for y in names] == [True, False, False, False]
            labels = [mul(r + 1, t) for r in AXES]
            recovered = [ternary(y, g, x) for y, x in zip(names, labels)]
            assert all(abs(y) == abs(t) for y in recovered)
            if side == 0:
                assert recovered == [t] * 4
                assert [early(mode, r, 0, t)[1] for r in AXES] == labels
    for xs in product(NAMES, repeat=4):
        assert all(signed_match(move_to_b(xs, i)) == signed_match(xs) for i in AXES)
    print("origins=8  same_ternary=yes  two_difference_test=yes  X,D=yes  XOR_sign=yes")


def rotation(r, t):
    """Кэли на плоскости (r,3), остальные направления тождественны."""
    a = [[int(j == k) for k in AXES] for j in AXES]
    if r in (1, 2):
        a[r][r] = a[3][3] = (4 - t*t) / (4 + t*t)
        a[r][3] = 4*t / (4 + t*t)
        a[3][r] = -a[r][3]
    return a


def matmul(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def read_loop(r, t, s, u, h, mark=None, shift=0):
    # При y=0, ell=1 в (Ск23) сдвиг G не входит.
    factors = ((r, s), (t, u), (r, -s), (t, -u))
    a = rotation(0, h)
    for j, (axis, sign) in enumerate(factors):
        a = matmul(a, rotation(axis, sign*(h + (shift if j == mark else 0))))
    return [[v if k == 0 else -v for k, v in enumerate(row)] for row in a]


def raw_count(v, scale):
    return 2 * ((scale*v + Q(1, 2)) // 1)


def ledger(v, i, j, direction, scale):
    """Старые числа знаков. Прямое сравнение адресов с их кратностями."""
    length = 16*scale
    column = [direction * raw_count(row[j], scale) for row in v]

    def multiplicity(k, x):
        axis = abs(x)-1
        diff = column[axis] if k == i else 2*scale*int(k == axis)
        return (length + (diff if x > 0 else -diff)) // 2

    cost = cost0 = order_only = 0
    for xs in product(NAMES, repeat=4):
        m = prod(multiplicity(k, x) for k, x in enumerate(xs))
        a, c, d, b = move_to_b(xs, i)
        f = lost(a, c, d)
        cost += 2*m*(b != f)
        cost0 += 2*m*(f != 0)
        if abs(f) == 1:
            order_only += m*signed_match((a, c, d, b))
    assert cost == 488*length**4 - (2*scale)**3*column[i]
    assert cost0 == 192*length**4 and order_only == 0


def check_same_window():
    scale = 4**12
    # Сравнить формы на обоих концах I ± K/2, убрав знаменатель 2M.
    def gram(plus, side):
        h = [[2*4**6*int(i == j) + side*int({i, j} in ({0, 1}, {0, 2}))
              for j in AXES] for i in AXES]
        return [[sum((1 if k == plus else -1)*h[k][i]*h[k][j] for k in AXES)
                 for j in AXES] for i in AXES]

    assert [i for i in AXES if gram(i, 1) == gram(i, -1)] == [0]
    # При нулевых углах и встречах 3,1 последний столбец равен -u_1.
    for xs in [(1, 2, 3, 4), (2, 3, 4, -1)]:
        for i, x in enumerate(xs):
            axis = abs(x) - 1
            value = int(i == axis) if i != 3 else -int(axis == 1)
            k = 0 if x > 0 else 16*scale-1
            assert (2*k-16*scale+1 <= 2*scale*value) == (x > 0)
        assert lost(*xs[:3]) == xs[3]


def check_price(n):
    h, step = Q(1, n), Q(1, n**6)
    scale = n**12 * (isqrt(n) if n >= 64 else 1)
    directions = list(permutations(AXES, 2))

    def total(displacement=None):
        result = restricted = 0
        for (r, t), s, u in product(directions, SIGNS, SIGNS):
            # У каждой из двух позиций ребра 1 ровно один перенос петли
            # ставит его на изменённое положительное ребро (с нужным знаком).
            marks = [None] if displacement is None else [
                k for k, axis in enumerate((r, t, r, t)) if axis == 1]
            for k in marks:
                v = read_loop(r, t, s, u, h, k, displacement or 0)
                for i, j, sign in ((r, t, s*u), (t, r, -s*u)):
                    value = sign * raw_count(v[i][j], scale)
                    result += value
                    restricted += value * (i == 0)
                    if n in (4, 64) and k is None and (r, t) == (1, 2):
                        ledger(v, i, j, sign, scale)
        assert restricted == 0
        return h*h * result / (32 * 2*scale)

    density = total()/h**4
    # Только разность двух локальных сумм имеет смысл в этой строке.
    mid = total(Q(0))
    both = [h*(total(s*step) - mid)/(s*step*h**4) for s in SIGNS]
    derivative = sum(both)/2
    if n >= 64:
        assert isqrt(n)**2 == n and n % 16 == 0
        cut = Q(9, 8*isqrt(n))
        assert all(y/h > cut for y in both)
        assert all(abs(y-Q(1, 2)) < h*h for y in both)
        print(f"n={n}  T=n^12*sqrt(n)  raw K: both exceed {cut}; restricted both zero")
    assert abs(density - Q(1, 2)) < h*h
    assert abs(derivative - Q(1, 2)) < h*h
    print(f"n={n}  W/h^4={density}  h*d_K(W)/h^4={derivative}  order_only=0")


if __name__ == "__main__":
    check_early()
    check_same_window()
    check_origins()
    for n in (4, 8, 16, 64, 256):
        check_price(n)
