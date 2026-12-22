#!/usr/bin/env python3
"""D0-CVFT-F1. Finite coefficient controls for the separate Lean obstruction."""
from fractions import Fraction as F

from sympy import diag, eye

from vp_alpha_mu1_rank_trace import mean_return
from vp_alpha_mu2_full_ledger import mul, reduced_weight
from vp_cvft_clifford_fock_capacity import exterior_dim


def main():
    # Dividing out a common gate weight leaves the normalized trace of
    # whichever operator it multiplied. The selected line matters.
    if mean_return(diag(1, 0, 0)) != F(1, 3) or mean_return(eye(3)) != 1:
        raise ValueError("rank-one vs whole-block return")
    # δ₀ = φ⁻³/2, π₀ = 6φ²/5. Work over ℚ(φ) throughout.
    delta = (F(-3, 2), F(1))
    pi_zero = (F(6, 5), F(6, 5))
    if mul(mul(delta, pi_zero), (0, 1)) != (F(3, 5), 0):
        raise ValueError("phase balance")
    weight, irrational = reduced_weight()
    size = exterior_dim(11)
    if irrational or size*weight != F(12288, 5):
        raise ValueError("full exterior trace")
    # A split of the 359 edges into two parts cannot supply this count
    # by counting one of the parts once, whatever the split.
    edges = 9*11 + 11*13 + 13*9
    if edges != 359 or size <= edges:
        raise ValueError("direct edge count bound")
    print("The chosen rank-one and exterior traces give 1/3 and 12288/5.")
    print("The scalar block or a direct edge count would change the result.")
    print("The inverse-log obstruction is conditional in D0.Spectral.DeltaAlphaResidueBlocked.")
    print("PASS_FESHBACH_RESIDUE_AMPLITUDES")


if __name__ == "__main__":
    main()
