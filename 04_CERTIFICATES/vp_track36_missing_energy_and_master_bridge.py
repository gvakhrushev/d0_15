#!/usr/bin/env python3
"""Track 36. Residual matrices, curve identities and conditional examples.

Book 07 §§07.53, 07.54 and 07.57 supply the conventions. We compute the
trace for the matrix samples. The curve tests take the contracted equation
as input, and the pair coefficients refer to the limiting model. The
bridge collects separate implications. These samples do not identify the
physical readings, derive the field equations or establish GR closure.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

from fractions import Fraction as F
from itertools import product
import math
from pathlib import Path
import re

from vp_track23_einstein_maxwell_spectral_a4 import check_source, strip_comments
from vp_track29_condensed_to_gr import mat_mul, mat_transpose
from vp_track30_condensed_variational_gr_wave import mat_add, mat_det4, mat_inv4, mat_scale, mat_trace
from vp_track35_resource_closure_and_42_realization import ZERO, answers, rejected, stage

CONDENSED = Path(__file__).resolve().parents[1] / "03_FORMALIZATION/D0/Condensed"
LEAN_36A = CONDENSED / "MissingEnergyBianchiClosure.lean"
LEAN_36B = CONDENSED / "CondensedTwoVerifierGRMasterBridge.lean"

THEOREMS_36A = (
    "reduced_iff_one_parameter",
    "single_timelike_energy_kills_reduced",
    "single_pair_reading_kills_reduced",
    "bianchi_integrating_factor_deriv",
    "reduced_bianchi_forces_global_constant",
    "global_closure_from_one_interior_point",
    "extra_branch_15_16_reduced_bianchi_at",
    "extra_branch_15_16_unit_readings",
    "extra_branch_15_16_log_profile",
    "extra_expanding_branch_15_16_passes_reduced_fails_full",
    "two_verifier_effective_epi_missing_energy_closure",
    "missing_energy_pointwise_stability",
)
THEOREMS_36B = (
    "condensed_two_verifier_gr_master_bridge",
    "master_bridge_four_way_negative_controls",
    "old_address_gap",
    "old_address_version_control",
    "frameDensity_finite_step",
    "frameDensity_det",
    "pairedDensity_bound",
    "pairedDensity_zero",
    "scalar_eq_of_rank_sum_lt_four",
    "scalar_collision_rank_le_two",
    "same_observations_force_same_coefficient",
    "paired_frame_forces_zero",
    "full_rank_can_cancel",
    "reduced_global_from_old_letter",
    "boundaryFrame_at_limit_of_tolerance",
    "paired_window_scale",
    "density_map_of_finite_variations",
    "reduced_tensor_closure_from_paired_counts",
    "rest_frame_finite_bound",
    "rest_frame_sharp",
    "branch_15_16_needs_error",
    "boundaryFrame_all_coefficients",
    "branch_15_16_boundary_attained",
    "two_detent_current",
    "scalar_secant_bound",
    "scalar_current_bound",
    "scalar_weak_limit",
    "scalar_pair_closes_reduced",
    "signed_square_test",
    "oscillation_hides_flux",
)


def check_lean_sources() -> None:
    for path, required in ((LEAN_36A, THEOREMS_36A), (LEAN_36B, THEOREMS_36B)):
        check_source(str(path), required)
        code = strip_comments(path.read_text(encoding="utf-8"))
        assert not re.search(r"\bnative_decide\b", code), path
        for name in required:
            assert re.search(rf"^\s*theorem\s+{re.escape(name)}\b", code, re.M), name
        if path == LEAN_36A:
            assert re.search(r"^\s*structure\s+CoupledResidualPoint\b", code, re.M)
            for name in ("CoupledResidualPoint.S", "CoupledResidualPoint.bPlus",
                         "CoupledResidualPoint.bMinus", "CoupledResidualPoint.Rstar",
                         "causalPairReading", "extraBranchPoint"):
                assert re.search(rf"^\s*(?:noncomputable\s+)?def\s+{re.escape(name)}\b", code, re.M), name
        else:
            assert re.search(r"^lemma rank_sub_le_four\b", code, re.M)
            assert re.search(r"^structure PairedFrameReadout\b", code, re.M)
            for name in ("pairedMark", "firstBit", "frameDensity", "pairedDensity", "boundaryFrame"):
                assert re.search(rf"^(?:noncomputable )?def {name}\b", code, re.M), name
            for name in ("ScalarCount", "ScaleSample"):
                assert re.search(rf"^structure {name}\b", code, re.M), name
            for name in ("squareTest", "ScalarCount.reading"):
                assert re.search(rf"^noncomputable def {re.escape(name)}\b", code, re.M), name
            # Locate uses in the bridge source, independently of its comments.
            for name in ("two_verifier_reproducibility_iff_descent", "d0_signature_uniqueness_4d",
                         "resource_closed_single_channel_kills_hidden1",
                         "global_closure_from_one_interior_point", "condensedGRFinish42_realization",
                         "single_verifier_admits_nonzero_einstein_defect",
                         "free_side_bit_per_site_restores_sr", "constant_leakage42_breaks_small_work",
                         "extra_expanding_branch_15_16_passes_reduced_fails_full"):
                assert re.search(rf"\b{re.escape(name)}\b", code), name


def diag(time, space):
    return [[F(time if i == 0 else space) if i == j else F(0) for j in range(4)]
            for i in range(4)]


ETA = diag(1, -1)
IDENTITY = diag(1, 1)
NULL = diag(0, 0)


def transform(A, frame):
    return mat_mul(mat_mul(mat_transpose(frame), A), frame)


def check_mixed(E, S):
    # In the orthonormal frame the tilted readings use v=(1,1,1,1)
    # and z_i=u_0+u_i. Subtract the six measured off-diagonal entries.
    d = []
    for i in range(1, 4):
        tilted = sum(E[j][0]+E[j][i] for j in range(4))
        rest = sum(E[0][j]+E[i][j] for j in range(1, 4) if i != j)
        d.append(tilted - 2*E[0][i] - rest)
    s00 = sum(d)/4
    assert S[0][0] == s00
    assert all(S[i][i] == d[i-1]-s00 for i in range(1, 4))
    assert all(S[i][j] == E[i][j] for i in range(4) for j in range(4) if i != j)


def point(g, ric, J, b0, b15, frame=IDENTITY):
    """Check a symmetric residual with lambda computed from the inverse metric."""
    assert transform(g, frame) == ETA and mat_det4(frame) > 0
    inverse = mat_inv4(g)
    R = mat_trace(mat_mul(inverse, ric))
    trace_J = mat_trace(mat_mul(inverse, J))
    G = mat_add(ric, g, -R/2)
    E = mat_add(G, mat_add(J, g, -trace_J/2), -3)
    assert E == mat_transpose(E)
    lam = mat_trace(mat_mul(inverse, E))/4
    assert 4*lam == -R + 3*trace_J
    S = mat_add(E, g, -lam)
    assert mat_trace(mat_mul(inverse, S)) == 0
    E_rest, S_rest = transform(E, frame), transform(S, frame)
    check_mixed(E_rest, S_rest)

    # §07.54, event and pair coefficients with no sampling remainder.
    Ru, Ju = transform(ric, frame)[0][0], transform(J, frame)[0][0]
    d2 = (2*R + 6*Ru)/315
    v1, v2 = Ju/20 - trace_J/30, (25*Ju - 8*trace_J)/420
    B = 315*d2/2 + (4410*v1 - 5670*v2)/13
    energy = E_rest[0][0]
    assert B == 3*S_rest[0][0] - 7*lam == 3*energy - 10*lam

    b0, b15 = F(b0), F(b15)
    scale = 4*lam + 3*(b0+b15)
    relative = b0-b15
    d, w, current = -energy, -scale/2, 3*relative
    assert (B-7*d)/10 == S_rest[0][0] and (-B-3*d)/10 == lam
    assert ((-2*w-4*lam+current)/6, (-2*w-4*lam-current)/6) == (b0, b15)

    reduced = S == NULL and scale == relative == 0
    assert reduced == (E == mat_scale(lam, g) and b0 == b15 == -2*lam/3)
    if reduced:
        assert energy == lam and B == -7*lam
        assert (energy == 0) == (B == 0) == (E == NULL and b0 == b15 == 0)

    # Componentwise estimates with the trace bound supplied separately.
    eS = max(abs(x) for row in S for x in row)
    for i, j in product(range(4), repeat=2):
        assert abs(E[i][j]) <= eS + abs(lam)*abs(g[i][j])
    assert abs(b0)+abs(b15) <= (abs(scale)+4*abs(lam))/3 + abs(relative)
    return lam, S, energy, B, scale, relative


def check_matrices():
    # Dense symmetric data in a nonorthogonal coordinate chart, det e = 1.
    e = [[1, 0, 0, 0], [F(1, 3), 1, 0, 0], [F(1, 2), F(-1, 4), 1, 0],
         [F(-1, 5), F(1, 4), F(1, 3), 1]]
    ric = [[2, 1, -3, 4], [1, 5, 2, -4], [-3, 2, 3, -2], [4, -4, -2, 7]]
    gradients = ((1, 2, 0, -1), (0, -1, 3, 1))
    J = [[sum(v[i]*v[j] for v in gradients) for j in range(4)] for i in range(4)]
    args = (F(2, 5), F(-3, 7))
    expected = point(ETA, ric, J, *args)
    g = transform(ETA, e)
    assert mat_det4(e) == 1 and mat_det4(g) == -1
    lam, S, *values = point(g, transform(ric, e), transform(J, e), *args, mat_inv4(e))
    assert lam == expected[0] and S == transform(expected[1], e)
    assert values == list(expected[2:]) and all(x for row in S for x in row)
    assert point(g, mat_scale(F(-15, 16), g), NULL, F(-5, 8), F(-5, 8), mat_inv4(e)) == (
        F(15, 16), NULL, F(15, 16), F(-105, 16), 0, 0)

    # Pointwise cancellations only. With J=0 and ric = S-lambda*g,
    # choose lambda=3 and b0=b15=-2 so R_* and b_- vanish.
    for suu in (7, -3):
        S = diag(suu, 0)
        S[1][1] = F(suu)
        lam, residual, energy, B, scale, relative = point(ETA, mat_add(S, ETA, -3), NULL, -2, -2)
        assert lam == 3 and residual == S != NULL and scale == relative == 0
        assert (energy, B) == ((10, 0) if suu == 7 else (0, -30))
    # Even both zero readings leave an off-diagonal error if S is unchecked.
    shear = diag(0, 0)
    shear[0][1] = shear[1][0] = F(1)
    assert point(ETA, shear, NULL, 0, 0) == (0, shear, 0, 0, 0, 0)
    assert point(ETA, NULL, NULL, 1, -1)[-2:] == (0, 2)
    assert point(ETA, NULL, NULL, 1, 1)[-2:] == (6, 0)


def check_curves():
    # Divide the local derivative identity by exp(-2*Sigma)>0. Compute
    # lambda' from the two individual scalar terms before changing variables.
    for lam, b0, b15, p0, p15, div_s in product(map(F, (-1, 0, 1)), repeat=6):
        ds, dd = p0 + p15, p0 - p15
        dlam = -div_s - 3*(b0*p0 + b15*p15)
        scale = 4*lam + 3*(b0+b15)
        assert dlam - 2*lam*ds == -div_s - scale*ds/2 - 3*(b0-b15)*dd/2

    # Smooth real-line examples with exp(2*Sigma) = 1+t^2, including
    # a zero gradient at the calibration point. The sign of C is free.
    for C in (F(-15, 16), F(0), F(15, 16)):
        for t in map(F, (-2, -1, 0, 1, 2)):
            factor = 1+t*t
            ds = t/factor
            lam, b = C*factor, -F(2, 3)*C*factor
            assert 2*C*t == -3*b*ds and lam/factor == C
            data = point(ETA, mat_scale(-lam, ETA), NULL, b, b)
            assert data == (lam, NULL, lam, -7*lam, 0, 0)
            assert (C == 0) == (lam == b == 0)
            # A null vector cannot replace the unit timelike vector.
            E = mat_scale(lam, ETA)
            assert E[0][0] + E[1][1] == 0
            if C:
                assert E[0][0] != 0
    # Without the contracted equation, lambda(t)=t, Sigma(t)=0 has
    # zero at 0 and nonzero at 1 despite the two reduced scalar checks.
    for t in (F(0), F(1)):
        b = -2*t/3
        assert 4*t+3*(b+b) == 0 and 1 != -3*b*0
        assert point(ETA, mat_scale(-t, ETA), NULL, b, b)[2] == t


def check_expanding_branch():
    # §07.57 and §08.52 on t>0. Work in the orthonormal frame for the
    # spatially flat a=t^(3/4), Phi_0=Phi_15=-log(t)/2.
    for t in (F(1, 2), F(1), F(3, 2), F(2)):
        H, dH = F(3, 4)/t, -F(3, 4)/t**2
        velocity, acceleration = -F(1, 2)/t, F(1, 2)/t**2
        ric = diag(-3*(dH + H**2), dH + 3*H**2)
        J = diag(2*velocity**2, 0)
        b = acceleration + 3*H*velocity
        lam, S, energy, B, scale, relative = point(ETA, ric, J, b, b)
        assert S == NULL and scale == relative == 0
        assert energy == 3*H**2 - 3*J[0][0]/2 == lam > 0
        assert t**2*lam == F(15, 16) and t**2*b == -F(5, 8)
        assert -F(15, 8)/t**3 == -6*b*velocity
        assert t**2*B == -F(105, 16)
        if t == 1:
            assert 3*H**2 == F(27, 16) and 3*J[0][0]/2 == F(12, 16)
            # Signed limiting variations of W at the identity coframe and
            # unit scales. The price divided by the fixed gain reverses sign.
            # Compare the limits to the bands, without simulating receipts.
            spatial = -2*dH - 3*H**2 - 3*J[0][0]/2
            responses = {}
            for side in (-1, 1):
                temporal = -energy*(2*side)/2
                diagonal = -spatial*(-2*side)/2
                scalar = 3*b*side
                assert B == 7*side*temporal == F(7, 2)*side*scalar
                responses[side] = (temporal, diagonal, scalar)
                for value, expected, count in ((temporal, F(15, 16), 26),
                                               (diagonal, F(15, 16), 26),
                                               (scalar, F(15, 8), 53)):
                    assert -side*value == expected > F(9, 128)
                    step = F(9, 256)
                    assert count*step < abs(value) <= (count+1)*step
            assert set(responses) == {-1, 1}
            assert responses[-1] == tuple(-x for x in responses[1])


def check_bridge_examples():
    # The zero descent theorem assumes zero on the cover. Agreement
    # also permits a nonzero function. Non-surjectivity loses uniqueness.
    for projection in ((0, 0, 1), (0, 0, 0)):
        for values in product((0, 1), repeat=3):
            lifts = [f for f in product((0, 1), repeat=2)
                     if tuple(f[i] for i in projection) == values]
            agrees = all(values[i] == values[j] for i, j in product(range(3), repeat=2)
                         if projection[i] == projection[j])
            assert agrees == bool(lifts)
            if agrees:
                assert len(lifts) == (1 if 1 in projection else 2)
                if 1 in projection:
                    assert any(lifts[0]) == any(values)
    assert [s for s in range(2, 8) if s*(s-1)//2 <= 1] == [2]
    assert math.comb(2, 2) == 1 and 2**2 == 4
    report = ((1, 0, 0, 0),)
    assert len(set(report)) == 1 and any(report[0])
    # All one-site encoders collide on three inputs with only two outputs.
    assert all(len(set(enc)) < 3 for enc in product((0, 1), repeat=3))
    for n in range(4):
        paired = {tuple((x == 1, x == 2) for x in state) for state in product(range(3), repeat=n)}
        assert len(paired) == 3**n
        # Independent 42-vector family at gain one, without identifying
        # its coordinates with the matrix residual of the curve.
        assert not rejected(answers((F(1, n+1),)*42, n))
        for c in (F(1, 8), F(1)):
            pull, paid = stage(ZERO, ZERO, 1, c)
            assert 2*abs(paid-pull) == 2*c > c


def check_missing_energy_bianchi_reduction() -> None:
    # Original numerical profile, separate from the logarithmic example.
    C = 15.0 / 16.0
    dt = 1e-6

    def sigma(x):
        return 0.4 * math.sin(x) + 0.1 * x

    def dsigma(x):
        return 0.4 * math.cos(x) + 0.1

    def lam(x):
        return C * math.exp(2.0 * sigma(x))

    def b0(x):
        return -(2.0 / 3.0) * lam(x)

    def b15(x):
        return -(2.0 / 3.0) * lam(x)

    for t in [-1.5, -0.3, 0.0, 0.7, 2.1]:
        R_star = 4.0 * lam(t) + 3.0 * (b0(t) + b15(t))
        b_minus = b0(t) - b15(t)
        assert abs(R_star) < 1e-14
        assert abs(b_minus) < 1e-14
        assert abs(b15(t) + (5.0 / 8.0) * math.exp(2.0 * sigma(t))) < 1e-14

        # Contracted Bianchi ODE: lam'(t) = -(3/2)(b0+b15) Sigma'(t) = 2 lam(t) Sigma'(t)
        dlam_num = (lam(t + dt) - lam(t - dt)) / (2.0 * dt)
        dlam_ode = -1.5 * (b0(t) + b15(t)) * dsigma(t)
        assert abs(dlam_num - dlam_ode) < 1e-9

        # Integrating factor invariant: exp(-2 Sigma(t)) * lam(t) == C
        inv_val = math.exp(-2.0 * sigma(t)) * lam(t)
        assert abs(inv_val - C) < 1e-14

    # C = 15/16 extra expanding branch negative control at Sigma(t0) = 0
    lam0 = 15.0 / 16.0
    b0_0 = -5.0 / 8.0
    b15_0 = -5.0 / 8.0
    assert abs(4.0 * lam0 + 3.0 * (b0_0 + b15_0)) < 1e-15
    assert abs(b0_0 - b15_0) < 1e-15
    B_reading = 3.0 * 0.0 - 7.0 * lam0
    assert abs(B_reading - (-105.0 / 16.0)) < 1e-15

    # Pointwise bounds on one entry and both scalar residuals.
    # |E_ij| <= eS + eL * |g_ij| and |b0| + |b15| <= (1/3)(eR + 4 eL) + eM
    eS, eL, eR, eM = 0.02, 0.03, 0.05, 0.01
    g_ij = -1.25
    S_ij = 0.015
    lam_p = -0.025
    E_ij = S_ij + lam_p * g_ij
    assert abs(E_ij) <= eS + eL * abs(g_ij) + 1e-15

    # Construct b0, b15 with |4 lam + 3(b0+b15)| <= eR and |b0 - b15| <= eM
    R_p = 0.04
    b_minus_p = -0.008
    b_plus_p = (R_p - 4.0 * lam_p) / 3.0
    b0_p = 0.5 * (b_plus_p + b_minus_p)
    b15_p = 0.5 * (b_plus_p - b_minus_p)
    assert abs(4.0 * lam_p + 3.0 * (b0_p + b15_p)) <= eR + 1e-15
    assert abs(b0_p - b15_p) <= eM + 1e-15
    assert abs(b0_p) + abs(b15_p) <= (1.0 / 3.0) * (eR + 4.0 * eL) + eM + 1e-15


def log_slope(s, u, lo, hi):
    assert 0 < u < s
    return ((s-u)*lo + (s+u)*hi)/2


def check_scalar_steps():
    for s, u in ((F(3, 2), F(1, 8)), (F(1), F(1, 2**60)),
                 (F(1), 1-F(1, 2**60))):
        for a, b in product((F(0), F(3, 7), F(-2**90)), repeat=2):
            def work(t):
                return 19 + a*t + b/t
            lo = (work(s) - work(s-u))/u
            hi = (work(s+u) - work(s))/u
            expected = a*s - b/s
            assert log_slope(s, u, lo, hi) == expected
            assert abs(expected) <= s*max(abs(hi), abs(lo))
            assert ((hi+lo)*s/2 == expected) == (b == 0)
            assert (log_slope(s, u, hi, lo) == expected) == (b == 0)
        # With unrestricted coefficients the upper side alone can vanish.
        b = s*(s+u)/u
        assert 1/u - b/(s*(s+u)) == 0 and s/u-b/s == -1


def square_flux(rho, q, grad):
    """Apply the four directed translation steps at e = I and K = 0."""
    result = F(0)
    for r, t, s, u in product(range(4), range(4), (-1, 1), (-1, 1)):
        if r == t:
            continue
        delta = [F(0)]*4
        position = F(0)
        for axis, sign, left, right in ((r, s, 1, rho), (t, u, rho, 1),
                                        (r, -s, 1, rho), (t, -u, rho, 1)):
            target = position + sign*grad[axis]
            delta[axis] += sign*(left*position + right*target)/2
            position = target
        assert position == 0
        result += s*u*(delta[r]*q[t] - delta[t]*q[r])/32
    return result


def check_square_flux():
    for q, grad in product(IDENTITY, repeat=2):
        unit = -F(3, 4)*sum(x*y for x, y in zip(q, grad))
        assert square_flux(F(1), q, grad) == unit
        even = square_flux(F(2), q, grad)
        odd = square_flux(F(1, 2), [-2*x for x in q], grad)
        assert even == F(3, 2)*unit and even + odd == 0
        # The mean of the amplitudes gives the wrong functional on the diagonal.
        assert (square_flux(F(1), [-F(x, 2) for x in q], grad) != 0) == (q == grad)


def check_scalar_window(clock, n, readings, cap):
    """Compare the issued rows with the unrounded loops of the same preparation."""
    import sys
    data = {}

    def capture(frame, event, result):
        if event == "return" and frame.f_code is clock.paper.stencil.__code__ and result is not None:
            for key in ("local_term", "node", "by_input"):
                data[key] = frame.f_locals[key]

    previous = sys.getprofile()
    try:
        sys.setprofile(capture)
        clock.paper.stencil("extra", n)
    finally:
        sys.setprofile(previous)
    m, t = n**6, n**12  # normalization of the archival smooth evaluator
    node = data["node"](clock.ORIGIN)
    issued = clock.issued_base("extra", n)(clock.ORIGIN)
    assert node == issued[:16] + issued[64:]
    for j in (16, 17):
        scale, u = F(node[j], m), F(1, m)
        assert scale == 1
        loops = data["by_input"][j]
        assert len(loops) == 192

        def work(k):
            return F(n*n, 32*m**3*t)*sum(data["local_term"](i, j, k, smooth=True) for i in loops)

        center = work(0)
        lo, hi = (center-work(-1))/u, (work(1)-center)/u
        # Independent algebraic reference from the factors 2 and 1/2.
        # These are offline evaluations, not additional allowed trials.
        target = (work(m)-work(-(m//2)))/F(3, 2)
        assert log_slope(scale, u, lo, hi) == target
        assert (lo+hi)*scale/2 != target
        rounded = log_slope(scale, u, *readings[j])
        error = max(abs(x-y) for x, y in zip(readings[j], (lo, hi)))
        assert 0 < abs(target-rounded) <= scale*error
        assert abs(target) > scale*(cap+error)
        print(f"n={n} scalar={j} unrounded={float(target):.12g} "
              f"rounding={float(error):.6g} lower_margin={float(abs(target)-scale*(cap+error)):.8g}")


def check_paired_mark():
    """Construct the response lists before reading the last interior rank."""
    for total in range(2, 13):
        for a, b in product(range(total+1), repeat=2):
            common = [True]*min(a, b) + [False]*(total-max(a, b))
            lists = [common + [value]*abs(a-b) for value in (a > b, b > a)]
            assert [sum(row) for row in lists] == [a, b]
            for g in range(1, total):
                j = total - g - 1
                for v, row in enumerate(lists):
                    assert row[j] == (j < min(a, b) or total <= j + (a, b)[v] - min(a, b))
                bits = set()
                for m in (0, 1):
                    v = 1-m
                    read = m ^ lists[0][j] ^ lists[v][j]
                    assert read ^ lists[0][j] ^ lists[v][j] == m
                    bits.add(read)
                assert (len(bits) == 2) == (abs(a-b) <= g)
                if len(bits) == 1:
                    assert bits == {1}


def check_frame_response():
    # Compare signed determinant increments with an independent inverse.
    frames = [IDENTITY, ETA, [[2, -1, 0, 0], [1, 3, 4, 0], [0, 1, -2, 0],
                              [F(3, 5), 1, 0, F(-4, 3)]]]
    for e in frames:
        det = mat_det4(e)
        assert det
        cofactor = mat_scale(det, mat_transpose(mat_inv4(e)))
        for a in (F(0), F(-2, 7), F(15, 16)):
            response = mat_scale(-a, cofactor)
            assert mat_det4(response) == a**4 * det**3
            for i, j, h in product(range(4), range(4), (F(1, 8), F(-1, 8),
                                                         F(1, 2**80), F(-1, 2**80))):
                f = [list(row) for row in e]
                f[i][j] += h
                assert -a * (mat_det4(f) - det) / h == response[i][j]
        # Two unknown perturbations of rank two can hide a scalar difference.
        u = [[-x if j < 2 else 0 for j, x in enumerate(row)] for row in cofactor]
        v = [[x if j >= 2 else 0 for j, x in enumerate(row)] for row in cofactor]
        assert mat_add(cofactor, u) == v
        assert mat_det4(u) == mat_det4(v) == 0
        assert mat_det4(mat_add(v, u, -1)) != 0

    # Complement of the projection onto the constant vector.
    lam = F(15, 16)
    bias = mat_scale(lam, [[int(i == j)-F(1, 4) for j in range(4)] for i in range(4)])
    assert mat_det4(bias) == 0 and all(sum(row) == 0 for row in bias)
    data = mat_add(mat_scale(-lam, IDENTITY), bias)
    assert all(x == -lam/4 for row in data for x in row)
    for j in range(2, 8):
        n = 4**j
        T = n**12 * 2**j
        step = F(73728*(n//16)**4*n**8, T)
        assert step == F(9, 8*2**j)
        assert (step < lam/4) == (n >= 64)
    # Either oriented coframe test permits the boundary. With one more
    # unmatched pair the crossed old answers collide.
    for g in (1, 2, 2**55+1):
        total, a, b = 16*g, 9*g, 8*g
        rank = total - g - 1
        assert rank + a - b < total <= rank + a - b + 1
        measured = F(9, 64) * F(b-a, g)
        err = abs(measured - data[0][0])
        assert err == F(3, 32)
        assert 4 * (abs(measured) + err - F(1, 2**80)) < lam
    # A full-rank uncalibrated term can hide every entry of a nonzero response.
    assert mat_add(mat_scale(lam, IDENTITY), mat_scale(-lam, IDENTITY)) == NULL
    assert mat_det4(mat_scale(lam, IDENTITY)) != 0


def distance_to_singular(y):
    """Smallest entrywise change that makes this nonsingular 4x4 matrix singular."""
    inverse = mat_inv4(y)
    assert mat_mul(y, inverse) == IDENTITY == mat_mul(inverse, y)
    # Maximize ||inverse s||_1 on the cube. It suffices to check its vertices.
    def candidate(s):
        x = tuple(sum(a*b for a, b in zip(row, s)) for row in inverse)
        return sum(map(abs, x)), s, x

    norm, s, x = max(candidate(s) for s in product((-1, 1), repeat=4))
    delta = 1 / norm
    # The opposite bound uses an explicit matrix. It sends x to zero.
    error = [[a * (1 if b >= 0 else -1) * delta for b in x] for a in s]
    mask = mat_add(error, y, -1)
    assert any(x) and all(sum(a*b for a, b in zip(row, x)) == 0 for row in mask)
    assert mat_det4(mask) == 0
    assert max(abs(v) for row in mat_add(y, mask) for v in row) == delta
    return delta


def check_paired_window():
    """Additional replay of the actual signed integer table from Book 03."""
    import sys
    sys.path.insert(0, str(CONDENSED.parents[2] / "05_EXPERIMENTS/CausalIntervals"))
    import check_price as clock

    clock.paper.mp.dps = 70
    assert clock.SIGNS == (1, 1, 1, -1, -1, -1)
    markers = clock.clock.literal_retention()
    for n in (16, 64, 256):
        t = n**12 * math.isqrt(n)
        cap = F(73728*(n//16)**4*n**8, t)
        raw = list(clock.signed(markers, clock.issued_base("extra", n), n, t))
        assert len(raw) == 74 and all(len(pair) == 2 for pair in raw)
        check_scalar_window(clock, n, raw, cap)
        for side in (0, 1):
            values = [F(row[side]) for row in raw]
            failed = {j for j, x in enumerate(values) if clock.last_interior(n, t, x)}
            assert failed == {0, 5, 10, 15, 16, 17}
            assert failed == {j for j, x in enumerate(values) if abs(x) > cap}
            # Only the first 16 coordinates enter the rank question.
            y = [values[4*i:4*i+4] for i in range(4)]
            error = max(abs(y[i][j] + F(15, 16)*(i == j)) for i, j in product(range(4), repeat=2))
            radius = distance_to_singular(y)
            assert abs(radius - F(15, 64)) <= error < F(1, n*n)
            assert (radius > cap) == (n >= 64)
            if n == 64:
                assert error < F(1, 50000)
                assert F(3, 32) < radius - cap < F(93754, 10**6)
            print(f"n={n} side={('-', '+')[side]} failed={sorted(failed)} "
                  f"max_error={float(error):.10g} radius={float(radius):.12g} "
                  f"tolerance={cap} margin={float(radius-cap):.12g}")


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired-window", action="store_true",
                        help="also replay the signed integer inputs of Book 03")
    args = parser.parse_args()
    check_paired_mark()
    check_scalar_steps()
    check_square_flux()
    assert distance_to_singular(mat_scale(F(-15, 16), IDENTITY)) == F(15, 64)
    if args.paired_window:
        check_paired_window()
    check_frame_response()
    check_lean_sources()
    check_missing_energy_bianchi_reduction()
    check_matrices()
    check_curves()
    check_expanding_branch()
    check_bridge_examples()
    print("PASS Track 36 finite residual, integrating-factor and conditional bridge checks.")


if __name__ == "__main__":
    main()
