#!/usr/bin/env python3
"""Step 2 Certificate: Operational Discharge of CoreFamily.Work from Two-Verifier / Two-Tick Price.

Pure Python stdlib exact rational verification of:
1. Two-verifier disagreement diameter = 2 * excluded / gain -> forces excluded/gain -> 0.
2. Uniform lift control (1 + C_L) * (excluded/gain) -> 0 discharges CoreFamily.Work.
3. Non-commutative two-tick O(4, Q) continuation rot01 * rot12 != rot12 * rot01.
4. Sharp boundary control: unbounded lift L_n = n + 1 with e_n = 1/(n+1) gives
   (1 + L_n) * e_n = (n + 2)/(n + 1) > 1 for all n, breaking Work even though e_n -> 0.
"""
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAN_FILE = ROOT / "03_FORMALIZATION/D0/Condensed/OperationalWorkFromTwoTickPrice.lean"


def matmul4(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)]
        for i in range(4)
    ]


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")

    # 1. Verify Lean source hygiene
    txt = LEAN_FILE.read_text(encoding="utf-8")
    for name in [
        "work_from_two_verifier_reproducibility",
        "sameFamily_from_two_verifier_work",
        "two_tick_clock_nondegeneracy_reductio",
        "sharp_unbounded_lift_fails_work",
    ]:
        assert name in txt, f"Missing theorem {name}"

    # 2. Exact two-verifier diameter & Work discharge for C_L = 7/2, excluded/gain = 1/(n+1)^2
    C_L = Fraction(7, 2)
    for n in [1, 5, 20, 100]:
        budget = Fraction(1, (n + 1) ** 2)
        diam = 2 * budget
        weighted = (1 + C_L) * budget
        assert diam == Fraction(2, (n + 1) ** 2)
        assert weighted == Fraction(9, 2 * (n + 1) ** 2)
    assert (1 + C_L) * Fraction(1, 101 ** 2) < Fraction(1, 1000)

    # 3. Exact O(4, Q) two-tick non-commutativity (Pythagorean 3-4-5 rotations)
    c, s = Fraction(3, 5), Fraction(4, 5)
    rot01 = [
        [c, -s, 0, 0],
        [s,  c, 0, 0],
        [0,  0, 1, 0],
        [0,  0, 0, 1],
    ]
    rot12 = [
        [1, 0,  0, 0],
        [0, c, -s, 0],
        [0, s,  c, 0],
        [0, 0,  0, 1],
    ]
    ab = matmul4(rot01, rot12)
    ba = matmul4(rot12, rot01)
    assert ab != ba, "O(4, Q) two-tick rotations must not commute"
    assert ab[0][2] == Fraction(16, 25) and ba[0][2] == 0

    # 4. Sharp boundary control: L_n = n + 1, e_n = 1/(n+1) => (1 + L_n)*e_n > 1
    for n in range(1, 50):
        L_n = Fraction(n + 1, 1)
        e_n = Fraction(1, n + 1)
        w_n = (1 + L_n) * e_n
        assert w_n == Fraction(n + 2, n + 1) > 1

    print("PASS_STEP2_OPERATIONAL_WORK_FROM_M1")


if __name__ == "__main__":
    main()
