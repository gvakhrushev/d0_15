"""D0-E8-COLDEA-ANCHOR-001. The exact identity uses no experimental data.

Coldea et al., Science 327 (2010), 177, is a source for comparison only.
Neither identification of modes nor a measured ratio is an input.
"""
import sympy as sp


def main():
    golden = (1 + sp.sqrt(5)) / 2
    ratio = 2 * sp.cos(sp.pi / 5)
    if sp.simplify(ratio - golden) != 0 or sp.simplify(ratio**2 - ratio - 1) != 0:
        raise ArithmeticError("golden identity failed")
    if not ratio - sp.Rational(3, 2) > sp.Rational(1, 10):
        raise ArithmeticError("separation from 3/2 failed")
    print("PASS_E8_COLDEA_ANCHOR  2 cos(pi/5) = phi (identity only)")


if __name__ == "__main__":
    main()
