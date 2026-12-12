#!/usr/bin/env python3
"""Unit action for the three observed transitions. Reuse the conditional prices."""
from argparse import ArgumentParser
from fractions import Fraction as F
import json
from pathlib import Path

import check_prefix_price as pp
from check_paired import I, check, prior

DRAFT = "adedbe05370d63b74b9998f7d9d563d17823ba11"
old = pp.old
a = F(1, 2)
check(prior.blob(prior.HERE/"check_prefix_price.py") ==
      "c90bba9a3dbe300f0cb6f9b79db5af77aa56270e", "prefix owner")


def floor_proof(v):
    # All legal leaf contrasts are in [7,21]. A middle contrast is an
    # integer plus at most 14v. Its two gain-zero endpoints are inaccessible.
    l, h = pp.binary(v, a)
    pp.band(l, "6.48", "6.49")
    pp.band(h, "21.62", "21.63")
    check(14*v.hi < F(".027"), "middle correction")
    check(l.lo-F(".027") > 6 and h.hi+F(".027") < 22, "middle integer range")
    check(6+F(".027") < l.lo and l.hi < 7-F(".027") and
          21+F(".027") < h.lo and h.hi < 22-F(".027"), "no endpoint zeros")
    # At the root subtract the two subtree expectations. Same conditional law.
    check(28*v.hi < F(".054"), "root correction")
    l0, h0 = pp.binary(old.w[0], a)
    pp.band(l0, "-2.89", "-2.87")
    pp.band(h0, "2.87", "2.89")
    check(old.entropy(old.w).lo > 1, "two first edges cannot both cost two")


def feasible(D, rare_first):
    # rare_first is the smaller-probability X=1. The dearer root bit z
    # can be assigned either way. No extra bits, no change of masses.
    z = [0, 1] if rare_first else [1, 0]
    cx = [2+i for i in z]
    w, H = old.w, old.entropy(old.w)
    t = sum(q*c for q, c in zip(w, cx))-(1+a)*H
    for q, c in zip(w, cx):
        gain = c+a*old.log(q)-t
        check(gain.lo > 0 and c-gain.hi > 1, "first transition")
    # R=[X=Y], P=[Y=B], cost 2+D for match and 2 otherwise.
    lo, hi = I(".0014"), I(".0024")
    lmin, lmax = pp.ell(hi).lo, pp.ell(lo).hi
    Hmax = old.entropy((hi, 1-hi)).hi
    eps = F(".001")*max(abs(D-(1+a)*lmin), abs(D-(1+a)*lmax))
    # h(q)/q-L(q)=-log_phi(1-q)/q >= 1/ln(phi).
    check(a*lmax < D-eps and D+eps < (1+a)*lmin+1/old.ell.hi, "all gains positive")
    check(Hmax+D+eps-a*lmin < D+1 and Hmax < 1, "all net actions above one")
    out = []
    for x, y, b in old.bits:
        cy = 2+D*(x == y)
        cb = 2+D*(y == b)
        check(cx[x] >= 1+x and cy >= 1+y and cb >= 1+b, "literal price floors")
        out.append(cx[x]+cy+cb)
    return out


if __name__ == "__main__":
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("main_root", type=Path)
    root = arg.parse_args().main_root.resolve()
    check(prior.blob(root/"03_FORMALIZATION/D0/Foundation/EndogenousActionQuantum.lean")
          == "605d451b74d5f76ad9a087f08cdd0af9acf4d9b1", "ActionProtocol")
    check(prior.blob(root/"02_REGISTRY/research/A4D_NATIVE_INFO_CONTRACT_SOURCE_AUDIT.md")
          == "cab908a86d441f0c12fd69e2b3fe30e88ee867cf", "Info boundary")
    s, c = old.ct.old.base.sincos(26, old.ct.p)
    v = c**2
    pp.band(v, ".00188", ".00189")
    check((s*c).hi < 0 and v.lo*F(".75") > F(".0014") and
          v.hi*F("1.25") < F(".0024"), "oriented window")
    floor_proof(v)
    expected, competing = feasible(7, True), feasible(7, False)
    check(old.w[0].lo > old.w[1].hi, "strict expected preference")
    high = feasible(20, True)
    L = pp.ell(v)
    pp.band(L, "13.03", "13.04")
    check(L.lo-7 > 6 and (1+a)*L.lo-7 > 12, "minimal positive")
    check(L.hi-20 < -6 and (1+a)*L.hi-20 < -F(".44"), "higher negative")
    check(3*old.ell.lo*F(".75")*(1-F(".0024")) > 1 and
          F(".44")-(1+a)*3/F(16) > F(".15"), "opposite finite arcs")
    log_bias = -pp.ell(old.w[0])
    check(0 < log_bias.lo and (1+a)*log_bias.hi < F("2e-27"), "true X bias")
    check(28*v.hi+28*v.hi**2 < F(".054") and 28*v.hi < F(".054") and
          v.lo**2 > F(".0000035"), "integer contrast separation")
    # Uniform symbolic margin for v<=.002 on the random preparation reader.
    vm = I(".002")
    Lm = pp.ell(vm)
    check(12 < Lm.lo <= Lm.hi < 13, "large odds")
    check((1+old.ct.p.lo)*F(".75")*F(".9975") > 1, "log-odds change below one")
    check(Lm.lo > 1/(old.ell.lo*(1-vm.hi)), "v times L increasing")
    check(F(".001")*(Lm.hi+2) < F(".02"), "continuation bound")
    check(old.entropy((I(".0025"), I(".9975"))).hi < F(".04"), "last entropy")
    check(old.entropy(old.w).lo > F("1.43") and old.log(2).hi < F("1.45") and
          old.w[0].hi < F(".501"), "root margins")
    print(json.dumps({"input": DRAFT, "least_mean_table": expected,
                      "other_nondominated_table": competing, "higher_table": high,
                      "least_mean_advantage": "p^132", "pressure_slope_margin_over_2r_gt": ".15",
                      "orientation_arc_abs_d_le": "1/16", "random_preparation_v_le": ".002", "net_per_registered_step_gt": 1,
                      "independent_X_exact_stationarity_without_extra_work": False,
                      "least_mean_abs_X_slope_gt": ".99", "physical_selector_proved": False, "GR_closed": False},
                     indent=2, sort_keys=True))
