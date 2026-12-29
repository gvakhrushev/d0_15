"""Д18. Конечные тождества для среза и номера отдельных вопросов."""
from fractions import Fraction as Fr
from itertools import permutations, product

import sympy as sp


def flux():
    eta = sp.diag(1, -1, -1, -1)
    frame = sp.Matrix([[2, 0, 0, 0], [sp.Rational(1, 4), 1, 0, 0],
                       [sp.Rational(-1, 3), 2, 2, 0], [0, 0, 1, 3]])
    g = frame.T * eta * frame
    a = g.inv()
    gamma = a[1:, 0] * a[0, 1:] / a[0, 0] - a[1:, 1:]
    assert gamma == (-g[1:, 1:]).inv()
    assert g[0, 0] > 0 and a[0, 0] > 0 and gamma.is_positive_definite
    errors = 0
    for v in product((-1, 0, 1), repeat=3):
        if sum(x*x for x in v) != 1:
            continue
        n = frame.T * sp.Matrix([1, *v])
        source = n * n.T
        assert sp.trace(a * source) == 0
        energy = (a * source * a)[0, 0] / a[0, 0]
        assert sp.trace(gamma * source[1:, 1:]) == energy == 1
        errors += int(-sp.trace(a[1:, 1:] * source[1:, 1:]) != energy)
    assert errors == 4
    for i in range(4):
        for j in range(i, 4):
            tensor = sp.zeros(4)
            tensor[i, j] = tensor[j, i] = 1
            tensor -= g * sp.trace(a * tensor) / 4
            assert sp.trace(gamma * tensor[1:, 1:]) == (a * tensor * a)[0, 0] / a[0, 0]
    print("Trace on 10 generators and 6 light rays. Dropping the shift fails on 4.")


def question(k):
    # k counts the odd-numbered eligible releases, starting at 1.
    m = (k & -k).bit_length()
    b = k >> m
    n, width = 2**m, 2*m*m + 1
    count = 6 * n * (n+1)**2 * width
    item, cut = divmod(b % count, width)
    index, meter = divmod(item, 2)
    axis, first = divmod(index, n*(n+1)**2)
    start = [0] * 3
    for i in reversed(range(3)):
        first, start[i] = divmod(first, n + (i != axis))
    return m, axis, tuple(start), meter, cut-m*m


def schedule(m):
    n = 2**m
    count = 6*n*(n+1)**2*(2*m*m+1)
    seen, best = set(), {}
    for b in range(count):
        k = 2**(m-1) * (2*b + 1)
        mm, axis, point, a, cut = question(k)
        assert mm == m and max(point) <= n and point[axis] < n
        assert question(k + 2**m * count) == (mm, axis, point, a, cut)
        key = (axis, point, a)
        seen.add((key, cut))
        # D = [0,1]^3. Ratio of two old positive integers crosses a
        # threshold at a slope known up to half of one interval.
        code = (sum(point) + axis + a) % 3 - 1
        offset = 1 - 2*(b % 2)
        denominator = 4*n*m
        numerator = denominator + m*code + 2*offset
        answer = numerator*(m*n) >= denominator*(m*n + cut)
        if answer:
            best[key] = max(best.get(key, -m*m), cut)
    assert len(seen) == count and len(best) == 6*n*(n+1)**2
    for (axis, point, a), cut in best.items():
        target = Fr((sum(point) + axis + a) % 3 - 1, 4)
        assert abs(Fr(cut, m) - target) <= Fr(3, 2*m)
    print(f"m={m}: {count} questions. Period in eligible positions {2**(m+1)*count}.")


def energy():
    # The derivative of the affine interpolant on each of the six tetrahedra.
    metric = sp.Matrix([[3, -1, 0], [-1, 2, 1], [0, 1, 3]])
    slopes = sp.Matrix([[1, 2, 3], [-2, 1, 1]])
    samples = {p: slopes * sp.Matrix(p) + sp.Matrix([7, 9])
               for p in product((0, 1), repeat=3)}
    total = 0
    for path in permutations(range(3)):
        p = [0, 0, 0]
        gradient = sp.zeros(2, 3)
        for i in path:
            old = samples[tuple(p)]
            p[i] = 1
            gradient[:, i] = samples[tuple(p)] - old
        assert gradient == slopes
        total += sp.trace(gradient * metric * gradient.T) / 6
    assert total == sp.trace(slopes * metric * slopes.T)
    assert Fr(3, 5)**2 * Fr(25, 9) == 1
    print(f"Two-field weighted energy on 6 tetrahedra: {total}.")


if __name__ == "__main__":
    flux()
    for depth in (1, 2):
        schedule(depth)
    energy()
