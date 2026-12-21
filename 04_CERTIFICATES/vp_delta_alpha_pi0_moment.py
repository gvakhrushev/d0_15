#!/usr/bin/env python3
"""Compare the original two terms with their polynomial in u = phi^-3."""
from fractions import Fraction as F

from golden_arithmetic import add, mul, positive, powphi, scale
from vp_alpha_alg_closed import ALG, polynomial
from vp_pi0_discrete_angle import DELTA0, PI0


def main():
    alg = add(scale(2048, mul(PI0, powphi(-8))), scale(F(2, 3), DELTA0))
    mu2 = scale(2048, mul(PI0, powphi(-2)))
    u = powphi(-3)
    if alg != ALG or mu2 != (F(12288, 5), 0) or polynomial(u, mu2) != alg:
        raise AssertionError("moment decomposition")
    if polynomial((0, 0)) != (0, 0) or mul(u, u) != powphi(-6):
        raise AssertionError("depth or constant term")
    if not positive(add(mul(u, u), scale(-1, powphi(-9)))):
        raise AssertionError("depth-three weight")
    for e in (-2, -4, -5, -7):
        if polynomial(powphi(e), mu2) == alg:
            raise AssertionError(f"accepted exponent {e}")
    if add(polynomial(u, mu2), (F(1, 1000), 0)) == alg:
        raise AssertionError("accepted a nonzero constant")
    if polynomial(u, scale(2048, powphi(-2))) == alg:
        raise AssertionError("accepted a missing pi0 factor")
    print("PASS_DELTA_ALPHA_PI0_MOMENT: polynomial identity at the stated coefficients")


if __name__ == "__main__":
    main()
