"""Cross-polarised Rosen frame. Reuse the full independent probes."""

from functools import lru_cache
from itertools import combinations
import sympy as s
from check_impulse_identities import axes, h, eta, M, N, raw_rows, central


def family(prefix):
    return [s.Matrix(2, 2, s.symbols(prefix + tag + "0:4")) for tag in ("t", "p", "m")]


def check():
    A = family("a")
    P = family("p")

    def E(j):
        return s.diag(1, 1, A[j])

    @lru_cache(None)
    def rotation(t, i, sg):
        if i < 2:
            return M
        z = sg * h * (P[t][0, i - 2] * N[2] + P[t][1, i - 2] * N[3])
        return M + z + z * z / 2

    def pair(X):
        return (A[0].adjugate() * X).trace()

    count, K, dE, dY = raw_rows(E, rotation)
    assert count == 48
    B = A[0].T * P[0]
    Z = (h * P[0] - central(A)).adjugate()
    targets = {
        (1, 0, 1): h * pair(P[0]) - central([x.det() for x in A]),
        (1, 2, 3): h * (B[1, 0] - B[0, 1]),
    }
    for i in (2, 3):
        for j in (2, 3):
            targets[i, 0, j] = Z[i - 2, j - 2]
    for i in axes:
        for j, k in combinations(axes, 2):
            X = (M[:, j] * M[:, k].T - M[:, k] * M[:, j].T) * eta
            assert s.cancel((K[i] * X).trace() - 16 * targets.get((i, j, k), 0)) == 0
    assert (dE - 16 * h * pair(central(P)) * M[:, 1] * M[:, 0].T).applyfunc(s.cancel).is_zero_matrix
    assert (
        (dY - 4 * h * pair(h * (P[1] + P[2]) - 2 * central(A)) * M[:, 0])
        .applyfunc(s.cancel)
        .is_zero_matrix
    )
    print(
        "48 signed loops: all independent rows agree for arbitrary 2x2 transverse frame and null rotations"
    )


def phase():
    # s0 = sin(theta), c0 = cos(theta), a = epsilon^2
    a, c0 = s.symbols("a c0")
    s02 = 1 - c0**2
    X = 1 - a * c0
    Y = a
    G = X * X + Y * Y * s02
    C = X * c0 - Y * s02
    S = X + Y * c0
    assert s.expand(Y - a * S) == 0
    assert s.expand(X - a * C - G) == 0
    C2 = X * X - Y**2 * s02 - a * (C * C - S * S * s02)
    assert s.expand(C2 - (1 - a) * (G + 2 * a * s02)) == 0
    print("phase identities: skew=0, C1^2=1-2ac+a^2, C2/C0=1+2a(1-c^2)/C1^2")


if __name__ == "__main__":
    check()
    phase()
