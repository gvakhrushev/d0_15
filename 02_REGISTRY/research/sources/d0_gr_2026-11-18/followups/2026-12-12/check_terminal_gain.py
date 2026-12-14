#!/usr/bin/env python3
"""Replay the two registered cuts on a balanced A88 mixed face. Read-only."""
import argparse
from fractions import Fraction as F
from itertools import product
import json
from math import factorial
from pathlib import Path
import runpy

import check_passive_tag as owner
from check_paired import I, check, prior

DRAFT = "f982c03fde018e473b04109ccfe95ba00e7c79b2"
MAIN = "e9cb61f5be6c67919282c2392d57d5ca57f393dc"
N = 44
Z = F(1, 2**20)
BITS = (0, 1)


def pinned(root):
    pilot = root / owner.transfer.DIRECT
    for name, want in {
        "check_passive_tag.py": "e71c4d4107d5535f641816aa0fd20bb83325ff1e",
        "PASSIVE_TAG_RU.md": "72363231eab8e13ec402122582051138911400c4",
        "check_paired.py": "4cdbbaa0eb18e736b07e9a8d7d2e7020c7250f32",
        "check_a90_transfer.py": "98baef9f4458e7e0166135277f613ae3158c9354",
    }.items():
        check(prior.blob(prior.HERE / name) == want, "draft drift: "+name)
    for name, want in {
        "round71/tariff/MINIMUM_OUTPUT_RU.md": "3e1064508a99baa94876ba4586524516b624a3ec",
        "round87/assembly/DYADIC_WRITER_RU.md": "fd2f4fe8b142dd0af0ef0cab2028d9768ce3966f",
        "round88/assembly/RETURNED_SOURCE_RU.md": "b0dfcb43d7a9dd88239898a32b8c18e71f29c3e2",
        "round88/assembly/check_returned_source.py": "8bb2025eeca204b1065c4743fa1ca002a0386e6b",
        "round89/assembly/AMPLITUDE_PRICE_RU.md": "1564b95b429d6f04f3706f53e60b09a1c6b24ea4",
    }.items():
        check(prior.blob(pilot / name) == want, "pilot drift: "+name)
    check(prior.blob(root / "03_FORMALIZATION/D0/Foundation/EndogenousActionQuantum.lean")
          == "605d451b74d5f76ad9a087f08cdd0af9acf4d9b1", "action interface drift")
    return runpy.run_path(str(pilot / "round88/assembly/check_returned_source.py"))


def face(lib):
    # Compose the existing A88 monomial with a SINGLE common G.
    # Both rail targets are physically called in each loader slot.
    def run(word, control, dirty, flip=0, angle=0):
        for op, idx in word:
            if op == "rot":
                angle += idx
            elif op == "hk":
                dirty ^= control << idx
            elif op == "bk":
                dirty ^= ((dirty >> 4) & 1) << idx
            elif op == "kt":
                if dirty & (1 << idx):
                    angle, flip = -angle, flip ^ 1
            else:
                raise ValueError(op)
        return dirty, flip, angle

    inventory = None
    tests = 0
    for digits in product(BITS, repeat=2):
        source = [("rot", 1)]+lib["compile_product"](digits, [0, 1], 257)
        word = []
        for op, addr in source:
            if op != "hk":
                word.append((op, addr))
                continue
            for target in (addr & ~1, addr | 1):
                for gate in ("PUPU" if target == addr else "PPUU"):
                    word.append(("hk", 4) if gate == "P" else ("bk", target))
        back = lib["reverse"](word)
        signature = (sorted(word), sorted(back))
        if inventory is None:
            inventory = signature
        check(signature == inventory, "named inventory")
        for control, dirty in product(BITS, range(32)):
            result = run(word, control, dirty)
            check(result == lib["run_column"](source, control, dirty)
                  == (dirty, 0, 1+1028*control*digits[0]*digits[1]), "mixed product")
            check(run(back, control, *result) == (dirty, 0, 0), "physical inverse")
            tests += 2
    rotations = sum(abs(i) for op, i in word if op == "rot")
    other = sum(op != "rot" for op, i in word)
    check((rotations, other) == (1029, 204), "operation count")
    return {"columns_in_both_directions": tests, "CX_per_pass_excluding_rotation_routing": other,
            "absolute_G_exponent_per_pass": rotations}


def literal():
    # Keep both initial parity sectors rather than injecting a maximally mixed state.
    fk = prior.native.GOLDEN_FIELD
    a, p = map(fk.from_sympy, (prior.native.A, prior.native.P))
    one, zero = fk.one, fk.zero
    v = (a, p)
    basis = [v, (-p, a)]
    weights = [(one+p**(3*N))/2, (one-p**(3*N))/2]
    w, w1 = weights
    r = w*p**2+w1*p
    pi = (one-r, r)

    def dot(u, t):
        return u[0]*t[0]+u[1]*t[1]

    def turn(t, sign=1):
        return a*t[0]-sign*p*t[1], sign*p*t[0]+a*t[1]

    def turns(t, power):
        for _ in range(abs(power)):
            t = turn(t, 1 if power > 0 else -1)
        return t

    slots, heads = [], []
    for bit in BITS:
        def cx(t):
            return t[::-1] if bit else t
        tail = cx(turn(cx(v)))
        check(dot(v, tail) == a and (not bit or tail == (one, zero)), "actual NC1")
        t, u = turn(cx(v)), cx(turn(cx(turn(v))))
        heads.append(v[bit]*dot(v, tail))
        slots.append(heads[bit]*dot(v, t)**5*dot(v, u))
    check(slots == [a*p**6]*2 and heads == [p, a*p], "tail overlaps")
    c = dot(v, turn(turn(v)))
    check(c == p**3, "conditional probe")
    eq, gram4, gram2 = [], [], []
    for shift in (0, 1028):
        cols = [[turns(t, 1+h*shift) for t in basis] for h in BITS]
        back = [[turns(t, -1-h*shift) for t in [(one, zero), (zero, one)]] for h in BITS]
        probs = [m[0][1]**2 for m in cols]
        check(probs[0] == 4*p**3 and one-probs[0] == p**6, "common angle")
        u = pi[0]*probs[0]+pi[1]*probs[1]
        q = p*probs[0]+p**2*probs[1]
        m2, b2, m4, b4 = {}, {}, {}, {}
        match = zero
        for x, y in product(BITS, repeat=2):
            marker = c if y else one
            m2[x, y] = b2[x, y] = zero
            for h in BITS:
                out = back[h][y]
                check(dot(out, out) == one, "reverse column")
                rho = sum((weights[i]*basis[i][h]**2 for i in BITS), zero)
                bra = sum((weights[i]*basis[i][h]*dot(v, basis[i]) for i in BITS), zero)
                check(rho == pi[h] and bra == w*v[h], "H purification")
                forward = cols[h][x][y]
                m = weights[x]*rho*forward**2
                amp = (weights[x]*dot(v, basis[x])*bra*forward*marker*slots[x]*slots[y])
                m2[x, y] += m
                b2[x, y] += amp*v[h]*dot(v, out)
                match += m*out[y]**2
                final = turn(out, -1)
                for b in BITS:
                    index = (x, h, y, b)
                    m4[index] = m*final[b]**2
                    b4[index] = amp*heads[h]*final[b]*heads[b]
                    probs_h = (one-probs[h], probs[h])
                    check(m4[index] == weights[x]*pi[h]*probs_h[x^y]*probs_h[y^b],
                          "two real conditional trials")
                    check(m4[index] != zero, "support")
            check(m2[x, y] == weights[x]*(u if x^y else one-u), "two-bit marginal")
            check(sum((m4[x, h, y, b] for h, b in product(BITS, repeat=2)), zero)
                  == m2[x, y], "exact coarse readout")
        check(sum(m4.values(), zero) == one, "complete mass")
        eq.append(match)
        check(match == pi[0]*a**2+pi[1]*turns((one, zero), 1+shift)[0]**2,
              "hidden quantum equality tariff")
        for mass, amplitude, store in ((m2, b2, gram2), (m4, b4, gram4)):
            store.append(sum((amplitude[i]**2/mass[i] for i in mass), zero))
        check(gram2[-1] == p**26*w**3*((one-q)**2/(one-u)+c**2*q**2/u), "RC3 two")
        check(gram4[-1] == p**28*w**3*(one+c**2)*(p**2/pi[0]+p**4/pi[1]), "RC3 four")
    check(gram4[0] == gram4[1] and gram2[0] != gram2[1] and eq[0] != eq[1],
          "changed cut cannot be dropped")
    return {"coarse_records": 4, "fine_records": 16, "early_rank": 8,
            "coarse_leaf_rank": 32, "fine_leaf_rank": 128, "exact_marginal_on_both_faces": True,
            "RC3_constant_only_after_fine_registration": True, "all_outcomes_retained": True}


def sincos(k, p):
    s, c, t, a = I(0), I(1), p, p.sqrt()
    while k:
        if k & 1:
            s, c = s*a+c*t, c*a-s*t
        a, t = a*a-t*t, 2*a*t
        k >>= 1
    return s, c


def bounds():
    p = (I(5).sqrt()-1)/2
    delta = p**(3*N)
    s0, c0 = sincos(2, p)
    s, c = sincos(1030, p)
    u0, u1 = s0**2, s**2
    diff = u1-u0
    check(s0.lo > 0 and c0.lo > 0 and c.lo > 0 and s.lo > 0, "positive arcs")
    check(F(".944") < u0.lo < u0.hi < F(".945"), "first angle")
    check(F(".955") < u1.lo < u1.hi < F(".957"), "second angle")
    check(diff.lo > F(".011") and 4*diff.hi < 1-u0.hi, "actual field interval")
    check(F(".94")*p.lo**5 > F(".06") and p.lo**2 > F(".38"), "log odds and r")
    check(2*s.lo*c.lo > F(".40"), "sine angle")
    check(F(".94")*p.lo**2 > F(".06") and
          (2*F(".94")-1)**2 > 4*F(".94")*F(".06"), "root sums for unit range")
    # D of oscillation <=1. In the fine record each switch changes
    # a bounded conditional cost by at most one for each of two trials.
    slope2 = F(".38")*(5-1)
    slope4 = F(".38")*(2*5-2-F(".056"))
    check(p.hi**6 < F(".056"), "n >= 2")
    check(F(".75") < 2*p.lo**2 < 2*p.hi**2 < F(".80"), "beta")
    # Every signed G in both passes paid even using the 11-stage route.
    late = 2*(11*1029+204)+2*26+14+11+4*3+32
    work = 7*delta.hi*late
    beta = F(4, 5)
    heat = 132*2*(beta/11)**32/(F(3, 4)*359*factorial(32)*(1-beta/(11*33)))
    check(late <= 24000 and work < F("5e-23") and heat < F("1e-68"), "budget")
    check(diff.lo*slope2-work-heat > F(".016") and
          diff.lo*slope4-work-heat > F(".033"), "physical gap")
    # No large or uncharged offsets. Shift both branches with paid G^k.
    ladder = {}
    for k, lower in [(1, 5), (39, 12), (322, 23)]:
        y, z = sincos(k+1, p)
        check((y*z).lo > 0 and (y**2*p**lower-z**2).lo > 0, "odds lower bound")
        ladder[str(k)] = lower
    free = F(".40")*(10-F(".056")-2)-F(1, 11)-2*work
    check(free > F("3.08"), "free continuous shift under RC2")
    # At k=322 and n=44 the joint residual quantum test reverses
    # the complete smooth CQ+J slope on the coarse cut.
    y, z = sincos(323, p)
    sy, cy = sincos(322, p)
    check((y**2*p**24-z**2).hi < 0 and (2*y*z).hi < F(".008"), "small arc")
    check((2*sy*cy).lo > F(".95"), "equality test still resolved")
    check(F(".008")*(24+F(".056")+1)-F(".95") < -F(".74"), "opposite slope")
    # For |U-U0| <= v/4, ratios A and B in [0.9,1.1].
    check((F(".5")-p.lo**2)/4/F(".875") < F(".10"), "A and B variation")
    check(F(".9")*(F(".55")-2*p.lo**2)+F(".056")*F("1.1")*2*p.hi**2 < 0,
          "RC3 derivative has the desired sign")
    check(8*Z*4/(1-Z) < F(".38"), "normalized J upper")
    return {"k_to_strict_log_phi_odds_lower": ladder,
            "U_at_zero_between": ["0.944", "0.945"], "U_at_one_between": ["0.955", "0.957"],
            "positive_step_gt": "0.011", "paid_stages_in_difference_le": late,
            "work_pair_lt": "5e-23", "heat_pair_lt": "1e-68",
            "CQ_with_work_clock_and_terminal_range_one_gap_gt": {"two": "0.016", "four": "0.033"},
            "coarse_hidden_equality_slope_divided_by_r_lt_at_k322": "-0.74",
            "conditional_free_common_shift_slope_gt_at_k1": "3.08"}


def tariff():
    # The four assignments of the two error bits on one branch.
    # Since a constant offset vanishes, extrema on range-one tables
    # occur at the vertices of the [0,1] cube.
    found = []
    for u in (F(".94"), F(".957")):
        coefs = (-2*(1-u), 1-2*u, 1-2*u, 2*u)
        vals = [sum(x*y for x, y in zip(coefs, d)) for d in product(BITS, repeat=4)]
        check(max(vals) == -min(vals) == 2*u <= 2, "all fine terminal directions")
        found.append(str(2*u))
    # If true label information is -log_phi P and the completed weights
    # reproduce P, fixed sibling charges cannot have both required gaps.
    # The first odds are 4 phi^3 = 4+8 phi.
    a, b = 4, 8
    norm = a*a+a*b-b*b
    check(norm == -16 and all(abs(norm)**m != 1 for m in (1, 2, 3)),
          "nonunit first odds")
    return {"fine_derivative_operator_norm_on_range_one_at_endpoints": found,
            "norm_of_first_odds_in_Qsqrt5": norm}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    lib = pinned(parser.parse_args().main_root.resolve())
    print(json.dumps({"draft": DRAFT, "pilot": MAIN, "word": face(lib),
                      "registration": literal(), "intervals": bounds(), "tariff": tariff(),
                      "physical_binding_proved": False, "GR_closed": False},
                     indent=2, sort_keys=True))
