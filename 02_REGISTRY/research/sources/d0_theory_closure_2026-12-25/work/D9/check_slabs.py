"""Identities in RESERVE and SLABS. Exact finite checks, no asymptotic inference."""

from itertools import product
import sympy as s

unit = s.eye(4)
eta = s.diag(1, -1, -1, -1)


def reserve():
    r = [unit[:, i] for i in range(4)]
    for scale in (3, 32, 4096):
        boost = unit.copy()
        boost[0, 0] = boost[1, 1] = s.Rational(scale**2 + 1, 2 * scale)
        boost[0, 1] = boost[1, 0] = s.Rational(scale**2 - 1, 2 * scale)
        e = s.Matrix([[1, 0, 2, 1], [0, 1, 0, 1], [0, 0, 1, 2], [0, 0, 0, s.Rational(1, scale)]])
        y = s.Matrix([2, -3, 1, 5])
        shift = r[0] + 2 * r[1] - r[2]
        for a in (boost, -boost):
            assert a.T * eta * a == eta and a.det() == 1
            W = eta * e.inv().T
            z = e.inv() * y
            V = a * W + shift * z.T
            U = a.inv() * (W - shift * z.T)
            assert W == V * e.T * eta * U + shift * z.T * (unit - e.T * eta * U)
            assert (unit + a) * W == V + a * U
        # Large nilpotent increment, both opposing sums exactly zero.
        step = scale * (r[0] + 2 * r[2]) * r[1].T
        assert step**2 == s.zeros(4)
        T = unit + step
        B = unit - step
        assert T + B == T.inv() + B.inv() == 2 * unit
        g = e.T * eta * e
        for F, P in ((g, T), (g.inv(), T.inv().T)):
            vals = [(P**k).T * F * (P**k) for k in range(4)]
            assert vals[3] - 3 * vals[2] + 3 * vals[1] - vals[0] == s.zeros(4)
            assert vals[2] - 2 * vals[1] + vals[0] == 2 * (P - unit).T * F * (P - unit)
        # Neither of the opposing sums may be used as a scalar polynomial in P.
        B = B + s.Rational(1, scale**4) * r[1] * r[0].T
        X = T + B
        Y = T.inv() + B.inv()
        Z = X.inv() * T
        assert X * Y != Y * X and Y * X == (Z * (unit - Z)).inv()
    print("RESERVE: both time orientations, primal and dual third differences, noncommuting sums.")


def slabs():
    # Integer cutoffs in (J) multiplied by R. Include centres in adjacent slices.
    w, R = 2, 23
    centres = ((0, 0, 0, 0), (1, 1, 1, 3), (-9, 4, 1, 12))
    normals = list(product((-1, 1), repeat=3))

    def cutoff(x, v):
        out = 0
        for z in centres:
            if abs(z[0] - x[0]) > w:
                continue
            k = tuple(q - p for q, p in zip(x[1:], z[1:]))
            if abs(sum(i * j for i, j in zip(k, v))) <= 3 * w:
                out = max(out, min(R, 2 * R - max(map(abs, k))))
        return out

    def shifted(x, i, a):
        return tuple(t + a * (j == i + 1) for j, t in enumerate(x))

    samples = set()
    for z in centres:
        for d in product(range(-w, w + 1), repeat=4):
            x = tuple(i + j for i, j in zip(z, d))
            samples.add(x)
            assert all(cutoff(x, v) == R for v in normals)
            for i, j in ((0, 1), (0, 2), (1, 2)):
                assert sum(v[i] * v[j] * cutoff(x, v) for v in normals) == 0
    # With the centre constrained to the same slice this point would be lost.
    assert all(z[0] != -1 for z in centres) and cutoff((-1, 0, 0, 0), normals[0]) == R
    for a, r, t in product((-9, -1, 0, 1), range(-2 * R - 1, 2 * R + 2), (-7, 0, 4, 6, 7, 8)):
        samples.add((a, r, t - r, 0))
    peak = 0
    for x, v in product(samples, normals):
        grad = [cutoff(shifted(x, i, 1), v) - cutoff(shifted(x, i, -1), v) for i in range(3)]
        for i, j in ((0, 1), (0, 2), (1, 2)):
            diff = abs(grad[i] - v[i] * v[j] * grad[j])
            assert diff <= 2
            peak = max(peak, diff)
    assert peak == 2
    # A single column annihilates every pair containing that column.
    M = s.Matrix([[5, 1, -4, 8], [2, -5, 1, 7], [0, 8, 2, -4], [-5, 1, 0, 8]])
    for a in range(4):
        J = s.Matrix(s.symbols("u0:4")) * unit[a, :]
        N = s.trace(J) * M - J * M - M * J.T
        assert (N - N.T).expand()[a, :] == s.zeros(1, 4)
    print(
        "SLABS:", len(samples), "locations, eight signs, adjacent slices, maximal difference 1/R."
    )


if __name__ == "__main__":
    reserve()
    slabs()
