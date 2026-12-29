"""Identify active losses and both multiplicities by one-unit y edits."""
from fractions import Fraction as Q
from itertools import permutations, product
from math import isqrt

from check_balance import ORIGIN, SIGNS, near, spike
from check_dial import ROLES, recorder

CORNERS = tuple((a, r, t, s, u) for a, (r, t), s, u in
                product((0, 1), permutations(ROLES, 2), SIGNS, SIGNS))
assert len(set(CORNERS)) == 96
PLANES = ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3))


def counts(n):
    assert n >= 64 and isqrt(n)**2 == n and n % 16 == 0
    m, T, sites = n**6, n**12*isqrt(n), (n//16)**4
    W = 192*sites
    capacity = 2*24*(16*T)**3*W
    assert capacity == 16*192*3*(16*T)**3*sites
    return m, T, sites, W, capacity


def delta(n, k):
    m, T, _, _, _ = counts(n)
    jump = Q(k, n*isqrt(n))
    assert (jump*m).denominator == 1 and (T*jump/(2*n*m)).denominator == 1
    return jump


def opposite(d):
    a, r, t, s, u = d
    return a, r, t, -s, u


def changes(n, d, eps=None):
    """Four corners of a plane (eps None) or a corner with an opposite rotation."""
    m, _, _, _, _ = counts(n)
    a, r, t, s, u = d
    info = {}
    for j, v in product(SIGNS, repeat=2):
        if eps is not None and (j, v) != (s, u):
            continue
        position = tuple(2*j*(k == r)+2*v*(k == t) for k in ROLES)
        angle = j*delta(n, 10) if eps is None else eps*delta(n, 36)
        info[position] = 64+a, m+int(m*angle)
    if eps is not None:
        k = min({1, 2, 3}-{r, t})
        pos, idx, value = spike(opposite(d), (t, k), m)
        assert pos not in info
        info[pos] = idx, value

    def base(x):
        z = [0]*74
        for i in (0, 5, 10, 15, 64, 65):
            z[i] = m
        if x in info:
            i, v = info[x]
            z[i] = v
        return z

    return base, 66+4*a+r


def current(n, markers, d, side, eps=None):
    """Use the integer engine and its actual 74-letter addressing."""
    m, T, _, _, budget = counts(n)
    base, idx = changes(n, d, eps)
    edit = [0]*74
    edit[idx] = side
    price = recorder.issued_differences(n, base, markers, {ORIGIN: edit}, widths=(m, T))
    return Q(price, budget)


def pair_table(markers, d, mode):
    """Double one chosen order in one loss to check its coefficient."""
    _, r, t, s, u = d
    table = markers.copy()
    j, v = ((r, s), (t, u)) if mode == 1 else ((t, u), (r, s))
    i, coeff = table[j, v, t]
    assert i == r
    table[j, v, t] = i, 2*coeff
    return table


def response(n, d, side, eps):
    """Two coefficients per nominal single copy."""
    m, T, sites, _, budget = counts(n)
    _, _, t, s, u = d
    primary = 2*(2*T)**3*int(delta(n, 36)*T/(2*n*m))
    assert 2*primary == budget
    assert Q(T*delta(n, 36), 1024*n*m*24) == 96*sites
    C = Q(3, 5) if t else Q(5, 3)
    shift = u*(1-C)*T*side/(2*n*m)
    assert (2*shift).denominator != 1 and abs(shift) > 1
    angular = 2*(2*T)**3*near(shift)*s*u
    border = Q(-side*eps*s*primary, budget)
    skew = Q(angular, budget)
    assert skew and abs(2*border) == 1
    return border, skew


def hostile(n, d):
    """No fixed precision in the split. Test a one-copy discrepancy with growing totals."""
    x = Q(1, n**27)
    even, odd = [], []
    for e in SIGNS:
        B, K = response(n, d, 1, e)
        even.append(abs(B*(2+x)))
        odd.append(abs(2*B+2*x*K))
    assert max(even) > 1 and max(odd) > 1 and min(odd) < 1


def run():
    markers = recorder.late_marker_table()
    assert {opposite(d) for d in CORNERS} == set(CORNERS)
    for n in (64, 256, 1024):
        m, T, sites, W, budget = counts(n)
        share = Q(T*delta(n, 10), 1024*n*m*192)
        assert share == Q(10, 3)*sites < len(PLANES)*sites
        assert 8*Q((2*T)**4, budget)*delta(n, 10)/(2*m*n) == Q(10, 9)
        cases, changed = 0, 0
        for d in CORNERS:
            hostile(n, d)
            for side, eps in product(SIGNS, repeat=2):
                B, K = response(n, d, side, eps)
                assert B == -response(n, d, side, -eps)[0]
                if n == 64:
                    actual = current(n, markers, d, side, eps)
                    assert actual == 2*B
                    cases += 1
                    if side == eps == 1:
                        for f, value in ((d, B), (opposite(d), K)):
                            for mode in (1, -1):
                                expected = actual+(value if f == d else mode*value)
                                assert current(n, pair_table(markers, f, mode),
                                               d, side, eps) == expected
                                changed += 1
        if n == 64:
            for (r, t), side in product(PLANES, SIGNS):
                assert current(n, markers, (0, r, t, 1, 1), side) == -side*Q(10, 9)
            print(f"n=64. Пять плоскостей, оба знака 10/9. "
                  f"На ≥8 осях сумма ≤(10/3)·{sites} < {len(PLANES)*sites}.")
            print(f"Сверка с исходными адресами. {cases} ответов ровно на границе, "
                  f"{changed} проверок отдельных коэффициентов.")
        print(f"n={n}. W/ν={W}. 96 пар на начало. "
              "Видно отклонение 1/n^27 в сумме и между порядками.")


if __name__ == "__main__":
    run()
