#!/usr/bin/env python3
"""Second calibration level and normalized spectral selection on the retained tape."""
from argparse import ArgumentParser
from fractions import Fraction as F
import json
from pathlib import Path
import runpy

import check_parity_copy as pc
from check_paired import I, check, prior

DRAFT = "966f84c1aa3d05800894ad14a050e8fe5c88fd8a"
p, w, z = pc.p, pc.w, pc.z
n = 44


def arithmetic(norm):
    # For |t|<=7 and |t*|<=1, b even, 0<=b<=8/sqrt(5).
    check(8 < 4*I(5).sqrt().lo, "even coefficient range")
    check(1 < 2*(1+p.lo)-1 < 3 < 2*(1+p.hi)+1 < 5, "odd coefficient")
    check(abs(norm(3, 2)) == 1, "unit at second level")
    check(((3+2*p)*p**3-1).lo <= 0 <= ((3+2*p)*p**3-1).hi, "phi^3")
    check((1-2*p**2-p**3).lo <= 0 <= (1-2*p**2-p**3).hi, "parity step")
    # Swapped golden law Q. Its square-density moment is a product.
    y = (p**2)**2/p+p**2/(p**2)
    check((y-1-p**3).lo <= 0 <= (y-1-p**3).hi, "density moment")
    return p.lo**4/(1+p.hi**3)**n


def spectral():
    # Bound L for arbitrary mixtures of the physical polarization variables.
    check(F(".75")**2/F("1.30")*p.lo > F(".26"), "overlap lower bound")
    check(1+F(".53")*(F("1.25")**2-1) < F("1.30"), "denominator")
    # Two distinct passive orientations. Confirm coefficients with true labels.
    l = [[I(0) for _ in range(3)] for x in range(2)]
    for x, y, b in pc.old.bits:
        l[x][(x ^ y)+(y ^ b)] += (p**2 if b == 0 else p**3)*(p**6 if y else 1)
    target = [[p**2, p**3*(1+p**6), p**8],
              [p**9, p**2*(1+p**6), p**3]]
    for x in range(2):
        for j in range(3):
            gap = l[x][j]-target[x][j]
            check(gap.lo <= 0 <= gap.hi, "actual head and probe")
        t = sum(l[x])-p*(1+p**6)
        check(t.lo <= 0 <= t.hi, "coincident anchors")
    # Same d derivative as FIELD_PREPARATION at the zero drive.
    sigma = F(".06")
    for row in l:
        check(-row[0].lo+(sigma-1)*row[1].lo/2+sigma*row[2].hi < -F(".16"),
              "both field orientations survive")
    check(4*p.lo**3 > F(".94") and pc.old.ct.r.hi < F(".53"), "strict control")
    return 8*z*p.lo**26*w.lo**2*F(".26")/2


def test_small_words():
    # Small adverse examples only. General bound is a conditional projection.
    for m in (1, 2, 3):
        mass = [p**(m+bin(s).count("1")) for s in range(2**m)]
        words = list(range(2**m))
        even = [s for s in words if bin(s).count("1") % 2 == 0]
        for mask in range(1, 2**len(words)-1):
            sets = [[s for s in words if ((mask >> s) & 1) == x] for x in (0, 1)]
            a = [sum((mass[s] for s in g if s in even), I(0)) for g in sets]
            b = [sum(mass[s] for s in g) for g in sets]
            V = sum(a[x]*(b[x]-a[x])/b[x] for x in (0, 1))
            if even in sets:
                check(V.lo <= 0 <= V.hi, "exact parity")
            else:
                check(V.lo > p.lo**(2*m)/2-F("1e-60"), "positive classification defect")
            for L0, L1 in ((F(1), F(2)), (F(2), F(1))):
                lhs = sum(a[x]**2/b[x]*v for x, v in enumerate((L0, L1)))
                rhs = (sum(a)-V)*max(L0, L1)
                check((rhs-lhs).lo > -F("1e-60"), "orientation control")


if __name__ == "__main__":
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("main_root", type=Path)
    root = arg.parse_args().main_root.resolve()
    cert = root/"04_CERTIFICATES/vp_golden_readout_symmetrization.py"
    for path, want in {
        cert: "e4a35b5a76bae4e56117a02f1a8baa9d55dfccc4",
        prior.HERE/"check_parity_copy.py": "6ba68aa7a3aebe5d4b0045c2a3faccd674a8accf",
        root/"01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md":
            "48ea1895694c89013b9edbced6a0abfd88986f92",
    }.items():
        check(prior.blob(path) == want, "changed input: "+str(path))
    reverse_floor = arithmetic(runpy.run_path(str(cert))["exact_norm_bound"])
    factor = spectral()
    test_small_words()
    check(reverse_floor > F(".000013"), "swapped-law classifier floor")
    heat = F("1e-68")
    check(factor*p.lo**88-heat > F("3.6e-31"), "all deterministic readers")
    check(factor*reverse_floor-heat-10*p.hi**132 > F("1.18e-17"), "registered robustness")
    check(7*p.hi**132 < F("1e-25"), "root near balance")
    print(json.dumps({"input": DRAFT, "sources": n, "next_bias_ratio": "phi^3",
                      "signed_bias_window": "7*p^132", "nonparity_classification_error_gt": ".000013",
                      "spectral_margin_all_gt": "3.6e-31",
                      "spectral_plus_registered_margin_in_window_gt": "1.18e-17",
                      "complement_requires_admission_or_tied_anchors": True,
                      "mandatory_minimization": False, "GR_closed": False},
                     indent=2, sort_keys=True))
