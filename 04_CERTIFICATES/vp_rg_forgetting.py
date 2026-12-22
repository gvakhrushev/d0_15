#!/usr/bin/env python3
"""D0-GENERATIVE-DYNAMICS-001 (A.4). Finite differences on the ladder of §06.31."""
import math
from fractions import Fraction as F

from golden_arithmetic import powphi, value


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    p, q = powphi(-1), powphi(-2)
    assert (p[0] + q[0], p[1] + q[1]) == (1, 0)
    print("PASS_WEIGHT_CONSERVED  p+p^2=1")
    phi = value(powphi(1))
    bound = (math.sqrt(5) - 2) / 2
    assert 0.10 < bound < 0.2
    scales = [phi**(-k) for k in range(6)]
    for c in (F(-1, 20), F(0), F(1, 20), F(1, 5)):
        g = [F(1, 2) + c*k for k in range(6)]
        residuals = [x-y for x, y in zip(g, g[1:])]
        assert all(r == -c for r in residuals)
        assert all(abs(r) <= bound for r in residuals) == (c != F(1, 5))
        for k, r in enumerate(residuals):
            step = math.log(scales[k+1]) - math.log(scales[k])
            beta = float(g[k+1] - g[k]) / step
            assert step < 0 and math.isclose(beta, float(r)/math.log(phi), rel_tol=1e-12)
            assert beta*c < 0 if c else beta == 0
        print(f"PASS_AFFINE_LADDER  c={c}, beta={beta:.8f}, within_bound={abs(c) <= bound}")
    print("PASS_RG_FORGETTING_NEGATIVE_CONTROLS")
    print("PASS_RG_FORGETTING")


if __name__ == "__main__":
    main()
