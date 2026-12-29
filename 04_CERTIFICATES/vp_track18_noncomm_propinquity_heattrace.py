#!/usr/bin/env python3
"""Track 18 research draft. Finite checks for matrix observables and heat sums.

Compare grid values and commutators, then test finite Fourier cutoffs.
A spectral distance and an infinite-cutoff Weyl law need further work.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Run the draft checks with assertions enabled.")

import cmath
import itertools
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def mat_mul(a: list[list[complex]], b: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    out = [[0j] * n for _ in range(n)]
    for i in range(n):
        ai = a[i]
        oi = out[i]
        for k in range(n):
            aik = ai[k]
            if aik != 0j:
                bk = b[k]
                for j in range(n):
                    oi[j] += aik * bk[j]
    return out


def mat_sub(a: list[list[complex]], b: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    return [[a[i][j] - b[i][j] for j in range(n)] for i in range(n)]


def mat_add(a: list[list[complex]], b: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    return [[a[i][j] + b[i][j] for j in range(n)] for i in range(n)]


def mat_scale(c: complex, a: list[list[complex]]) -> list[list[complex]]:
    n = len(a)
    return [[c * a[i][j] for j in range(n)] for i in range(n)]


def mat_comm(d: list[list[complex]], a: list[list[complex]]) -> list[list[complex]]:
    return mat_sub(mat_mul(d, a), mat_mul(a, d))


def frob_norm(a: list[list[complex]]) -> float:
    return math.sqrt(sum((z.real * z.real + z.imag * z.imag) for row in a for z in row))


def s1_point(x: float) -> complex:
    return cmath.exp(2j * math.pi * x)


def torus4_dist(x: tuple[float, ...], y: tuple[float, ...]) -> float:
    return max(abs(s1_point(a) - s1_point(b)) for a, b in zip(x, y))


def verify_noncomm_fiber_propinquity() -> None:
    dim = 16
    # Diagonal fiber matrix D_fib = diag(0, 1, ..., 15)
    d_fib = [[complex(i) if i == j else 0j for j in range(dim)] for i in range(dim)]

    # Deterministic noncommuting 16x16 fiber matrices A, B
    a_mat = [[0j] * dim for _ in range(dim)]
    b_mat = [[0j] * dim for _ in range(dim)]
    for i in range(dim):
        a_mat[i][i] = complex(0.15 * math.cos(i + 1), 0.1 * math.sin(i + 1))
        a_mat[i][(i + 1) % dim] = complex(0.05 / (i + 1), -0.03 / (i + 1))
        b_mat[i][i] = complex(0.12 * math.sin(2 * i + 1), 0.08 * math.cos(i + 2))
        b_mat[i][(i + 2) % dim] = complex(-0.04 / (i + 2), 0.02 / (i + 1))

    # 1. Numerical check of the derivation identity [D, AB] = [D, A]B + A[D, B]
    ab = mat_mul(a_mat, b_mat)
    lhs = mat_comm(d_fib, ab)
    rhs = mat_add(mat_mul(mat_comm(d_fib, a_mat), b_mat), mat_mul(a_mat, mat_comm(d_fib, b_mat)))
    deriv_err = frob_norm(mat_sub(lhs, rhs))
    assert deriv_err < 1e-13, f"Derivation identity error too large: {deriv_err}"

    # 2. Commutator Leibniz inequality
    comm_ab_norm = frob_norm(lhs)
    comm_leibniz_rhs = (
        frob_norm(mat_comm(d_fib, a_mat)) * frob_norm(b_mat)
        + frob_norm(a_mat) * frob_norm(mat_comm(d_fib, b_mat))
    )
    assert comm_ab_norm <= comm_leibniz_rhs + 1e-12

    # 3. Matrix-valued torus observable F(x) = s1(x_0) * A and G(x) = s1(x_1) * B
    sup_f = frob_norm(a_mat)
    sup_g = frob_norm(b_mat)
    horiz_f = sup_f
    horiz_g = sup_g
    comm_f = frob_norm(mat_comm(d_fib, a_mat))
    comm_g = frob_norm(mat_comm(d_fib, b_mat))
    nc_lip_f = max(horiz_f, comm_f)
    nc_lip_g = max(horiz_g, comm_g)

    # Leibniz bound for the recorded constants
    prod_horiz = sup_f * horiz_g + horiz_f * sup_g
    prod_comm = comm_f * sup_g + sup_f * comm_g
    prod_nc_lip = max(prod_horiz, prod_comm)
    assert prod_nc_lip <= sup_f * nc_lip_g + nc_lip_f * sup_g + 1e-12

    # 4. Quantitative 4D grid approximation <= nc_lip_f * (pi / L)
    sample_points = [
        (0.13, 0.27, 0.41, 0.89),
        (0.51, 0.02, 0.73, 0.37),
        (0.99, 0.64, 0.18, 0.55),
    ]
    for stage_l in (4, 8, 16, 32):
        bound = nc_lip_f * (math.pi / stage_l)
        for x in sample_points:
            nearest_k = tuple(round(stage_l * coord) % stage_l for coord in x)
            grid_x = tuple(k / stage_l for k in nearest_k)
            assert torus4_dist(x, grid_x) <= math.pi / stage_l + 1e-12
            fx = mat_scale(s1_point(x[0]), a_mat)
            fg = mat_scale(s1_point(grid_x[0]), a_mat)
            err = frob_norm(mat_sub(fx, fg))
            assert err <= bound + 1e-12, f"Grid approx violated at L={stage_l}: {err} > {bound}"

    # 5. Negative control: spatially constant carShift01 (E_01) has horizLip = 0 yet [D, E_01] != 0
    shift01 = [[1j * 0 + (1.0 if (i == 0 and j == 1) else 0.0) for j in range(dim)] for i in range(dim)]
    comm_shift = mat_comm(d_fib, shift01)
    assert abs(comm_shift[0][1] - (-1.0 + 0j)) < 1e-15
    assert frob_norm(comm_shift) == 1.0
    nc_lip_shift = max(0.0, frob_norm(comm_shift))
    assert nc_lip_shift > 0.0

    # D itself gives a nonscalar spatial constant with a zero commutator.
    assert d_fib[0][0] != d_fib[1][1]
    assert frob_norm(mat_comm(d_fib, d_fib)) == 0.0
    # Any looser nonnegative horizontal bound works for the same function.
    for b in (0.0, 1.0):
        for x, y in itertools.combinations(sample_points, 2):
            assert frob_norm(mat_sub(d_fib, d_fib)) <= b * torus4_dist(x, y)
        assert max(b, frob_norm(mat_comm(d_fib, d_fib))) == b


def heat_1d(k_max: int, t: float) -> float:
    return 1.0 + 2.0 * sum(math.exp(-(4.0 * math.pi * math.pi * k * k) * t) for k in range(1, k_max + 1))


def heat_4d(k_max: int, t: float) -> float:
    return heat_1d(k_max, t) ** 4


def heat_car(k_max: int, t: float) -> float:
    return 16.0 * heat_4d(k_max, t)


def heat_car_no_zero(k_max: int, t: float) -> float:
    nz = 2.0 * sum(math.exp(-(4.0 * math.pi * math.pi * k * k) * t) for k in range(1, k_max + 1))
    return 16.0 * (nz ** 4)


def verify_heat_trace_weyl() -> None:
    k_max = 40

    # Directly sum a small 4D cube. Removing only the zero vector and
    # removing zero in every factor give different finite traces.
    for k in (0, 1, 2):
        for t in (0.0, 0.015, 0.125):
            modes = [(n, 16.0 * math.exp(-4 * math.pi**2 * sum(i * i for i in n) * t))
                     for n in itertools.product(range(-k, k + 1), repeat=4)]
            whole = math.fsum(v for _, v in modes)
            punctured = math.fsum(v for n, v in modes if any(n))
            all_nonzero = math.fsum(v for n, v in modes if all(n))
            assert math.isclose(heat_car(k, t), whole, rel_tol=1e-13)
            assert math.isclose(whole - 16, punctured, rel_tol=1e-13)
            assert math.isclose(heat_car_no_zero(k, t), all_nonzero, rel_tol=1e-13)
            if k > 0:
                assert punctured > all_nonzero
            else:
                assert whole == 16.0 and punctured == all_nonzero == 0.0

    # Positive cutoff, one spatially constant term per fiber state.
    t_vals = [0.005, 0.01, 0.05, 0.1, 0.2, 0.5]
    z_vals = [heat_car(k_max, t) for t in t_vals]
    for t, z in zip(t_vals, z_vals):
        assert z >= 16.0
        assert abs(z - 16.0 * (heat_1d(k_max, t) ** 4)) < 1e-12 * z
    for z1, z2 in zip(z_vals, z_vals[1:]):
        assert z2 < z1, f"Strict monotonicity failed: {z2} >= {z1}"

    # 2. Large-time zero-mode persistence = 16 vs negative control = 0
    assert abs(heat_car(k_max, 2.0) - 16.0) < 1e-12
    assert heat_car_no_zero(k_max, 2.0) < 1e-30

    # 3. A finite window near 16 at cutoff 40. The tolerance is a test
    # at three sample points. It does not extend to arbitrarily small t.
    for t in (0.01, 0.005, 0.002):
        weyl_scaled = ((4.0 * math.pi * t) ** 2) * heat_car(k_max, t)
        instanton_bound = 200.0 * math.exp(-1.0 / (4.0 * t)) + 1e-11
        assert abs(weyl_scaled - 16.0) < instanton_bound, (
            f"Weyl scaling mismatch at t={t}: {weyl_scaled} (bound {instanton_bound})"
        )

    # A smaller time at the same cutoff leaves that window. The finite
    # number of terms gives a direct bound on the scaled sum.
    t = 1e-10
    scaled = (4.0 * math.pi * t) ** 2 * heat_car(k_max, t)
    upper = (4.0 * math.pi * t) ** 2 * 16 * (2 * k_max + 1) ** 4
    assert 0.0 < scaled <= upper < 1e-8

    # 4. Equality with a prescribed power at a nonunit argument
    t_probe = 0.25
    matching_dims = [
        d for d in range(1, 9) if abs((t_probe ** (-d / 2.0)) - (t_probe ** (-2.0))) < 1e-12
    ]
    assert matching_dims == [4], f"Expected unique D=4, got {matching_dims}"

    # 5. Finite truncation tail domination bound
    for t in (0.002, 0.02, 0.1, 0.5):
        k_cut, m_cut = 5, 25
        gap = heat_1d(m_cut, t) - heat_1d(k_cut, t)
        bound = 2.0 * (m_cut - k_cut) * math.exp(-(4.0 * math.pi * math.pi * ((k_cut + 1) ** 2)) * t)
        assert 0.0 <= gap <= bound + 1e-15
        if t == 0.002:
            assert gap > 0.0


def verify_lean_modules_clean() -> None:
    targets = [
        ROOT / "03_FORMALIZATION/D0/Condensed/FiberSpectralPropinquity.lean",
        ROOT / "03_FORMALIZATION/D0/GRClosure/HeatTraceWeylAsymptotics.lean",
    ]
    sorry_pat = re.compile(r"\bsorry\b")
    axiom_pat = re.compile(r"^\s*axiom\b", re.MULTILINE)
    for path in targets:
        assert path.is_file(), f"Missing Lean module: {path}"
        text = path.read_text(encoding="utf-8")
        assert not sorry_pat.search(text), f"`sorry` found in {path}"
        assert not axiom_pat.search(text), f"custom `axiom` found in {path}"


def main() -> int:
    verify_noncomm_fiber_propinquity()
    verify_heat_trace_weyl()
    verify_lean_modules_clean()
    print("PASS Track 18 finite matrix, grid, heat sum and source checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
