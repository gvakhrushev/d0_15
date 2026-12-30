#!/usr/bin/env python3
"""Track 29. Finite coframe, tensor prefix and curvature checks.

Research draft. The source scan locates Lean declarations. The examples
test assigned formulas on finite data. They do not prove compactness,
infinite completeness or a physical link from the shift to Einstein's law.
"""

from __future__ import annotations

from fractions import Fraction as F
import itertools
import math
from pathlib import Path

if not __debug__:
    raise SystemExit("Track 29 needs assertions enabled. Run without -O.")

from vp_track20_curved_bianchi_seeley_dewitt import flrw_perturbed_div0
from vp_track23_einstein_maxwell_spectral_a4 import check_source
from vp_track25_kottler_sm_rg import check_kottler, profile
from vp_track28_condensed_liquid_propinquity import (
    absolute_gap, finite_real, pliquid_dist as p_liquid_dist,
)

CONDENSED = Path(__file__).resolve().parents[1] / "03_FORMALIZATION" / "D0" / "Condensed"
POINTS = tuple(itertools.product((0, 1), repeat=8))


def check_sources() -> None:
    check_source(str(CONDENSED / "CondensedLorentzianDescent.lean"), (
        "continuous_matrix4_det", "continuous_coframeMetric",
        "coframe_uniform_det_lower_bound_of_compact",
        "condensed_coframe_uniform_det_lower_bound", "condensed_lorentzian_effectiveEpi_descent",
        "condensed_unrestricted_match_iff", "condensed_lorentzian_estimates_of_right_inverse_match",
        "condensed_gr_uniform_infsup", "condensed_lorentzian_core_family_closure",
        "non_surjective_cover_fails_metric_descent", "singular_fiber_breaks_uniform_lorentzian_floor",
    ))
    check_source(str(CONDENSED / "CondensedEinsteinBianchi.lean"), (
        "pLiquidSym4Matrix_isSymm", "pLiquidSym4Dist_nonneg", "pLiquidSym4Dist_self",
        "pLiquidSym4Dist_symm", "pLiquidSym4_comp_le_dist", "pLiquidSym4Dist_eq_zero_iff",
        "pLiquidSym4Dist_not_separating", "pLiquidSym4_det_tendsto_background",
        "pLiquidSym4_uniform_det_iff", "pLiquidSym4_no_uniform_negative_det",
        "pLiquidSym4Dist_triangle", "pLiquidSym4_cauchy_converges", "pLiquidSym4_limit_unique",
        "pLiquid_metric_completion_preserves_lorentzian", "goldenTransferSym4_dist_eq",
        "condensed_golden_einstein_fixed_point", "condensed_kottler_einstein_bianchi",
        "condensed_kottler_uniform_nariai_margin", "condensed_super_nariai_fiber_destroys_static_region",
        "condensed_kottler_margin_iff", "condensed_kottler_supercritical",
        "flrw_family_time_test_iff", "wrong_einstein_coeff_breaks_condensed_bianchi",
    ))


def check_array(a, rows=4, cols=4) -> None:
    if len(a) != rows or any(len(row) != cols for row in a):
        raise ValueError("unexpected array shape")
    if any(not all(map(finite_real, row)) for row in a):
        raise ValueError("nonfinite or nonreal entry")


ETA4 = [
    [-1, 0, 0, 0],
    [0, 1, 0, 0],
    [0, 0, 1, 0],
    [0, 0, 0, 1],
]

PHI = (1.0 + math.sqrt(5.0)) / 2.0
PHI_INV = 1.0 / PHI


def mat_transpose(a):
    check_array(a)
    return [[a[j][i] for j in range(4)] for i in range(4)]


def exact_matrix(a) -> list[list[F]]:
    """Preserve the supplied entries, including the actual binary values of floats."""
    check_array(a)
    return [[F(x) for x in row] for row in a]


def mat_mul(a, b) -> list[list[F]]:
    a, b = exact_matrix(a), exact_matrix(b)
    out = [
        [sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)]
        for i in range(4)
    ]
    check_array(out)
    return out


def mat_add(a, b) -> list[list[F]]:
    a, b = exact_matrix(a), exact_matrix(b)
    out = [[a[i][j] + b[i][j] for j in range(4)] for i in range(4)]
    check_array(out)
    return out


def mat_det4(a) -> F:
    a = exact_matrix(a)
    total = 0
    for perm in itertools.permutations(range(4)):
        inversions = sum(
            1 for i in range(4) for j in range(i + 1, 4) if perm[i] > perm[j]
        )
        sign = -1 if inversions % 2 else 1
        prod = 1
        for i in range(4):
            prod *= a[perm[i]][i]
        total += sign * prod
    if not finite_real(total):
        raise ValueError("determinant overflow")
    return total


def mat_max_diff(a, b) -> float | F:
    check_array(a)
    check_array(b)
    return max(absolute_gap(a[i][j], b[i][j]) for i in range(4) for j in range(4))


def coframe_metric(e) -> list[list[F]]:
    return mat_mul(mat_mul(mat_transpose(e), ETA4), e)


def lorentz_boost_x(beta: float) -> list[list[float]]:
    if not finite_real(beta) or abs(beta) >= 1:
        raise ValueError("expected |beta| < 1")
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    return [
        [gamma, -gamma * beta, 0.0, 0.0],
        [-gamma * beta, gamma, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]


def sym4_of_vec(v):
    if len(v) != 10 or not all(map(finite_real, v)):
        raise ValueError("expected ten finite coordinates")
    # (00, 01, 02, 03, 11, 12, 13, 22, 23, 33)
    return [
        [v[0], v[1], v[2], v[3]],
        [v[1], v[4], v[5], v[6]],
        [v[2], v[5], v[7], v[8]],
        [v[3], v[6], v[8], v[9]],
    ]


def cantor_coord(bits: tuple[int, ...]) -> float:
    return sum(b * (0.5 ** (k + 1)) for k, b in enumerate(bits))


def test_29a_uniform_det_floor_and_effective_epi_descent() -> None:
    """Compare pullbacks on a finite surjection and one restriction."""
    assert len(POINTS) == 256
    assert [cantor_coord(t) for t in POINTS] == [F(k, 256) for k in range(256)]

    def base_coframe(bits: tuple[int, ...]) -> list[list[float]]:
        x = cantor_coord(bits)  # in [0, 1)
        a = 1.0 + 0.35 * x
        b = 0.2 * math.sin(math.pi * x)
        return [
            [a, b, 0.0, 0.0],
            [0.0, 1.0 + 0.25 * x, 0.0, 0.0],
            [0.0, 0.0, 1.0 + 0.15 * x, 0.0],
            [0.0, 0.0, 0.0, 1.0 + 0.10 * x],
        ]

    # Uniform determinant floor c = min_{t in T_8} |det e(t)| > 0
    abs_dets = [abs(mat_det4(base_coframe(t))) for t in POINTS]
    c_floor = min(abs_dets)
    assert c_floor >= 1.0 - 1e-12, f"Expected uniform floor >= 1.0, got {c_floor}"

    for t in POINTS:
        e = base_coframe(t)
        g = coframe_metric(e)
        assert mat_max_diff(g, mat_transpose(g)) < 1e-14
        det_g = mat_det4(g)
        det_e = mat_det4(e)
        assert math.isclose(det_e, math.prod(e[i][i] for i in range(4)), rel_tol=1e-14)
        assert det_g == -(det_e * det_e)
        assert det_g <= -(c_floor * c_floor) + 1e-12
        assert det_g < 0.0

    # The beta=3/5 sample also admits a rational check with a shear.
    exact = [[F(5, 4), F(-3, 4), 0, 0], [F(-3, 4), F(5, 4), 0, 0],
             [0, 0, 1, 0], [0, 0, 0, 1]]
    shear = [[1, F(1, 3), 0, 0], [0, 2, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1]]
    assert mat_det4(exact) == 1 and coframe_metric(exact) == ETA4
    assert mat_det4(shear) == -2 and mat_det4(coframe_metric(shear)) == -4
    assert coframe_metric(mat_mul(exact, shear)) == coframe_metric(shear)

    # Four boosts per fiber of the projection onto the 8-bit points.
    boosts = [lorentz_boost_x(beta) for beta in (-0.4, 0.0, 0.3, 0.6)]
    for lam in boosts:
        assert mat_max_diff(coframe_metric(lam), ETA4) < 1e-13

    descended: dict[tuple[int, ...], list[list[F]]] = {}
    for t in POINTS:
        e_base = base_coframe(t)
        g_expected = coframe_metric(e_base)
        for fiber_idx, lam in enumerate(boosts):
            e_s = mat_mul(lam, e_base)
            g_s = coframe_metric(e_s)
            assert mat_max_diff(g_s, g_expected) < 1e-12, f"O(1,3) invariance failed at {t}, {fiber_idx}"
            if t in descended:
                assert mat_max_diff(descended[t], g_s) < 1e-12
            else:
                descended[t] = g_s

    assert set(descended) == set(POINTS)
    for g in descended.values():
        assert mat_max_diff(g, mat_transpose(g)) < 1e-14 and mat_det4(g) < 0
    # An invertible change of coframe alone can break fiber invariance.
    scaled = [[2 * x for x in row] for row in base_coframe(POINTS[0])]
    assert mat_det4(scaled) != 0
    assert mat_max_diff(coframe_metric(scaled), descended[POINTS[0]]) > 1

    # Omitting t0 leaves the pulled-back data unable to distinguish two metrics.
    t0 = POINTS[0]
    g1_t0 = ETA4
    g2_t0 = [[2.0 * ETA4[i][j] for j in range(4)] for i in range(4)]
    assert mat_det4(g1_t0) == -1.0 and mat_det4(g2_t0) == -16.0
    assert mat_max_diff(g1_t0, g2_t0) >= 1.0

    g1 = dict.fromkeys(POINTS, g1_t0)
    g2 = dict(g1)
    g2[t0] = g2_t0
    restricted = list(itertools.product(POINTS[1:], range(len(boosts))))
    assert {t for t, _ in restricted} == set(POINTS) - {t0}
    assert g1 != g2 and all(g1[t] == g2[t] for t, _ in restricted)
    for g in (g1_t0, g2_t0):
        assert g == mat_transpose(g) and mat_det4(g) < 0

    # A singular fiber violates the positive floor.
    e_sing = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
        [0.0, 0.0, 0.0, 1.0],
    ]
    assert abs(mat_det4(e_sing)) < 1e-15
    assert abs(mat_det4(coframe_metric(e_sing))) < 1e-15
    assert mat_det4(coframe_metric(e_sing)) == 0 > -c_floor**2


def test_29a_condensed_uniform_infsup() -> None:
    """Check P R = 1 and a norm bound on 256 Euclidean samples."""
    max_r_norm = 0.0
    for t in POINTS:
        x = cantor_coord(t)
        # P(x) = [a(x), b(x)] : R^2 -> R with a(x) = 1 + 0.5 x, b(x) = 0.25 cos(pi x)
        a = 1.0 + 0.5 * x
        b = 0.25 * math.cos(math.pi * x)
        denom = a * a + b * b
        # Moore-Penrose right inverse R(x) = P(x)^T / (a^2 + b^2)
        r0, r1 = a / denom, b / denom
        # Check P(x) R(x) = 1
        assert abs(a * r0 + b * r1 - 1.0) < 1e-14
        r_norm = math.sqrt(r0 * r0 + r1 * r1)
        assert math.isclose(r_norm, 1/math.hypot(a, b), rel_tol=1e-14)
        if r_norm > max_r_norm:
            max_r_norm = r_norm
    assert 0.0 < max_r_norm <= 1.0 + 1e-12

    # For P(x,y)=x, right inverses have column (1,b). A lift of norm
    # 1/2 fits these bounds. The original match over all bounded maps
    # also admits R=0, forcing lift norm <= 0.
    lift = F(1, 2)
    for b in (F(-2), F(0), F(1, 3)):
        column = (F(1), b)
        M = 1 + abs(b)
        assert column[0] == 1 and lift**2 <= sum(r**2 for r in column) <= M**2
    zero = (F(0), F(0))
    assert zero[0] != 1 and sum(r**2 for r in zero) == 0 < lift**2


def check_prefixes(u, v) -> int:
    if len(u) != 10 or not u[0]:
        raise ValueError("expected ten nonempty prefixes")
    n = len(u[0])
    check_array(u, 10, n)
    check_array(v, 10, n)
    return n


def p_liquid_sym4_dist(u, v, p) -> float:
    check_prefixes(u, v)
    try:
        return math.fsum(p_liquid_dist(u[c], v[c], p) for c in range(10))
    except OverflowError as exc:
        raise ValueError("tensor distance overflow") from exc


def golden_transfer_sym4(src, u):
    n = check_prefixes(src, u)
    out = [
        [src[c][0]] + [src[c][i] + PHI_INV*u[c][i-1] for i in range(1, n)]
        for c in range(10)
    ]
    check_array(out, 10, n)
    return out


def check_bad_inputs() -> None:
    # Adjacent exact entries can have the same binary64 image.
    n = 2**53
    a = [[n + 1, float(n), 0, 0], [1., 1., 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    b = [row[:] for row in a]
    b[0][0] = float(n)
    assert mat_max_diff(a, b) == mat_max_diff(b, a) == 1
    assert mat_det4(a) == 1 and mat_det4(b) == 0
    assert mat_det4(coframe_metric(a)) == -1 and mat_det4(coframe_metric(b)) == 0
    assert mat_add(a, [[-x for x in row] for row in b])[0][0] == 1
    assert mat_mul(a, [[1., 0, 0, 0], [-1., 1., 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])[0][0] == 1
    x = [[0.0, 1.0] for _ in range(10)]
    u, v = [row[:] for row in x], [row[:] for row in x]
    u[9][1], v[9][1] = n + 1, float(n)
    assert p_liquid_sym4_dist(u, v, 1) == 1
    for bad in (x[:-1], x + x[:1], x[:-1] + [[0]], x[:-1] + [[math.nan, 1]],
                x[:-1] + [[0, math.inf]], [[0]] * 10, [[]] * 10):
        for op, args in ((p_liquid_sym4_dist, (x, bad, 1)), (golden_transfer_sym4, (bad, x))):
            try:
                op(*args)
            except ValueError:
                continue
            raise AssertionError("accepted malformed tensor")


def test_29b_pliquid_sym4_completion_and_golden_contraction() -> None:
    """Compare finite shifts to their formulas in ten components."""
    trunc = 100
    src = [
        [0.02 * ((c + 1) / 10.0) * (PHI_INV ** n) for n in range(trunc)]
        for c in range(10)
    ]

    for p in (0.5, 0.75, 1.0):
        expected_q = PHI_INV ** p
        assert 0.0 < expected_q < 1.0

        # A finite shift drops the last coordinate, unlike the full tower.
        u0 = [[0.0] * trunc for _ in range(10)]
        v0 = [[0.01 * (PHI_INV ** (n + 1)) for n in range(trunc)] for _ in range(10)]
        d0 = p_liquid_sym4_dist(u0, v0, p)
        d1 = p_liquid_sym4_dist(
            golden_transfer_sym4(src, u0), golden_transfer_sym4(src, v0), p
        )
        assert p_liquid_sym4_dist(u0, u0, p) == 0 < d0 == p_liquid_sym4_dist(v0, u0, p)
        assert p_liquid_dist(u0[0], v0[0], p) <= d0
        # The distance ignores the chosen upper bounds on partial sums.
        records = [(u0, [bound]*10) for bound in (0, 1)]
        assert records[0] != records[1]
        assert p_liquid_sym4_dist(records[0][0], records[1][0], p) == 0
        tail = math.fsum(abs(row[-1])**p for row in v0)
        assert math.isclose(d1, expected_q*(d0 - tail), rel_tol=1e-13)
        assert abs(d1 / d0 - expected_q) < 1e-8, f"Contraction ratio mismatch for p={p}"

        lost = [row.copy() for row in u0]
        lost[-1][-1] = 1.0
        assert p_liquid_sym4_dist(lost, u0, p) == 1
        assert golden_transfer_sym4(src, lost) == golden_transfer_sym4(src, u0)

        # After k shifts, coordinate n equals min(k,n+1) times src[c][n].
        cur = u0
        iterates = [cur]
        for _ in range(85):
            cur = golden_transfer_sym4(src, cur)
            iterates.append(cur)

        last = iterates[-1]
        for c in range(10):
            for n in range(trunc):
                expected = min(85, n + 1)*src[c][n]
                assert math.isclose(last[c][n], expected, rel_tol=1e-13)
        fp_res = p_liquid_sym4_dist(golden_transfer_sym4(src, last), last, p)
        remaining = math.fsum(x**p for row in src for x in row[85:])
        assert math.isclose(fp_res, remaining, rel_tol=1e-12)
        assert fp_res < 1e-8, f"Fixed point residual too large: {fp_res}"

        # Triangle inequality check
        d_ac = p_liquid_sym4_dist(iterates[0], iterates[10], p)
        d_ab = p_liquid_sym4_dist(iterates[0], iterates[5], p)
        d_bc = p_liquid_sym4_dist(iterates[5], iterates[10], p)
        assert d_ac <= d_ab + d_bc + 1e-12

        # The determinant bound is an input at a fixed stage. Check stage 0.
        c_floor = 0.5
        for it in iterates:
            pert = sym4_of_vec([it[c][0] for c in range(10)])
            g_m = mat_add(ETA4, pert)
            assert mat_max_diff(g_m, mat_transpose(g_m)) < 1e-14
            assert mat_det4(g_m) <= -(c_floor * c_floor)
        # The last iterate is only approximate. At stage zero the fixed
        # point is known independently from the first source coefficient.
        pert_lim = sym4_of_vec([row[0] for row in src])
        assert sym4_of_vec([row[0] for row in last]) == pert_lim
        g_lim = mat_add(ETA4, pert_lim)
        assert mat_det4(g_lim) <= -(c_floor * c_floor) and mat_det4(g_lim) < 0.0

    # For u(n)=2^(-n)*eta, the determinant of u alone approaches zero.
    # With the eta background it stays <= -1 on these samples.
    for n in (0, 1, 4, 16):
        q = F(1, 2**n)
        pert = sym4_of_vec([-q, 0, 0, 0, q, 0, 0, q, 0, q])
        assert mat_det4(pert) == -q**4
        assert (mat_det4(pert) <= -F(1, 4)) == (n == 0)
        assert mat_det4(mat_add(ETA4, pert)) == -(1 + q)**4 <= -1

    # A finite perturbation at a single stage can instead make g singular.
    bad = sym4_of_vec([1] + [0]*9)
    assert mat_det4(mat_add(ETA4, bad)) == 0


def kottler_a(m: float, lam: float, r: float) -> float:
    return 1.0 - 2.0 * m / r - (lam / 3.0) * r * r


def test_29b_condensed_kottler_and_bianchi_negative_controls() -> None:
    """Check rational and floating Kottler samples and a bounce component."""

    def m_fn(bits: tuple[int, ...]) -> float:
        return 0.5 + 0.5 * cantor_coord(bits)  # in [0.5, 1.0)

    def lam_fn(bits: tuple[int, ...]) -> float:
        return 0.02 + 0.05 * cantor_coord(bits)  # in [0.02, 0.07)

    # Uniform sub-Nariai staticity margin delta = min_t (1 - 9 M(t)^2 Lambda(t)) > 0
    margins = [1.0 - 9.0 * (m_fn(t) ** 2) * lam_fn(t) for t in POINTS]
    delta = min(margins)
    assert delta > 0.35, f"Expected positive uniform Nariai margin, got {delta}"

    # Fiberwise Einstein + scalar curvature + Kretschmann check at r = 2.5
    r_test = 2.5
    exact_margins = []
    for k, t in enumerate(POINTS):
        x = F(k, 256)
        mass, cosm = (1 + x)/2, F(1, 50) + x/20
        exact_margins.append(1 - 9*mass**2*cosm)
        radius = F(5, 2)
        # All three mixed entries, the trace and curvature via Track 25.
        check_kottler(mass, cosm, radius)
        m = m_fn(t)
        lam = lam_fn(t)
        f = kottler_a(m, lam, r_test)
        assert f > 0.0
        assert math.isclose(f, profile(mass, cosm, radius)[0], abs_tol=1e-15, rel_tol=0)
        # Independent reduced radial expressions with the original tolerances.
        f1 = 2.0 * m / (r_test ** 2) - (2.0 * lam / 3.0) * r_test
        f2 = -4.0 * m / (r_test ** 3) - (2.0 * lam / 3.0)
        g_tt = (r_test * f1 + f - 1.0) / (r_test ** 2)
        g_thth = f2 / 2.0 + f1 / r_test
        assert abs(g_tt + lam) < 1e-12
        assert abs(g_thth + lam) < 1e-12
        kret_expected = 48.0 * (m ** 2) / (r_test ** 6) + (8.0 / 3.0) * (lam ** 2)
        kret_direct = (
            f2 ** 2
            + 4.0 * (f1 / r_test) ** 2
            + 4.0 * ((1.0 - f) / (r_test ** 2)) ** 2
        )
        assert abs(kret_direct - kret_expected) < 1e-12

    assert min(exact_margins) == exact_margins[-1] > F(35, 100)
    assert abs(delta - float(min(exact_margins))) < 1e-15

    # At equality the strict margin and the reciprocal both fail at r=3M.
    assert profile(F(1), F(1, 9), F(3))[:2] == (0, 0)
    # A single supercritical fiber also rules out the common margin.
    excess = 9*F(1)**2*F(1, 5) - 1
    assert excess > 0 and min(exact_margins[:-1] + [-excess]) < 0
    m_super, lam_super = 1.0, 0.2  # 9 * 1 * 0.2 = 1.8 > 1
    for k in range(1, 500):
        r = 0.05 * k
        assert kottler_a(m_super, lam_super, r) < 0.0
        radius = F(k, 20)
        a = profile(F(1), F(1, 5), radius)[0]
        assert 27*radius*a == -(radius - 3)**2*(radius + 6) - excess*radius**3 < 0
    assert profile(F(-1), F(1, 5), F(1))[0] > 0

    # Bounce a(t) = 1 + t^2 at t = 1, time component only.
    for c in (-1.0, -0.5, 0.0, 0.5, 1.0):
        # Evaluate the contracted covariant derivative before comparison.
        div0 = flrw_perturbed_div0(2.0, 2.0, 2.0, 0.0, c)
        assert div0 == -6.0 * (c + 0.5)
        # At t=0 the same component vanishes for every sampled c.
        assert flrw_perturbed_div0(1.0, 0.0, 2.0, 0.0, c) == 0
        if abs(c - (-0.5)) < 1e-15:
            assert abs(div0) < 1e-15
        else:
            assert abs(div0) > 1e-12


def main() -> int:
    check_sources()
    check_bad_inputs()
    test_29a_uniform_det_floor_and_effective_epi_descent()
    test_29a_condensed_uniform_infsup()
    test_29b_pliquid_sym4_completion_and_golden_contraction()
    test_29b_condensed_kottler_and_bianchi_negative_controls()
    print("PASS Track 29 finite coframe, tensor prefix, Kottler and bounce checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
