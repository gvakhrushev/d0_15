"""Initial identities for the two real polarizations, arbitrary independent letters."""

from check_impulse_identities import M, N, raw_rows, h, central, s, eta, axes, product, combinations
from functools import lru_cache

J = s.Matrix([[0, 1], [1, 0]])
vars = {x: s.symbols(x + " " + x + "p " + x + "m") for x in "acdRbpu"}
a, c, d, R, b, p, u = vars.values()
A = [R[i] * s.eye(2) + b[i] * J for i in range(3)]
P = [p[i] * s.eye(2) + u[i] * J for i in range(3)]


def frame(i):
    E = s.diag(a[i], d[i], A[i])
    E[1, 0] = c[i]
    return E


@lru_cache(None)
def rot(i, j, sgn):
    if j < 2:
        return M
    z = h * sgn * (p[i] * N[j] + u[i] * N[5 - j])
    return M + z + z * z / 2


def check():
    count, K, E, y = raw_rows(frame, rot)
    print("raw", count)
    assert count == 48
    mass = central([x.det() for x in A])
    L = a[0] * d[0] * h * P[0] - central([x * t for x, t in zip(A, d)])
    T = h * a[0] * (A[0].adjugate() * P[0]).trace() - mass
    expected = {(1, 0, 1): 16 * T}
    for i, j in product((2, 3), repeat=2):
        expected[(i, 0, j)] = 16 * L.adjugate()[i - 2, j - 2]
    for i in axes:
        for right, r in combinations(axes, 2):
            X = (M[:, right] * M[:, r].T - M[:, r] * M[:, right].T) * eta
            z = s.cancel((K[i] * X).trace() - expected.get((i, right, r), 0))
            if z:
                print("k", i, right, r, s.factor(z))
            assert not z
    print("K 24 exact")
    U = 16 * h * a[0] * (A[0].adjugate() * central(P)).trace()
    for i, j in product(axes, repeat=2):
        z = s.cancel(E[j, i] - (U if (i, j) == (0, 1) else 0))
        if z:
            print("e", i, j, s.factor(z), s.factor(E[j, i]))
        assert not z
    print("E 16 exact")
    Y = (
        A[0].det() * (d[1] - d[-1])
        + d[0] * (A[0].adjugate() * (A[1] - A[-1])).trace()
        - h
        * d[0]
        / 2
        * (A[0].adjugate() * sum(((a[0] + a[t]) * P[t] for t in (-1, 1)), s.zeros(2))).trace()
    )
    assert (y + 4 * a[0] * h * Y * M[:, 0]).applyfunc(s.cancel).is_zero_matrix
    print("Y 4 exact")


if __name__ == "__main__":
    check()
