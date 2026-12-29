"""Д8. Доля расхождений, проверка независимого и общего порогов.

Численная проверка деформации периода отделена от точного подсчёта.
"""

from fractions import Fraction as Q

import numpy as np

from check_record import generators, add, zero
from check_same_price import prepare


def period(N, s, goal):
    """Равномерная сетка исходного периода. Изменяется плотность."""
    t = 2 * np.pi * np.arange(N) / N
    w = (1 - s) * np.sin(t) + s * np.sin(2 * t)

    def H(x):
        y = np.zeros_like(x)
        y[x > 0] = np.exp(-1 / x[x > 0])
        return y

    a, b = H(np.abs(w) - 0.125), H(0.5 - np.abs(w))
    alpha = np.pi * np.sign(w) * a / (a + b)
    z = np.column_stack((np.cos(alpha), np.sin(alpha)))
    xi = np.zeros(2)
    for r in range(32):
        v = np.einsum("ij,j->i", z, xi)
        weights = np.exp(v - np.max(v))
        weights /= weights.sum()
        expected = (weights * z.T.copy()).sum(axis=1)
        cov = np.einsum("i,ij,ik->jk", weights, z, z) - np.outer(expected, expected)
        assert np.linalg.eigvalsh(cov)[0] > 1e-5
        if np.max(np.abs(expected - goal)) < 5e-14:
            break
        step = np.linalg.solve(cov, expected - goal)
        xi -= step / max(1.0, np.linalg.norm(step))
    else:
        raise ArithmeticError("tilt")
    assert np.min(weights) > 0
    assert np.max(np.abs((z * z).sum(axis=1) - 1)) < 2e-15
    # Две короткие суммы. Длинный последовательный префикс в float64
    # заметно сдвигает фазу там, где обратная плотность велика.
    blocks = weights.reshape(-1, 512)
    ends = np.concatenate(([0.0], np.cumsum(blocks.sum(axis=1))))
    theta = (blocks.cumsum(axis=1) + ends[:-1, None]).ravel() - weights / 2
    t_new = np.arange(524288) / 524288
    phase = np.interp(t_new, theta, alpha)
    flat = np.column_stack((np.cos(phase), np.sin(phase)))
    assert np.max(np.abs(flat.mean(axis=0) - goal)) < 3e-6
    return xi, flat


def numerics():
    trials = 0
    for goal in (np.array([0.0, 0.0]), np.array([1 / 3, -1 / 4]), np.array([-1 / 3, 1 / 2])):
        ends = []
        for s in (0.0, 1 / 4, 1 / 2, 3 / 4, 1.0):
            a, first = period(131072, s, goal)
            b, y = period(262144, s, goal)
            assert np.max(np.abs(a - b)) < 2e-10
            if s in (0.0, 1.0):
                ends.append(first if s == 0.0 else y)
            trials += 1
        assert np.max(np.abs(ends[1] - np.tile(ends[0][::2], (2, 1)))) < 1e-7
    print(f"numerical changing periods: {trials} tilted means, 3 doublings, 2 mesh sizes")


def independent(x, a, y, b):
    """На 2a и 2b местах число положительных равно a+x и b+y."""
    assert abs(x) <= a and abs(y) <= b
    return Q((a + x) * (b - y) + (a - x) * (b + y), 4 * a * b)


def common(x, a, y, b):
    # Для старых порогов (2i+1-2a)/(2a), i=0,...,2a-1.
    other = (2 * a * y + b * (2 * a + 1)) // (2 * b)
    return Q(abs(a + x - other), 2 * a)


def exact_pair(old, new, n, m):
    assert len(old) == len(new) == 2
    shifted, reference, fixed = Q(0), Q(0), Q(0)
    cross, diff2, diff1 = Q(0), Q(0), Q(0)
    for x, y in zip(old, new):
        a, b = n**5, m**5
        p = independent(x, a, y, b)
        p0 = independent(x, a, x, a)
        prior = independent(x, 8 * n**6, y, 8 * m**6)
        assert 1 - 2 * p == 64 * n * m * (1 - 2 * prior)
        shifted += p / 2
        reference += p0 / 2
        fixed += common(x, a, y, b) / 2
        dx = Q(x, a) - Q(y, b)
        cross += Q(x, a) * dx
        diff2 += dx**2
        diff1 += abs(dx)
    assert 4 * (shifted - reference) == cross
    assert abs(4 * fixed - diff1) <= Q(1, n**5)
    assert fixed + Q(1, n**5) >= diff2 / 8
    assert 8 * max(Q(0), fixed - Q(1, n**5)) ** 2 <= diff2
    return cross, diff2, fixed


def check():
    # Включая точное попадание нового числа на старый порог.
    for a in range(1, 7):
        for b in range(a, 13):
            for y in range(-b, b + 1):
                for x in range(-a, a + 1):
                    k = sum(
                        ((2 * i + 1 - 2 * a) <= 2 * x) != ((2 * i + 1 - 2 * a) * b <= 2 * a * y)
                        for i in range(2 * a)
                    )
                    assert common(x, a, y, b) == Q(k, 2 * a)

    def read(n, phase):
        data = prepare(n, n // 8, 4, phase)(add(zero, 2, 1))
        angles = []
        for a in (0, 1):
            offset = 16 + 24 * a + 12
            raw = data[offset : offset + 6]
            component = sum(int(g[2, 0]) * v for g, v in zip(generators, raw))
            assert component == data[29 + 24 * a]
            angles.append(component)
        return angles

    n, m = 64, 4096
    v, w = read(n, Q(0)), read(m, Q(1, 2))
    assert exact_pair(v, v, n, n) == (0, 0, 0)
    assert exact_pair(v, w, n, m)[2] > 0
    print(
        "exact slots 29,53: common and independent thresholds, signed list scaling, old vs changed"
    )

    # На равных ячейках два независимых периода с общим q.
    # Каждая пара фаз встречается ровно раз. Выбраны целые скорости
    # для проверки алгебры предела, без допущения гладкости этих ступеней.
    c = Q(1, 16)
    q = Q(-1, 1024)
    for directions in ([(1, 0)] * 4, [(1, 0)] * 3 + [(-1, 0)], [(1, 0), (0, 1), (-1, 0), (0, -1)]):

        def ints(e, d):
            v = [(x * c + q) * d**5 for x in e]
            assert all(x.denominator == 1 for x in v)
            return [int(x) for x in v]

        trials = [exact_pair(ints(x, n), ints(y, m), n, m) for x in directions for y in directions]
        E = c**2 - sum((c * sum(col) / 4) ** 2 for col in zip(*directions))
        cross, diff2, fixed = [sum(col) / 16 for col in zip(*trials)]
        assert cross == E and diff2 == 2 * E
        assert (fixed == 0) == (E == 0)
        print(
            f"exact complete pairs: 12*(p_jk-p_jj)={3 * E}, squared gap={diff2}, shared threshold={fixed}"
        )
    numerics()


if __name__ == "__main__":
    check()
