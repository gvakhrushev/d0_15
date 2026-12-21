#!/usr/bin/env python3
"""D0-PAGE-CURVE-FINITE-RANK-OWNER-001. Normalized rank statistic, Book 07 §07.50."""
from fractions import Fraction

from vp_page_turning_point_rank import rank_support


def s_page(nA, D):
    if D <= 0:
        raise ValueError("A positive total dimension is required.")
    return Fraction(rank_support(nA, D), D)


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    for D in range(1, 65):
        curve = [s_page(a, D) for a in range(D+1)]
        assert curve[0] == curve[-1] == 0
        assert curve == curve[::-1]
        assert max(curve) == Fraction(D//2, D)
        assert all(0 <= value <= Fraction(1, 2) for value in curve)
        assert (Fraction(1, 2) in curve) == (D % 2 == 0)
        assert all(curve[a] < curve[a+1] for a in range(D//2))
        assert [Fraction(a, D) for a in range(D+1)] != curve
    assert s_page(4, 8) == Fraction(1, 2)
    assert s_page(16, 33) == s_page(17, 33) == Fraction(16, 33)
    print("Direct-sum dimension statistic only. No density matrix is supplied.")
    print("PASS_PAGE_CURVE_FINITE_RANK_OWNER")


if __name__ == "__main__":
    main()
