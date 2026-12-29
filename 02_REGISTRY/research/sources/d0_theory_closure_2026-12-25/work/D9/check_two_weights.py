"""Целые коэффициенты 48 путей, обе мерки, две степени и контроль с неправильным весом."""

from itertools import permutations, product
from random import Random
import sympy as s

axes = range(4)
eye = s.eye(4)
J0 = s.zeros(4)
eta = s.diag(1, -1, -1, -1)
pairs = list(permutations(axes, 2))
rng = Random(90112)


def basis(i, j):
    return eye[:, i] * eye[j, :]


def form(a, b):
    return a * b - b * a


def anti(A, i, j):
    return A[i, j] - A[j, i]


def hj(P, V):
    return P.trace() * V - P * V - V * P.T


def incidence():
    # First order loop at each signed starting point. The marked edge is
    # translated to the origin before reading the coefficient on the coframe.
    ang = {}
    sh = {}
    for i, j in pairs:
        for d, k in product(axes, repeat=2):
            ang[i, j, d, k] = sh[i, j, d, k] = 0
        for p, t in product((-1, 1), repeat=2):
            x = [0] * 4
            for k, u in ((i, p), (j, t), (i, -p), (j, -t)):
                y = x[:]
                y[k] += u
                for d in axes:
                    # For a negative edge, its positive base is at the other end.
                    ang[i, j, d, k] -= p * t * u * (x if u > 0 else y)[d]
                    sh[i, j, d, k] += p * t * u * (x[d] + y[d])  # double the midpoint
                x = y
            assert x == [0] * 4
    return ang, sh


ang, sh = incidence()


def coeffs(H, p, P, d, z, b):
    vec = H.inv() * b
    Z = 4 * z * vec
    X = [eye[:, i] * p.T - p * eye[i, :] for i in axes]
    # First variation after summing over the signed words, before dividing by 32.
    ar = 0
    sr = 0
    for i, j in pairs:
        for k in axes:
            if ang[i, j, d, k]:
                ar += z * ang[i, j, d, k] * anti(hj(P, X[k]), i, j)
            if sh[i, j, d, k]:
                sr += sh[i, j, d, k] * anti(P[:, k] * Z.T, i, j)
    sr = s.Rational(sr, 2)
    assert ar == 32 * z * (P.trace() * p[d] - (P * p)[d])
    assert sr == 8 * ((P * Z)[d] - P.trace() * Z[d])
    v = z * (p - vec)
    assert ar + sr == 32 * (P.trace() * v[d] - (P * v)[d])
    return ar


def signed_form(U, i, j, p, t):
    # Literal Cayley factors through second order. Backward edges use -U.
    first = J0
    second = J0
    for k, u in ((i, p), (j, t), (i, -p), (j, -t)):
        b = u * U[k]
        second += first * b + b * b / 2
        first += b
    assert first == J0
    assert second == p * t * form(U[i], U[j])
    return second


def quad(H, p, P, z):
    # Integer normalization by 32; polarize the K row.
    X = [eye[:, i] * p.T - p * eye[i, :] for i in axes]
    F = [x * H for x in X]
    T = [hj(P, x) * H for x in X]
    G = H.inv()
    val = 0
    for i, j in pairs:
        v = form(F[i], F[j])
        dv = form(F[i] + T[i], F[j] + T[j]) - v - form(T[i], T[j])
        val += 4 * z * anti(hj(P, v * G) - dv * G, i, j)
    a = (p.T * H * p)[0]
    b = (p.T * H * P * p)[0]
    assert val == 48 * z * (P.trace() * a - 2 * b)
    return val


def samples():
    yield eta
    yield s.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    yield s.Matrix([[0 if a == b else 1 for a in axes] for b in axes])
    for _ in range(4):
        B = eye.copy()
        for _ in range(6):
            i, j = rng.sample(list(axes), 2)
            B = B * (eye + rng.choice([-2, -1, 1, 2]) * basis(i, j))
        yield B.T * eta * B


def main():
    total = 0
    signs = set()
    wrong = [0, 0]
    for H in samples():
        assert H.det() < 0 and H == H.T
        z = s.Integer(3)
        b = s.Matrix([2, -3, 4, 1])
        pairs0 = [(basis(i, j), 0) for i, j in pairs]
        pairs0.extend([(basis(i, i) - basis(3, 3), 0) for i in range(3)])
        pairs0.append((eye, 1))
        vecs = [
            s.Matrix([0, 1, 0, 0]),
            s.Matrix([2, 3, -1, 4]),
            s.Matrix([1, -1, 0, 0]),
            s.Matrix([1, 0, 0, 0]),
        ]
        for p in vecs:
            signs.add(s.sign((p.T * H * p)[0]))
            Y = [(eye[:, i] * p.T - p * eye[i, :]) * H for i in axes]
            for i, j in pairs:
                for r, t in product((-1, 1), repeat=2):
                    signed_form(Y, i, j, r, t)
            for P, kind in pairs0:
                residual = quad(H, p, P, z)
                # normalized derivative of z = 2 z H p
                grad = sum((H * p)[d] * coeffs(H, p, P, d, z, b) for d in axes)
                assert grad == 32 * z * (P.trace() * (p.T * H * p)[0] - (p.T * H * P * p)[0])
                exponent2 = (-3, -1)[kind]
                assert residual + exponent2 * grad == 0
                if residual + (-1, -3)[kind] * grad != 0:
                    wrong[kind] += 1
                total += 1
    assert signs == {-1, 0, 1}
    assert all(wrong)
    print(
        "Exact 48-word coefficients with scalar cancellation,",
        4 * total,
        "matrix derivative probes.",
    )
    print(
        "Trace-free and trace exponents verified:",
        total,
        "quadratic tests, swapped weights fail",
        *wrong,
    )


if __name__ == "__main__":
    main()
