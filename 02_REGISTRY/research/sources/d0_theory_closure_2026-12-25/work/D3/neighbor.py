"""D3 NEIGHBOR. Exact local ranks, one-sided comparisons and old aliases."""

from itertools import permutations, product
from fractions import Fraction as Q


def edge(perm, active, tested):
    """On this support use the independent variables v_i=u_i*r_i on active i.

    Only the zero pattern of the coefficients on the individual entries matters.
    The final equation constrains the sum over the active coordinates.
    """
    read = {perm[i] for i in tested if i in active}
    return len(read) + int(not active.issubset(read))


def verify_rank():
    axes = set(range(4))
    choices = [p for p in permutations(axes) if all(i != p[i] for i in axes)]
    supports = [axes] + [axes - {k} for k in sorted(axes)]
    tests = 0
    dropped = 0
    for p in choices:
        for active in supports:
            assert edge(p, active, axes) == 4
            tests += 1
        for i in axes:
            assert edge(p, axes, axes - {i}) == 4
            for k in axes - {i}:
                active = axes - {k}
                assert edge(p, active, axes - {i}) == 3
                dropped += 1
    for p in permutations(axes):
        for i in axes:
            if p[i] == i:
                # Even allowing the simplified r_p test, a fixed point
                # would leave the missing coordinate free.
                assert edge(p, axes - {i}, axes) == 3
    print(
        "derangements", len(choices), "full ranks", tests, "rank 3 on omission", dropped
    )


def old_line():
    count = 0
    for order in (1, 2, 3, 4, 5, 6):
        for z in product((-2, 0, 1), repeat=order):

            def e(k):
                return z[k % order]

            def d(k):
                return e(k + 1) - e(k)

            assert sum(d(k) for k in range(order)) == 0
            assert all(d(k) <= 0 for k in range(order)) == (len(set(z)) == 1)
            for n in (4, 16, 64):
                left = sum(e(n + k) - e(k) for k in range(n))
                right = sum(min(k + 1, 2 * n - 1 - k) * d(k) for k in range(2 * n - 1))
                assert left == right
                count += 1
    print("one-sided and inherited differences", count)


def stored():
    # STORED §§1–2, t=10 mod 12, b=2 mod 4. No term from P at these indices.
    def sine(n):
        return (0, 1, 0, -1)[n % 4]

    def cosine(n):
        return sine(n + 1)

    def f(n):
        k, j = divmod(n, 4)
        return (-sine(k), cosine(k), 0, -cosine(k + 1))[j]

    t, b = 10, 2
    w, v = (0, 2, -2)[t % 3], (2, -1, -1)[t % 3]
    chi = w * cosine(t) + 2 * v * sine(t)
    for out in (False, True):

        def potential(z):
            age1 = 3 * sine(z) * (chi * cosine(b) if out else w)
            age2 = 12 * chi * cosine(b) * f(z) if out else 0
            return age1 + age2

        def row(z):
            return Q(potential(z + 1) - potential(z - 1), 2)

        def test(z):
            return row(z + 2) - 2 * row(z + 1) + row(z)

        assert test(1) == (24 if out else 12) and test(3) == -12
        assert sum(test(z) for z in range(16)) == 0
        print("exit" if out else "wait", "z=1,3 numerators", test(1), test(3))
    print("fraction of each certified residue", Q(1, 12 * 4 * 16))


def zero_density():
    for p in range(1, 13):
        dates = [4 ** (j * j) + 2**i for j in range(1, p + 1) for i in range(j)]
        assert all(x < y for x, y in zip(dates, dates[1:]))
        assert dates[-p:] == [4 ** (p * p) + 2**i for i in range(p)]
    print("last block", p, "total readings", len(dates), "last release", dates[-1])


if __name__ == "__main__":
    verify_rank()
    old_line()
    stored()
    zero_density()
