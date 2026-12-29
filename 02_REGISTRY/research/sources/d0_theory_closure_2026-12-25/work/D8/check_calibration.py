"""Д8. Идентификация свёртки по пробам y, точные контрольные матрицы."""

from itertools import combinations, combinations_with_replacement, product

import sympy as s

from check_record import Q, axes, identity, issued, original, unit

pairs = list(combinations(axes, 2))
unknowns = list(product(pairs, axes, axes))
index = {key: n for n, key in enumerate(unknowns)}
r = [unit[:, i] for i in axes]


def row(i, a, v):
    """Формула (4) без предположений о содержимом тензора C."""
    out = s.zeros(1, len(unknowns))
    for j, p, q in product(axes, repeat=3):
        if i != j:
            k = index[(tuple(sorted((i, j))), p, q)]
            out[k] += (1 if i < j else -1) * a[p, j] * v[q]
    return out


def projectors(i, j):
    yield r[j] * r[j].T
    for p in axes:
        if p not in (i, j):
            yield (r[j] + r[p]) * r[j].T


def rank_and_sign():
    base, mixed, off, same = [], [], [], []
    for i in axes:
        for j in axes:
            if i == j:
                continue
            for n, p in enumerate(projectors(i, j)):
                assert p * p == p and p.trace() == 1
                for v in r:
                    (base if n == 0 else mixed).append(row(i, unit - 3 * p, v))
            off.append(row(i, unit, r[j]))
        if i != 0:
            same.append(row(i, unit, r[i] - r[0]) + row(0, unit, r[i] - r[0]))
    target = s.Matrix([int((i, j) == (p, q)) - int((i, j) == (q, p)) for (i, j), p, q in unknowns])
    axial = s.Matrix(
        [
            int((i, j, p, q) == (0, 1, 2, 3)) - int((i, j, p, q) == (0, 1, 3, 2))
            for (i, j), p, q in unknowns
        ]
    )
    ranks = []
    for rows in [base + off + same, base + mixed, base + mixed + off, base + mixed + off + same]:
        mat = s.Matrix.vstack(*rows)
        ranks.append(mat.rank())
        assert mat * target == s.zeros(mat.rows, 1)
        assert (mat * axial == s.zeros(mat.rows, 1)) == (len(ranks) == 1)
    assert ranks == [47, 80, 92, 95]
    assert (row(0, unit, r[0]) * target)[0] == -3
    assert mat.col_join(row(0, unit, r[0])).rank() == len(unknowns) == 96
    print(
        "96 coefficients, ranks",
        *ranks,
        "96; off-plane addition detected only with mixed projectors",
    )


def interpolation():
    """Мономы в 16 переменных. Каждый индекс хранится как список множителей."""
    ids = set()
    for twice in axes:
        lists = []
        for j in axes:
            choices = [()] + [(4 * j + i,) for i in axes]
            if j == twice:
                choices += [
                    (4 * j + i, 4 * j + second)
                    for i, second in combinations_with_replacement(axes, 2)
                ]
            lists.append(choices)
        for choice in product(*lists):
            ids.add(sum(choice, ()))
    assert len(ids) == 5625
    assert all(a[:i] + a[i + 1 :] in ids for a in ids for i in range(len(a)))
    print("interpolation nodes=5625 downward closed")


def original_dials():
    """Исходные 148 секущих на каждой подготовке, без численной производной."""
    markers = original.late_marker_table()
    n = 64
    m = n**6
    e0 = s.Matrix([[12, 1, 0, 0], [0, 8, 1, 0], [0, 0, 8, -1], [0, 0, 0, 8]]) / 8
    cases = 0
    worst = Q(0)
    for e in (unit, e0):
        for i in axes:
            slopes = [unit]
            for j in axes:
                if j != i:
                    slopes.extend(unit - 3 * p for p in projectors(i, j))
            for a in slopes:
                centre = [int(t * m) for t in e]
                slope = [int(t * (m // (2 * n))) for t in e * a]

                def read(x):
                    v = identity(m)
                    v[:16] = [base + x[i] * step for base, step in zip(centre, slope)]
                    return tuple(v)

                data, _, gain, _ = issued(n, markers, read)
                predicted = e.det() * (a - a.trace() * unit)[i, :] * e.inv() / 4
                if a != unit:
                    assert predicted == s.zeros(1, 4)
                for start, j, col in product((66, 70), axes, (0, 1)):
                    p, q = predicted[j].as_numer_denom()
                    observed = Q(data[start + j][col], gain)
                    err = abs(observed - (2 * col - 1) * Q(int(p), int(q)))
                    worst = max(worst, err)
                cases += 1
    assert cases == 80 and worst <= Q(32, n**4)
    print("original 148 secants per preparation, cases=%d y-error<=32/n^4" % cases)


if __name__ == "__main__":
    rank_and_sign()
    interpolation()
    original_dials()
