#!/usr/bin/env python3
"""D0-SCENE-ACTIVE-EIGENVALUES-001. Two exact normalized scene roots.

Book 06 also reports four numerical thresholds. They use a separate
scale p=1/phi on the entire normalized spectrum. Recovering the table
does not derive this choice of scale or an interpretation in cosmology.
"""
import math
from fractions import Fraction as F

R10 = 10.0 ** 0.5


# exact a + b√10 over Q
def mul(x, y):
    a, b = x; c, d = y
    return (a * c + 10 * b * d, a * d + b * c)


def add(*xs):
    return (sum(x[0] for x in xs), sum(x[1] for x in xs))


def smul(c, x):
    return (c * x[0], c * x[1])


def val(x):
    return float(x[0]) + float(x[1]) * R10


def thresholds(roots):
    phi = (1 + math.sqrt(5)) / 2
    levels = (phi**-16, phi**-8, phi**-5, phi**-3 / 2)
    rates = [(1, 30)] + [(v, 1) for v in roots]  # zero mode contributes 0 to D

    def defect(t, scale):
        u = t * levels[0] * scale
        return -math.fsum(m * math.expm1(-u*x) for x, m in rates) / 33

    def solve(target, scale):
        lo, hi = 0., 512.
        assert defect(lo, scale) < target < defect(hi, scale)
        for _ in range(60):
            mid = (lo + hi) / 2
            if defect(mid, scale) < target:
                lo = mid
            else:
                hi = mid
        assert defect(lo, scale) <= target <= defect(hi, scale)
        assert hi - lo < 1e-10
        return lo

    scaled = [solve(k, 1 / phi) for k in levels]
    unit = [solve(k, 1) for k in levels]
    assert [round(t, 4) for t in scaled] == [1.6184, 76.8719, 338.1960, 449.8500]
    assert [round(t, 4) for t in unit] == [1.0002, 47.5094, 209.0166, 278.0226]
    assert all(abs(x - phi*y) < 1e-10 for x, y in zip(scaled, unit))
    for x, y in zip(scaled, unit):
        print(f"Book 06 threshold  normalized={y:.8f}  scaled by 1/phi={x:.8f}")


def main() -> int:
    if not __debug__:
        raise RuntimeError("Run certificate without -O")
    print("=== D0-SCENE-ACTIVE-EIGENVALUES-001  active eigenvalues = 3/2 ± √10/40 (exact) ===")

    n = (9, 11, 13)
    d = (24, 22, 20)

    # radicand 528·440·480 = (d0 d1)(d1 d2)(d0 d2) = (d0 d1 d2)² ⇒ √ = d0 d1 d2 = 10560 exactly
    radicand = (d[0] * d[1]) * (d[1] * d[2]) * (d[0] * d[2])
    assert radicand == 528 * 440 * 480 == 111_513_600, "radicand 528·440·480"
    assert 10560 ** 2 == radicand and 24 * 22 * 20 == 10560, "√(528·440·480) = 10560 = d0 d1 d2"
    print(f"PASS_SQRT_PRODUCT  √(528·440·480) = √{radicand} = 10560 = 24·22·20 (exact)")

    # det(S) = 2·(9·11·13)/10560 = 39/160
    detS = F(2 * (n[0] * n[1] * n[2]), 10560)
    assert detS == F(39, 160), f"det(S) must be 39/160, got {detS}"
    print(f"PASS_DET_S  det(S) = 2·1287/10560 = {detS} = 39/160")

    # active eigenvalues: sum = 3, product = 2 + det(S) = 359/160
    s = F(3)
    p = 2 + detS
    assert p == F(359, 160), f"λ1 λ2 must be 359/160, got {p}"
    print(f"PASS_SUM_PROD  λ1+λ2 = {s} (= tr L_part),  λ1 λ2 = 2+det(S) = {p} = 359/160")

    # quadratic 160 λ² − 480 λ + 359   (= λ² − 3λ + 359/160 scaled)
    # exact roots 3/2 ± √10/40
    lam_plus = (F(3, 2), F(1, 40))    # 3/2 + (1/40)√10
    lam_minus = (F(3, 2), F(-1, 40))  # 3/2 − (1/40)√10
    for lam, tag in [(lam_plus, "+"), (lam_minus, "-")]:
        q = add(smul(160, mul(lam, lam)), smul(-480, lam), (F(359), F(0)))
        assert q == (F(0), F(0)), f"160λ²−480λ+359 must vanish at 3/2{tag}√10/40: {q}"
    print("PASS_EXACT_ROOTS  160λ²−480λ+359 = 0 at λ = 3/2 ± √10/40 (exact in ℚ(√10))")

    # numeric: correct values, and the historical table's values are WRONG (sum ≠ 3)
    correct = (val(lam_plus), val(lam_minus))
    stated = (1.579158554151, 1.420838683198)
    assert abs(correct[0] + correct[1] - 3.0) < 1e-12, "exact eigenvalues sum to 3"
    assert abs(stated[0] + stated[1] - 3.0) > 1e-6, "legacy §04.2 stated values do NOT sum to 3 (they are wrong)"
    print(f"PASS_CORRECT_NUMERIC  λ = {correct[0]:.9f}, {correct[1]:.9f} (sum exactly 3)")
    print(f"FAIL_BOOK_DECIMALS_WERE_WRONG  legacy §04.2 stated {stated[0]:.9f}, {stated[1]:.9f} "
          f"(sum {stated[0]+stated[1]:.9f} ≠ 3) — corrected to 3/2 ± √10/40")

    # negative control: a wrong determinant gives a different quadratic / non-vanishing
    bad = add(smul(160, mul(lam_plus, lam_plus)), smul(-480, lam_plus), (F(360), F(0)))  # +360 not +359
    assert bad != (F(0), F(0)), "control: 160λ²−480λ+360 does NOT vanish at 3/2+√10/40"
    print("FAIL_CONTROL_WRONG_CONSTANT_DOES_NOT_VANISH  (359 is forced by det(S)=39/160)")

    thresholds(correct)
    print("PASS_SCENE_ACTIVE_EIGENVALUES")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
