"""Exact archive-duration tests on the paid 11-stage ZC12c clock.

No hidden axis, intermediate positive answer, phase label or active
waiting time occurs in the two reported events. Durations count visits
to Q including the first. Powers lie in Z[a], a^4+a^2=1, p=a^2.
"""
from fractions import Fraction

from check_tag_journal import apply, bracket, density_step, higher, merge, neg, total
from check_tag_selection import (
    D, H, I, P, Z, add, check, complement, cut_data, hs2,
    mul, paid_clock, product, scale, trace,
)


def entry(yes, no, start):
    # start[t] is the subnormalized density already on the active side.
    # All durations of the active visit are summed. A^T vanishes here.
    size = len(yes)
    out = [{} for _ in range(size)]
    for t, state in enumerate(start):
        for j in range(t, t+size):
            k, k1 = j % size, (j+1) % size
            out[k1] = merge(out[k1], apply(no[k], state))
            state = apply(yes[k], state)
            if not state:
                break
        check(not state, "an active history did not end")
    check(mass(start) == mass(out), "no postselection at archive entry")
    return out


def mass(states):
    return add(*(total(y) for y in states))


def shifted(ops, x):
    v = [apply(op, y) for op, y in zip(ops, x)]
    return v[-1:] + v[:-1]


def sparse(matrix):
    return {(i, j): v for j, col in enumerate(matrix) for i, v in col.items()}


def tests(extra, k):
    w, _ = paid_clock()
    T = len(w)
    _, _, active, cuts = cut_data(w, extra)
    yes = [density_step(product(cuts[(t+1) % T], u)) for t, u in enumerate(w)]
    no = [density_step(product(complement(cuts[(t+1) % T]), u)) for t, u in enumerate(w)]
    x = entry(yes, no, [{(0, 0): I}]+[{} for _ in range(T-1)])
    for _ in range(18):
        x = shifted(no, x)
    check(mass(x) == I, "first waiting time >= 19")
    y = shifted(yes, x)
    x = shifted(no, x)
    hit = mass(y)
    check(hit == (H if k else Z), "first waiting time exactly 19")
    check(add(hit, mass(x)) == I, "19th transition includes both results")
    y = entry(yes, no, y)
    for _ in range(22):
        y = shifted(no, y)
    pair = mass(y)
    check(pair == (H if k == 1 else Z), "first 19 and second >= 23")

    # Start the Q visit also with the unnormalized incoming flux, whose
    # origin is the stationary identity, independently of the pure run.
    flux = shifted(no, list(map(sparse, cuts)))
    f = add(*(hs2(product(complement(cuts[(t+1) % T]), product(u, cuts[t])))
              for t, u in enumerate(w)))
    rank = add(*(trace(c) for c in cuts))
    q = add(scale(D*T, I), neg(rank))
    check(mass(flux) == f == add(I, mul(P, P), scale(k, I)), "flux = feedback trace")
    check(rank == scale(4 if k == 0 else 6, I), "whole active rank")
    check(add(*(trace(c) for c in active)) == scale(4, I), "working rank")
    archive = [sparse(complement(c)) for c in cuts]
    state = archive
    run, exited = flux, [{} for _ in cuts]
    cum = Z
    for j in range(1, 181):
        cum = add(cum, mass(run))
        exited = [merge(u, v) for u, v in zip(exited, shifted(yes, run))]
        state, run = shifted(no, state), shifted(no, run)
        check(add(cum, mass(state)) == q, "finite survival telescope")
        check(add(mass(exited), mass(run)) == f, "finite exit law")
        if j in (1, 19, 79, 180):
            check(run == [merge(a, {pos: neg(b) for pos, b in s.items()})
                          for a, s in zip(state, shifted(no, state))],
                  "B^j flux (B*)^j equals difference of two powers")
    low, high = bracket(f)
    waiting = Fraction(q[0], 1)/high, Fraction(q[0], 1)/low
    check(waiting[1]-waiting[0] < Fraction(1, 10**18), "delay enclosure")
    print("K", k, "rank P", rank[0], "P[19], P[19,>=23]", hit, pair,
          "mean", f"{float(waiting[0]):.10f}", "180-step remainder",
          f"{float(bracket(mass(state))[1]):.8f}")
    return waiting


def duration_pattern(s):
    check(s[0] == "1" and s[4] == "0", "only one root at phase zero")
    return [len(t) for t in (s*4).split("1") if t]


def integer_control():
    # A cyclic shift on 8 axes split into four phases of width two.
    # On phase t the reached axis is t, the reserve is t+4.
    u, v = "11100100", "11100111"
    check(u[:4] == v[:4] == "1110", "same first pass")
    check(duration_pattern(u) == [2]*8 and duration_pattern(v) == [2]*4,
          "identical constant process of positive archive visits")
    check((u.count("10"), v.count("10")) == (2, 1), "different feedback traces")
    check((u.count("0"), v.count("0")) == (4, 2), "different archive ranks")
    print("rational control", u, v, "same duration 2, K=1 and K=0")


def golden_gap():
    # At the paired field probe M0 = b(1+2 p^3). Use the exact
    # quadratic norm, including pairs with the same rank but different K.
    size, b = 28, 2
    pairs = [(q, k) for q in range(1, size+1) for k in range(size)
             if not higher(add(scale(b, add(I, scale(2, H))), scale(k, I)), scale(q, I))]
    count = 0
    for i, (q, k) in enumerate(pairs):
        for r, l in pairs[:i]:
            a = q*l-r*k-3*b*(q-r)
            c = 2*b*(q-r)
            check(abs(a*a-5*c*c) >= 1, "nonzero integer norm")
            check(abs(a)+Fraction(9, 4)*abs(c) <= 9*size**2, "conjugate bound")
            count += 1
    print("quadratic gap", len(pairs), "possible pairs,", count, "separations")


def borderline():
    # A compulsory empty position at 3 on a 4-phase, width-2 clock.
    # At position 1 the early refusal never reaches the all-yes branch.
    q = Fraction(2, 3)
    d, l, b, r = 8, 2, 1, 1
    base = b+q
    observed = 2
    e0_gap = 1-q
    penalty = Fraction((l-1)**2*l, 2)/e0_gap
    check((d-l*r-b)/base == Fraction(d-r-b, observed) == penalty == 3,
          "strict archive reserve is necessary in the free-rank criterion")
    check(observed-base == 1-q and (1-2*q)**2 > 0, "wrong price with successful tag")


if __name__ == "__main__":
    shortest = [tests(i, k) for k, i in enumerate((0, 4, 8))]
    check(all(y[1] < x[0] for x, y in zip(shortest, shortest[1:])), "strict separation")
    integer_control()
    golden_gap()
    borderline()
