#!/usr/bin/env python3
"""A91 passive seed and retained traces. Replay on #334 with a pinned main checkout."""
import argparse
from fractions import Fraction as F
from itertools import product
from math import factorial
from pathlib import Path
import json
import runpy

import check_a90_transfer as transfer
from check_paired import I, bounds, check, prior

OWNER = "e049fde3281797ca03250b93d7eb43dda43e212c"
N = 44
Z = F(1, 2**20)


def pinned(root):
    for name, sha in [
        ("check_a90_transfer.py", "98baef9f4458e7e0166135277f613ae3158c9354"),
        ("check_paired.py", "4cdbbaa0eb18e736b07e9a8d7d2e7020c7250f32"),
        ("check_minimum.py", "7b78a76a007a95cc7ded6f2c3b9e64283b011cd8"),
    ]:
        check(prior.blob(prior.HERE / name) == sha, "changed owner " + name)
    for path, sha in [
        ("round79/heat/COLLECTOR_HEAT_RU.md", "8e2da6698264f704c90844bb22dec8bef8ee9c35"),
        ("round87/assembly/DYADIC_WRITER_RU.md", "fd2f4fe8b142dd0af0ef0cab2028d9768ce3966f"),
        ("round88/assembly/MASKED_PRICE_RU.md", "03e02f08116b332fea65e56a3051fc4320a5b0c6"),
        ("round88/assembly/RETURNED_SOURCE_RU.md", "b0dfcb43d7a9dd88239898a32b8c18e71f29c3e2"),
        ("round88/assembly/check_returned_source.py", "8bb2025eeca204b1065c4743fa1ca002a0386e6b"),
        ("round88/clock/BALANCED_KEY_RU.md", "d348d0ed320baf1f122c0557abc26f77bf1a7162"),
        ("round90/geometry/NAME_FREE_GEOMETRY_RU.md", "f3aa55e2ae4f2531faea3ecb81359e5a1fcd4066"),
        ("round91/clock/PREPARED_COLD_RU.md", "9d4eb802abd6fa06be91c4f6bf61f37eb0a0c9e5"),
        ("round91/clock/check_prepared_cold.py", "d37cebc81478b657f08398b2ddd3067b95c71386"),
    ]:
        check(prior.blob(root / transfer.DIRECT / path) == sha, "changed main " + path)
    return transfer.source(root)


def switch():
    # Full dirty borrow bit in the optional inventory balancer.
    for u, b, t, on in product(range(2), repeat=4):
        x, y = b, t
        for gate in ("PUPU" if on else "PPUU"):
            if gate == "P":
                x ^= u
            else:
                y ^= x
        check((x, y) == (b, t ^ (on & u)), "matched CX on all columns")
    for x, y, active in product(range(2), repeat=3):
        a, b = x, y
        if active:
            b ^= a
            a ^= b
            b ^= a
        check((a, b) == ((y, x) if active else (x, y)), "optional SWAP")


def dyadic(root):
    # Substitute the address-balanced query into the actual published compiler.
    lib = runpy.run_path(str(root / transfer.DIRECT / "round88/assembly/check_returned_source.py"))
    inventory = None
    count = 0
    for bits in product(range(2), repeat=2):
        source = [("rot", 5), ("ht", None), ("rot", -5), ("ht", None)]
        source += lib["compile_product"](bits, [0, 1], 257)
        word = []
        for gate, addr in source:
            if gate != "hk":
                word.append((gate, addr))
                continue
            for target in (addr & ~1, addr | 1):
                for letter in ("PUPU" if target == addr else "PPUU"):
                    word.append(("hk", 4) if letter == "P" else ("bk", target))
        signature = sorted(word)
        if inventory is None:
            inventory = signature
        check(signature == inventory, "physical rail inventory")
        for h, dirty in product(range(2), range(32)):
            k, flip, power = dirty, 0, 0
            for op, j in word:
                if op == "hk":
                    k ^= h << j
                elif op == "bk":
                    k ^= ((k >> 4) & 1) << j
                elif op == "rot":
                    power += j
                elif op in ("ht", "kt"):
                    control = h if op == "ht" else (k >> j) & 1
                    if control:
                        power, flip = -power, flip ^ 1
                else:
                    raise ValueError(op)
            expected = lib["run_column"](source, h, dirty)
            check((k, flip, power) == expected ==
                  (dirty, 0, h*(10+1028*bits[0]*bits[1])), "dirty rails and borrow")
            count += 2
    # Literal G CX G^-1 CX on the initially canonical probe.
    field = prior.native.GOLDEN_FIELD
    a, p = map(field.from_sympy, (prior.native.A, prior.native.P))
    for bit in (0, 1):
        x, y = a, p
        for sign in (1, -1):
            x, y = a*x-sign*p*y, sign*p*x+a*y
            if bit:
                x, y = y, x
        check(a*x+p*y == (p**3 if bit else field.one), "one-bit mark")
    for x in (F(2), F(11, 5)):
        lower = sum((-1)**i*x**(2*i+1)/factorial(2*i+1) for i in range(4))
        check(lower > F(3, 4), "sine on arc")
    return {"mixed_face_columns_with_borrow": count, "marked_overlap": "p^3",
            "active_signal_bits": 2, "sine_lower": "3/4",
            "all42_scope": "analytic central secants on the A87 stratum only"}


def joint_record():
    # The T seed is physically copied before its last turn. For each T
    # input the two possible H columns contribute incoherently to Pr(T=1).
    p = (I(5).sqrt()-1)/2
    sin_one_lower = sum(F((-1)**i, factorial(2*i+1)) for i in range(4))
    low = p**2+p**2*(sin_one_lower**2-p**2)
    high = (1+p**2)/2
    check(low.lo > F(".505") and high.hi < F(".70"), "joint event range")
    check(p.lo**2*F(3, 4) > F(".28"), "joint angular slope")
    check(13*p.lo > 8 and p.hi < F(2, 3), "1/3 < ln(phi) < 1/2")
    check(F(".28")*2*F(2, 101) > F(".01"), "joint CQ lower slope")
    check(2*p.hi/(1+p.lo**2) < F(".90") and F(".28")*F(".10")/2 > F(".01"),
          "positive sum lower slope")
    # Independent exact check of both conditional probabilities. Use the literal mixed monomial angles on all columns.
    fk = prior.native.GOLDEN_FIELD
    a, g = map(fk.from_sympy, (prior.native.A, prior.native.P))
    v = [(a, g), (-g, a)]
    w = [(fk.one+g**(3*N))/2, (fk.one-g**(3*N))/2]
    r = w[0]*g**2+w[1]*g
    check(r+r == fk.one-g**(3*N+3), "biased H activation")
    for power in (10, 1038):
        rot = list(v)
        for _ in range(power):
            rot = [(a*x-g*y, g*x+a*y) for x, y in rot]
        q = g**2+r*(rot[0][1]**2-g**2)
        record = []
        for j in (0, 1):
            prob = sum((w[i]*(v[i][0]**2*v[j][1]**2+v[i][1]**2*rot[j][1]**2)
                        for i in (0, 1)), fk.zero)
            check(prob == (q if j == 0 else fk.one-q), "conditional click")
            record.append(w[j]*prob)
        check(sum(record, fk.zero) == w[1]+g**(3*N)*q, "unconditional click")
    return {"archived_bits": 2, "q_conditional_between": ["0.505", "0.70"],
            "CQ_slope_gt": "0.01", "fixed_0_10_root_price_slope_gt": "0.01",
            "extra_births": 7, "extra_square_stages": 26}


def registered():
    # The two actual CX,G,CX instruments are on the two A79 sharp
    # heads. The tails and the full four conditional ranges are kept.
    fk = prior.native.GOLDEN_FIELD
    a, p = map(fk.from_sympy, (prior.native.A, prior.native.P))
    one, zero = fk.one, fk.zero
    cols = [(a, p), (-p, a)]
    v = cols[0]
    w = [(one+p**(3*N))/2, (one-p**(3*N))/2]

    def dot(x, y):
        return x[0]*y[0]+x[1]*y[1]

    def turn(x):
        return (a*x[0]-p*x[1], p*x[0]+a*x[1])

    bank = []
    for bit in (0, 1):
        def cx(x):
            return x[::-1] if bit else x
        tail = cx(turn(cx(v)))
        check(dot(tail, tail) == one and dot(v, tail) == a, "literal NC1")
        check(not bit or tail == (one, zero), "dark 11")
        # A79 sharp head plus five t and one u, then its NC1 tail.
        t, u = turn(cx(v)), cx(turn(cx(turn(v))))
        bank.append(v[bit]*dot(v, t)**5*dot(v, u)*dot(v, tail))
    check(bank == [a*p**6]*2, "both registered archive slots")
    c = dot(v, turn(turn(v)))
    check(c == p**3, "probe")
    for power in (10, 1038):
        rot = list(cols)
        for _ in range(power):
            rot = [turn(x) for x in rot]
        q = p**3+p**2*rot[0][1]**2
        u = p**2+(w[0]*p**2+w[1]*p)*(rot[0][1]**2-p**2)
        mass, amp = {}, {}
        for x, y in product(range(2), repeat=2):
            m, b = zero, zero
            for i, control in product(range(2), repeat=2):
                # H parity i, T parity x, H control, actual T archive y.
                basis = rot if control else cols
                forward = cols[i][control]*basis[x][y]
                reverse = v[control]*basis[0][y]
                m += w[i]*w[x]*forward**2
                b += w[i]*w[x]*dot(v, cols[i])*dot(v, cols[x])*forward*reverse
            mass[x, y] = m
            amp[x, y] = b*bank[x]*bank[y]*(c if y else one)
            check(m == w[x]*(u if x != y else one-u), "actual leaf mass")
            expected = p**13*w[0]**2*(one-q if not y else c*q)
            check(amp[x, y] == (zero if x else expected), "unnormalized return")
        check(sum(mass.values(), zero) == one, "all paid leaves")
        gram = sum((amp[j]**2/mass[j] for j in mass), zero)
        exact = p**26*w[0]**3*((one-q)**2/(one-u)+c**2*q**2/u)
        check(gram == exact and gram != sum((t*t for t in amp.values()), zero),
              "RC3 must normalize every nonzero column")
    # Uniform analytic bounds on [1,1.1], with r=8 and n>=2.
    p = (I(5).sqrt()-1)/2
    s_hi = sum((-1)**i*F(11, 10)**(2*i+1)/factorial(2*i+1) for i in range(3))
    check(s_hi**2 < F(".80") and (p.hi**2+F(".80"))/2 < F(".60"), "u upper")
    check(F(".76") < 2*p.lo**2 and 2*p.hi**2 < F(".77") and p.hi**6 < F(".056"),
          "slope constants")
    bracket = F(".625")-F(".76")+F(".056")*F(".77")
    check(bracket*F(".75") < -F(".06"), "strict RC3 orientation")
    lo = Z*p.lo**26*F(".06")
    hi = 8*Z*p.hi**26*4/(1-Z)
    check(lo > F("2e-13") and hi < F("2e-10"), "raw rank-eight J")
    check(8*Z*p.hi**26*(60/(1-Z)+16*Z/(1-Z)**2) < F("1e-8"), "second derivative")
    check(F(3, 2)**7*p.hi**6 < 1, "log_phi(3/2)")
    check((F(".056")+F(6, 7)-1)*F(".28")+hi < -F(".02"), "equality tariff")
    beta = F(4, 5)
    heat = 132*2*(beta/11)**32/(F(3, 4)*359*factorial(32)*(1-beta/(11*33)))
    check(heat < F("1e-68"), "both Hodge degrees")
    return {"old_rank": 8, "retained_leaf_rank": 32, "positive_records": 4,
            "raw_J_angular_slope_between": ["2e-13", "2e-10"],
            "CQ_plus_J_angular_slope_gt": "0.01", "with_equality_tariff_slope_lt": "-0.02",
            "unscaled_heat_pair_lt": "1e-68", "N_after_registration": 32,
            "unnormalized_gram_rejected": True}


def columns():
    # Real native algebra. Never take a floating difference of two near-unit determinants.
    prior.native_check(prior.DIRECT[0], False)
    k = prior.native.GOLDEN_FIELD
    a, p = map(k.from_sympy, (prior.native.A, prior.native.P))
    zero, one = k.zero, k.one
    check(a*a == p and p+p*p == one, "Golden normalization")

    def turn(w, sign=1):
        x, y = w
        return (a*x-sign*p*y, sign*p*x+a*y)

    def dot(x, y):
        return sum((u*v for u, v in zip(x, y)), zero)

    v = (a, p)
    # A79 with a physical clean zero and seven live outputs per archived bit.
    archive = []
    for bit in (0, 1):
        def flip(z):
            return z[::-1] if bit else z
        r = flip(turn(v, -1))
        t = turn(flip(v))
        u = flip(turn(flip(turn(v))))
        archive.append(dot(v, r)*dot(v, t)**5*dot(v, u))
        check(r[bit] == one and r[1-bit] == zero, "sharp label")
    check(archive == [p**6]*2, "both passive A79 columns")
    probe = v
    for _ in range(8):
        probe = turn(probe)
    c = dot(probe, v)
    w = [one, zero]
    for _ in range(N):
        w = [w[0]*p+w[1]*p*p, w[1]*p+w[0]*p*p]
    check(w[0]+w[1] == one and w[0]-w[1] == p**(3*N), "actual parity law")
    # Positive Z Z G and Z G Z give opposite turns. Both macros use
    # the same resident PORT, two SWAPs and four SourceI gates.
    for sign, word in [(1, "ZZG"), (-1, "ZGZ")]:
        for z in [(one, zero), (zero, one)]:
            u = z
            for op in word:
                u = turn(u) if op == "G" else (u[0], -u[1])
            check(u == turn(z, sign), "balanced physical rotation")

    def input_word(x):
        bits = [turn((zero, one) if x & (1 << i) else (one, zero)) for i in range(3)]
        return [bits[0][j & 1]*bits[1][(j >> 1) & 1]*bits[2][j >> 2] for j in range(8)]

    def run(vec, sign):
        # A91: G_low, CX(low,high), G_middle^(+/-1), CX(middle,low).
        v1 = list(vec)
        for i in range(0, 8, 2):
            v1[i], v1[i+1] = turn(v1[i:i+2])
        v2 = [v1[i ^ (4 if i & 1 else 0)] for i in range(8)]
        for i in (0, 1, 4, 5):
            v2[i], v2[i+2] = turn((v2[i], v2[i+2]), sign)
        return [v2[i ^ (1 if i & 2 else 0)] for i in range(8)]

    old = input_word(0)
    xmass = []
    for x in range(8):
        j = bin(x).count("1")
        xmass.append(w[0]**(3-j)*w[1]**j)
    check(sum(xmass, zero) == one, "all seeds")
    q, wrong, marg = [], [], []
    for sign in (-1, 1):
        col = [run(input_word(x), sign) for x in range(8)]
        for x, y in product(range(8), repeat=2):
            check(dot(col[x], col[y]) == (one if x == y else zero), "unitary")
        weighted, uniform = [zero]*8, [zero]*8
        cold, missing_tag = zero, zero
        for x, h in product(range(8), repeat=2):
            # The reverse word contributes the original column, not a second
            # independently prepared copy. All 64 seed/log pairs are retained.
            weight = archive[h & 1]*archive[(h >> 1) & 1]*archive[h >> 2]
            term = xmass[x]*col[0][h]*col[x][h]*weight*(c if h == 5 else one)
            cold += dot(old, input_word(x))*term
            missing_tag += old[x]*term
            weighted[h] += xmass[x]*col[x][h]**2
            uniform[h] += col[x][h]**2
        q.append(col[0][5]**2)
        check(cold == w[0]**3*p**18*(one-(one-c)*q[-1]), "passive contraction")
        check(uniform == [one]*8 and sum(weighted, zero) == one, "all logs")
        check(missing_tag != cold, "omitting tag turn must change cold return")
        wrong.append(missing_tag)
        marg.append(weighted)
    check(q == [4*p**4, 4*p**4*(one-4*p**3)], "two A91 values")
    check(wrong[0]**2 != wrong[1]**2, "omitted tag is not constant")
    check(marg[0] != marg[1], "finite parity error was not rounded away")
    return {"early_columns": 8, "logs_per_column": 8, "exact_field": "Q(sqrt(p))",
            "native_marker_columns": 64, "omitting_tag_turn_changes_return": True}


def small():
    p = (I(5).sqrt()-1)/2
    c = 2*(2*(2*p-1)**2-1)**2-1
    delta = p**(3*N)
    w = (1+delta)/2
    q0, q1 = 4*p**4, 4*p**4*(1-4*p**3)
    check(F(".57") < c.lo < c.hi < F(".59"), "positive slope")
    def det(q):
        return 1-Z+Z*p**36*w**6*(1-(1-c)*q)**2
    t = (det(q1)-det(q0))/det(q0)
    check(t.lo > 0, "orientation")
    # 14 forward, 24 reverse, three 26-gate writers, 24 + 6 probe.
    stages = 14+24+3*26+30
    eps = 3*delta.hi
    work = stages*eps
    # Report range one; entropy in base phi. Each log probability > 1/16.
    check(eps < F(1, 16), "probability floor")
    cq = 7*eps  # 16 < phi^6
    check(16*p.hi**6 < 1, "entropy oscillation")
    beta = F(4, 5)
    age = 24
    tail = 2*(beta/11)**age/factorial(age)/(1-beta/(11*(age+1)))
    heat = 132*tail/(359*F(3, 4))
    check(F(3, 4) < 2*p.lo**2 < 2*p.hi**2 < beta, "heat beta")
    error = work+heat+cq
    # Optional local vertex entropy. d <= 8, TV <= eps, ln(8/eps) < 100.
    check(8 < 2**100*eps and p.hi < F(2, 3), "entropy scale")
    # ln(phi) > 1/3 since phi > 3/2 and ln(1+x) >= x/(1+x).
    local_info = 3*101*stages*eps
    check(local_info < F("3.5e-23"), "local entropy budget")
    j = I(t.lo/(1+t.lo), t.hi)
    check(10**8*error < j.lo, "normalized uncertainty")
    check(j.lo-error-local_info > F("1.802349e-16"), "vertex entropy")
    joint = w**3*(q0-q1)
    check(joint.lo > F(".0688") and j.hi+error-joint.lo < 0, "reference-access reversal")
    return {"n": N, "late_stages": stages, "J_negative_turn_minus_positive_turn": bounds(
            "J", j, "1.80235034e-16", "1.80235036e-16"),
            "price_gap_with_optional_record_term": bounds(
                "total", I(j.lo-error, j.hi+error), "1.80235034e-16", "1.80235036e-16"),
            "work_bound_lt": bounds("work", I(work), "0", "1.14e-25")[1],
            "heat_bound_lt": bounds("heat", I(heat), "0", "1e-50")[1],
            "record_bound_lt": bounds("record", I(cq), "0", "5.5e-27")[1],
            "extra_vertex_entropy_bound_lt": "3.5e-23",
            "joint_tariff_reverses_sign": True, "joint_gap_gt": ".0688"}


def distributed():
    # One input. Grant full dephased labels for all touched groups.
    # Residual quantum states in each label sector are prepared locally.
    m, groups, n = 3, 4, 54
    p = (I(5).sqrt()-1)/2
    delta = p**(3*n)
    w = [(1+delta)/2, (1-delta)/2]
    for seen in range(groups+1):
        norm = I(0)
        for prefix in product(range(2), repeat=seen):
            mass = [I(0), I(0)]
            for tail in product(range(2), repeat=groups-seen):
                x = prefix+tail
                mass[sum(x) % 2] += w[1]**sum(x)*w[0]**(groups-sum(x))
            gap = mass[sum(prefix) % 2]-mass[1-sum(prefix) % 2]
            norm += gap
        # When several groups are missing, the difference may be below the
        # 80-digit working grid. For the sharp case one hidden group suffices.
        exact = delta**(groups-seen)
        check(norm.lo <= exact.hi and exact.lo <= norm.hi, "retained subset")
        if seen == groups-1:
            check(0 < norm.lo <= norm.hi < F("2e-34"), "worst leak")
        if seen == groups:
            check(norm.lo > F(".99"), "complete access")
    c = 2*(2*(2*p-1)**2-1)**2-1
    k = Z*p**36*w[0]**(2*m*groups)
    def det(q):
        return 1-Z+k*(1-(1-c)*q)**2
    a, b = 4*p**4, 4*p**4*(1-4*p**3)
    x = (det(b)-det(a))/det(a)
    error = m*(146+7)*delta.hi+F("1e-50")
    check(x.lo/(1+x.lo)-error > F("6.87e-22") and x.hi+error < F("6.88e-22"),
          "distributed signal")
    check(10**7*error < x.lo/(1+x.lo), "distributed gain")
    return {"n": n, "groups_per_bit": groups, "copies_per_group": groups,
            "allowed_extra_wires_per_charge": groups-1,
            "price_gap_with_optional_record_term": ["6.87e-22", "6.88e-22"]}


def a90(root):
    pilot, slots = pinned(root)
    p = (I(5).sqrt()-1)/2
    lam = -(1099527356400+824647876594*p)/68720525311
    e = 2*(4*p*transfer.angle(448, p))**2
    g = p**3*slots["clearing_denominator"]/65536/(1 << slots["coherent_address_bits"])
    d = transfer.angle(158 << 20, p)/32
    check(d.lo > 0 and g.lo > 0, "real pulse")
    # Physical background coin is retained. Use the published source and
    # exact cleared slots. Do not use the economic sum of square roots.
    profiles = [transfer.materialize(pilot, dens)[0] for dens in
                ((100, 100), (128, 128), (100, 128))]
    transfer.solve(profiles, slots)
    eta, b = 5*p**3/256, 2*p**3*F(11, 16)
    rows = {}
    for key, rho in zip(("AA", "BB", "AB"), profiles):
        sig = []
        for j in (0, 1):
            mu = b+eta*e*(1+j)
            ell = [rho[j]-2*lam*(m-b)/eta for m in (0, 1)]
            s = (1-mu)*ell[0]+mu*ell[1]
            check(s.lo > 0 and (s-rho[j]+2*lam*e*(1+j)).lo <= 0 <=
                  (s-rho[j]+2*lam*e*(1+j)).hi, "both recorded rows")
            for l in ell:
                check(2*d.hi*g.hi*max(abs(l.lo), abs(l.hi)) < F("1e-7"), "all probabilities")
            sig.append(s)
        sig.append(sum(sig))
        for s in sig:
            t = d.hi*g.hi*s.hi/2  # alpha <= 1
            u = 2*Z*t/(1-Z)
            check(0 < t < F("5e-12") and u < 1, "centered step")
            check(Z*t*t/(1-Z)+u*u/(3*(1-u*u)) < F("3e-29"), "relative log error")
        def decimal(k):
            return f"{k // 10**10}.{k % 10**10:010d}"
        rows[key] = [[decimal(int(s.lo*10**10)), decimal(-int(-s.hi*10**10//1))] for s in sig]
    return {"row_enclosures_0_1_sum": rows, "relative_J_secant_error_lt": "3e-29",
            "applies_if_balanced_prepared_word_exists": True, "full_A90_tape_built": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("main_root", type=Path)
    root = parser.parse_args().main_root.resolve()
    inputs = a90(root)
    switch()
    print(json.dumps({"draft_input": OWNER, "main": transfer.MAIN, "columns": columns(),
                      "small": small(), "distributed": distributed(), "dyadic": dyadic(root),
                      "joint_record": joint_record(), "geometric": inputs,
                      "registered": registered(), "physical_price_selected": False,
                      "GR_closed": False}, indent=2, sort_keys=True))
