#!/usr/bin/env python3
"""Conditional Bellman gains at all three registrations and signed source tests."""
from fractions import Fraction as F
import json
from math import ceil, floor

import check_common_cost as old
from check_paired import I, check, prior

HEAD = "c48f8b5b45f0f7e31b60b5439e367f18b0b0b351"
check(prior.blob(prior.HERE/'check_common_cost.py') ==
      'd344e5a8a3b2c4c29ac6e11e7d72c400a4fd3a8d', 'wrong three-record reader')
r = old.ct.r
half = F(1, 2)


def ell(q):
    return old.log((1-q)/q)


def binary(q, a):
    H = old.entropy((q, 1-q))
    return a*ell(q)-H/(1-q), a*ell(q)+H/q


def band(x, lo, hi):
    check(F(lo) < x.lo <= x.hi < F(hi), "signed interval")
    return [lo, hi]


def table(D):
    return [4+x+D*(2-(x ^ y)-(b ^ y)) for x, y, b in old.bits]


def universal(v, a, D, low, high):
    # At zero the two errors are independent. Integer prices in each subtree
    # force both final contrasts, and the contrast of the preceding prefix.
    l, h = binary(v, a)
    check(ceil(l.lo) == ceil(l.hi) == D and floor(h.lo) == floor(h.hi), "integer support")
    cap = floor(h.hi)
    check(D-1+v.hi*(cap-D) < l.lo, "no compensation by the other child")
    # Whole interval. The ratios and entropy bounds hold pointwise.
    q, b = I(low), I(high)
    L = ell(q).hi
    B = ell(b).lo
    H = old.entropy((q, 1-q)).lo
    lower = a*L-H/(1-q.lo)
    upper = (1+a)*B
    change = (b.hi-q.lo)*max(abs(D-(1+a)*L), abs(D-(1+a)*B))
    check(lower < D-change and D+change < upper, "all final and middle gains")
    # Charge x=0 minus x=1 is -1. Their continuing trials have the same T.
    l0, h0 = binary(old.w[0], a)
    check(l0.hi < -1 < h0.lo, "first bit")
    costs = table(D)
    check(all(ci >= f for ci, f in zip(costs, old.base)), "extra payment nonnegative")
    return dict(total_charges=costs, required_final_contrast=D, max_final_contrast_at_zero=cap)


def prefixes(row, a, costs):
    # Independent backward pass. Pay the actual 0/10 bit prices and the
    # additional charge only on the last edge. Check every conditional mean.
    masses, logs, entropy = row
    gains = {}
    def rec(prefix, subset):
        if len(subset) == 1:
            return I(0)
        k = len(prefix)
        mass = sum(masses[i] for i in subset)
        prices, probs = [], []
        for b in (0, 1):
            js = [i for i in subset if old.bits[i][k] == b]
            probs.append(sum(masses[i] for i in js)/mass)
            surcharge = costs[js[0]]-old.base[js[0]] if k == 2 else 0
            prices.append(1+b+surcharge+rec(prefix+(b,), js))
        logs = list(map(old.log, probs))
        H = -sum(p*l for p, l in zip(probs, logs))
        T = sum(p*c for p, c in zip(probs, prices))-(1+a)*H
        g = [c+a*l-T for c, l in zip(prices, logs)]
        for b in (0, 1):
            gains[prefix+(b,)] = g[b]
        residual = sum(p*f for p, f in zip(probs, g))-H
        check(residual.lo <= 0 <= residual.hi and residual.hi-residual.lo < F("1e-52"),
              "local mean")
        return T
    root = rec((), list(range(8)))
    check(len(gains) == 14, "all prefix edges")
    for idx, bits in enumerate(old.bits):
        x = costs[idx]-sum(gains[bits[:k]] for k in (1, 2, 3))+a*logs[idx]-root
        check(x.lo <= 0 <= x.hi and x.hi-x.lo < F("1e-52"), "whole BORN identity")
    return min(g.lo for g in gains.values()), min(g.hi for g in gains.values())


def differences(rows, a, D):
    table0 = list(map(I, table(D)))
    T0 = old.pressure(table0, rows[0], a)
    def gap(key):
        row = rows[key]
        T = old.pressure(table0, row, a)-T0
        S = T+a*(row[2]-rows[0][2])
        return T, S
    t, s = gap(1160)
    _, m = gap(1028)
    check(t.lo > F(".015"), "pressure sign")
    return {"T_at_1160_gt": ".015",
            "S_at_1160": band(s, "-.00024907", "-.00024905") if a == 1 else
                         band(s, ".0078443", ".0078444"),
            "S_at_1028": band(m, ".0000058775", ".0000058776") if a == 1 else
                         band(m, ".0351310", ".0351311")}


if __name__ == '__main__':
    rows = {k: old.inputs(1, k) for k in [0, 1028, 1160, 5800]}
    v = 1-old.ct.g(1, 0)[2]
    band(v, ".05572", ".05573")
    check(r.hi < F(".501"), "n=44")
    for step in (1028, 1160, 2320, 3480, 4640, 5800):
        increment = old.ct.g(1, step)[2]-(1-v)
        band(increment, 0, ".013")
    qmin = v.lo-r.hi*F(".013")
    check(qmin-F(".013")**2/(4*(1-v.hi)) > F(".048"), "conditional rare lower")
    out = {}
    for a, D in ((F(1), 6), (half, 3)):
        u = universal(v, a, D, ".048", ".056")
        for step in rows:
            check(prefixes(rows[step], a, table(D))[0] > 0, "positive gains")
        # A pooled price can attain its aggregate mean but fail at a prefix.
        pool = old.least_integer(list(rows.values()), a)
        check(prefixes(rows[0], a, [int(c.lo) for c in pool])[1] < 0, "pooled negative control")
        u.update(differences(rows, a, D))
        out[str(a)] = u
    s, c = old.ct.old.base.sincos(26, old.ct.p)
    v = c**2
    check((s*c).hi < 0, "m=-26 has positive orientation")
    band(v, ".00188", ".00189")
    check(F(".75")*v.lo > F(".0014") and F("1.25")*v.hi < F(".0024"), "arc")
    wide = universal(v, half, 7, ".0014", ".0024")
    check(ell(v).lo-7 > 6 and F("1.5")*ell(v).lo-7 > 12, "two positive gains")
    check(3*old.ell.lo*F(".75")*(1-F(".0024")) > 1, "uniform log-odds change")
    print(json.dumps(dict(draft=HEAD, zero_bias_k1=out, oriented_k_minus27=wide,
                          signed_rows_at_k1=True, pooled_price_fails_prefix=True,
                          compulsory_prefixes=False, GR_closed=False),
                     indent=2, sort_keys=True))
