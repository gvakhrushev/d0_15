"""Exact controls for SERIES_RU. The limiting argument is in the text."""

from fractions import Fraction as F

from dini import test_lines


def scales():
    k = F(1, 16)
    assert 1 - F(7, 8) - k > 0
    assert F(3, 4) - k > 0 and F(1, 2) - 2 * k > 0
    # Critical covering factor in (10). A is only used through log2 A.
    for delta in [F(1, 1000), F(1, 11), F(1, 3), F(1), F(17)]:
        a = 2 + 8 / delta
        assert delta * a / 4 - 1 - delta / 2 == 1
        # At fixed depth z, bound on the count of steps for the smaller cubes.
        for z in [0, 1, 3, 7, 13]:
            assert z - (1 + a) * z - 2 + a * z == -2
        print("delta", delta, "log2 A", a, "gap per J", delta * a / 4 - 1 - delta / 2)


def kernel():
    # A rational geometric kernel with the same bounds (slightly smaller kappa).
    q = F(24, 25)
    assert q**16 > F(1, 2) and q < 1
    L = 38
    steps = 7
    peaks = [(0, 3, F(1, 7)), (3, 7, F(1, 11)), (3, 15, F(1, 2)), (5, 24, F(3))]
    bound = max(sum(w for i, b, w in peaks if i == k) for k in range(steps))
    m = {
        (j, b): q**b + sum(w * q ** (abs(i - j) + abs(b - c)) for i, c, w in peaks)
        for j in range(steps)
        for b in range(L)
    }
    for j, c in m:
        for a, b in [(j, c + 1), (j + 1, c)]:
            if (a, b) in m:
                assert q * m[j, c] <= m[a, b] <= m[j, c] / q
        assert (
            sum(m[j, b] - q**b for b in range(c, L)) <= bound * ((1 + q) / (1 - q)) ** 2
        )
    assert m[5, 24] > m[5, 23]
    assert m[5, 24] > m[5, 25]
    print("two-sided kernel: nonmonotone, ratios and tails", len(m), "sites")


def windows():
    for m in (6, 8, 11, 16, 22, 26):
        J = 5 * 2 ** (m - 2)
        last = J + J // 3
        assert 2**m + 1 < J <= last < 2 ** (m + 1)
        assert J - 2**m == 2 ** (m - 2)
        # lower bound at one excluded level, before the old envelope
        j = 2**m + 1
        assert (1 + 4 * j // 7) * 7 >= 4 * j
        print("series", J, last, "peak lower / epsilon", F(1 + 4 * j // 7, m * m))


def samples(j, b):
    # On a plateau, 1-cos(pi*x/h_j) at adjacent integer nodes.
    a = F(1, j)
    h = F(1, 2**j)
    d = F(1, 2**b)

    def term(k, x):
        assert k >= j
        return a * (1 - (-1) ** ((x * 2 ** (k - j)) % 2))

    for p in range(11):
        diff = (term(j, p - 1) + term(j, p + 1)) / 2 - term(j, p)
        assert abs(diff) == 2 * a and term(j + 1, p) == 0
    # A cube maps into an interval of length at most twice its side.
    assert 2 * d + 4 * h < F(1, 2 * j * j)
    assert d**7 >= h**4


def pulses():
    for j in (56, 112, 448, 1792, 7168):
        b0 = (j**3 - 1).bit_length()
        b1 = 4 * j // 7
        assert b0 <= b1
        samples(j, b0)
        samples(j, b1)
        assert j % 7 == 0
        # Thin strip: a fixed subcube fits in the plateau with one-step margin.
        w = F(1, 2 ** (4 * j // 7))
        h = F(1, 2**j)
        assert 2 * (w / 16) + 4 * h < w / 2
        print(
            "j",
            j,
            "broad lower / epsilon",
            2 * F(1 + b1 - b0, j),
            "thin fraction >=",
            F(1, 16**3),
        )
    # Majorant inside (13) for all residues modulo seven by geometric sum.
    q = F(3, 4)
    assert q * q > F(1, 2)
    for k in range(7):
        for d in range(64):
            n = 4 * (k + d) // 7
            e = 4 * k // 7
            upper = sum(q ** max(e - b, 0) for b in range(n + 1))
            assert upper <= 4 + d
    assert sum(F(1 + d, 2**d) for d in range(80)) < 4
    print("thin sum, seven residues; upper 4+d, total kernel mass 4")


if __name__ == "__main__":
    scales()
    kernel()
    windows()
    pulses()
    test_lines()
    print("D4 series OK")
