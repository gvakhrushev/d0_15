"""Independent exact checks for SMOOTHED_RU.md, including the old coefficient."""

from itertools import product, combinations
from fractions import Fraction as Q
import sympy as s

r = list(range(4))
unit = s.eye(4)
axis = [unit[:, k] for k in r]
pairs = list(combinations(r, 2))


def algebra():
    p = s.symbols("p")
    G = s.diag(s.Matrix([[0, 1], [1, p]]), -1, -1)
    x = s.symbols("x:18")
    X = [s.zeros(4) for i in r]
    for j in range(1, 4):
        for a, (k, last) in enumerate(pairs):
            X[j][k, last] = x[6 * j - 6 + a]
            X[j][last, k] = -X[j][k, last]
    Z = [Y * G for Y in X]
    P = sum((X[i] * G * X[j] - X[j] * G * X[i])[i, j] for i, j in product(r, repeat=2))
    H = s.hessian(P, x)
    J = s.Matrix(4, 4, s.symbols("J:16"))
    tr = J.trace()

    def variation(Z):
        total = s.Integer(0)
        for i, j in product(r, repeat=2):
            V = (Z[i] * Z[j] - Z[j] * Z[i]) * G.inv()
            R = tr * V - J * V - V * J.T
            total += (R[i, j] - R[j, i]) / 8
        return s.factor(total)

    assert H.rank() == 12
    free = next(iter(s.linsolve((H, s.zeros(18, 1)), x)))
    sub = dict(zip(x, free))
    Q0 = variation([A.subs(sub) for A in Z])
    assert Q0 == J[1, 0] * (x[1] * x[17] + x[2] * x[12] + x[14] ** 2 - x[13] ** 2)
    coef = -(x[13] ** 2) * J[1, 0]
    assert Q0.subs({x[12]: 0, x[14]: 0, x[17]: 0}) == coef
    print(
        "K-only kernel: dimension 6, both signs. K plus old y: -v^2 J[1,0] with the same normalization."
    )
    # Variation for arbitrary skew Z, before restricting to the kernel.
    J[:, 0] = s.zeros(4, 1)
    dZ = [-sum((J[i, j] * X[i] for i in r), s.zeros(4)) for j in r]
    deltaP = sum(
        s.diff(P, x[6 * i - 6 + k]) * dZ[i][m, n]
        for i in (1, 2, 3)
        for k, (m, n) in enumerate(pairs)
    )
    total = 0
    for i, j in product(r, repeat=2):
        V = X[i] * G * X[j] - X[j] * G * X[i]
        total += (J.trace() * V - J * V - V * J.T)[i, j]
    assert s.expand(total - J.trace() * P - deltaP) == 0
    print(
        "Column cancellation on the whole kernel by a polynomial identity before imposing stationarity."
    )


def displacements():
    def step(x, i, t):
        return tuple(y + t * (j == i) for j, y in enumerate(x))

    def ell(x):
        return Q(8 + sum((k + 3) * (y + 2) ** 2 for k, y in enumerate(x)), 7)

    def u(x):
        return s.Matrix(
            [
                Q(1 + (len(x) + k) * sum((j + 1) * (y + 2) ** 3 for j, y in enumerate(x)), 7 + k)
                for k in r
            ]
        )

    def DA(x, j, i, f):
        return (
            sum(
                sg * w * f(step(step(x, i, t), j, sg))
                for sg in (-1, 1)
                for t, w in ((0, 2), (-1, 1), (1, 1))
            )
            / 8
        )

    count = 0
    for x in product((0, 1), repeat=4):
        for i, j in product(r, repeat=2):
            if i == j:
                continue
            pair = s.zeros(4, 1)
            perturbed = s.zeros(4, 1)
            for sig, tau in product((-1, 1), repeat=2):
                start = x
                for a, t in ((i, sig), (j, tau), (i, -sig), (j, -tau)):
                    end = step(start, a, t)
                    for z in (start, end):
                        pair += (Q(sig * tau * t, 2) * ell(z) / ell(x)) * axis[a]
                        if a == i:
                            perturbed += (Q(sig * tau * t, 2) * ell(z) / ell(x)) * u(z)
                    start = end
            independent = 4 * (-DA(x, j, i, ell) * axis[i] + DA(x, i, j, ell) * axis[j]) / ell(x)
            assert pair == independent
            independent = s.Matrix(
                [-4 * DA(x, j, i, lambda y: ell(y) * u(y)[a]) / ell(x) for a in r]
            )
            assert perturbed == independent
            count += 1
    print(
        "Signed scalar shifts and free single-column variations:",
        count,
        "ordered pairs of distinct axes at 16 starts.",
    )


def boxes():
    sites = list(product((0, 1), repeat=3))
    count = 0
    for mask in range(256):
        E = [u for i, u in enumerate(sites) if mask & (1 << i)]
        n = len(E)
        ns = [len({x[:i] + x[i + 1 :] for x in E}) for i in range(3)]
        assert n * n <= ns[0] * ns[1] * ns[2]
        assert 27 * n * n <= sum(ns) ** 3
        count += 1
    print("Exact transverse projection bounds:", count, "supports.")


if __name__ == "__main__":
    algebra()
    displacements()
    boxes()
