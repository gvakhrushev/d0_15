"""Неплоское решение со стыком без конечных циклов. Только целые числа и рациональные границы."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
import sympy as sp
from check_record import original, issued, matrix_reader, stored, generators

axes = range(4)
pairs = list(combinations(axes, 2))
eta = sp.diag(1, -1, -1, -1)
eta_u = sp.Matrix([1, -1, 0, 0])
u0 = eta * eta_u


def continuous():
    a, b, c, k = sp.symbols("a b c k", positive=True)
    x = sp.symbols("x0:4", real=True)
    E = sp.diag(1, a, b, c)
    u = x[0] + a * x[1]
    g = sp.exp(2 * k * u) * E * eta * E
    gi = sp.exp(-2 * k * u) * E.inv() * eta * E.inv()
    cov = sp.Matrix([u.diff(t) for t in x])
    assert (cov.T * gi * cov)[0].expand() == 0
    L = [
        sp.Matrix(
            4,
            4,
            lambda r, j: sp.simplify(
                sum(
                    gi[r, v] * (g[v, j].diff(x[i]) + g[i, v].diff(x[j]) - g[i, j].diff(x[v]))
                    for v in axes
                )
                / 2
            ),
        )
        for i in axes
    ]
    for i in axes:
        assert (
            L[i]
            - k
            * (
                cov[i] * sp.eye(4)
                + E.inv() * E[i, i] * (sp.eye(4).col(i) * u0.T - eta_u * eta.row(i)) * E
            )
        ).applyfunc(sp.expand) == sp.zeros(4)
    R = sp.Matrix(
        4,
        4,
        lambda m, j: sum(
            L[j][i, m].diff(x[i]) - L[i][i, m].diff(x[j]) + (L[i] * L[j] - L[j] * L[i])[i, m]
            for i in axes
        ),
    )
    assert (R - 2 * k * k * cov * cov.T).applyfunc(sp.simplify) == sp.zeros(4)
    assert sp.simplify((gi * R).trace()) == 0
    assert sp.simplify(sum((sp.exp(4 * k * u) * (gi * cov)[i]).diff(x[i]) for i in axes)) == 0
    degrees = {i + 6 * j + 36 * r for i, j, r in product(range(6), repeat=3) if i + j + r <= 5}
    assert len(degrees) == 56 and max(degrees) == 180 and sp.isprime(181)
    print("56 distinct degrees below 181; metric, curvature, connection and wave exact")


def root(x, grid):
    a = isqrt((x.numerator * grid**2) // x.denominator)
    assert Q(a * a, grid**2) <= x < Q((a + 1) ** 2, grid**2)
    return Q(a, grid)


@lru_cache(None)
def constants(n):
    grid = n**12
    den = 2 * grid**181
    base = int(sp.integer_nthroot(den, 181)[0])
    assert base**181 <= den < (base + 1) ** 181
    beta = Q(base, grid)
    d = [Q(1)]
    for i in (1, 6, 36):
        d.append(root(1 / (1 - beta**i / 128), grid))
    return grid, d, root(Q(15, 128), grid)


def reader(n, site=(0, 0, 0, 0), empty=False):
    grid, d, gamma = constants(n)
    m = n**6

    def exponential(x):
        assert abs(x) < Q(1, 2)
        k = 1
        term, total = Q(1), Q(1)
        while True:
            term = term * x / k
            total += term
            if 2 * grid * abs(term) < 1:
                return Q(round(total * grid), grid)
            k += 1

    theta = (Q(0), Q(0)) if empty else (Q(1, 8), Q(1, 4))

    def mark(x):
        assert abs(x) < 2
        return round(x * m)

    angles = [0] * 74
    for idx, alpha in enumerate(theta):
        for i in axes:
            J = sp.eye(4).col(i) * u0.T - eta_u * eta.row(i)
            coeff = [int(J[r, v] * gen[r, v]) for (r, v), gen in zip(pairs, generators)]
            assert sum((z * gen for z, gen in zip(coeff, generators)), sp.zeros(4)) == J
            for j, t in enumerate(coeff):
                angles[16 + 24 * idx + 6 * i + j] = mark(t * (gamma + alpha) * d[i] / n)

    @lru_cache(None)
    def field(offset):
        u = sum((2 * site[i] + offset[i]) * d[i] / (2 * n) for i in (0, 1))
        scale = exponential(gamma * u)
        vals = angles.copy()
        for i in axes:
            vals[5 * i] = mark(d[i] * scale)
        for idx, alpha in enumerate(theta):
            vals[64 + idx] = mark(exponential(alpha * u))
            vals[66 + 4 * idx] = mark(4 * alpha / scale)
            vals[67 + 4 * idx] = -vals[66 + 4 * idx]
        return tuple(vals)

    return field


def main():
    continuous()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        for site in ((0, 0, 0, 0), (n // 16, -n // 32, 0, 0)):
            f = reader(n, site)
            a, slots, _, bad = issued(n, markers, f)
            peak = Q(max(abs(v) for row in a for v in row), slots)
            assert peak < Q(1, 25)
            assert bad == [[], []]
            M = matrix_reader(n, f)
            N = matrix_reader(4 * n, reader(4 * n, tuple(4 * j for j in site)))
            error = stored(M, N)
            assert n**3 * error < Q(1, 60)
            print(n, site, "148 comparisons, peak < 1/25 of threshold, storage < h^3/60")
        a, slots, _, bad = issued(n, markers, reader(n, empty=True))
        assert bad == [[0, 1, 4, 5]] * 2
        print(n, "after removing both fields and changing the internal solution", bad)


if __name__ == "__main__":
    main()
