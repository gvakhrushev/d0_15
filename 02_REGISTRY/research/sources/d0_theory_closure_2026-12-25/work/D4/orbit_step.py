"""Д4. Свободные скалярные строки на двух шагах и проба Риччи."""

from itertools import product
import sympy as s


def scalar():
    a, phi, p, parent_p = s.symbols("a phi p parent_p")
    x = s.symbols("x:3")
    c = [(u + 1) / 2 for u in x]
    j = phi - 3 * a
    for l in range(3):
        original = -(phi - a) * (sum(c) - c[l]) - phi - a - 2 * c[l] * a
        expected = c[l] * j - (phi - a) * sum(c) - phi - a
        assert s.expand(original - expected) == 0
        assert s.expand(original - expected + 2 * c[l] * a) != 0
    print("three scalar rows, J = phi - 3a, wrong coefficient detected")

    def potential(i, k, v):
        u, w = x[i], x[k]
        parent = w**2 * j + parent_p
        child = c[k] * j + p
        return s.expand(parent - v(u, w) * child)

    def factor(u, w):
        return 2 * (u + w)

    def wrong(u, w):
        return u + w

    for i, k in ((0, 1), (1, 2), (2, 0)):
        u, w = x[i], x[k]
        common = parent_p - 2 * (u + w) * p - (u + w + u * w) * j
        assert s.expand(potential(i, k, factor) - common) == 0
        assert potential(i, k, factor) == potential(k, i, factor)
        assert potential(i, k, wrong) != potential(k, i, wrong)
    print("common scalar potential for both orders, half factor rejected")


def stencil():
    # Проверка до деления, по реальным решёточным шаблонам с 2-периодами.
    from fractions import Fraction as F
    from functools import lru_cache

    def plus(p, i, d):
        return tuple(u + (d if j == i else 0) for j, u in enumerate(p))

    def chi(f, i, d=1):
        return lambda p: (f(plus(p, i, d)) + f(plus(p, i, -d))) / 2

    def diff(f, i, d=1):
        return lambda p: (f(plus(p, i, d)) - f(plus(p, i, -d))) / (2 * d)

    def C(f, i, d):
        return lambda p: (f(p) + chi(f, i, d)(p)) / 2

    @lru_cache(None)
    def field(p, m):
        # Периоды 2, 4, 6 и 10 дают косинусы -1, 0 и общие значения.
        u, v, w = (p[k] % (2, 4, 6, 10)[(m + k) % 4] for k in range(3))
        return F(
            2 * u
            - v * w
            + (m + 1) * (1 + w * u + v**3 + u * v)
            + ((p[0] + 3 * p[1] + 2 * p[2]) ** 3 % (11 + m)),
            m + 3,
        )

    def scalar_row(i, d):
        return diff(lambda p: C(lambda q: field(q, 0), i, d)(p) + field(p, d), i, d)

    def u_row(i, d):
        return diff(
            lambda p: sum(
                C(lambda q: field(q, l + 3), i, d)(p)
                - C(lambda q: field(q, l + 3), l, d)(p)
                for l in range(3)
            ),
            i,
            d,
        )

    def curl(row, i, k, d):
        return lambda p: d * (diff(row(k, d), i, d)(p) - diff(row(i, d), k, d)(p))

    total = 0
    nonzero = [0, 0]
    for z, row in enumerate((scalar_row, u_row)):
        for i, k in ((0, 1), (1, 2), (2, 0)):
            old = curl(row, i, k, 2)
            fine = curl(row, i, k, 1)
            shift = lambda q: chi(fine, i)(q) + chi(fine, k)(q)
            rhs = chi(chi(shift, i), k)
            for p in product(range(-2, 4, 2), repeat=3):
                a, b = old(p), 4 * rhs(p)
                assert a == b
                nonzero[z] += a != 0
                total += 1
    assert min(nonzero) > 0
    print("two-scale curl at old sites incl. parity", total, "nonzero", nonzero)


def ricci():
    eta = s.diag(-1, -1, -1, 1)
    S = s.Matrix([[2, 3, 5], [0, 1, 4], [0, 0, 3]])
    rho = s.Integer(7)
    shift = s.Matrix([[2, 3, 5]])
    E = S.row_join(s.zeros(3, 1)).col_join((rho * shift).row_join(s.Matrix([[rho]])))
    assert (E.T * eta * E).inv()[3, 3] < 0
    a = s.Matrix(4, 4, s.symbols("a:16"))
    beta = a.T * eta + eta * a
    B = beta - s.trace(a) * eta
    D = s.Matrix(4, 4, lambda i, j: s.Symbol("d%d%d" % (min(i, j), max(i, j))))
    stress = D - s.trace(eta * D) * eta / 2
    assert (
        s.expand(s.trace(eta * D * eta * B) - s.trace(eta * stress * eta * beta)) == 0
    )
    assert (
        s.expand(s.trace(eta * D * eta * beta) - s.trace(eta * stress * eta * beta))
        != 0
    )
    mixed = ((E.T * eta * E).inv() * (E.T * D * E))[3, 3]
    assert s.expand(mixed - D[3, 3]) != 0
    assert s.expand(mixed - D[3, 3]).subs({D[i, 3]: 0 for i in range(3)}) == 0
    print(
        "trace reversal, G > 0 > g^33, mixed component needed",
        s.factor(mixed - D[3, 3]),
    )


if __name__ == "__main__":
    scalar()
    stencil()
    ricci()
