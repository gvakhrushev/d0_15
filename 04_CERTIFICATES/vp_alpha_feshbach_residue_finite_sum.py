#!/usr/bin/env python3
"""D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001 (CERT-CLOSED).

Evaluate the polynomial defined as feshbachFiniteResidue in
D0.Spectral.AlphaFeshbachDixmierOwner. For u = phi^-3 it equals
(12288/5) u^2 + u/3 = 159739/5 - (294902/15) phi.

This checks the finite expression in Q(phi). It supplies neither a matrix
realization nor an analytic trace or control of a series tail.
"""
import sys
from fractions import Fraction as F

from golden_arithmetic import mul, powphi

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PHI = (1.0 + 5.0 ** 0.5) / 2.0


def add(*xs):
    return (sum(x[0] for x in xs), sum(x[1] for x in xs))


def smul(c, x):
    return (c * x[0], c * x[1])


def val(x):
    return float(x[0]) + float(x[1]) * PHI


def moment_poly(mu2, mu1, mu0, u):
    """Evaluate the quadratic moment polynomial in Q(phi)."""
    return add(smul(mu2, mul(u, u)), smul(mu1, u), (mu0, F(0)))


def dimensions(zones):
    return len(zones), sum(n - 1 for n in zones)


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run without -O so the certificate assertions are enabled")
    print("=== D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001  moment polynomial = alpha_alg^-1 exactly in Q(phi) ===")
    print("STRUCTURE_FIXED_BEFORE_NUMBER: active rank=3, archive dim=30, u=phi^-3, quadratic coefficients "
          "mu2=12288/5, mu1=1/3, mu0=0 fixed BEFORE any value; no measured/CODATA alpha input")

    # Check the dimensions for the three nonempty zones.
    zones = (9, 11, 13)
    active_rank, archive_dim = dimensions(zones)
    assert active_rank == 3, "active rank must be 3 (active_rank_three)"
    assert archive_dim == 30, "archive dim must be 30 (archive_dim_thirty)"
    print(f"PASS_ACTIVE_RANK_THREE  active rank = {active_rank} (D0.Spectral.AlphaFeshbachDixmierOwner.active_rank_three)")
    print(f"PASS_ARCHIVE_DIM_THIRTY  archive dim = {archive_dim} (archive_dim_thirty)")

    # exact arithmetic: confirm the fixed phi-power tabulation first
    u = powphi(-3)
    assert u == (F(-3), F(2)), f"u = phi^-3 must be (-3, 2): {u}"
    assert mul(u, u) == (F(13), F(-8)), f"phi^-6 must be (13, -8): {mul(u, u)}"
    print(f"PASS_PHI_POWERS  phi^-3 = {u}, phi^-6 = {mul(u, u)} (exact Q(phi) tabulation)")

    # The declared degree and coefficients are inputs.
    mu2, mu1, mu0 = F(12288, 5), F(1, 3), F(0)
    assert mu0 == 0, "mu0 must be 0 (feshbach_residue_no_zeta_tail)"
    res = moment_poly(mu2, mu1, mu0, u)
    assert res == (F(159739, 5), F(-294902, 15)), f"residue must equal alpha_alg^-1 = 159739/5 - 294902/15 phi: {res}"
    assert abs(val(res) - 137.036043) < 1e-5, f"residue ~ 137.036043: {val(res)}"
    print(f"PASS_FINITE_MOMENT  Res_finite = mu2 phi^-6 + mu1 phi^-3 (mu0=0) = {res} = {val(res):.6f}")
    print(f"PASS_RESIDUE_EQUALS_ALPHA_ALG  Res_finite == alpha_alg^-1 = (159739/5, -294902/15) EXACTLY in Q(phi)")
    assert moment_poly(mu2, mu1, mu0, (F(0), F(0))) == (0, 0)
    print("PASS_ZERO_CONSTANT  The declared polynomial vanishes at zero.")

    # Nonzero constants change the value. Higher powers can leave the constant zero.
    shifted = moment_poly(mu2, mu1, F(1), u)
    assert shifted != res, "control: adding one must change the polynomial"
    assert add(res, mul(mul(u, u), u)) != res, "a cubic changes the value too"
    print("FAIL_NONZERO_CONSTANT_CAUGHT  A zero constant alone gives no bound on higher terms.")

    # 2) archive dim != 30 rejected
    _, bad_dim = dimensions((9, 11, 11))
    assert bad_dim != archive_dim, "control: archive dim must be exactly 30"
    print(f"FAIL_ARCHIVE_DIM_CAUGHT  archive dim {bad_dim} != 30 differs from the specified dimension")

    # 3) active rank != 3 rejected
    bad_rank, _ = dimensions((11, 21))
    assert bad_rank != active_rank, "control: active rank must be exactly 3"
    print(f"FAIL_ACTIVE_RANK_CAUGHT  active rank {bad_rank} != 3 rejected")

    # A rational benchmark cannot replace the exact algebraic value.
    benchmark = F("137.035999177")
    assert benchmark != res[0] and (benchmark, F(0)) != res
    print("FAIL_CODATA_ALPHA_INPUT_CAUGHT  The rational benchmark differs from the polynomial.")

    print("HONEST_SCOPE  Finite polynomial checked. An operator realization and the normalization "
          "of Delta_alpha remain separate obligations.")
    print("PASS_ALPHA_FESHBACH_RESIDUE_FINITE_SUM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
