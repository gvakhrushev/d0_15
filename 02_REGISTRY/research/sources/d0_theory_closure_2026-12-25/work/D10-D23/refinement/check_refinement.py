"""Д22. Конечная проверка трёх шагов доказательства при редких чётных делениях.

Все решения о равенстве принимаются на целых или рациональных числах
и символах. Проверка не выдаёт оценки на бесконечном хвосте.
"""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product

from sympy import Matrix, Rational, diag, eye, factor, symbols, zeros


AX = range(4)
I = eye(4)
ZERO = (0,)*4
E = tuple(tuple(int(i == j) for j in AX) for i in AX)
SIGNS = (-1, 1)


def plus(a, b, k=1):
    return tuple(x+k*y for x, y in zip(a, b))


def scale(k, a):
    return tuple(k*x for x in a)


@lru_cache(None)
def dual(b):
    A = Matrix(b).T
    assert abs(A.det()) == 1, b
    return tuple(map(tuple, A.inv().tolist()))


def tails():
    # If t=a and s=a+2b, the two columns have rank one modulo two.
    assert all(v % 2 == 0 for v in plus(E[0], E[1], 2)[1:])
    bases = set()
    total = 0
    for (a, b), t in product(permutations(E, 2), E):
        c = next(v for v in E if v not in (a, b, t))
        base = plus(plus(a, b), c)
        for v in (ZERO, *E):
            w = plus(t, plus(base, v))
            removed = next(k for k in AX if w[k] == 1 and E[k] != t)
            d, f = [x for x in E if x not in (t, E[removed])]
            direct = dual((t, w, d, f))
            bases.add((t, w, d, f))
            for k, r in product((2, 3), (0, 1)):
                frame = [t, w, d, f]
                frame[k] = plus(frame[k], frame[r])
                aux = dual(tuple(frame))
                assert aux[r] == plus(direct[r], direct[k], -1)
                bases.add(tuple(frame))
            total += 1
    print(f"tails: {total} placements, {len(bases)} ordered unimodular bases")


def local_shear():
    """A row is a linear form on vector values f(v) with first column fixed."""
    bases = set()

    def change(u, x, y, z, second):
        # Order u, x, y, z. second is the index of the column added to x.
        old = (u, x, y, z)
        new = (u, plus(x, old[second]), y, z)
        a, b = dual(old), dual(new)
        bases.update((old, new))
        difference = defaultdict(lambda: ZERO)
        for k in (1, 2, 3):
            difference[old[k]] = plus(difference[old[k]], a[k], -1)
            difference[new[k]] = plus(difference[new[k]], b[k])
        expected = {new[1]: a[1], old[1]: scale(-1, a[1])}
        if second:
            expected[old[second]] = scale(-1, a[1])
        assert {k: v for k, v in difference.items() if v != ZERO} == expected
        return a[1]

    def add(u, x, y, z):
        a = change(u, x, y, z, 2)
        b = change(u, y, x, z, 2)
        c = change(u, x, y, plus(z, x), 2)
        assert (a, b, plus(a, c, -1)) == dual((u, x, y, z))[1:]

    def same(u, x, y, z):
        a = change(u, x, y, z, 0)
        b = change(u, x, plus(y, x), z, 0)
        c = change(u, x, y, plus(z, x), 0)
        assert (a, plus(a, b, -1), plus(a, c, -1)) == dual((u, x, y, z))[1:]

    def times(u, x, y, z, n):
        for i in range(abs(n)):
            sign = 1 if n > 0 else -1
            add(u, plus(x, y, sign*i), scale(sign, y), z)

    count = 0
    for a, b, d, f in permutations(E, 4):
        for n in (-3, -2, -1, 1, 2, 3):
            v = plus(a, b, n)
            for k in range(min(0, n), max(0, n)):
                same(b, plus(a, b, k), d, f)
            times(d, a, b, f, n)
            same(b, d, a, f)
            add(a, b, d, f)
            add(b, a, d, f)
            same(a, d, b, f)
            for u in (plus(b, d), plus(a, d)):
                times(u, a, b, f, n)
            add(v, b, d, f)
            times(v, d, b, f, -n)
            same(v, plus(d, b, -n), b, f)
            bases.add((v, b, d, f))
            dual((v, b, d, f))
            # covector kills v and respectively b+d or a+d
            for u, k in ((plus(b, d), -1), (plus(a, d), n)):
                row = plus(plus(b, a, -n), d, k)
                assert all(sum(x*y for x, y in zip(row, w)) == 0 for w in (v, u))
            count += 1
    assert Matrix([[1, -1], [2, -1]]).det() == 1
    print(f"shears: {count} signed reductions, {len(bases)} ordered bases, exact dual rows")


def symbols_check():
    z = symbols("z", nonzero=True)
    expected = (z-1)**12*(z+1)**4/z**8
    # shifting the range of n acts by triangular blocks with determinant product 1
    test = Matrix([[t for x in (1/z, 1, z) for t in (x**n, n*x**n)]
                   for n in range(1, 7)])
    assert factor(test.det(method="domain-ge")-expected) == 0
    for numerator in ((z**2-1)**14/(expected*(z-1/z)**2),
                      (z**2-1)**12/(expected*(1+z))):
        assert factor(numerator).is_polynomial(z)
    print("symbols: p(z)=(z-1)^12 (z+1)^4/z^8, powers 14,12,24")


def stencil():
    """Match each site/field coefficient by differentiating every occurrence.

    Independent of the field examples in ../referee/check_referee.py. Work in
    basis coordinates after the change of axes. No periodic identification.
    """
    half = Rational(1, 2)
    eta = diag(1, -1, -1, -1)
    tilt = Matrix([[1, 1, 0, 2], [1, -1, 1, 0], [0, 0, 1, 1], [0, 0, 0, 1]])
    assert tilt.det() != 0
    null = tilt.T * eta * tilt
    assert null[0, 0] == null[1, 1] == 0
    count = positions = terms = 0
    for G in (eta, null):
        for a, b in combinations(AX, 2):
            W = I[:, a] * I[:, b].T - I[:, b] * I[:, a].T
            X = W * G
            assert X.T * G + G * X == zeros(4)
            for r in AX:
                lhs, rhs = defaultdict(int), defaultdict(int)
                for i, l in permutations(AX, 2):
                    if r not in (i, l):
                        continue
                    for s, t in product(SIGNS, repeat=2):
                        path = ((i, s), (l, t), (i, -s), (l, -t))
                        step = [scale(j, E[k]) for k, j in path]
                        prefix = ZERO
                        for k, (axis, eps) in enumerate(path):
                            if axis == r:
                                low = prefix if eps > 0 else plus(prefix, E[r], -1)
                                # Offset of the base whose k-th edge uses (0,r).
                                origin = scale(-1, low)
                                tail = scale(half, step[k])
                                for move in step[k+1:]:
                                    tail = plus(tail, move)
                                # dQ = eps X, ds = eps X (w_k/2 + remaining path).
                                ds = X * Matrix(tail)
                                weight = s * t * eps * half
                                lhs[origin, -1] += weight * (W[i, l] - W[l, i])
                                lhs[origin, l] += weight * ds[i]
                                lhs[origin, i] -= weight * ds[l]
                                positions += 1
                            prefix = plus(prefix, step[k])
                        assert prefix == ZERO
                for v, end, direction in product(AX, (0, 1), SIGNS):
                    if v == r:
                        continue
                    p = plus(scale(end, E[r]), E[v], direction)
                    rhs[p, -1] -= 2 * direction * W[v, r]
                    coeff = -direction * (1 - 2 * end) * half
                    rhs[p, v] += coeff * X[r, r] + X[r, v]
                    rhs[p, r] -= coeff * X[v, r] + X[v, v]
                left = {k: val for k, val in lhs.items() if val != 0}
                right = {k: val for k, val in rhs.items() if val != 0}
                assert left == right, (a, b, r, left, right)
                terms += len(left)
                count += 1
    print(f"stencil (8): {count} rows, {positions} edge occurrences, {terms} nonzero coefficients")


def parity():
    """Check §5 and the exact alias factors in §7."""
    changes = labels = 0
    for q in product((0, 1), repeat=4):
        # One even axis, all the others odd, obtained by integer column moves.
        even = [k for k in AX if not q[k]]
        if not any(q):
            continue
        if even:
            k = q.index(1)
            candidates = [(i, E, k) for i in even]
        else:
            candidates = []
            for i, k in ((0, 1), (1, 0)):
                cols = list(E)
                cols[i] = plus(E[i], E[k])
                candidates.append((i, tuple(cols), k))
        rows = []
        for i, cols, k in candidates:
            b = list(cols)
            for v in AX:
                if v != i and sum(a * t for a, t in zip(q, b[v])) % 2 == 0:
                    b[v] = plus(b[v], b[k])
            assert [sum(a * t for a, t in zip(q, w)) % 2
                    for w in b] == [int(v != i) for v in AX]
            rows.append(dual(tuple(b))[i])
            c = list(b)
            c[k] = plus(c[k], c[i])
            rows.append(dual(tuple(c))[i])
            changes += 1
        assert Matrix(rows).rank() >= 2
        for m in range(2, 33):
            target = tuple((m * a) % 2 for a in q)
            assert target == (q if m % 2 else ZERO)
            for bit in q:
                multiplier = sum((-1)**(bit * k) for k in range(m))
                assert multiplier == (m % 2 if bit else m)
                labels += 1
    print(f"parity: {changes} positive-axis bases, {labels} decimation multipliers")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    tails()
    local_shear()
    symbols_check()
    stencil()
    parity()
