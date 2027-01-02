#!/usr/bin/env python3
"""Exact stdlib certificate for:
1. D0.Algebra.S3YukawaEmbeddingNoGo (BOOK_04 §04.16.7, Ye Zhou arXiv:2608.29259 & Gresnigt arXiv:2604.24795)
2. D0.Cosmology.PhasonLogDetWindowBridge (BOOK_08 §08.12.5)
"""
import math
from fractions import Fraction


def svd_L20(c: float, p: float, q: float):
    s = math.sqrt(c * c + 4.0 * (p * p + q * q))
    vals = sorted([abs(c), abs(3.0 * c + s) / 2.0, abs(3.0 * c - s) / 2.0])
    return vals


def main():
    # --- Part 1: L_{2,0} sharp singular-value barrier & lepton exclusion ---
    for ci in range(0, 11):
        for pi in range(0, 15):
            for qi in range(0, 8):
                m1, m2, m3 = svd_L20(ci / 2.0, pi / 3.0, qi / 3.0)
                assert m1 + m2 <= m3 + 1e-12
                assert m3 <= m1 + 3.0 * m2 + 1e-12

    # PDG charged-lepton masses (MeV)
    me, mmu, mtau = 0.51099895, 105.6583755, 1776.86
    assert mtau > me + 3.0 * mmu
    assert mtau / (me + 3.0 * mmu) > 5.5

    # Exact rank-1 point at kappa = 1/2, (c, p, q) = (1, 2, 0)
    M_rk1 = [[Fraction(2), Fraction(2), Fraction(0)],
             [Fraction(2), Fraction(2), Fraction(0)],
             [Fraction(0), Fraction(0), Fraction(0)]]
    v1, v2, v3 = [Fraction(1), Fraction(-1), Fraction(0)], [Fraction(0), Fraction(0), Fraction(1)], [Fraction(1), Fraction(1), Fraction(0)]
    for v, lam in ((v1, Fraction(0)), (v2, Fraction(0)), (v3, Fraction(4))):
        Mv = [sum(M_rk1[i][j] * v[j] for j in range(3)) for i in range(3)]
        assert Mv == [lam * x for x in v]

    # Arbitrary hierarchy escape at kappa = 1/2 for R = 20 (> m_tau/m_mu = 16.82)
    R = 20.0
    eps = min(0.25, 1.0 / (R + 2.0))
    tr2 = 4.0 - eps / 2.0
    det2 = eps * (3.0 - eps)
    disc = tr2 * tr2 - 4.0 * det2
    lam1 = eps / 2.0
    lam2 = (tr2 - math.sqrt(disc)) / 2.0
    lam3 = (tr2 + math.sqrt(disc)) / 2.0
    assert 0.0 < lam1 < lam2 < lam3
    assert lam3 > R * lam2
    assert lam3 > lam1 + 3.0 * lam2

    # --- Part 2: BOOK_08 Phason log-det window & Q(phi) disjointness ---
    l_minus = 1.5 - math.sqrt(10.0) / 40.0
    l_plus = 1.5 + math.sqrt(10.0) / 40.0
    assert abs(160.0 * l_minus ** 2 - 480.0 * l_minus + 359.0) < 1e-12
    assert abs(160.0 * l_plus ** 2 - 480.0 * l_plus + 359.0) < 1e-12

    # Exact Bezout identity over Q at integer sample points (degree <= 4 => 5 points exact)
    for t in range(-2, 4):
        P = 160 * t ** 2 - 480 * t + 359
        Q = t ** 3 - 359 * t - 2574
        B = (-9017440 * t ** 2 + 66066720 * t + 3455694001) * P + (1442790400 * t - 14899046400) * Q
        assert B == 39590739579959

    # Effective scale flow F'(u)
    def eff(u: float) -> float:
        e1 = math.exp(-u * l_minus)
        e2 = math.exp(-u * l_plus)
        return (l_minus * e1 + l_plus * e2) / (e1 + e2)

    assert abs(eff(0.0) - 1.5) < 1e-15
    us = [-5.0, -1.0, 0.0, 1.0, 5.0, 20.0, 100.0]
    vals = [eff(u) for u in us]
    assert all(l_minus < v < l_plus for v in vals)
    assert all(a > b for a, b in zip(vals, vals[1:]))
    assert abs(eff(200.0) - l_minus) < 1e-12

    print(
        "PASS_S3_YUKAWA_NOGO_AND_PHASON_LOGDET "
        f"L20_excl_ratio={mtau / (me + 3 * mmu):.2f}x "
        f"kappa_half_ratio={lam3 / lam2:.2f} "
        f"bezout=39590739579959 eff0=1.5 eff200={eff(200.0):.8f}"
    )


if __name__ == "__main__":
    main()
