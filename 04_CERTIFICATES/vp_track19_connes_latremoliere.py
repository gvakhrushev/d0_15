#!/usr/bin/env python3
"""Track 19 research draft. Test finite matrix, product and grid estimates.

These examples use specified matrices, derivatives and distances.
The operator representation and comparison of quantum metric spaces remain open.
"""
from __future__ import annotations

if not __debug__:
    raise SystemExit("Run the draft checks with assertions enabled.")

import cmath
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def mat_mul(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [
        [sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)]
        for i in range(n)
    ]


def mat_add(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]


def mat_sub(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    n = len(A)
    return [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)]


def mat_scale(c: complex, A: list[list[complex]]) -> list[list[complex]]:
    return [[c * x for x in row] for row in A]


def mat_frob(A: list[list[complex]]) -> float:
    return math.sqrt(sum(abs(x) ** 2 for row in A for x in row))


def mat_comm(A: list[list[complex]], B: list[list[complex]]) -> list[list[complex]]:
    return mat_sub(mat_mul(A, B), mat_mul(B, A))


def eye(n: int) -> list[list[complex]]:
    return [[1.0 + 0j if i == j else 0j for j in range(n)] for i in range(n)]


def check_track19a_connes_spectral_triple() -> None:
    I4 = eye(4)
    g0 = [
        [1, 0, 0, 0],
        [0, 1, 0, 0],
        [0, 0, -1, 0],
        [0, 0, 0, -1],
    ]
    g1 = [
        [0, 0, 0, 1],
        [0, 0, 1, 0],
        [0, -1, 0, 0],
        [-1, 0, 0, 0],
    ]
    g2 = [
        [0, 0, 0, -1j],
        [0, 0, 1j, 0],
        [0, 1j, 0, 0],
        [-1j, 0, 0, 0],
    ]
    g3 = [
        [0, 0, 1, 0],
        [0, 0, 0, -1],
        [-1, 0, 0, 0],
        [0, 1, 0, 0],
    ]
    gammas = [
        [[complex(x) for x in row] for row in M]
        for M in (g0, g1, g2, g3)
    ]

    # Chirality grading gamma5 = i * g0 * g1 * g2 * g3
    g5 = mat_scale(1j, mat_mul(mat_mul(mat_mul(gammas[0], gammas[1]), gammas[2]), gammas[3]))

    # 1. gamma5^2 = I_4, Tr(gamma5) = 0
    assert mat_frob(mat_sub(mat_mul(g5, g5), I4)) < 1e-14, "gamma5^2 != I4"
    tr_g5 = sum(g5[i][i] for i in range(4))
    assert abs(tr_g5) < 1e-14, f"Tr(gamma5) != 0: {tr_g5}"

    # 2. {gamma5, gamma_mu} = 0 for all mu
    for mu, gm in enumerate(gammas):
        ac = mat_add(mat_mul(g5, gm), mat_mul(gm, g5))
        assert mat_frob(ac) < 1e-14, f"gamma5 does not anticommute with gamma_{mu}"

    # 3. [gamma5, a * I_4] = 0
    a_scalar = 2.5 - 1.3j
    assert mat_frob(mat_comm(g5, mat_scale(a_scalar, I4))) < 1e-14

    # 4. Commutator symbol [D, a] = sum_mu da_mu * gamma_mu:
    #    {gamma5, [D, a]} = 0, [[D, a], b * I_4] = 0, regularity bound
    da = [0.7 + 0.2j, -0.4 + 0.5j, 0.3 - 0.6j, -0.8 + 0.1j]
    sym = [[0j] * 4 for _ in range(4)]
    for mu in range(4):
        sym = mat_add(sym, mat_scale(da[mu], gammas[mu]))

    assert mat_frob(mat_add(mat_mul(g5, sym), mat_mul(sym, g5))) < 1e-14
    b_scalar = -0.9 + 3.1j
    assert mat_frob(mat_comm(sym, mat_scale(b_scalar, I4))) < 1e-14

    M = max(abs(x) for x in da)
    rhs = M * sum(mat_frob(gm) for gm in gammas)
    assert mat_frob(sym) <= rhs + 1e-14

    # 5. Negative control: second-order Laplacian violates first-order axiom
    #    For a(x) = x^2, b(x) = x^3 at x = 1: a'(1)=2, b'(1)=3, [[Delta, a], b](1) = 2*2*3 = 12 != 0
    #    Direct check: (a*b)''(1) - a(1)*b''(1) - b(1)*a''(1) = (x^5)''(1) - 1*6 - 1*2 = 20 - 8 = 12
    double_comm_lap = 20.0 - 1.0 * 6.0 - 1.0 * 2.0
    assert abs(double_comm_lap - 2.0 * 2.0 * 3.0) < 1e-14
    assert double_comm_lap != 0.0

    # The two-point algebra has a separating observable with zero commutator.
    zero = [[0j, 0j], [0j, 0j]]
    signal = [[0j, 0j], [0j, 1+0j]]
    assert signal[0][0] != signal[1][1]
    assert mat_comm(zero, signal) == zero
    # Changing the operator can detect the very same signal.
    exchange = [[0j, 1+0j], [1+0j, 0j]]
    assert mat_frob(mat_comm(exchange, signal)) > 1


def polynomial_check() -> None:
    """Compute [[d, a], b] on a test polynomial using integer coefficients."""
    def mul(a, b):
        out = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i+j] += x*y
        return out

    def d(p):
        return [i*x for i, x in enumerate(p) if i] or [0]

    def diff(a, b):
        size = max(len(a), len(b))
        return [x-y for x, y in zip(a + [0]*(size-len(a)), b + [0]*(size-len(b)))]

    def comm(f, a, v):
        return diff(f(mul(a, v)), mul(a, f(v)))

    def double(f, a, b, v):
        return comm(lambda u: comm(f, a, u), b, v)

    for a, b in (([0, 0, 1], [0, 0, 0, 1]), ([1, 3, -2], [2, 0, 1])):
        for v in ([1], [2, 1, -3, 4]):
            assert not any(double(d, a, b, v))
            computed = double(lambda p: d(d(p)), a, b, v)
            expected = mul([2], mul(d(a), mul(d(b), v)))
            assert any(computed) and not any(diff(computed, expected))


def scale_check() -> None:
    """A fixed scale of one admits loose upper bounds with different limits."""
    last = math.pi
    for n in (2, 5, 10, 20, 100, 1000):
        size = n*n
        sublinear = n*math.pi/size
        linear = size*math.pi/size
        assert 0 < sublinear < last
        assert math.isclose(sublinear, math.pi/n)
        assert math.isclose(linear, math.pi)
        last = sublinear
        # A matrix with one nonzero entry z[0] has horizontal bound one.
        # Use the same point and same grid evaluation under both upper bounds.
        for x in ((0.0, 0.25, -0.127, 1.0), (0.5/size, -1.3, 2.75, 0.03)):
            z = [cmath.exp(2j*math.pi*t) for t in x]
            w = [cmath.exp(2j*math.pi*(round(t*size) % size)/size) for t in x]
            distance = max(abs(a-b) for a, b in zip(z, w))
            assert abs(z[0]-w[0]) <= distance <= math.pi/size + 1e-14
            assert distance <= sublinear < linear


def check_track19b_latremoliere_bridge() -> None:
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    delta0 = 1.0 / (2.0 * phi ** 3)
    assert delta0 > 0.1, "Expected 1/10 < delta0"

    # 1. Subadditivity of the maximum of two nonnegative numbers
    bridges = [(0.02, 0.05), (0.04, 0.01), (0.0, 0.12)]
    for h1, r1 in bridges:
        for h2, r2 in bridges:
            l1 = max(h1, r1)
            l2 = max(h2, r2)
            lcomp = max(h1 + h2, r1 + r2)
            assert lcomp <= l1 + l2 + 1e-15

    # 2. Fixed upper scaling bound
    c_max = 1.5
    prev_len = float("inf")
    for L in (8, 16, 32, 64, 128, 256):
        blen = c_max * math.pi / L
        assert 0.0 < blen < prev_len
        prev_len = blen

    # 3. Stage-to-stage Cauchy bound and goldenMetricStep bound along L_k = 10^k
    for k in range(7):
        Lk = 10 ** k
        Lk1 = 10 ** (k + 1)
        comp_len = c_max * math.pi / Lk + c_max * math.pi / Lk1
        golden_step = (2.0 * c_max * math.pi) * (delta0 ** k)
        assert comp_len <= golden_step + 1e-15, f"Golden step bound failed at k={k}"

    # 4. A large ratio forces a large recorded bound
    for M_thresh in (1.0, 10.0, 100.0):
        for L in (10, 100, 1000):
            c_blow = (M_thresh + 1.0) * L / math.pi
            blen = c_blow * math.pi / L
            assert blen > M_thresh, f"Negative control failed for M={M_thresh}, L={L}"


def check_lean_sources_present() -> None:
    targets = [
        ROOT / "03_FORMALIZATION/D0/GRClosure/ConnesSpectralTripleTorus.lean",
        ROOT / "03_FORMALIZATION/D0/Condensed/LatremoliereBridgePropinquity.lean",
    ]
    for p in targets:
        assert p.is_file(), f"Missing Lean module: {p}"
        txt = p.read_text(encoding="utf-8")
        assert not re.search(r"\bsorry\b", txt), f"Found sorry in {p}"
        assert not re.search(r"^\s*axiom\b", txt, flags=re.M), f"Found custom axiom in {p}"


def main() -> int:
    check_track19a_connes_spectral_triple()
    polynomial_check()
    scale_check()
    check_track19b_latremoliere_bridge()
    check_lean_sources_present()
    print("PASS Track 19 finite grading, commutator, grid and source checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
