#!/usr/bin/env python3
"""D0-ALPHA-SEAM-FORM-FORCED-001. Check the candidate in Book 02 §02.13.h.

S1 compares the exact coefficients of 1 and phi and checks the decimal
formula. S2 distinguishes seven specified changes from that rounded value.
S3 tests whether the product alone forces equal weights. S4 keeps the
separate moment problem D0-ALPHA-SEAM-REALIZATION-NOGO-001 out of this test.

D0.Spectral.SeamRateImport proves isometry at every turn. The entropy
interpretation of the toral rate is a separate input in Book 01 §01.21.4.
D0.heavy_branch_product in D0.Phi gives a sufficient condition for the product
on a specified set of crossings. Its application to physical transport
remains open. The same applies to the orientation, detector and rate.

Return 2 for the registered open question and 1 on a failed check.
--grant-ks-rate runs a conditional comparison only (success returns 0).
"""
import argparse
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf, sqrt, log, sin, power

from golden_arithmetic import add, mul, positive, powphi, scale

mp.dps = 40

PHI = (1 + sqrt(5)) / 2
FROZEN_BOOK_VALUE = mpf("137.035999151")   # section 02.13.h frozen value (object B)
CODATA_2018 = mpf("137.035999084")          # printed for context only; NEVER a pass/fail input


def crossing_control() -> bool:
    """Eleven equal strict contractions and a different twelfth can give the same total."""
    w = Fraction(2, 3)
    # p < 2/3, hence u = p (p/w)^11 lies strictly between zero and p.
    u = scale(1 / w**11, powphi(-12))
    return (positive(u) and positive(add(powphi(-1), scale(-1, u)))
            and positive(add((w, 0), scale(-1, powphi(-1))))
            and mul(powphi(-5), scale(w**11, u)) == powphi(-17))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grant-ks-rate", action="store_true",
                        help="compare the fixed tuple and seven alternatives assuming the toral rate")
    grant = parser.parse_args().grant_ks_rate
    failures = []

    # Compare exact pairs first, then evaluate the two numerical expressions.
    exact = add(scale(359, powphi(-2)), scale(-1, powphi(-5)))
    r1 = 359 * power(PHI, -2) - power(PHI, -5)
    r2 = 726 - 364 * PHI
    ok_top = exact == (726, -364) and abs(r1 - r2) < mpf("1e-35")
    h_ks = log(PHI)
    dressing = power(PHI, -17) * (1 + h_ks * sin(mpf(12) / 5))
    alpha_d0 = r1 + dressing
    ok_nine = abs(alpha_d0 - FROZEN_BOOK_VALUE) < mpf("5e-10")
    print(f"S1 assembly: alpha_top^-1 two-route agree={ok_top}; "
          f"alpha_D0^-1={mp.nstr(alpha_d0, 12)} vs frozen {mp.nstr(FROZEN_BOOK_VALUE, 12)} "
          f"(CODATA context {mp.nstr(CODATA_2018, 12)}): {'PASS' if ok_top and ok_nine else 'FAIL'}")
    if not (ok_top and ok_nine):
        failures.append("S1")

    # Each of these seven alternative expressions must miss the rounded value.
    rivals = {
        "F1-exp-form":      r1 + power(PHI, -17) * (mp.e ** (h_ks * sin(mpf(12) / 5))),
        "F2-cos-channel":   r1 + power(PHI, -17) * (1 + h_ks * mp.cos(mpf(12) / 5)),
        "F3-depth-16":      r1 + power(PHI, -16) * (1 + h_ks * sin(mpf(12) / 5)),
        "F3-depth-18":      r1 + power(PHI, -18) * (1 + h_ks * sin(mpf(12) / 5)),
        "F4-rate-1":        r1 + power(PHI, -17) * (1 + 1 * sin(mpf(12) / 5)),
        "F4-rate-ln2":      r1 + power(PHI, -17) * (1 + log(2) * sin(mpf(12) / 5)),
        "F4-rate-phiinv":   r1 + power(PHI, -17) * (1 + (1 / PHI) * sin(mpf(12) / 5)),
    }
    sep_ok = True
    for name, val in rivals.items():
        dist = abs(val - FROZEN_BOOK_VALUE)
        good = dist > mpf("1e-6")
        sep_ok &= good
        print(f"  S2 {name}: |delta|={mp.nstr(dist, 3)} {'SEPARATED' if good else 'COLLIDES'}")
    print(f"S2 separation: {'PASS' if sep_ok else 'FAIL'}")
    if not sep_ok:
        failures.append("S2")

    nonuniform = crossing_control()
    print(f"S3 same product with unequal weights: {'PASS' if nonuniform else 'FAIL'}")
    if not nonuniform:
        failures.append("S3")

    # Keep the original textual check separate from the arithmetic.
    src = Path(__file__).read_text(encoding="utf-8")
    banned = ["D_Sigma-normal" + "ized dressing", "rho-normal" + "ized dressing",
              "real" + "izes mu2", "der" + "ives (1/3, 12288/5"]
    ok_fw = not any(b in src for b in banned)
    print(f"S4 firewall-guard (object B only, no realization claim): {'PASS' if ok_fw else 'FAIL'}")
    if not ok_fw:
        failures.append("S4")

    if failures:
        print(f"RESULT: FAIL {','.join(failures)} rc=1")
        return 1

    print("D0-ALPHA-SEAM-FORM-FORCED-001 remains OPEN. Test which crossings are charged, "
          "how the weights compose and which detector and rate are realized.")
    if grant:
        print("PASS conditional comparison only (--grant-ks-rate). "
              "The fixed tuple is distinguished from the seven listed alternatives.")
        return 0
    print("RESULT: HONEST-OPEN rc=2 Physical selection remains a PROOF-TARGET.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
