#!/usr/bin/env python3
"""Track 30. Fixed-Ricci variations, TT matrices and scalar wave samples.

Research draft. The source scan locates Lean declarations. The prescribed
Ricci matrix stays fixed during variation and the matter term is supplied.
The scalar wave law and the two amplitudes are separate inputs. These tests
do not derive metric field dynamics, a physical speed or gravitational energy.
"""

from fractions import Fraction as F
import math
from pathlib import Path

if not __debug__:
    raise SystemExit("Track 30 needs assertions enabled. Run without -O.")

from vp_track23_einstein_maxwell_spectral_a4 import check_source
from vp_track28_condensed_liquid_propinquity import finite_real, pliquid_dist
from vp_track29_condensed_to_gr import (
    ETA4, check_array, coframe_metric, exact_matrix,
    mat_add as add_matrices, mat_det4 as permutation_det,
    mat_mul, mat_transpose, sym4_of_vec,
)

CONDENSED = Path(__file__).resolve().parents[1] / "03_FORMALIZATION" / "D0" / "Condensed"


def check_sources() -> None:
    check_source(str(CONDENSED / "CondensedSpectralActionGravity.lean"), (
        "perm_ne_one_exists_moved_ne", "hasDerivAt_det_one_add_smul", "hasDerivAt_det_add_smul",
        "hasDerivAt_sqrt_neg_det_add_smul", "differentiableAt_adjugate_add_smul",
        "differentiableAt_inv_add_smul", "hasDerivAt_inv_add_smul", "hasDerivAt_trace_inv_mul",
        "hasDerivAt_einsteinHilbertLagrangian", "inv_isSymm_of_isSymm",
        "eq_zero_of_isSymm_trace_mul_self_eq_zero", "variational_stationarity_iff_einstein_eq",
        "variational_stationarity_iff_of_symmetric_coefficient", "condensed_variational_descent_of_source",
        "spectral_density_stationarity_iff_of_nonzero_scale",
        "condensed_variational_einstein_iff", "condensed_variational_effectiveEpi_descent",
        "condensed_spectral_action_einstein_coupling", "omitting_volume_variation_breaks_deSitter",
        "offShell_ricci_gives_nonzero_variation",
    ))
    check_source(str(CONDENSED / "CondensedLorentzianCausalWave.lean"), (
        "nullWaveVectorZ_is_null", "ttGravitationalWave_isSymm", "ttGravitationalWave_traceless",
        "ttGravitationalWave_transverse", "wave_local_energy_conservation",
        "ttGravitationalWave_eq_iff", "tt_constraints_admit_other_matrices",
        "wave_characteristic_roots", "dalembert_zero_of_feet", "wave_uniform_zero_of_speed_bound",
        "euclidean_mode_initial_velocity",
        "wave_dominant_energy_condition", "gw_tt_dominant_energy_condition",
        "wave_null_flux_saturation_iff", "dalembert_solves_waveEq",
        "dalembert_causal_domain_of_dependence", "condensed_wave_uniform_causal_cone",
        "pLiquid_tt_wave_limit_preserves_gauge", "euclidean_laplace_breaks_causality",
        "superluminal_signal_violates_causal_flux_bound",
    ))


def mat_scale(a, M):
    if not finite_real(a):
        raise ValueError("expected a finite scale")
    scale = F(a)
    out = [[scale*x for x in row] for row in exact_matrix(M)]
    check_array(out)
    return out


def mat_add(A, B, s=1):
    return add_matrices(A, mat_scale(s, B))


def mat_trace(A):
    A = exact_matrix(A)
    return sum(A[i][i] for i in range(4))


def mat_det4(M):
    M = exact_matrix(M)

    def det3(m):
        return (
            m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
            - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
        )

    total = 0
    for c in range(4):
        sub = [[M[r][j] for j in range(4) if j != c] for r in range(1, 4)]
        total += ((-1) ** c) * M[0][c] * det3(sub)
    if not finite_real(total):
        raise ValueError("determinant overflow")
    return total


def mat_inv4(M):
    M = exact_matrix(M)
    # Preserve the actual input values, including the binary values of floats.
    # Rounding the first pivot can make proportional rows look independent.
    aug = [row + [int(i == j) for j in range(4)]
           for i, row in enumerate(M)]
    for col in range(4):
        piv = max(range(col, 4), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        d = aug[col][col]
        if abs(d) <= 1e-14:
            raise ValueError("zero or small pivot")
        aug[col] = [v / d for v in aug[col]]
        for r in range(4):
            if r != col:
                f = aug[r][col]
                aug[r] = [aug[r][j] - f * aug[col][j] for j in range(8)]
    inv = [row[4:] for row in aug]
    check_array(inv)
    return inv


def slope(poly):
    """Coefficient of x for polynomials of degree at most four."""
    return (poly(-2) - 8*poly(-1) + 8*poly(1) - poly(2))*F(1, 12)


def rational(M):
    return [[F(str(x)) for x in row] for row in M]


def check_exact_variations(e, h, Ric):
    # Use the original decimals as rationals, now with Lean's (-+++) sign.
    e, h, Ric = map(rational, (e, h, Ric))
    g = coframe_metric(e)
    inv = mat_inv4(g)
    unit = mat_mul(ETA4, ETA4)
    zero = mat_scale(0, unit)
    vol = abs(mat_det4(e))
    assert mat_det4(g) == permutation_det(g) == -vol**2 < 0
    assert mat_mul(inv, g) == mat_mul(g, inv) == unit
    assert mat_transpose(g) == g and mat_transpose(inv) == inv

    def contract(X):
        return mat_trace(mat_mul(inv, X))

    def raised(X):
        return mat_mul(mat_mul(inv, X), inv)

    # Ten symmetric basis directions test all independent entries.
    probes = [sym4_of_vec([int(i == j) for j in range(10)]) for i in range(10)]
    slots = [(i, j) for i in range(4) for j in range(i, 4)]
    assert len(probes) == 10 and all(H == mat_transpose(H) for H in probes)
    assert {tuple(H[i][j] for i, j in slots) for H in probes} == {
        tuple(int(slot == selected) for slot in slots) for selected in slots
    }
    variations = []
    for H in probes + [h]:
        # Interpolate the quartic determinant independently of Jacobi's formula.
        ddet = slope(lambda x: mat_det4(mat_add(g, H, x)))
        assert ddet == mat_det4(g)*contract(H)
        dvol = -ddet/(2*vol)
        assert dvol == vol*contract(H)/2
        dinv = mat_scale(-1, raised(H))
        assert mat_add(mat_mul(g, dinv), mat_mul(H, inv)) == zero
        variations.append((H, dvol, dinv))

    lam, kappa, T = F(1, 4), F(3, 2), h
    # Prescribe a nonzero matter term and solve the trace equation for Ric.
    on = mat_add(mat_scale(kappa, T), g, lam - kappa*contract(T)/2)
    for R, source, stationary in (
        (on, T, True), (Ric, T, False), (mat_scale(lam, g), zero, True), (Ric, zero, False)
    ):
        residual = mat_add(mat_add(R, g, lam - contract(R)/2), source, -kappa)
        A = raised(residual)
        assert A == mat_transpose(A)
        responses = []
        for H, dvol, dinv in variations:
            dscalar = mat_trace(mat_mul(dinv, R))
            gravity = dvol*(contract(R) - 2*lam) + vol*dscalar
            matter = kappa*vol*mat_trace(mat_mul(raised(source), H))
            assert gravity + matter == -vol*mat_trace(mat_mul(A, H))
            responses.append(gravity + matter)
        assert (not any(responses)) == (residual == zero) == stationary
        assert mat_trace(mat_mul(A, A)) == sum(x*x for row in A for x in row)

    # An antisymmetric source is invisible to symmetric variations and
    # changes the matrix equation if the raised coefficient has no symmetry constraint.
    skew = mat_scale(0, unit)
    skew[0][1], skew[1][0] = 1, -1
    assert raised(skew) != zero
    assert all(mat_trace(mat_mul(raised(skew), H)) == 0 for H in probes)

    # The individual inputs can lose symmetry while the raised coefficient
    # stays symmetric, here by exact cancellation of the skew terms.
    R_skew = mat_add(Ric, skew, kappa)
    T_skew = mat_add(T, skew)
    assert R_skew != mat_transpose(R_skew) and T_skew != mat_transpose(T_skew)
    A = raised(mat_add(mat_add(R_skew, g, lam - contract(R_skew)/2), T_skew, -kappa))
    assert A == mat_transpose(A) and A != zero

    # Identical field data on each two-point fiber with distinct coframes.
    # Both choices of Lambda solve the equations with their corresponding Ric.
    data = {}
    for j, shift in enumerate((F(0), F(1, 3))):
        for sign in (-1, 1):
            metric = coframe_metric(mat_scale(sign, e))
            local_R = mat_add(on, metric, shift)
            local_lam = lam + shift
            # Recover Ric from the common data via the 4D trace equation.
            scalar = 4*local_lam - kappa*contract(T)
            recovered = mat_add(mat_scale(kappa, T), metric, scalar/2 - local_lam)
            assert recovered == local_R
            packet = (metric, recovered, local_lam, T)
            if j in data:
                assert data[j] == packet
            else:
                data[j] = packet
            assert mat_add(local_R, metric, local_lam - contract(local_R)/2) == mat_scale(kappa, T)
    # Merging those fibers preserves g and stationarity, but loses Ric and Lambda.
    assert data[0][0] == data[1][0] and data[0][1:3] != data[1][1:3]

    c0, c2, cutoff = F(-3, 5), F(3, 2), F(2)

    def spectral(R, cut, coeff=c2):
        scale, constant = coeff*cut**2, c0*cut**4
        responses = []
        for H, dvol, dinv in variations:
            derivative = dvol*(constant + scale*contract(R)) + vol*scale*mat_trace(mat_mul(dinv, R))
            if scale:
                eff = -constant/(2*scale)
                A = raised(mat_add(R, g, eff - contract(R)/2))
                assert derivative == -scale*vol*mat_trace(mat_mul(A, H))
            responses.append(derivative)
        return responses

    assert any(spectral(Ric, cutoff))
    assert not any(spectral(mat_scale(F(4, 5), g), cutoff))
    assert spectral(Ric, cutoff) == spectral(Ric, -cutoff)
    assert not any(spectral(mat_scale(F(-4, 5), g), cutoff, -c2))
    assert any(spectral(Ric, cutoff, F(0)))
    # With zero cutoff the prescribed density vanishes for every Ric.
    # Its stationarity cannot even force the zero-Lambda equation.
    assert mat_add(Ric, g, -contract(Ric)/2) != zero
    assert not any(spectral(Ric, F(0)))

    # At eta, h=0, Lambda=0, Ric(0)=0 and volume=1. Varying Ric adds
    # a term invisible in the fixed-Ricci formula even at this same base point.
    assert mat_det4(ETA4) == -1 and mat_mul(ETA4, ETA4) == unit
    assert slope(lambda x: mat_trace(mat_mul(ETA4, zero))) == 0
    assert slope(lambda x: mat_trace(mat_mul(ETA4, mat_scale(x, ETA4)))) == 4


def verify_track30a() -> None:
    # Original numerical example with the opposite sign convention from ETA4.
    eta = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, -1.0, 0.0, 0.0],
        [0.0, 0.0, -1.0, 0.0],
        [0.0, 0.0, 0.0, -1.0],
    ]
    e = [
        [1.2, 0.15, 0.0, 0.05],
        [0.1, 1.1, 0.2, 0.0],
        [0.0, 0.05, 0.95, 0.12],
        [0.04, 0.0, 0.08, 1.05],
    ]
    eT = [[e[j][i] for j in range(4)] for i in range(4)]
    g = mat_mul(mat_mul(eT, eta), e)
    g_inv = mat_inv4(g)
    det_g = mat_det4(g)
    assert det_g < 0.0

    # Arbitrary symmetric perturbation h
    h = [
        [0.3, -0.1, 0.05, 0.2],
        [-0.1, 0.4, 0.15, -0.08],
        [0.05, 0.15, -0.2, 0.11],
        [0.2, -0.08, 0.11, 0.25],
    ]

    # Numerical comparisons by central differences.
    eps = 1e-6
    ddet_num = (mat_det4(mat_add(g, h, eps)) - mat_det4(mat_add(g, h, -eps))) / (2 * eps)
    ddet_exact = det_g * mat_trace(mat_mul(g_inv, h))
    assert abs(ddet_num - ddet_exact) < 1e-9

    dvol_num = (
        math.sqrt(-mat_det4(mat_add(g, h, eps))) - math.sqrt(-mat_det4(mat_add(g, h, -eps)))
    ) / (2 * eps)
    dvol_exact = 0.5 * math.sqrt(-det_g) * mat_trace(mat_mul(g_inv, h))
    assert abs(dvol_num - dvol_exact) < 1e-9

    # Inverse derivative in the same perturbation direction.
    inv_p = mat_inv4(mat_add(g, h, eps))
    inv_m = mat_inv4(mat_add(g, h, -eps))
    dinv_exact = mat_mul(mat_mul(g_inv, h), g_inv)
    for i in range(4):
        for j in range(4):
            dinv_num = (inv_p[i][j] - inv_m[i][j]) / (2 * eps)
            assert abs(dinv_num - (-dinv_exact[i][j])) < 1e-8

    # Differentiate the prescribed density while holding Ric fixed.
    Ric = [
        [0.7, 0.05, -0.03, 0.02],
        [0.05, -0.4, 0.1, 0.04],
        [-0.03, 0.1, -0.5, -0.06],
        [0.02, 0.04, -0.06, -0.35],
    ]
    Lam = 0.25

    check_exact_variations(e, h, Ric)

    def L_eh(gm):
        gi = mat_inv4(gm)
        return math.sqrt(-mat_det4(gm)) * (mat_trace(mat_mul(gi, Ric)) - 2.0 * Lam)

    R_scal = mat_trace(mat_mul(g_inv, Ric))
    G_plus_L = mat_add(Ric, g, Lam - 0.5 * R_scal)
    dL_num = (L_eh(mat_add(g, h, eps)) - L_eh(mat_add(g, h, -eps))) / (2 * eps)
    dL_exact = -math.sqrt(-det_g) * mat_trace(mat_mul(mat_mul(mat_mul(g_inv, G_plus_L), g_inv), h))
    assert abs(dL_num - dL_exact) < 1e-8

    # The supplied matrix Ric = Lam*g satisfies the vacuum algebraic equation.
    Ric_ds = [[Lam * g[i][j] for j in range(4)] for i in range(4)]
    R_ds = mat_trace(mat_mul(g_inv, Ric_ds))
    assert abs(R_ds - 4.0 * Lam) < 1e-12
    G_ds = mat_add(Ric_ds, g, Lam - 0.5 * R_ds)
    assert max(abs(G_ds[i][j]) for i in range(4) for j in range(4)) < 1e-12

    # Original effective cosmological coefficient.
    c0, c2, Lcut = -0.6, 1.5, 2.0
    Lam_eff = -(c0 * Lcut * Lcut) / (2.0 * c2)
    assert abs(Lam_eff - 0.8) < 1e-15

    # Dropping the volume derivative leaves a nonzero term at Ric = Lam*g.
    dR_ds_at_g = -mat_trace(mat_mul(mat_mul(mat_mul(g_inv, Ric_ds), g_inv), g))
    assert abs(dR_ds_at_g - (-4.0 * Lam)) < 1e-12 and abs(dR_ds_at_g) > 0.5

    # The symmetric residual supplies a direction with a nonzero derivative.
    A_off = mat_mul(mat_mul(g_inv, G_plus_L), g_inv)
    dL_off = -math.sqrt(-det_g) * mat_trace(mat_mul(A_off, A_off))
    assert dL_off < -1e-4
    numeric = (L_eh(mat_add(g, A_off, eps)) - L_eh(mat_add(g, A_off, -eps))) / (2*eps)
    assert abs(numeric - dL_off) < 1e-8


def check_tt_profiles():
    def tt(plus, cross):
        return sym4_of_vec([0, 0, 0, 0, plus, cross, 0, -plus, 0, 0])

    def constraints(A):
        # eta*k = (-1,0,0,1) for Lean's signature.
        return (mat_transpose(A) == A, mat_trace(mat_mul(ETA4, A)) == 0,
                all(row[3] - row[0] == 0 for row in A))

    plus = [F(37, 100)*F(1, 2)**i for i in range(16)]
    cross = [F(-13, 25)*F(-1, 3)**i for i in range(16)]
    for i in range(16):
        H = tt(plus[i], cross[i])
        assert all(constraints(H)) and (H[1][1], H[1][2]) == (plus[i], cross[i])
    # All three constraints also admit k k^T, outside this template.
    k = (1, 0, 0, 1)
    outer = [[a*b for a in k] for b in k]
    assert all(constraints(outer)) and outer[0][0] != tt(plus[0], cross[0])[0][0]
    # Distances to a fixed finite profile shrink as prefixes are restored.
    for p in (0.5, 1.0):
        for target in (plus, cross):
            prev = math.inf
            for n in (0, 4, 8, 16):
                prefix = target[:n] + [0]*(16 - n)
                dist = pliquid_dist(prefix, target, p)
                assert 0 <= dist < prev and (dist == 0) == (n == 16)
                prev = dist
    H = tt(plus[0], cross[0])
    H[1][1] += 1
    assert constraints(H) == (True, False, True)
    H = tt(plus[0], cross[0])
    H[1][0] = H[0][1] = 1
    assert constraints(H) == (True, True, False)


def energy_flux(c, ut, uz):
    return (ut**2 + c**2*uz**2)*F(1, 2), -c**2*ut*uz


def check_polynomial_waves():
    # Centered second differences are exact up to degree three. The
    # energy and flux have degree at most four, so slope is exact too.
    t, z = F(2, 5), F(7, 10)
    for c in (F(1), F(3, 2)):
        def wave(t, z):
            a, b = z - c*t, z + c*t
            return a**3 - a + 2*b**2 - b

        def pair(t, z):
            ut = slope(lambda x: wave(t + x, z))
            uz = slope(lambda x: wave(t, z + x))
            return energy_flux(c, ut, uz)

        utt = wave(t+1, z) - 2*wave(t, z) + wave(t-1, z)
        uzz = wave(t, z+1) - 2*wave(t, z) + wave(t, z-1)
        assert utt == c**2*uzz != 0
        dE = slope(lambda x: pair(t+x, z)[0])
        dS = slope(lambda x: pair(t, z+x)[1])
        assert dE == -dS != 0

        # The assigned first-order fields ut=z, uz=1 obey the first
        # equation alone. Their incompatible mixed partials leave a defect.
        assert slope(lambda x: energy_flux(c, z+x, 1)[1]) == -c**2 != 0
        # For u=t^2+z the mixed partials agree but the wave equation fails.
        assert slope(lambda x: energy_flux(c, 2*(t+x), 1)[0]) == 4*t != 0

        for ut in (-c, c, 0, 2*c):
            E, S = energy_flux(c, ut, 1)
            assert c*E - S == c*(ut+c)**2/2 >= 0
            assert c*E + S == c*(ut-c)**2/2 >= 0
            assert (abs(S) == c*E) == (abs(ut) == c)
            # Opposite moving null polarizations can cancel their flux.
            Ex, Sx = energy_flux(c, c, 1)
            assert abs(S + Sx) <= c*(E + Ex)
            if ut == -c:
                assert S + Sx == 0 < E + Ex

    for c in (F(-1), F(0), F(3, 2)):
        for xi in (F(0), F(2, 3)):
            roots = {c*xi, -c*xi}
            assert (len(roots) == 2) == (c != 0 and xi != 0)
            for tau in roots | {F(0), F(2)}:
                assert (tau**2 == c**2*xi**2) == (tau in roots)

    # Zero speed gives equality without the null slope condition.
    E, S = energy_flux(0, 1, 1)
    assert E > 0 and S == 0


def check_cones(speeds):
    # Check both feet for every original speed, including both cone edges.
    center, end, upper = F(-1, 3), F(1), F(23, 20)
    for i, sample in enumerate(speeds):
        c = F(17 + i % 7, 20)
        assert abs(sample - float(c)) < 1e-15 and 0 < c <= upper
        for t in (F(0), F(1, 4), F(1, 2), F(3, 4), end):
            for ratio in (-1, F(-9, 10), 0, F(9, 10), 1):
                z = center + ratio*c*(end - t)
                left, right = z - c*t, z + c*t
                assert center - upper*end <= left <= right <= center + upper*end
                # f(x)=x, g(x)=-x gives zero initial displacement, but
                # initial velocity -2c and nonzero values at positive time.
                assert left - right == -2*c*t and ((left == right) == (t == 0))
    # A common interval also supports a zero-speed sample. The two
    # profiles are nonzero constants of opposite sign there, with zero
    # derivatives. Outside the interval both can grow.
    def bump(x):
        return max(F(0), abs(x - center) - upper*end)**3

    for c in (F(0), F(17, 20), upper):
        for t in (F(0), F(1, 2), end):
            for z in (center - upper*(end - t), center, center + upper*(end - t)):
                left, right = z - c*t, z + c*t
                assert (1 + bump(left)) + (-1 + bump(right)) == 0
    assert bump(center + upper*end + 1) > 0

    # Using the slowest speed misses the right foot from the fastest
    # sample at the cone apex.
    fastest = F(str(max(speeds)))
    slowest = F(str(min(speeds)))
    assert center + fastest*end > center + slowest*end


def verify_track30b() -> None:
    eta = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, -1.0, 0.0, 0.0],
        [0.0, 0.0, -1.0, 0.0],
        [0.0, 0.0, 0.0, -1.0],
    ]
    k = [1.0, 0.0, 0.0, 1.0]
    eta_k = [sum(eta[i][j] * k[j] for j in range(4)) for i in range(4)]
    assert abs(sum(k[i] * eta_k[i] for i in range(4))) < 1e-15

    # Original TT amplitudes in the opposite sign convention.
    hp, hx = 0.37, -0.52
    H = [
        [0.0, 0.0, 0.0, 0.0],
        [0.0, hp, hx, 0.0],
        [0.0, hx, -hp, 0.0],
        [0.0, 0.0, 0.0, 0.0],
    ]
    assert all(H[i][j] == H[j][i] for i in range(4) for j in range(4))
    assert abs(mat_trace(mat_mul(eta, H))) < 1e-15
    trans = [sum(H[i][j] * eta_k[j] for j in range(4)) for i in range(4)]
    assert max(abs(v) for v in trans) < 1e-15

    # Numerical derivatives for a prescribed scalar profile.
    c = 1.0
    f = lambda x: math.sin(2.0 * x) + 0.3 * math.cos(x)
    g = lambda x: 0.5 * math.exp(-0.2 * x * x)
    u = lambda t, z: f(z - c * t) + g(z + c * t)
    t0, z0, h = 0.4, 0.7, 1e-5
    utt = (u(t0 + h, z0) - 2 * u(t0, z0) + u(t0 - h, z0)) / (h * h)
    uzz = (u(t0, z0 + h) - 2 * u(t0, z0) + u(t0, z0 - h)) / (h * h)
    assert abs(utt - c * c * uzz) < 1e-5

    def E_loc(t: float, z: float) -> float:
        ut = (u(t + h, z) - u(t - h, z)) / (2 * h)
        uz = (u(t, z + h) - u(t, z - h)) / (2 * h)
        return 0.5 * (ut * ut + c * c * uz * uz)

    def S_loc(t: float, z: float) -> float:
        ut = (u(t + h, z) - u(t - h, z)) / (2 * h)
        uz = (u(t, z + h) - u(t, z - h)) / (2 * h)
        return -(c * c * ut * uz)

    dEt = (E_loc(t0 + h, z0) - E_loc(t0 - h, z0)) / (2 * h)
    dSz = (S_loc(t0, z0 + h) - S_loc(t0, z0 - h)) / (2 * h)
    assert abs(dEt + dSz) < 1e-4
    assert abs(S_loc(t0, z0)) <= c * E_loc(t0, z0) + 1e-12

    # Null saturation: purely right-moving ut = -c uz => |S| = c E
    uz_val = 1.7
    ut_null = -c * uz_val
    assert abs(abs(-(c * c * ut_null * uz_val)) - c * 0.5 * (ut_null**2 + c * c * uz_val**2)) < 1e-15

    # The profile vanishes on [-1,1] and grows outside it.
    T_end = 1.0
    bump = lambda x: 0.0 if abs(x) <= 1.0 else (abs(x) - 1.0) ** 3
    for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
        for z in [-0.9 * (T_end - t), 0.0, 0.9 * (T_end - t)]:
            val = bump(z - c * t) + bump(z + c * t)
            assert val == 0.0

    assert bump(1.25) > 0.0
    # Finite sample of positive speeds.
    speeds = [0.85 + 0.05 * (k_idx % 7) for k_idx in range(32)]
    assert len(speeds) == 32
    c_min, c_max = min(speeds), max(speeds)
    assert 0.0 < c_min <= c_max
    check_cones(speeds)

    # Laplace example with zero displacement and nonzero initial velocity.
    k_mode = 3.0
    u_euc = lambda t, z: math.sinh(k_mode * t) * math.sin(k_mode * z)
    assert u_euc(0.0, math.pi / (2.0 * k_mode)) == 0.0
    assert u_euc(3.0, math.pi / (2.0 * k_mode)) > 4000.0

    peak = math.pi / (2.0 * k_mode)
    initial_speed = k_mode*math.cosh(0.0)*math.sin(k_mode*peak)
    observed = (u_euc(h, peak) - u_euc(-h, peak))/(2*h)
    assert abs(observed - initial_speed) < 1e-9 and initial_speed == k_mode > 0
    step = 1e-4
    tt = (u_euc(t0+step, peak) - 2*u_euc(t0, peak) + u_euc(t0-step, peak))/step**2
    zz = (u_euc(t0, peak+step) - 2*u_euc(t0, peak) + u_euc(t0, peak-step))/step**2
    assert abs(tt + zz) < 1e-6 and abs(tt - zz) > 1

    # Compare the v-flux with the smaller reference speed c.
    v_super = 1.5
    ut_sup = -v_super * uz_val
    E_sup = 0.5 * (ut_sup**2 + v_super**2 * uz_val**2)
    S_sup = abs(-(v_super**2 * ut_sup * uz_val))
    assert S_sup > c * E_sup
    # Keeping the same speed in the flux, energy and bound restores it.
    v, uz = F(3, 2), F(17, 10)
    Ev, Sv = energy_flux(v, -v*uz, uz)
    Ec, Sc = energy_flux(F(1), -v*uz, uz)
    assert abs(Sv) == v*Ev > Ev and abs(Sc) < Ec


def main() -> None:
    check_sources()
    n = 2**53
    mixed = [[n + 1, float(n), 0, 0], [1., 1., 0, 0],
             [0, 0, 1, 0], [0, 0, 0, 1]]
    assert mat_det4(mixed) == permutation_det(mixed) == 1
    rounded = [row[:] for row in mixed]
    rounded[0][0] = float(n)
    assert mat_det4(rounded) == permutation_det(rounded) == 0
    assert mat_add(mixed, rounded, -1)[0][0] == 1
    assert mat_trace(mat_add(mixed, rounded, -1)) == 1
    singular = [[n + 1, n, 0, 0], [3*(n + 1), 3*n, 0, 0],
                [0, 0, 1, 0], [0, 0, 0, 1]]
    assert mat_det4(singular) == 0
    nearby = [row[:] for row in singular]
    nearby[1][1] += 1
    assert mat_det4(nearby) == n + 1
    inverse = mat_inv4(nearby)
    assert mat_mul(nearby, inverse) == mat_mul(inverse, nearby) == mat_mul(ETA4, ETA4)
    for invalid in (singular, rounded, ETA4[:-1], ETA4 + ETA4[:1], mat_scale(0, ETA4),
                    [[math.nan]*4]*4, [[math.inf]*4]*4):
        try:
            mat_inv4(invalid)
        except ValueError:
            continue
        raise AssertionError("accepted invalid inverse input")
    verify_track30a()
    check_tt_profiles()
    check_polynomial_waves()
    verify_track30b()
    print("PASS Track 30 finite fixed-Ricci, TT and scalar wave checks.")


if __name__ == "__main__":
    main()
