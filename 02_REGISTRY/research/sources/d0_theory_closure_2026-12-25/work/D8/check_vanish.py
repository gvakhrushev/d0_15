"""Д8. Два начала, их сумма и знак энергии на световой частоте."""

from fractions import Fraction as Q
from itertools import product, permutations

import sympy as s
from check_record import identity, original, issued
from check_symbol import formula, joined, loop_matrix

axes = range(4)
eye = s.eye(4)
eta = s.diag(1, -1, -1, -1)


def signed(n, markers):
    m = n**6
    v = (1, -2, 3, 4, 5, 2, -1, -6)

    def make(location, polarity=1):
        def read(address):
            p = tuple(x // 2 for x in address)
            sign = polarity * (-1) ** (sum(p) % 2)
            a = identity(m)
            a[66:74] = [sign * x * (m // 8) for x in v]
            if p == location:
                a[66] += m // 4
            assert all(isinstance(t, int) for t in a)
            return tuple(a)

        return read

    good, cap, gain, fails = issued(n, markers, make(None))
    assert fails == [[], []]
    odd, _, _, _ = issued(n, markers, make(None, -1))
    assert not any(v for pair in odd + good for v in pair)
    assert all(abs(x) <= cap for row in good for x in row)
    _, _, _, same = issued(n, markers, make((0, 0, 0, 0)))
    assert same == [[], []]
    bad, _, _, missed = issued(n, markers, make((1, 0, 0, 0)))
    assert missed[0] == missed[1] == [5, 10, 15, 22, 29, 36, 64]
    assert missed[0] and missed[1]
    assert max(abs(x) for row in bad for x in row) > cap
    error = max(Q(abs(x), gain) for row in good for x in row)
    print(
        f"n={n}: alternating pair 148 signs pass, max normalized={error}; "
        f"one-site change first seen from adjacent node, both sides ({len(missed[0])}, {len(missed[1])})"
    )


def projection():
    # Equal weights at a common frame. No phi rows used here.
    g = s.Matrix(4, 4, lambda i, j: s.Symbol(f"g{min(i, j)}{max(i, j)}"))
    sint = s.symbols("s:4")
    c = s.symbols("c:4")
    mat = joined(formula(g, sint, [2 * t * t - 1 for t in c], c, s.symbols("u:4")))
    projected = mat[:16, :].col_join(mat[16:40, :] + mat[40:64, :])
    assert projected[:, 1:5] == projected[:, 5:9]
    k = projected[:16, 1:5]
    # Sum the diagonal equations after cancellation of c_i^2.
    trace = sum((k[5 * i, :] / c[i] ** 2 for i in axes), s.zeros(1, 4))
    assert (trace - 3 * s.I * s.Matrix(1, 4, sint)).applyfunc(s.expand) == s.zeros(1, 4)
    for i, j in product(axes, repeat=2):
        r = (k[4 * i + j, :] / c[j] ** 2 - int(i == j) * trace / 3).applyfunc(s.expand)
        assert r == -s.I * sint[i] * eye[j, :]
    dc = joined(loop_matrix(eta, [s.S.One] * 4))
    assert dc[16:40, 1:5].rank() == 4 and dc[40:64, 5:9].rank() == 4
    alternating = joined(loop_matrix(eta, [s.I] * 4))
    assert alternating == s.zeros(74, 9)
    a = s.Rational(1, 3)
    singular = joined(
        formula(
            s.diag(a, -1, -1, -1),
            [2 * s.sqrt(2) * a] * 4,
            [a] * 4,
            [s.sqrt(2 * a)] * 4,
            [s.sqrt(a)] * 4,
        )
    )
    reduced = singular[:16, :5].col_join(singular[16:40, :5] + singular[40:64, :5])
    assert singular.rank() == 8 and reduced.rank() == 5
    print("two K blocks: mean ranks 4+4, alternating rank 0; trace=3, resonance ranks 8/9 -> 5/5")


def null_energy():
    # Differentiate the complementary two-by-two minors explicitly. Compute
    # the B'' term after contraction, without forming a matrix of minors.
    p, q, f, g = s.symbols("p q f g", real=True)
    wave = s.zeros(4)
    wave[1:3, 1:3] = s.Matrix([[p, q], [q, -p]])
    for sign in (-1, 1):
        k = s.Matrix([1, 0, 0, sign])
        v = [eta * (wave[:, r] * k.T - k * wave[r, :]) / 2 for r in axes]
        assert sum((k[r] * v[r] for r in axes), s.zeros(4)) == s.zeros(4)
        assert all((a * b - b * a).applyfunc(s.expand) == s.zeros(4) for a, b in product(v, v))
        two = 0
        for r, t, m in permutations((1, 2, 3)):
            for a, b, d in permutations((1, 2, 3)):
                two += (
                    s.LeviCivita(r, t, m, 0)
                    * s.LeviCivita(a, b, d, 0)
                    * v[r][d, m]
                    * (v[t] * eta)[a, b]
                )
        assert s.expand(two) == p**2 + q**2
        # At the flat frame, D=det(b) (b^T eta b)^{-1}.
        t = s.symbols("t")
        rep = s.diag(1 + t, 1, 1, 1)
        dd = (rep.det() * (rep.T * eta * rep).inv()).diff(t).subs(t, 0)
        assert dd == -eye
        matter = -s.Rational(3, 2) * (k.T * dd * k)[0] * (f * f + g * g)
        assert matter == 3 * (f * f + g * g)
    print("both null orientations: [V_r,V_t]=0; Q=(p^2+q^2)/2+3(f^2+g^2)")


if __name__ == "__main__":
    projection()
    null_energy()
    markers = original.late_marker_table()
    for n in (64, 256):
        signed(n, markers)
