#!/usr/bin/env python3
"""Track 25. Finite tests of prescribed radial and scale formulas.

Research draft. Lean treats the general identities separately. The tests
use assigned metric components, normalizations and affine slopes.
"""

from fractions import Fraction as Q

if not __debug__:
    raise SystemExit("Track 25 needs assertions enabled. Run without -O.")

from vp_track23_einstein_maxwell_spectral_a4 import check_source


def check_sources() -> None:
    check_source("DeSitterBlackHoleHorizons.lean", (
        "kottler_einstein_lambda_eq_zero", "kottler_scalarCurv_eq_four_lambda",
        "kottler_kretschmann_exact", "kottler_strictly_curved",
        "kottler_asymptotically_dS", "kottler_kretschmann_tendsto",
        "nariai_extremal_double_root", "nariai_second_deriv_neg", "kottler_negative_of_supercritical",
        "schwarzschild_first_law_exact", "schwarzschild_smarr_exact",
        "kottler_nonzero_lambda_violates_vacuum", "super_nariai_no_static_region",
    ))
    check_source("SpectralActionRenormFlow.lean", (
        "spectral_action_scaling_hierarchy", "a4_sector_uv_invariant",
        "spectral_action_scaling_difference", "spectral_action_gut_couplings",
        "gut_weinberg_angle_exact", "nonunified_violates_weinberg_3_8",
        "oneloop_rg_invariant_exact", "sm_oneloop_rg_invariant",
        "sm_unification_ratio_exact", "sm_beta_diffs", "perturbed_beta_breaks_rg_invariant",
    ))


def profile(M: Q, lam: Q, r: Q) -> tuple[Q, Q, Q]:
    """A and its first two derivatives. The reciprocal needs a separate test."""
    if r == 0:
        raise ValueError("zero radius")
    return (1 - 2*M/r - lam*r**2/3,
            2*M/r**2 - 2*lam*r/3,
            -4*M/r**3 - 2*lam/3)


def check_kottler(M: Q, lam: Q, r: Q) -> None:
    A, dA, ddA = profile(M, lam, r)
    if not A:
        raise ValueError("singular reciprocal")
    B, dB = 1/A, -dA/A**2
    # Start with the three mixed Ricci entries used by Track 22.
    common = ddA/A - dA**2/(2*A**2) - dA*dB/(2*A*B)
    Rtt = -(common + 2*dA/(r*A))/(2*B)
    Rrr = -(common - 2*dB/(r*B))/(2*B)
    Rth = (1 - 1/B)/r**2 + (dB/B - dA/A)/(2*r*B)
    scalar = Rtt + Rrr + 2*Rth
    assert scalar == 4*lam
    Gtt, Grr, Gth = (v - scalar/2 for v in (Rtt, Rrr, Rth))
    assert Gtt == Grr == Gth == -lam
    assert (Gtt == 0) == (lam == 0)
    assert Gtt == (A - 1)/r**2 + dA/r
    assert Gth == ddA/2 + dA/r

    k1 = -common/(2*B)
    k2 = -dA/(2*r*A*B)
    k3 = dB/(2*r*B**2)
    k4 = (1 - 1/B)/r**2
    assert k1 == -ddA/2 and k2 == k3 == -dA/(2*r)
    curvature = 4*(k1**2 + 2*k2**2 + 2*k3**2 + k4**2)
    assert curvature == 48*M**2/r**6 + Q(8, 3)*lam**2
    assert (curvature > 0) == bool(M or lam)


def check_nariai_and_super_nariai() -> None:
    for M in (Q(1), Q(2), Q(3, 5)):
        critical, radius = 1/(9*M**2), 3*M
        A, dA, ddA = profile(M, critical, radius)
        assert A == dA == 0 and ddA == -2*critical < 0
        for offset in (Q(-1, 1000), Q(0), Q(1, 1000)):
            assert profile(M, critical*(1 + offset), radius)[0] == -offset/3
    # A is regular at the double root, but 1/A is not.
    for r, reason in ((Q(0), "zero radius"), (Q(3), "singular reciprocal")):
        try:
            check_kottler(Q(1), Q(1, 9), r)
        except ValueError as exc:
            assert str(exc) == reason
        else:
            raise AssertionError((r, reason))

    M, lam = Q(1), Q(1, 5)
    excess = 9*M**2*lam - 1
    assert excess > 0
    for r in map(Q, ("0.1", "0.5", "1", "2", "2.236", "3", "10", "100")):
        A = profile(M, lam, r)[0]
        assert 27*M**2*r*A == -(r - 3*M)**2*(r + 6*M) - excess*r**3 < 0
    # Changing the sign of the mass preserves the excess and can change the sign of A.
    assert profile(-M, lam, Q(1))[0] > 0


def check_schwarzschild_thermodynamics() -> None:
    # Work with S/pi and pi*T. The central difference is exact for this quadratic.
    def entropy_over_pi(m):
        return (2*m)**2

    for M in (Q(1, 2), Q(1), Q(5, 2), Q(7)):
        A, dA, _ = profile(M, Q(0), 2*M)
        assert A == 0
        kappa = abs(dA)/2
        assert kappa == 1/(4*M)
        h = M/7
        derivative = (entropy_over_pi(M + h) - entropy_over_pi(M - h))/(2*h)
        pi_temp = kappa/2
        assert derivative == 8*M
        assert pi_temp*derivative == 1
        assert 2*pi_temp*entropy_over_pi(M) == M


def check_spectral_action_and_rg() -> None:
    def cutoff(scale, c4, c2, c0):
        return c4*scale**4 + c2*scale**2 + c0

    # Each c includes its prescribed moment and heat coefficient.
    c4, c2, c0, lam = Q(3), Q(-5), Q(7), Q(3, 2)
    for s in (Q(1, 2), Q(1), Q(3)):
        value = cutoff(s*lam, c4, c2, c0)
        assert value - cutoff(lam, c4, c2, c0) == (
            (s**4 - 1)*c4*lam**4 + (s**2 - 1)*c2*lam**2)
        assert cutoff(s*lam, 0, 0, c0) == c0
        assert (value == cutoff(s*lam, c4, c2, s*c0)) == (s == 1)

    # Use f0/pi² to test the specified normalization exactly.
    for f in (Q(1), Q(2, 3)):
        g3sq, g2sq, gYsq = 12/f, 12/f, Q(3, 5)*12/f
        assert g3sq == g2sq == Q(5, 3)*gYsq > 0
        for y in (gYsq, Q(4, 5)*g2sq):
            assert (y/(y + g2sq) == Q(3, 8)) == (5*y == 3*g2sq)
        # The angle does not depend on the third coupling.
        assert 2*g3sq != g2sq and gYsq/(gYsq + g2sq) == Q(3, 8)

    # Here the first inverse coupling uses the normalized (5/3)*gY².
    b1, b2, b3 = slopes = (Q(41, 10), Q(-19, 6), Q(-7))
    assert (b1 - b2, b2 - b3) == (Q(109, 15), Q(23, 6))
    ratio = (b1 - b2)/(b2 - b3)
    assert ratio == Q(218, 115)

    def run(start, beta, step):
        return tuple(a + b*step for a, b in zip(start, beta))

    def invariant(beta, values):
        x, y, z = beta
        a, b, c = values
        return (y-z)*a + (z-x)*b + (x-y)*c

    common = (Q(25),)*3
    different = (Q(59), Q(29), Q(9))
    # step = t/(2*pi). Real affine samples can leave the positive region.
    for step in (Q(-1, 3), Q(0), Q(7, 3)):
        a, b, c = run(common, slopes, step)
        if step:
            assert b != c and (a - b)/(b - c) == ratio
        else:
            assert a == b == c
        moved = run(different, slopes, step)
        assert invariant(slopes, moved) == invariant(slopes, different) != 0
        assert moved[0] - moved[1] != ratio*(moved[1] - moved[2])
        if step == Q(7, 3):
            assert moved[2] == Q(-22, 3)

        for beta in (slopes, (b1, b2, b2)):
            for delta in (Q(0), Q(1, 10)):
                changed = (b1 + delta, *beta[1:])
                end = run(different, changed, step)
                diff = invariant(beta, end) - invariant(beta, different)
                assert diff == (beta[1] - beta[2])*delta*step
                assert (diff != 0) == bool(beta[1] != beta[2] and delta and step)
                assert invariant(changed, end) == invariant(changed, different)


def main() -> int:
    check_sources()
    for M, lam, r in (
        (Q(1), Q(1, 12), Q(3)), (Q(2), Q(-1, 5), Q(5)),
        (Q(3, 2), Q(0), Q(4)), (Q(0), Q(3, 4), Q(3)), (Q(0), Q(0), Q(1)),
    ):
        check_kottler(M, lam, r)
    check_nariai_and_super_nariai()
    check_schwarzschild_thermodynamics()
    check_spectral_action_and_rg()
    print("PASS Track 25 finite checks of the radial formulas, assigned scales and affine flow.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
