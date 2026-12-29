"""Д8. Старое место, нулевой блок, настоящее вырождение и не двоичные уровни."""

from fractions import Fraction as Q
from itertools import product
from math import factorial, gcd

import sympy as sp

from check_record import issued, matrix_reader, original, zero
from check_regular import reader
from check_resonance import full


def digits():
    # b_j имеет редкие всплески, предел 0. При возрасте l ненулевые
    # места — старые копии всех ненулевых цифр начального всплеска.
    for m in [4, 16, 36, 100]:
        first = 1 - Q(1, m**4)
        assert first == Q(m**4 - 1, m**4)
        for age in [0, 1, 2, 10, 20]:
            prob = first / m ** (4 * age)
            height = m**age
            assert prob * height**4 == first
            assert prob * height**2 == first / m ** (2 * age)
            assert prob * height**3 == first / m**age
            # Новый левый угол при совпадении b, а также любая
            # аффинная функция b(x)=a+v.x независимо от всплеска.
            a = Q(17, 3)
            v = (1, -2, 3, -7)
            n = (4, -1, 2, 6)
            h = Q(1, 16 * m**age)
            base = a + h * sum(u * i for u, i in zip(v, n))

            def corner(k):
                mean = base + k * sum(v) / 2
                return (base + h * height - mean) / k + Q(sum(v), 2)

            assert corner(h) == height and corner(h / m) == m * height
    print("old digit: m=4,16,36,100 critical moment 4; lower moments decay")


def constant_and_cycle():
    idx = list(range(16, 40)) + list(range(41, 45))
    resonant = sp.diag(1, -7, -1, -1)
    resonant[1, 2] = resonant[2, 1] = 2
    light = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    A = sp.Matrix([[2, 3, 0, 1], [0, 4, 3, 2], [0, 0, 5, -2], [0, 0, 0, 1]])
    for G in [sp.diag(1, -1, -1, -1), light, A.T * light * A, resonant]:
        S = full(G, [sp.S.Zero] * 4, [sp.S.One] * 4).extract(idx, idx)
        H, C = S[:24, :24], S[:24, 24:]
        assert H.det(method="domain-ge") == 2**32 * G.det() ** 6
        assert -C.T * H.inv() * C == 3 * G / 4
        assert S.det(method="domain-ge") == 2**24 * 3**4 * G.det() ** 7
        assert S.rank() == 28 and S[1:, :].rank() == 27
    print("4 frames: constant angular rank 24, Schur 3G/4, full rank 28; deleted row 27")
    s = [sp.S.Zero, sp.sqrt(3) / 2, sp.S.Zero, sp.S.Zero]
    c = [sp.S.One, -sp.S.Half, sp.S.One, sp.S.One]
    H = full(resonant, s, c)
    S = H.extract(idx, idx)
    assert S.rank() == 26 and H.extract(idx + [40], idx).rank() == 26
    assert sp.Matrix.vstack(S, sp.eye(28)[6:12, :]).rank() == 28
    assert resonant[1, 1] * resonant.inv()[1, 1] == sp.Rational(7, 3)
    print("one exact order-3 resonance on a Lorentz matrix: angular-origin rank 26")


def powers():
    # Для двух мономов с c1+c2=1 и обеими c ненулевыми
    # отношение lambda1/lambda2 возводится в степень a_k-1.
    a = [4**k * factorial(k) ** 2 for k in range(4)]
    assert a == [1, 4, 64, 2304]
    assert [gcd(*[x - 1 for x in a[1 : k + 1]]) for k in range(1, 4)] == [3, 3, 1]
    m = [a[j] // a[j - 1] for j in range(3, 0, -1)]
    assert m == [36, 16, 4]
    assert [x % 3 for x in a] == [1, 1, 1, 0]
    print("two monomials: reverse divisors", m, "orders after tests 3,3,1")
    # Тождество положительности обобщённого Вандермонда.
    x = sp.symbols("x0:3")

    def ratio(q):
        if len(q) == 1:
            return x[0] ** q[0]
        return sum(
            x[len(q) - 1] ** (sum(q) - sum(p) - len(p)) * ratio(p)
            for p in product(*(range(i, j) for i, j in zip(q, q[1:])))
        )

    for q in [(0, 2, 4), (1, 4, 16), (2, 4, 6)]:
        R = sp.Poly(ratio(q), *x)
        assert all(t > 0 for t in R.coeffs()) and R.total_degree() == sum(q) - 3

        def det(exps):
            return sp.Matrix([[v**e for v in x] for e in exps]).det()

        assert sp.Poly(det(q), *x) == R * sp.Poly(det(range(3)), *x)
    print("alternant recursion verified as polynomials, including powers 1,4,16")


def real_levels():
    markers = original.late_marker_table()
    site = (2, -1, 0, 0)
    n = 64
    for m in (36, 16, 4):
        new = tuple(v * m for v in site)
        finer = reader(n * m, new)
        rows, slots, gain, missed = issued(n * m, markers, finer)
        assert missed == [[], []] and Q(slots, gain) == Q(9, 8 * int(sp.sqrt(n * m)))
        assert max(abs(v) for row in rows for v in row) * 25 < slots
        f = reader(n, site)
        assert all(
            f(zero)[i] * m**6 == finer(zero)[i] or abs(f(zero)[i] * m**6 - finer(zero)[i]) <= m**6
            for i in [*range(16), 64, 65]
        )
        M, N = matrix_reader(n, f), matrix_reader(n * m, finer)
        for a, i in product(range(2), range(4)):
            diff = M(zero, a, [(i, 1)]) - N(zero, a, [(i, 1)] * m)
            assert max(map(abs, diff)) * n**2 < 1
        print(n, "->", n * m, "148 signs, peak < 1/25 of threshold, 8 products within h^2")
        n, site = n * m, new
    bad = issued(n, markers, reader(n, site, empty=True))[-1]
    assert bad == [[0, 1, 4, 5]] * 2
    print(n, "after removing both scalar fields:", bad)


if __name__ == "__main__":
    digits()
    constant_and_cycle()
    powers()
    real_levels()
