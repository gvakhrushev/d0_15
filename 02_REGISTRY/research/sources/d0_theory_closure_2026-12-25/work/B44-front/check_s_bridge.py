"""Конечная проверка к S_BRIDGE_RU.md. Только стандартная библиотека."""
from fractions import Fraction as F
from itertools import product


def rank(rows):
    a = [[F(x) for x in row] for row in rows]
    r = 0
    for j in range(len(a[0])):
        i = next((i for i in range(r, len(a)) if a[i][j]), None)
        if i is None:
            continue
        a[i], a[r] = a[r], a[i]
        pivot = a[r][j]
        a[r] = [v / pivot for v in a[r]]
        for k in range(r + 1, len(a)):
            coefficient = a[k][j]
            a[k] = [x - coefficient * y for x, y in zip(a[k], a[r])]
        r += 1
    return r


def retained_rank(t):
    # tan(k/2)=t, k_3=0. После двух порядков S и совместимости
    # остались Z_+ и масштаб. В последних трёх строках уже вычтен блок Z_+.
    t = (*t, 0)
    s = [F(2 * x, 1 + x*x) for x in t]
    d = [F(1, 1 + x*x) for x in t]
    rows = [[d[j] * ((l == j) * s[i] - (i == j) * s[l]) for l in range(4)] + [0]
            for i, j in product(range(4), repeat=2)]
    return rank(rows), rank(rows + [[0]*4 + [2 * v] for v in s[:3]])


def depth(path):
    # Фазы в долях оборота. Четыре вершины читаются от ребёнка к корню.
    for d in range(4):
        q = tuple(2**(3-d) * x % 16 for x in path)
        if 8 not in q:
            return d
    raise AssertionError(path)


def jitter(j):
    # C2/JITTER при gamma=1/2. N=v l^t, N^2=0.
    h = F(1, 2**j)
    f = sum(2**m*h / 2**((m+1)//2) for m in range(j)) / 64
    return 2*f/h


def main():
    samples = list(product(range(-2, 3), repeat=3))
    samples.remove((0, 0, 0))
    assert all(retained_rank(t) == (4, 5) for t in samples)
    assert retained_rank((0, 0, 0)) == (0, 0)
    paths = [q for q in product(range(16), repeat=3) if any(x % 2 for x in q)]
    assert max(map(depth, paths)) == 3
    print(f"nonzero phases without pi = {len(samples)}, ranks 4 -> 5, zero phase 0")
    print(f"dyadic paths = {len(paths)}, maximum depth = 3")
    for n in (4, 8, 12):
        assert jitter(2*n) == F(2**n-1, 16)
        print(f"C2/JITTER j = {2*n}, S/h = {jitter(2*n)}")


if __name__ == '__main__':
    main()
