#!/usr/bin/env python3
"""D0-DELTA-ALPHA-SEAM-CLOSED-001 - the gluing-anomaly seam invariant Delta_alpha (exact, bounded).

Delta_alpha := alpha_top^-1 - alpha_alg^-1 is the exact finite seam between two independently closed
D0 canonizations: alpha_top^-1 = 726 - 364 phi (topological channel count) and alpha_alg^-1 =
159739/5 - (294902/15) phi (algebraic/archive). It is NOT a fitted residual:
    Delta_alpha = -156109/5 + (289442/15) phi   (exact in Q(phi)),   |Delta_alpha| ~ 4.152e-4 < phi^-16 ~ 4.531e-4.
No measured alpha is used. The neutrino/mass reading P_sterile = Delta_alpha^2 stays a passport
(D0-NEUTRINO-MASS-PASSPORT-001), not CORE.

Lean proves the signed identity in D0.Spectral.DeltaAlphaExact.delta_alpha_exact.
The rational sign checks below also prove the strict bounds on its magnitude.
"""
import sys
from fractions import Fraction as F

from golden_arithmetic import positive, powphi

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PHI = (1.0 + 5.0 ** 0.5) / 2.0


def sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def val(x):
    return float(x[0]) + float(x[1]) * PHI


def main() -> int:
    print("=== D0-DELTA-ALPHA-SEAM-CLOSED-001  Delta_alpha = alpha_top^-1 - alpha_alg^-1 exact seam invariant ===")
    print("STRUCTURE_FIXED_BEFORE_NUMBER: alpha_top^-1=726-364phi (channel count) and alpha_alg^-1=159739/5-294902/15 phi "
          "(archive) are independently closed Q(phi) forms; the seam is their exact difference, no measured alpha")
    a_top = (F(726), F(-364))
    a_alg = (F(159739, 5), F(-294902, 15))
    d = sub(a_top, a_alg)
    assert d == (F(-156109, 5), F(289442, 15)), f"Delta_alpha must be -156109/5 + 289442/15 phi: {d}"
    assert d[1] != 0, "Delta_alpha phi-coefficient must be nonzero (=> irrational => != 0)"
    magnitude = sub(a_alg, a_top)
    assert positive(magnitude), "top - alg must be strictly negative"
    assert not positive(d), "do not replace the signed seam by its magnitude"
    bound = powphi(-16)
    assert positive(sub(bound, magnitude)), "the magnitude must be below phi^-16"
    phi_inv16 = val(bound)
    assert 0 < abs(val(d)) < phi_inv16, f"0 < |Delta_alpha| < phi^-16 must hold: {abs(val(d))} vs {phi_inv16}"
    print(f"PASS_SEAM_EXACT  Delta_alpha = {d} = {val(d):.3e}; nonzero (phi-coeff != 0); 0 < |Delta_alpha| < phi^-16={phi_inv16:.3e}")

    assert abs(abs(val(d)) - 3.71e-4) > 1e-5, "control: |Delta_alpha| is NOT the data residual ~3.71e-4 (must not be conflated)"
    print("FAIL_NOT_DATA_RESIDUAL  |Delta_alpha|~4.15e-4 != the data residual ~3.71e-4 (the seam is algebraic, not a data fit)")
    print("HONEST_CONSOLIDATION  Lean proves the signed identity. The exact sign and bounds are checked here. "
          "The physical residue extraction remains open (D0-DIXMIER-RESIDUE-OWNER-001).")
    print("PASS_DELTA_ALPHA_SEAM_CLOSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
