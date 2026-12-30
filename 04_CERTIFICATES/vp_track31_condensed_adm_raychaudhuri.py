#!/usr/bin/env python3
"""Track 31. Finite ADM matrix, Kasner and scalar focusing examples.

Research draft. The matrix and scalar data are inputs. The time bound
concerns a regular solution of the stated differential equation on a
closed interval. No spacetime singularity, geodesic incompleteness or
dynamical realization follows from these samples. Run Lean for proofs.
"""

from fractions import Fraction as F
import math
from pathlib import Path
import re

if not __debug__:
    raise SystemExit("Track 31 needs assertions enabled. Run without -O.")

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments
from vp_track25_kottler_sm_rg import profile
from vp_track28_condensed_liquid_propinquity import finite_real, pliquid_dist
from vp_track29_condensed_to_gr import (
    check_array, mat_det4 as permutation_det, mat_mul as mat_mul4, mat_transpose,
)
from vp_track30_condensed_variational_gr_wave import mat_det4, mat_inv4, mat_trace

CONDENSED = Path(__file__).resolve().parents[1] / "03_FORMALIZATION" / "D0" / "Condensed"


def check_sources():
    def scan(name, declarations, definitions, family):
        path = CONDENSED / name
        check_source(str(path), declarations)
        code = strip_comments(path.read_text(encoding="utf-8"))
        assert not re.search(r"\bnative_decide\b", code), name
        assert re.search(rf"^\s*structure\s+{family}\b", code, re.M), family
        for symbol in definitions:
            assert re.search(rf"^\s*def\s+{symbol}\b", code, re.M), symbol

    scan("CondensedADMHamiltonianGR.lean", (
        "admMetric_isSymm", "admInvMetric_isSymm", "admMetric_mul_admInvMetric",
        "admMetric_eq_shift_factor", "admShiftMat_det", "admBlockDiag_det",
        "admMetric_det_general", "admMetric_det_neg_iff", "admMetric_sqrt_neg_det_abs",
        "conformal_trace_scaling", "kasner_component_evolution_iff", "condensed_adm_data_descent",
        "admMetric_det", "admMetric_det_neg", "admMetric_sqrt_neg_det",
        "lichnerowicz_york_conformal_A_sq", "kasner_hamiltonian_constraint_iff",
        "kasner_vacuum_adm_evolution", "kasner_has_contracting_direction",
        "continuous_admMetric", "continuous_matrix3_det",
        "adm_uniform_lapse_and_volume_floor_of_compact",
        "condensed_adm_uniform_lapse_and_volume_floor", "condensed_adm_effectiveEpi_descent",
        "zero_lapse_destroys_lorentzian_det", "isotropic_nonzero_expansion_violates_vacuum_hamiltonian",
    ), (
        "admMetric", "admInvMetric", "admShiftMat", "admBlockDiag",
        "admHamiltonianConstraint", "kasnerK", "kasnerKTr", "kasnerKSq",
    ), "CondensedADMData")
    scan("CondensedGeodesicRaychaudhuri.lean", (
        "raychaudhuri_comparison_iff_sum", "raychaudhuri_reciprocal_growth_of_sum",
        "raychaudhuri_interval_bound_of_sum", "raychaudhuri_interval_bound_with_vorticity",
        "raychaudhuri_zero_source_interval_iff", "raychaudhuri_zero_source_left_limit",
        "null_area_radius_nonpos_of_sum",
        "raychaudhuri_focusing_inequality", "nonincreasing_of_hasDerivAt_nonpos",
        "nondecreasing_of_hasDerivAt_nonneg", "raychaudhuri_reciprocal_growth",
        "penrose_hawking_incompleteness_bound", "raychaudhuri_exact_blowup_solution",
        "null_area_radius_concave", "schwarzschild_tidal_tensor_traceless",
        "condensed_uniform_focal_time_bound", "condensed_focusing_effectiveEpi_descent",
        "pLiquid_raychaudhuri_limit_preserves_focusing", "negative_ricci_deSitter_avoids_focusing",
        "vorticity_counterexample_blocks_focusing",
    ), ("RaychaudhuriEq", "schwarzschildTidal"), "CondensedFocusingFamily")


def exact3(M):
    """Convert actual binary values before any products or subtraction."""
    check_array(M, 3, 3)
    return [[F(x) for x in row] for row in M]


def mat_mul(A, B):
    if len(A) == 4:
        return mat_mul4(A, B)
    A, B = exact3(A), exact3(B)
    return exact3([[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
                   for i in range(3)])


def trace(M):
    if len(M) == 4:
        return mat_trace(M)
    M = exact3(M)
    return sum(M[i][i] for i in range(3))


def mat_det3(M):
    M = exact3(M)
    value = (
        M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
        - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
        + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])
    )
    if not finite_real(value):
        raise ValueError("determinant overflow")
    return value


def mat_inv3(M):
    M = exact3(M)
    d = mat_det3(M)
    if abs(d) <= 1e-12:
        raise ValueError("zero or small spatial determinant")
    cof = [
        [
            (M[1][1] * M[2][2] - M[1][2] * M[2][1]),
            -(M[1][0] * M[2][2] - M[1][2] * M[2][0]),
            (M[1][0] * M[2][1] - M[1][1] * M[2][0]),
        ],
        [
            -(M[0][1] * M[2][2] - M[0][2] * M[2][1]),
            (M[0][0] * M[2][2] - M[0][2] * M[2][0]),
            -(M[0][0] * M[2][1] - M[0][1] * M[2][0]),
        ],
        [
            (M[0][1] * M[1][2] - M[0][2] * M[1][1]),
            -(M[0][0] * M[1][2] - M[0][2] * M[1][0]),
            (M[0][0] * M[1][1] - M[0][1] * M[1][0]),
        ],
    ]
    return exact3([[cof[j][i] / d for j in range(3)] for i in range(3)])


def adm_inputs(N, beta, gamma):
    if not finite_real(N) or len(beta) != 3 or not all(map(finite_real, beta)):
        raise ValueError("expected a finite lapse and three finite shift components")
    return F(N), list(map(F, beta)), exact3(gamma)


def adm_metric(N, beta, gamma):
    N, beta, gamma = adm_inputs(N, beta, gamma)
    g = [[0] * 4 for _ in range(4)]
    beta_norm_sq = sum(
        beta[i] * gamma[i][j] * beta[j] for i in range(3) for j in range(3)
    )
    g[0][0] = -(N ** 2) + beta_norm_sq
    for i in range(3):
        val = sum(gamma[i][k] * beta[k] for k in range(3))
        g[0][i + 1] = val
        g[i + 1][0] = val
    for i in range(3):
        for j in range(3):
            g[i + 1][j + 1] = gamma[i][j]
    check_array(g)
    return g


def adm_inv_metric(N, beta, gamma):
    N, beta, gamma = adm_inputs(N, beta, gamma)
    if not N or any(gamma[i][j] != gamma[j][i] for i in range(3) for j in range(3)):
        raise ValueError("ADM inverse needs nonzero lapse and symmetric spatial block")
    ginv3 = mat_inv3(gamma)
    inv = [[0] * 4 for _ in range(4)]
    inv[0][0] = -1 / (N ** 2)
    for i in range(3):
        inv[0][i + 1] = beta[i] / (N ** 2)
        inv[i + 1][0] = beta[i] / (N ** 2)
    for i in range(3):
        for j in range(3):
            inv[i + 1][j + 1] = ginv3[i][j] - beta[i] * beta[j] / (N ** 2)
    check_array(inv)
    return inv


def check_adm(N, beta, gamma):
    # Build the independent factorization from the original coordinates.
    # A shared normalization error would otherwise affect both sides.
    N, beta = F(N), [F(x) for x in beta]
    gamma = [[F(x) for x in row] for row in gamma]
    unit = [[int(i == j) for j in range(4)] for i in range(4)]
    shift = [[1, 0, 0, 0]] + [[beta[i]] + unit[i+1][1:] for i in range(3)]
    block = [[-N**2, 0, 0, 0]] + [[0] + row for row in gamma]
    g = adm_metric(N, beta, gamma)
    assert mat_det4(shift) == 1
    assert mat_mul(mat_mul(mat_transpose(shift), block), shift) == g
    assert g == mat_transpose(g)
    assert mat_det4(g) == permutation_det(g) == -N**2*mat_det3(gamma)
    inverse = adm_inv_metric(N, beta, gamma)
    assert inverse == mat_transpose(inverse) == mat_inv4(g)
    assert mat_mul(g, inverse) == mat_mul(inverse, g) == unit
    assert [-inverse[0][j]/inverse[0][0] for j in range(1, 4)] == beta
    assert -1/inverse[0][0] == N**2
    assert adm_metric(-N, beta, gamma) == g

    # A positive spatial determinant alone is weaker than positive definiteness.
    indefinite = [[-1, 0, 0], [0, -1, 0], [0, 0, 1]]
    assert indefinite[0][0] < 0 and mat_det3(indefinite) == 1
    assert mat_det4(adm_metric(N, beta, indefinite)) == -N**2
    assert mat_det4(adm_metric(0, beta, gamma)) == 0

    # With an early float conversion the two products here round to the
    # same value, hiding a unit determinant.
    m = 2**54
    close = [[float(m), m-1, 0], [m+1, m, 0], [0, 0, 1]]
    assert mat_det3(close) == 1
    assert mat_mul(close, mat_inv3(close)) == [row[:3] for row in unit[:3]]
    assert trace([[float(m), 0, 0], [0, 1, 0], [0, 0, -m]]) == 1
    # The product remains a nonzero rational below the float range.
    tiny = F(1, 2**800)
    assert mat_det3([[tiny, 0, 0], [0, tiny, 0], [0, 0, 1]]) == tiny**2 > 0
    singular = [[1, 2, 0], [2, 4, 0], [0, 0, 1]]
    # The determinant formula also holds for nonsymmetric blocks. The
    # symmetric inverse formula needs additional hypotheses.
    negative = [[-1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for block in (singular, negative, close, gamma):
        det = mat_det3(block)
        for lapse in (-N, F(0), N):
            val = mat_det4(adm_metric(lapse, beta, block))
            assert val == -lapse**2*det
            assert (val < 0) == (lapse != 0 and det > 0)
            if det >= 0:
                assert abs(math.sqrt(-val) - abs(lapse)*math.sqrt(det)) < 1e-12
    for args in (
        (0, beta, gamma), (N, beta, singular), (N, beta, close),
        (N, beta[:2], gamma), (math.nan, beta, gamma), (N, beta, gamma[:2]),
        (N, [1, math.inf, 2], gamma), (N, beta, gamma[:2] + [[0, 0, True]]),
    ):
        try:
            adm_inv_metric(*args)
        except ValueError:
            continue
        raise AssertionError("accepted invalid inverse data")


def check_conformal(gamma, A, phi):
    gamma, A, phi = exact3(gamma), exact3(A), F(phi)
    inv = mat_inv3(gamma)
    mixed = mat_mul(inv, A)
    # The original example does not have zero trace relative to gamma.
    assert trace(mixed) != 0
    for factor in (phi, -phi):
        scaled = [[factor**4*x for x in row] for row in gamma]
        A_scaled = [[factor**-2*x for x in row] for row in A]
        mixed_scaled = mat_mul(mat_inv3(scaled), A_scaled)
        assert mixed_scaled == [[factor**-6*x for x in row] for row in mixed]
        sq = trace(mat_mul(mixed, mixed))
        assert trace(mat_mul(mixed_scaled, mixed_scaled)) == factor**-12*sq > 0
        # Rescaling only gamma leaves a different exponent.
        wrong = mat_mul(mat_inv3(scaled), A)
        assert trace(mat_mul(wrong, wrong)) == factor**-8*sq != factor**-12*sq


def hamiltonian(R3, K, Ksq, lam, kappa, rho):
    return R3 + K**2 - Ksq - 2*lam - 2*kappa*rho


def check_kasner():
    t = F(5, 2)
    for p, vacuum, evolves, contracts in (
        ((F(-1, 3), F(2, 3), F(2, 3)), True, True, True),
        ((1, 0, 0), True, True, False),
        ((2, 0, 0), True, False, False),
        ((F(1, 3),)*3, False, True, False),
        ((0, 0, 0), True, True, False),
    ):
        K = [x/t for x in p]
        residual = hamiltonian(0, sum(K), sum(k*k for k in K), 0, 1, 0)
        assert (residual == 0) == (sum(p)**2 == sum(x*x for x in p)) == vacuum
        rates = [-p[i]/t**2 + sum(K)*K[i] for i in range(3)]
        assert all((rates[i] == 0) == (p[i] == 0 or sum(p) == 1) for i in range(3))
        assert (not any(rates)) == evolves
        assert (min(p) < 0) == contracts
        if vacuum and sum(p) == 1:
            assert contracts == (1 not in p)


def check_focusing_controls():
    # Equality solution on the regular side of the pole. A value beyond
    # the zero denominator does not extend the same regular interval.
    d, initial = F(3), F(-3, 2)
    pole = -d/initial
    assert 1 + initial*pole/d == 0
    for end in (F(0), F(3, 2), F(2), F(5, 2)):
        assert (1 + initial*end/d > 0) == (end < pole)
    for offset in (F(2), F(3, 2), F(1), F(1, 2), F(1, 100), F(1, 10**6)):
        t = pole - offset
        theta = initial/(1 + initial*t/d)
        assert theta == -d/offset < 0 and 1/theta == 1/initial + t/d
        derivative = -d/offset**2
        assert derivative == -theta**2/d and -derivative/theta**2 == 1/d

    # Only the sum of the additional terms enters the scalar equation.
    for shear, ricci in ((F(1), F(-1, 4)), (F(1, 4), F(1, 2)), (F(0), F(-3, 4))):
        rate = -initial**2/d - shear - ricci
        assert (rate <= -initial**2/d) == (shear + ricci >= 0)
        assert (-rate/initial**2 >= 1/d) == (shear + ricci >= 0)
        if shear + ricci < 0:
            assert rate == 0 and initial < 0
    # Equality at the vorticity threshold for comparison leaves the
    # zero-source law. Above it the derivative need not yet be positive.
    for rotation in (F(0), F(3, 4), F(1), F(2)):
        source = F(1, 4) + F(1, 2)
        rate = -initial**2/d - source + rotation
        assert (rate <= -initial**2/d) == (rotation <= source)
        assert (rate > 0) == (rotation > source + initial**2/d)
    threshold = initial**2/d
    for omega_sq in (F(0), threshold, threshold + F(1, 2)):
        assert (-initial**2/d + omega_sq > 0) == (omega_sq > threshold)

    # Derive A, A' and A'' at 0 from an independent quadratic. Both
    # signs of the quadratic coefficient test the quotient derivative.
    for curvature in (F(-1, 5), F(1, 5)):
        def radius(t):
            return 2 - F(3, 5)*t + curvature*t**2

        a = radius(0)
        da = (radius(1) - radius(-1))/2
        dda = radius(1) - 2*a + radius(-1)
        assert a == 2 and da == F(-3, 5)
        theta = 2*da/a
        derivative = 2*(dda*a - da**2)/a**2
        shear = F(3, 20)
        ricci = -derivative - theta**2/2 - shear
        assert dda == -(shear + ricci)*a/2
        if curvature < 0:
            assert ricci == F(1, 4) and dda == F(-2, 5)
        else:
            assert ricci < 0 and dda > 0

    # Finite nonnegative prefixes test only the sign of the scalar data.
    target = [F(1, 4**n) for n in range(12)]
    for p in (0.5, 1.0):
        prev = math.inf
        for n in (0, 4, 8, 12):
            sample = target[:n] + [0]*(12-n)
            dist = pliquid_dist(sample, target, p)
            assert all(x >= 0 for x in sample)
            assert dist == sum(2.0**(-2*k*p) for k in range(n, 12)) < prev
            prev = dist


def check_finite_family(beta, gamma, lapses, initials):
    # Original five points with a two-sheeted projection. Keep the
    # scalar inputs independent of the assigned spatial block.
    data = {}
    kappa = F(3, 2)
    volume_floor_sq = F(11, 10)**2 * mat_det3(gamma)
    assert volume_floor_sq > 0 and len(lapses) == len(initials) == 5
    for index in range(5):
        x = F(index + 1, 5)
        lapse, initial = 1 + x/2, -(F(4, 5) + 2*x/5)
        assert abs(lapses[index] - float(lapse)) < 1e-15
        assert abs(initials[index] - float(initial)) < 1e-15
        assert lapse >= F(11, 10) and 0 < 3/(-initial) <= F(75, 22)
        volume_sq = -mat_det4(adm_metric(lapse, beta, gamma))
        assert volume_sq >= volume_floor_sq
        assert (volume_sq == volume_floor_sq) == (index == 0)
        K, Ksq, lam, rho = 3*x, 3*x**2, x/2, 2*x
        R3 = -6*x**2 + 7*x
        assert hamiltonian(R3, K, Ksq, lam, kappa, rho) == 0
        data[index] = (lapse, beta, gamma, K, Ksq, lam, rho, R3, initial)
        # Altering density and curvature together preserves the scalar
        # equation while violating descent of those fields.
        assert hamiltonian(R3 + 2*kappa, K, Ksq, lam, kappa, rho + 1) == 0
        assert hamiltonian(R3, K, Ksq, lam, kappa, rho + 1) != 0

    # Compute the two lifts using the three separate diagonal entries.
    # The constraint recovers R3 from the other descended fields.
    for point in range(10):
        index = point % 5
        x = F(index + 1, 5)
        rates = (x, x, x)
        K, Ksq = sum(rates), sum(v*v for v in rates)
        lam, rho = x/2, 2*x
        recovered = Ksq - K**2 + 2*lam + 2*kappa*rho
        initial = -F(4, 5)*(1 + lam)
        assert data[index] == (1 + lam, beta, gamma, K, Ksq, lam, rho, recovered, initial)
    assert set(data) == set(range(5))


def check_track31():
    check_sources()
    # Original ADM data and tolerances.
    N = 1.7
    beta = [0.3, -0.5, 0.25]
    gamma = [
        [2.0, 0.3, -0.1],
        [0.3, 1.5, 0.2],
        [-0.1, 0.2, 1.8],
    ]
    check_adm(N, beta, gamma)
    g = adm_metric(N, beta, gamma)
    ginv = adm_inv_metric(N, beta, gamma)
    prod = mat_mul(g, ginv)
    for i in range(4):
        for j in range(4):
            expected = 1.0 if i == j else 0.0
            assert abs(prod[i][j] - expected) < 1e-12
            assert abs(g[i][j] - g[j][i]) < 1e-12
    det_g = mat_det4(g)
    det_gamma = mat_det3(gamma)
    assert abs(det_g - (-(N ** 2) * det_gamma)) < 1e-12
    assert det_g < 0.0
    assert abs(math.sqrt(-det_g) - N * math.sqrt(det_gamma)) < 1e-12

    # Conformal scaling.
    phi = 1.35
    A = [
        [0.4, -0.2, 0.1],
        [-0.2, -0.1, 0.3],
        [0.1, 0.3, -0.3],
    ]
    check_conformal(gamma, A, phi)
    gamma_t = [[(phi ** 4) * gamma[i][j] for j in range(3)] for i in range(3)]
    A_t = [[(phi ** -2) * A[i][j] for j in range(3)] for i in range(3)]
    lhs = trace(mat_mul(mat_mul(mat_inv3(gamma_t), A_t), mat_mul(mat_inv3(gamma_t), A_t)))
    rhs = (phi ** -12) * trace(mat_mul(mat_mul(mat_inv3(gamma), A), mat_mul(mat_inv3(gamma), A)))
    assert abs(lhs - rhs) < 1e-12

    # Diagonal Kasner sample.
    check_kasner()
    p = (-1.0 / 3.0, 2.0 / 3.0, 2.0 / 3.0)
    assert abs(sum(p) - 1.0) < 1e-12
    assert abs(sum(x ** 2 for x in p) - 1.0) < 1e-12
    assert any(x < 0.0 for x in p)
    t = 2.5
    K_tr = sum(p) / t
    K_sq = sum(x ** 2 for x in p) / (t ** 2)
    H_kasner = 0.0 + K_tr ** 2 - K_sq
    assert abs(H_kasner) < 1e-12
    for pi in p:
        dK_dt = -pi / (t ** 2)
        assert abs(dK_dt + K_tr * (pi / t)) < 1e-12

    # The scalar equation and an upper bound on its regular interval.
    check_focusing_controls()
    d = 3.0
    theta0 = -1.5
    tau_star = d / (-theta0)  # 2.0
    # RK4 integration with positive sigma^2 and RicUU
    dt = 1e-4
    tau = 0.0
    theta = theta0
    sigma_sq = 0.25
    ric_uu = 0.5

    def f_rhs(th):
        return -(th ** 2) / d - sigma_sq - ric_uu

    # For the assigned constants the tangent solution has its first pole
    # at pi/2. Compare every original RK4 step to this separate formula.
    pole = math.pi/2
    assert 1.2 < pole < tau_star
    # Preserve all 12,000 original evaluations without a floating stop test.
    for _ in range(12_000):
        previous = theta
        k1 = f_rhs(theta)
        k2 = f_rhs(theta + 0.5 * dt * k1)
        k3 = f_rhs(theta + 0.5 * dt * k2)
        k4 = f_rhs(theta + dt * k3)
        theta += (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        tau += dt
        assert theta < previous < 0.0
        exact = -1.5*math.tan(math.pi/4 + tau/2)
        assert abs(theta - exact) < 1e-10
        assert (1.0 / theta) >= (1.0 / theta0) + tau / d - 1e-9
    assert 1.2 - dt <= tau <= 1.2 < tau_star and abs(tau - 1.2) < 1e-12
    for gap in (0.1, 0.01, 0.001):
        t = pole - gap
        sample = -1.5*math.tan(math.pi/4 + t/2)
        assert sample < theta
        assert 0 < sample*gap + d < gap**2

    # Exact zero-shear/zero-Ricci blowup witness
    for tau_val in [0.0, 0.5, 1.0, 1.5]:
        th_val = theta0 / (1.0 + theta0 * tau_val / d)
        dth = -(theta0 ** 2 / d) / ((1.0 + theta0 * tau_val / d) ** 2)
        assert abs(dth - (-(th_val ** 2) / d)) < 1e-12

    # Area-radius and prescribed Schwarzschild tidal entries.
    A_val = 2.0
    A_prime = -0.6
    sigma_null = 0.15
    ric_null = 0.25
    A_pp = -0.5 * (sigma_null + ric_null) * A_val
    assert A_pp <= 0.0
    assert (A_val, A_prime, A_pp) == (2, -0.6, -0.4)
    M, r = 1.5, 4.0
    tidal = [-2.0 * M / (r ** 3), M / (r ** 3), M / (r ** 3)]
    # Independent radial derivatives of the zero-Lambda profile.
    _, slope, second = profile(F(M), F(0), F(r))
    assert tidal == [second/2, slope/(2*F(r)), slope/(2*F(r))]
    assert sum(x**2 for x in tidal) > 0
    assert abs(sum(tidal)) < 1e-12
    assert tidal[0] < 0.0 and tidal[1] > 0.0
    assert abs(sum(x ** 2 for x in tidal) - 6.0 * (M ** 2) / (r ** 6)) < 1e-12

    # Lapse, volume and time bounds on the five input points.
    fibers = [0.2 * k for k in range(1, 6)]
    N_fibers = [1.0 + 0.5 * s for s in fibers]
    theta0_fibers = [-(0.8 + 0.4 * s) for s in fibers]
    N_min = min(N_fibers)
    tau_max = max(d / (-th0) for th0 in theta0_fibers)
    assert N_min > 0.0 and tau_max > 0.0
    assert all(d / (-th0) <= tau_max for th0 in theta0_fibers)
    assert abs(tau_max - 75/22) < 1e-14
    check_finite_family(beta, gamma, N_fibers, theta0_fibers)

    # Original negative examples.
    # A zero lapse gives a singular matrix.
    assert abs(mat_det4(adm_metric(0.0, beta, gamma))) < 1e-12
    # Nonzero isotropic flat expansion violates the vacuum constraint.
    H_iso = 0.7
    H_vac_iso = (3.0 * H_iso) ** 2 - 3.0 * (H_iso ** 2)
    assert abs(H_vac_iso - 6.0 * (H_iso ** 2)) < 1e-12 and H_vac_iso > 0.0
    # A negative Ricci input permits constant negative expansion.
    H_dS = 0.5
    th_dS = -d * H_dS
    ric_dS = -d * (H_dS ** 2)
    assert abs(-(th_dS ** 2) / d - ric_dS) < 1e-12
    assert d / (-th_dS) < 2.0 / H_dS
    # A sufficiently large positive extra term reverses the local sign.
    omega_sq = (theta0 ** 2) / d + 0.5
    assert -(theta0 ** 2) / d + omega_sq > 0.0

    print("PASS Track 31 finite ADM, Kasner and scalar focusing checks.")


if __name__ == "__main__":
    check_track31()
