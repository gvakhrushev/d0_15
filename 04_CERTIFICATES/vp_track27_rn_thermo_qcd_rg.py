#!/usr/bin/env python3
"""Track 27. Finite checks of charged roots and assigned running laws.

Research draft. The radial formulas assume zero cosmological constant.
An absent positive root alone gives no global causal conclusion. The two
beta polynomials and the one-loop trajectory are inputs to separate checks.
"""

from fractions import Fraction as F
import math

if not __debug__:
    raise SystemExit("Track 27 needs assertions enabled. Run without -O.")

from golden_arithmetic import add, mul, positive, scale
from vp_track23_einstein_maxwell_spectral_a4 import check_source
from vp_track26_rnds_higgs_rg import charged_profile


def check_sources() -> None:
    check_source("RNdSThermodynamicsExtremal.lean", (
        "rn_radial_roots_iff", "rn_radii_order_iff", "rn_uncharged_radii",
        "rn_horizons_exact", "rnTemp_eq", "rn_smarr_exact", "rn_smarr_of_le",
        "rn_extremal_double_root", "rn_smarr_without_charge_iff",
        "rn_first_law_dM_exact", "rn_first_law_dQ_exact", "rn_extremal_zero_temp",
        "rn_naked_singularity_no_horizon", "rn_smarr_missing_charge_term_fails",
    ))
    check_source("TwoLoopSMBetaInvariants.lean", (
        "top_yukawa_pendleton_ross_exact", "top_yukawa_beta_sign_dichotomy",
        "qcd_asymptotic_freedom_ode_exact", "qcd_asymptotic_freedom_pos",
        "qcd_asymptotic_freedom_tendsto_zero", "sm_qcd_no_banks_zaks_fp",
        "top_yukawa_ratio_deriv_pos_at_beta_zero", "wrong_sign_b3_gives_landau_pole",
    ))


def check_rational_roots() -> None:
    # Compute pi*T from the slope and differentiate A(M,Q,r)=0 implicitly.
    for M, Q, delta in (
        (F(1), F(0), F(1)), (F(1), F(3, 5), F(4, 5)),
        (F(5, 2), F(3, 2), F(2)), (F(5, 2), F(-3, 2), F(2)),
    ):
        assert M > 0 and delta**2 == M**2 - Q**2 > 0 and delta > 0
        lo, hi = M - delta, M + delta
        assert 0 <= lo < hi and lo + hi == 2*M and lo*hi == Q**2
        assert (lo == 0) == (Q == 0)
        if lo:
            inner, inner_slope, _ = charged_profile(M, Q, F(0), lo)
            assert inner == 0 and inner_slope < 0
        else:
            # Zero is a root of the cleared polynomial outside the domain of A.
            try:
                charged_profile(M, Q, F(0), lo)
            except ValueError as exc:
                assert str(exc) == "zero radius"
            else:
                raise AssertionError("accepted zero radius")
        outer, slope, _ = charged_profile(M, Q, F(0), hi)
        assert outer == 0 and slope > 0
        pi_temp = abs(slope)/4
        assert pi_temp == delta/(2*hi**2)
        potential = Q/hi
        heat = 2*pi_temp*hi**2
        assert heat + potential*Q == M
        assert (heat != M) == (Q != 0)
        dr_dM = (2/hi)/slope
        dr_dQ = -(2*Q/hi**2)/slope
        assert dr_dM == 1 + M/delta and dr_dQ == -Q/delta
        assert pi_temp*2*hi*dr_dM == 1
        assert pi_temp*2*hi*dr_dQ + potential == 0

    # The discriminant alone does not ensure a positive outer root.
    M, Q, delta = F(-1), F(3, 5), F(4, 5)
    assert delta**2 == M**2 - Q**2 > 0 and M + delta < 0

    # At equality the root is double and division by its slope would fail.
    M = F(2)
    for Q in (M, -M):
        A, dA, ddA = charged_profile(M, Q, F(0), M)
        assert A == dA == 0 and ddA == 2/M**2 > 0
        # The charge term alone supplies the mass at the double root.
        assert 2*(abs(dA)/4)*M**2 + (Q/M)*Q == M
    for M in (F(1), F(-1)):
        Q = F(3, 2)
        for r in map(F, ("0.05", "0.2", "1", "2", "10")):
            A = charged_profile(M, Q, F(0), r)[0]
            assert r**2*A == (r - M)**2 + (Q**2 - M**2) > 0


def check_surd_roots() -> None:
    # The fourth original case has M=3, Q=-2 and delta=sqrt(5)=2*phi-1.
    # Work in Q(phi) and use r_- r_+ = Q² to invert r_+.
    M, Q = F(3), F(-2)
    delta = (F(-1), F(2))
    assert positive(delta) and mul(delta, delta) == (M**2 - Q**2, 0)
    hi, lo = add((M, 0), delta), add((M, 0), scale(-1, delta))
    assert positive(lo) and add(hi, lo) == (2*M, 0) and mul(hi, lo) == (Q**2, 0)
    for r in (lo, hi):
        assert add(mul(r, r), (Q**2, 0)) == scale(2*M, r)
    inv = scale(1/Q**2, lo)
    inv2 = mul(inv, inv)
    slope = add(scale(2*M, inv2), scale(-2*Q**2, mul(inv2, inv)))
    assert positive(slope) and slope == scale(2, mul(delta, inv2))
    pi_temp = scale(F(1, 4), slope)
    heat = scale(2, mul(pi_temp, mul(hi, hi)))
    potential = scale(Q, inv)
    assert heat != (M, 0) and add(heat, scale(Q, potential)) == (M, 0)
    inv_delta = scale(F(1, 5), delta)
    prefactor = scale(2, mul(pi_temp, hi))
    assert mul(prefactor, add((1, 0), scale(M, inv_delta))) == (1, 0)
    assert mul(prefactor, scale(-Q, inv_delta)) == scale(-1, potential)


def check_rn_thermodynamics() -> None:
    for M, Q in [(1.0, 0.0), (1.0, 0.6), (2.5, 1.5), (3.0, -2.0)]:
        assert M > 0 and Q * Q < M * M
        delta = math.sqrt(M * M - Q * Q)
        r_plus = M + delta
        r_minus = M - delta
        assert abs(r_minus + r_plus - 2.0 * M) < 1e-12
        assert abs(r_minus * r_plus - Q * Q) < 1e-12

        f_plus = 1.0 - 2.0 * M / r_plus + Q * Q / (r_plus * r_plus)
        assert abs(f_plus) < 1e-12

        S = math.pi * r_plus * r_plus
        T = delta / (2.0 * math.pi * r_plus * r_plus)
        Phi = Q / r_plus

        # Numerical check of 2 T S + Phi Q = M
        assert abs(2.0 * T * S + Phi * Q - M) < 1e-12

        # Negative control: missing charge term breaks Smarr when Q != 0
        if Q != 0.0:
            assert abs(2.0 * T * S - M) > 1e-6

        # First Law finite-difference check: dM = T dS + Phi dQ
        eps = 1e-7
        rp_dM = (M + eps) + math.sqrt((M + eps) ** 2 - Q * Q)
        rm_dM = (M - eps) + math.sqrt((M - eps) ** 2 - Q * Q)
        dS_dM = math.pi * (rp_dM**2 - rm_dM**2) / (2.0 * eps)
        assert abs(T * dS_dM - 1.0) < 1e-8

        rp_dQ = M + math.sqrt(M * M - (Q + eps) ** 2)
        rm_dQ = M + math.sqrt(M * M - (Q - eps) ** 2)
        dS_dQ = math.pi * (rp_dQ**2 - rm_dQ**2) / (2.0 * eps)
        assert abs(T * dS_dQ + Phi) < 1e-8

    # Extremal limit Q = M
    M = 2.0
    f_ext = 1.0 - 2.0 * M / M + M * M / (M * M)
    fp_ext = 2.0 * M / (M * M) - 2.0 * M * M / (M**3)
    assert abs(f_ext) < 1e-15 and abs(fp_ext) < 1e-15

    # Samples of the radial expression above the charge threshold.
    M, Q = 1.0, 1.5
    assert Q * Q > M * M
    for r in (0.05, 0.2, 1.0, 2.0, 10.0):
        assert 1.0 - 2.0 * M / r + Q * Q / (r * r) > 0.0


def check_scaled_running() -> None:
    # Scale derivatives by 16*pi². Zero Yukawa slope alone need not preserve
    # the coupling ratio when the independently prescribed QCD slope is used.
    for g in map(F, ("0.8", "1.2", "1.5")):
        for factor in map(F, ("-1", "-0.9", "0", "0.9", "1", "1.1")):
            y = factor*F(4, 3)*g
            dy = y*(F(9, 2)*y**2 - 8*g**2)
            assert (dy == 0) == (y == 0 or 9*y**2 == 16*g**2)
            if y > 0:
                assert (dy < 0) == (9*y**2 < 16*g**2)
            if y < 0 and 9*y**2 < 16*g**2:
                assert dy > 0
            if y != 0 and dy == 0:
                dg2 = -14*g**4
                ratio_deriv = (2*y*dy*g**2 - y**2*dg2)/g**4
                assert ratio_deriv == 14*y**2 > 0

    # In u=t/(8*pi²) the reciprocal of X=g3² is affine with slope 7.
    initial = F(7, 5)
    pole = 1/(7*initial)
    assert 1 - 7*initial*pole == 0
    assert 1 + 7*initial*pole == 2
    previous = initial
    for u in (F(0), F(1, 10), F(1), F(100)):
        denom = 1 + 7*initial*u
        value = initial/denom
        assert 1/value == 1/initial + 7*u
        assert -7*initial**2/denom**2 == -7*value**2
        assert value > 0
        if u:
            assert value < previous and value < 1/(7*u)
        previous = value
    # Positivity extends to some negative times, up to the denominator zero.
    assert 1 + 7*initial*(-pole/2) > 0
    assert 1 + 7*initial*(-pole) == 0
    assert 1 + 7*initial*(-2*pole) < 0

    # For g3=4*pi*x, the two-loop polynomial divided by 4*pi is rational.
    for x in map(F, ("-1", "0", "0.1", "0.5", "1", "2", "5")):
        beta = -7*x**3 - 26*x**5
        assert beta == -x**3*(7 + 26*x**2)
        assert (beta < 0) == (x > 0) and (beta == 0) == (x == 0)


def check_top_qcd_rg() -> None:
    def beta_yt(yt: float, g3: float) -> float:
        return (yt / (16.0 * math.pi * math.pi)) * (4.5 * yt * yt - 8.0 * g3 * g3)

    for g3 in (0.8, 1.2, 1.5):
        yt_pr = (4.0 / 3.0) * g3
        assert abs(beta_yt(yt_pr, g3)) < 1e-14
        assert beta_yt(yt_pr * 0.9, g3) < 0.0
        assert beta_yt(yt_pr * 1.1, g3) > 0.0

    # Pure-QCD asymptotic freedom ODE check
    g3sq0 = 1.4
    c = 7.0 * g3sq0 / (8.0 * math.pi * math.pi)

    def g3sq_run(t):
        return g3sq0 / (1.0 + c * t)

    t = 10.0
    eps = 1e-7
    fd = (g3sq_run(t + eps) - g3sq_run(t - eps)) / (2.0 * eps)
    rhs = -(7.0 / (8.0 * math.pi * math.pi)) * g3sq_run(t) ** 2
    assert abs(fd - rhs) < 1e-9
    assert g3sq_run(1000.0) > 0.0 and g3sq_run(1000.0) < g3sq_run(10.0)

    # Original positive samples for the assigned two-loop polynomial.
    for g3 in (0.1, 0.5, 1.0, 2.0, 5.0):
        b2 = (
            -7.0 * (g3**3) / (16.0 * math.pi * math.pi)
            - 26.0 * (g3**5) / ((16.0 * math.pi * math.pi) ** 2)
        )
        assert b2 < 0.0

    # Reversing the sign places the denominator zero at positive time.
    t_star = 8.0 * math.pi * math.pi / (7.0 * g3sq0)
    assert abs(1.0 - c * t_star) < 1e-14


def main() -> int:
    check_sources()
    check_rational_roots()
    check_surd_roots()
    check_rn_thermodynamics()
    check_scaled_running()
    check_top_qcd_rg()
    print("PASS Track 27 finite checks of charged roots, entropy derivatives and running laws.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
