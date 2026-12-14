#!/usr/bin/env python3
"""Three registered bits. Replay real occupied columns and uniform slope bounds."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

import check_terminal_gain as base
from check_paired import I, check, prior

DRAFT = "bd019a5a265af9ab0d9d19c952310f6cdb3c07a5"
BITS = (0, 1)


def literal(extra, common=1):
    fk = prior.native.GOLDEN_FIELD
    a, p = map(fk.from_sympy, (prior.native.A, prior.native.P))
    one, zero = fk.one, fk.zero
    v = (a, p)
    basis = [v, (-p, a)]
    weights = [(one+p**(3*base.N))/2, (one-p**(3*base.N))/2]
    w = weights[0]

    def dot(u, t):
        return u[0]*t[0]+u[1]*t[1]

    def turns(t, power):
        for _ in range(abs(power)):
            s = p if power > 0 else -p
            t = a*t[0]-s*t[1], s*t[0]+a*t[1]
        return t

    slot, head = [], []
    for bit in BITS:
        def cx(t):
            return t[::-1] if bit else t
        tail = cx(turns(cx(v), 1))
        check(dot(v, tail) == a and (not bit or tail == (one, zero)), "actual NC1")
        t = turns(cx(v), 1)
        u = cx(turns(cx(turns(v, 1)), 1))
        head.append(v[bit]*dot(v, tail))
        slot.append(head[bit]*dot(v, t)**5*dot(v, u))
    check(slot == [a*p**6]*2 and head == [p, a*p], "tail overlaps")
    c = dot(v, turns(v, 2))
    controls = [turns(t, extra) for t in basis]
    A = controls[0][1]**2
    r = sum((weights[i]*controls[i][1]**2 for i in BITS), zero)
    check(A == (4*p**3 if extra else p**2), "control overlap")
    check(r == w*A+weights[1]*(one-A), "control density")
    grams = []
    for shift in ((0, 1028) if common == 1 else (0,)):
        cols = [[turns(t, common+h*shift) for t in basis] for h in BITS]
        back = [[turns(t, -1-common-h*shift) for t in [(one, zero), (zero, one)]] for h in BITS]
        U = [m[0][1]**2 for m in cols]
        mass, amp = {}, {}
        for x, y, b in product(BITS, repeat=3):
            m, z = zero, zero
            for i in BITS:
                # The control paths coexist on the same retained leaf.
                # Sum amplitudes after undoing the extra G on the actual H.
                pair = [cols[h][x][y]*back[h][y][b] for h in BITS]
                out = turns(tuple(controls[i][h]*pair[h] for h in BITS), -extra)
                m += weights[x]*weights[i]*dot(out, out)
                z += (weights[x]*weights[i]*dot(v, basis[x])*dot(v, basis[i])
                      *dot(v, out)*slot[x]*slot[y]*head[b]*(c if y else one))
            j = (x ^ y)+(b ^ y)
            prob = [(u**j)*(one-u)**(2-j) for u in U]
            check(m == weights[x]*((one-r)*prob[0]+r*prob[1]) and m != zero, "leaf mass")
            check((z == zero) == (x == 1), "passive support")
            mass[x, y, b], amp[x, y, b] = m, z
        check(sum(mass.values(), zero) == one, "all eight leaves")
        gram = sum((amp[t]**2/mass[t] for t in mass), zero)
        g = [(one-u, row[0][0]*row[0][1], u) for u, row in zip(U, cols)]
        coeff = (p**2, p**3*(one+c**2), p**2*c**2)
        theory = zero
        for j in range(3):
            l, u = g[0][j], g[1][j]
            theory += coeff[j]*((one-A)*l+A*u)**2/((one-r)*l**2+r*u**2)
        check(gram == p**26*w**3*theory, "actual normalized RC3")
        check(gram != sum((amp[t]**2 for t in amp), zero), "missing normalization")
        grams.append(gram)
    if common == 1:
        check(grams[0] != grams[1], "nonconstant return")
    return grams


def interval_sign(extra):
    p = (I(5).sqrt()-1)/2
    w = (1+p**(3*base.N))/2
    A = 4*p**3 if extra else p**2
    r = w*A+(1-w)*(1-A)
    c = p**3
    vals = []
    for power in (2, 1030):
        s, _ = base.sincos(power, p)
        u = s**2
        g0 = [1-4*p**3, (4*p**3*(1-4*p**3)).sqrt(), 4*p**3]
        g1 = [1-u, (u*(1-u)).sqrt(), u]
        terms = [(1-A)*x+A*y for x, y in zip(g0, g1)]
        denom = [(1-r)*x**2+r*y**2 for x, y in zip(g0, g1)]
        h = sum(k*t**2/d for k, t, d in zip([p**2, p**3*(1+c**2), p**2*c**2],
                                            terms, denom))
        vals.append(1-base.Z+base.Z*p**26*w**3*h)
    # J_high - J_low = ln(D_low/D_high).
    x = (vals[0]-vals[1])/vals[1]
    check(x.lo > 0 if extra else x.hi < 0, "control orientation")
    return I(x.lo/(1+x.lo), x.hi)


def analytic():
    # Entire d-arc. Bounds deliberately rounded away from the interval edges.
    lo, hi = F(".75"), F("1.25")
    A0, r1, l = F(".94"), F(".53"), F(".06")
    d = F(1, 4)
    check(A0*(1-r1)-r1*(1-A0)*hi > F(".40"), "numerator")
    check(1+r1*(lo**2-1) > lo and 1+r1*(hi**2-1) < F("1.30"), "denominator")
    check(2*lo*F(".40")/F("1.30")**2 > F(".33"), "R lower")
    check(2*hi/lo**2 < 5 and 2*(1+hi)/lo**2+4*hi*(2*r1*hi)/lo**3 < 25,
          "R derivatives")
    check((1-d)*(1-l*d) > F(".85")**2 and (1+d)*(1+l*d) < hi**2, "middle root")
    slope = (1+2*l*d)/(2*F(".85"))
    check(slope < 1 and (l+slope**2)/F(".85") < 2, "middle derivatives")
    p = (I(5).sqrt()-1)/2
    check(p.hi**6/(1-p.hi**6) < l and 4*p.lo**3 > A0 and
          (1+p.hi**6)/2 < r1, "physical constants")
    check(p.lo**2*F(".33")-p.hi**2*p.hi**6*5*l > F(".11"), "strict feedback")
    check((p.hi**2+p.hi**3)*(1+p.hi**6) < 1, "coefficient sum")
    z = base.Z
    check(8*z*p.lo**26/8*F(".11") > F("3e-13"), "raw d slope")
    check((35/(1-z)+25*z/(1-z)**2)/F(".11") < 400, "relative slope error")
    check(hi/(4*lo*(1-hi*F(".056"))) < 1, "terminal trace sensitivity")
    # k=1, n=44. Direct finite cost difference for the mixed monomial.
    check(F(".94")*p.lo**5 > F(".06") and p.hi**6 < F(".056"), "CQ lower")
    work = 7*(p**(3*base.N)).hi*25000
    heat = F("1e-68")
    check(F(".011")*(5-F(".056")-4)-work > F(".01"), "full terminal charge")
    check(work < F("5e-23"), "full 39-turn inventory")
    return work, heat


def common_mode_test(budget, work, heat):
    fk = prior.native.GOLDEN_FIELD
    a, p = map(fk.from_sympy, (prior.native.A, prior.native.P))
    for k in (1, 39):
        seq = [1]*((39+k)//2)+[-1]*((39-k)//2)
        for initial in ((fk.one, fk.zero), (fk.zero, fk.one)):
            x, y = initial
            for rev in (False, True):
                word = [-t for t in reversed(seq)] if rev else seq
                for sign in word:
                    for op in ("ZZG" if sign == 1 else "ZGZ"):
                        if op == "G":
                            x, y = a*x-p*y, p*x+a*y
                        else:
                            y = -y
                u, v = initial
                if not rev:
                    for _ in range(k):
                        u, v = a*u-p*v, p*u+a*v
                check((x, y) == (u, v), "balanced common bias and inverse")
    p = (I(5).sqrt()-1)/2
    low = base.sincos(2, p)[0]**2
    high = base.sincos(40, p)[0]**2
    check((high-low).lo > F(".05") and high.hi < 1, "equal-length common change")
    check(F(".05")*(10-F(".056")-2)-work > F(".39"), "common mode CQ")
    check(budget["paid_stages_in_difference_le"]+12+2*38*11 <= 25000, "39-bias budget")
    check(F("4.57888e-14")*F(".39")-10*heat > F("1.78e-14"), "two-column wedge")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    root = parser.parse_args().main_root.resolve()
    check(prior.blob(prior.HERE / "check_terminal_gain.py") ==
          "df7d968242ed0d77dd0b4bcffce1a24433df3cce", "terminal owner changed")
    word = base.face(base.pinned(root))
    budget = base.bounds()
    check(budget["paid_stages_in_difference_le"]+12 <= 24000, "two extra control turns")
    work, heat = analytic()
    g = literal(True)
    literal(False)
    check(g[0] == literal(True, 39)[0], "same RC3 across both real common settings")
    common_mode_test(budget, work, heat)
    good, bad = interval_sign(True), interval_sign(False)
    def band(x, low, high):
        check(F(low) < x.lo-heat-work and x.hi+heat+work < F(high), "gap including budgets")
        return [low, high]
    print(json.dumps({"input": DRAFT, "pilot": base.MAIN, "word": word,
                      "records": 8, "leaf_rank": 64,
                      "cold_return_nonconstant": True, "normalized_gram_verified": True,
                      "spectral_gap_with_optional_local_work":
                          band(good, "4.57888e-14", "4.57890e-14"),
                      "spectral_gap_without_control_turn":
                          band(bad, "-9.54449e-15", "-9.54446e-15"),
                      "registered_gap_with_local_work_and_full_unit_terminal_charge_gt": "0.01",
                      "raw_J_derivative_in_d_gt": "3e-13",
                      "balanced_stages_each_bias_pass": 429,
                      "common_rotation_registered_gap_gt": "0.39",
                      "common_rotation_spectral_gap_abs_lt": "1e-68",
                      "two_direction_determinant_gt": "1.78e-14",
                      "terminal_trace_norm_derivative_in_U_le": 8,
                      "physical_binding_proved": False, "GR_closed": False},
                     indent=2, sort_keys=True))
