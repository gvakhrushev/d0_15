"""Д4. Передача без z, знаки углов и проверка 148 реальных сторон."""

from fractions import Fraction as F
from functools import lru_cache
from math import ceil, floor
import numpy as np
import sympy as sp
from mass_rows import all_tests
from levels import alt, A, beta, eye, check, skew


def algebra():
    u = lambda name: sp.Matrix(sp.symbols(f"{name}0:3"))
    v, w, b, z, xi = map(u, ("v", "w", "b_", "Z", "q"))
    p = alt(v)
    scalar = sp.Symbol("r")
    star = A + beta * beta.T
    wedge = lambda x, y: x * y.T - y * x.T

    def read(j, P, psi, omega, sign=1):
        e = eye[:, j]
        return P + wedge(e, (psi + sign * star[j, j] * omega * e) / beta[j])

    for j in range(3):
        e = eye[:, j]
        check(wedge(e, (alt(w) - w[j] * alt(e)) * v) - v[j] * wedge(e, alt(w) * e))
        omega = scalar * alt(xi)
        P = wedge(e, b - omega * beta + z / 2) + xi[j] * p
        psi = -omega * A * e + b * beta[j]
        n = -alt(e) * star * e / beta[j]
        answer = wedge(e, 2 * b + z / 2 + scalar * xi[j] * n) + xi[j] * p
        check(read(j, P, psi, omega) - answer)

        for i in range(3):
            omega = scalar * alt(eye[:, i])
            B = b - eye[:, i] * b[i]
            P = wedge(e, -B - omega * beta) if i != j else sp.zeros(3)
            psi = -omega * A * e + B * beta[j] if i != j else sp.zeros(3, 1)
            check(read(j, P, psi, omega))
            if i != j:
                assert (
                    not read(j, P, psi, omega, -1).applyfunc(sp.cancel).is_zero_matrix
                )
    print("three long identities, nine corner identities; wrong sign ruled out on six")

    S = sp.Matrix([[1, 2, 3], [1, 1, 0], [0, 1, 2]])
    rho = sp.Symbol("rho", nonzero=True)
    E = S.row_join(sp.zeros(3, 1)).col_join((rho * beta.T).row_join(sp.Matrix([[rho]])))
    eta = sp.diag(-1, -1, -1, 1)
    g = E.T * eta * E
    omega = skew(alt(v), b) * eta
    X = E.inv() * omega * eta * E.inv().T
    check(X[:3, :3] + S.inv() * omega[:3, :3] * S.inv().T)
    check((X * g)[:3, 3] / rho**2 - S.inv() * b / rho)
    print("non-diagonal frame, arbitrary shift and infinitesimal angle")


def series():
    a = F(99, 200)
    assert 2 * a * (1 + F(1, 98)) - 1 == F(1, 9800)
    assert 2 * a * (1 + F(1, 99)) - 1 == 0
    print("terminal surplus", F(1, 9800), "J/99 is borderline")
    for j in (7, 16, 32, 64, 128, 512, 4096, 65536):
        slope = [F(2**k, 2 ** ceil(k * a)) for k in range(min(33, j))]
        if j <= 32:
            moment = F(sum(t * t for t in slope), 2**j)
            assert moment >= F(2 ** (j - 2), 2 ** (2 * ceil((j - 1) * a)))
        end = j + ceil(F(j, 98))
        cost = sum(F(1, (k + 1) * (k + 1).bit_length()) for k in range(j, end + 1))
        assert cost <= F(end - j + 1, (j + 1) * (j + 1).bit_length())
        if j >= 512:
            print("window", j, end, "shift sequence sum", format(float(cost), ".7g"))


def profile(s, n):
    a = F(99, 200)
    eps = F(1, 64)
    j = n.bit_length() - 1
    assert 2**j == n
    t = abs(F(s, n))
    f = 1 + eps * sum(
        F(abs(2**k * t - floor(2**k * t + F(1, 2))), 2 ** ceil(k * a)) for k in range(j)
    )
    if t == 0:
        return f, F(0)
    k = max(0, j - abs(s).bit_length())
    scale = lambda i: F(1, (i + 1) * (i + 1).bit_length())
    assert F(1, 2 ** (k + 1)) <= t <= F(1, 2**k)
    c = 2 ** (k + 1) * t - 1
    return f, eps * (scale(k) * c + scale(k + 1) * (1 - c))


def record(n, site, negative=False, profile_at=profile):
    M = n**6
    E = np.array(
        [[1, 1, -1, 8], [-8, 0, 0, 0], [0, 8, 0, 0], [0, 0, 8, 0]], dtype=object
    ) * (M // 8)

    @lru_cache(None)
    def node(x, meter):
        A0 = E.copy()
        f, r = profile_at(x[0] + site, n)
        for k in range(4):
            A0[k, 0] = floor(f * E[k, 0] + r * E[k, 3] + F(1, 2))
        if negative:
            A0[1, 0] += M * x[1] // 32
        return A0, M, np.zeros(4, dtype=object)

    return node, lambda x, channel, i: [0] * 6


def run():
    algebra()
    series()
    for n in (64, 256):
        for site in (0, 1, n // 4):
            cut, worst, fail, val = all_tests(n, "band", record(n, site))
            assert not fail and len(val) == 148
            print(
                "n", n, "site", site, "148 accepted; max/cut", max(worst.values()) / cut
            )
    _, _, fail, _ = all_tests(4096, "change", record(4096, 0, True))
    print("transverse perturbation", len(fail), "rejections among 148")
    assert fail


if __name__ == "__main__":
    run()
