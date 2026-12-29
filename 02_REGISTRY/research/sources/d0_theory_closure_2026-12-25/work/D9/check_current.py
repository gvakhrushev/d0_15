"""Finite checks for CURRENT_RU.md. Flux at original 48 loops, integer example and two-minor identities."""

from collections import defaultdict
from itertools import combinations, permutations, product
from fractions import Fraction as Q
from functools import lru_cache
import sympy as s
import mpmath as mp
from check_two_sides import eye4, eta, r, h, z, step, frame, G, P, signs
from issued_rows import original, generators, issued, matrix_reader, stored, zero

axes = range(4)
pairs = list(combinations(axes, 2))


def flux():
    def psi(x):
        return s.Rational(7 + sum((i + 1) * (u + 1) ** 3 for i, u in enumerate(x)), 17)

    count = 0
    for a in (0, 15):
        Y = s.Matrix([1, 3, -5, 4])
        E = frame(z)
        Z = E.det() * Y
        flat = s.zeros(4, 1)
        row = 0
        fluxes = defaultdict(int)
        for (i, j), sg, th in product(permutations(axes, 2), signs, signs):
            path = ((i, sg), (j, th), (i, -sg), (j, -th))
            direct = s.eye(5)
            derivative = s.zeros(5)
            pos = z
            prefix = []
            M = eye4
            for k, t in path:
                end = step(pos, k, t)
                link = G(pos, k, t, a)
                diff = s.zeros(5)
                diff[:4, :4] = (psi(end) - psi(pos)) * link[:4, :4]
                diff[:4, 4] = t * h * diff[:4, :4] * frame(end)[:, k] / 2
                derivative = derivative * link + direct * diff
                direct = direct * link
                for corner in (0, 1):
                    if corner:
                        M = M * P(pos, k, t, a)
                        prefix.append((pos if t == 1 else end, k, t))
                    v = M * r[k]
                    d = sg * th * t * (v[i] * Z[j] - v[j] * Z[i]) / s.Integer(64)
                    d0 = sg * th * t * (r[k][i] * Z[j] - r[k][j] * Z[i]) / s.Integer(64)
                    for y, m, u in prefix:
                        fluxes[y, m] -= u * d / 3
                        flat[m] -= u * d0 / 3
                pos = end
            assert pos == z
            shift = E.inv() * derivative[:4, 4] / (32 * h * h)
            row += sg * th * (shift[i] * Z[j] - shift[j] * Z[i])
            count += 1
        assert flat == Z / 4
        got = -3 * sum(c * (psi(step(x, k, 1)) - psi(x)) / h for (x, k), c in fluxes.items())
        assert s.cancel(row - got) == 0
    print(
        "Three-dimensional face flux: derivative of all",
        count,
        "noncommuting ordered loops, exact weights and factor Z/4.",
    )


def wedge():
    x = s.symbols("x:8")
    B = s.Matrix(2, 4, x)
    S = B.T * B
    a = B.extract([0, 1], [1, 2]).det()
    J = s.Matrix(
        [a * a, -S[0, 1] * S[2, 2] + S[0, 2] * S[1, 2], -S[0, 2] * S[1, 1] + S[0, 1] * S[1, 2], 0]
    )
    assert s.simplify(B * J) == s.zeros(2, 1)
    assert s.expand(J[1] ** 2 - a**2 * (S[0, 0] * S[2, 2] - S[0, 2] ** 2)) == 0
    v = s.Matrix(s.symbols("v:4"))
    g = s.Matrix(4, 4, lambda i, j: s.Symbol("g%d%d" % (min(i, j), max(i, j))))
    # Algebra of each contraction after writing w=g^{-1}v.
    w = s.Matrix(s.symbols("w:4"))
    v = g * w
    C = [r[i] * v.T - w * r[i].T * g for i in axes]
    assert all(s.expand(y.trace()) == 0 for y in C)
    assert all(s.expand(sum(C[i][i, j] for i in axes) - 3 * v[j]) == 0 for j in axes)
    print("Exact tensor reconstruction and the common current for an arbitrary two-row gradient.")


def flrw():
    a, ap, v = s.symbols("a ap v")
    E = s.diag(1, a, a, a)
    g = E.T * eta * E
    gamma = [s.zeros(4) for i in axes]
    for i in (1, 2, 3):
        gamma[i][0, i] = a * ap
        gamma[0][i, i] = gamma[i][i, 0] = ap / a
    grad = v * eye4[:, 0]
    ks = []
    for i in axes:
        C = eye4[:, i] * grad.T - g.inv() * grad * eye4[i, :] * g
        w = s.simplify((E * (gamma[i] + C) - int(i == 0) * ap * E.diff(a)) * E.inv())
        assert w.T * eta + eta * w == s.zeros(4)
        coeff = [s.simplify(w[i, j] * gen[i, j]) for (i, j), gen in zip(pairs, generators)]
        assert s.simplify(
            sum((m * gen for m, gen in zip(coeff, generators)), s.zeros(4)) - w
        ) == s.zeros(4)
        ks += coeff
    evaluate = s.lambdify((a, ap, v), list(E) + ks + list(4 * E * g.inv() * grad), "mpmath")

    def reader(j, t0):
        n = 4**j

        @lru_cache(None)
        def node(k, places):
            with mp.workdps(places):
                t = mp.mpf(t0.numerator) / t0.denominator + mp.mpf(k) / (2 * n)
                scale = (1 + t) ** (mp.mpf(1) / 3)
                deriv = scale / (3 * (1 + t))
                angle = mp.log(j + 1)
                vals = [0] * 74

                def issue(y):
                    return int(mp.nint(n**6 * y))

                for sect, amp in enumerate(
                    (mp.cos(angle) * mp.sqrt(2) / 3, mp.sin(angle) * mp.sqrt(2) / 3)
                ):
                    data = evaluate(scale, deriv, amp / (1 + t))
                    vals[:16] = list(map(issue, data[:16]))
                    vals[16 + 24 * sect : 40 + 24 * sect] = [issue(x / n) for x in data[16:40]]
                    vals[64 + sect] = issue(mp.exp(amp * mp.log(1 + t)))
                    vals[66 + 4 * sect : 70 + 4 * sect] = list(map(issue, data[40:]))
                return tuple(vals)

        def read(x):
            value = node(x[0], 65)
            assert value == node(x[0], 100)
            return value

        return read

    markers = original.late_marker_table()
    for j in (3, 4, 5):
        n = 4**j
        for at in (Q(0), Q(1, 16)):
            read = reader(j, at)
            if not at:
                assert read(zero)[64:66] == (n**6, n**6)
            nxt = reader(j + 1, at)
            rows, slots, _, missed = issued(n, markers, read)
            assert missed == [[], []], (j, at, missed)
            word = matrix_reader(n, read)
            assert stored(word, matrix_reader(4 * n, nxt)) * n * j < 4
            peak = 0
            for sect, i in product((0, 1), axes):
                vals = [word(zero, sect, ((i, d),)) for d in signs]
                scales = [
                    s.Rational(
                        read(zero)[64 + sect],
                        read(tuple(2 * d * int(k == i) for k in axes))[64 + sect],
                    )
                    for d in signs
                ]
                X, W = vals
                N, B = (u * last for u, last in zip(vals, scales))
                for C in (X + W - 2 * eye4, X.inv() + W.inv() - 2 * eye4, N + B - 2 * eye4):
                    peak = max(peak, max(map(abs, C)))
            assert peak * n * n < 8
            print("FLRW n", n, "t", at, "all 148 sides pass, all components <8h², M errors <4h/j")


if __name__ == "__main__":
    flux()
    wedge()
    flrw()
