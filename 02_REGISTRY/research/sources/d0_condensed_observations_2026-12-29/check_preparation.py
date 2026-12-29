#!/usr/bin/env python3
"""Exact checks for PREPARATION_RU.md over Q and Q[p], no simulation."""
from collections import Counter
from fractions import Fraction as F

from check_precision_cost import G, ONE, P, ZERO, length, prefix, require, scale, square, total, words
from check_order_price import fib


def equal_pair(counts):
    n = sum(counts.values())
    return sum(F(k, n)**2 for k in counts.values())


def blocks(limit=18):
    # Reader knows the sequence of cut budgets j. All chosen words,
    # including crossings, have to remain independently recoverable.
    h_max, bits = 0, 0
    for j in range(1, limit+1):
        leaves = sorted(words(j))
        k = len(leaves).bit_length()-1
        code = leaves[:2**k]
        require(len(leaves) == fib(j+2), "cut")
        require(len(code) <= len(leaves) < 2*len(code), "maximal binary input")
        require(len(set(code)) == 2**k, "all challenges")
        h_max += j+1
        bits += k
        require(G(2**(bits+j))*scale(h_max-j) >= ONE, "total challenge rate")
        for h in range(j+1):
            partial = Counter(prefix(w, h) for w in code)
            require(set(partial) <= words(h), "coarsen")
            require(equal_pair(partial) <= F(max(partial.values()), len(code)), "labels")
        require(equal_pair(Counter(code)) == F(1, len(code)), "full block")
    return h_max, bits


def comparison():
    # Two unrelated preparations with correlated internal evidence.
    cases = 0
    for k in range(2, 21):
        for width in range(1, 8):
            hidden = Counter()
            visible = Counter()
            old = Counter()
            for i in range(k):
                for j in range(1, 6):
                    w = (i+1)*j
                    y = (i//width, (i+j) % 3)
                    r = i % width
                    hidden[y, r] += w
                    visible[y] += w
                    old[i] += w
                    require(y[0]*width+r == i, "old question")
            require(equal_pair(visible) <= width*equal_pair(hidden) <= width*equal_pair(old),
                    "arbitrary auxiliary memory")
            cases += 1
    return cases


def clocks():
    # Collision on a cost cut. A fair first letter alone changes all initial
    # predictions while keeping the normalized collision bounded.
    for h in range(1, 13):
        w = words(h)
        long = G(fib(h))*scale(h+1)
        gold = total(scale(2*length(u)) for u in w)
        require(gold == scale(h)*(ONE-long+P*long), "projective cut")
        biased = total(G(F(1, 4))*scale(2*length(u[1:])) for u in w)
        require(G(len(w))*biased >= ONE and biased <= G(2)*scale(h), "bounded rate")
        require(total(G(F(1, 2))*scale(length(u[1:])) for u in w if u[0] == "A")
                == G(F(1, 2)), "first letter")
    # Uniform input, unknown initial label. Cauchy is tight when all old
    # inputs are packed evenly into the available auxiliary alphabet.
    for k in range(1, 10):
        for b in range(1, 6):
            require(equal_pair(Counter(i//b for i in range(k*b))) == b*F(1, k*b),
                    "sharp side-information loss")


half = G(F(1, 2))
reserve = {"R": {"A": P, "B": square(P)},
           "O": {"U": half*(ONE+P), "V": half*square(P)}}


def first(q):
    # Only the stored mark and one fresh letter are known at this instant.
    return half if q[0] == q[1] else G(F(3, 4))


def triples(state, old, fresh):
    """A single transition. Returned words exclude any initial mandatory 0."""
    if state == "O":
        if fresh == "AB":
            return {("AB", old): ONE}
        new = "A" if (old == "U") == (fresh != "BA") else "B"
        return {("AA", new): half, ("B", new): half}
    q = old+fresh
    p0 = first(q[:2])
    j = q.count("B")
    if j in (0, 3):
        new = "U" if j == 0 else "V"
        return {("AAB", new): p0, ("BB", new): ONE-p0}
    new = "A" if j == 1 else "B"
    return {("AAA", new): half*p0, ("AB", new): half*p0, ("BA", new): ONE-p0}


def block_identity():
    # The output word and the mark have the required joint law. Check all
    # input rows, including agreement with the already released first answer.
    for state, d in reserve.items():
        aggregate = {}
        for old, mu in d.items():
            for z in ("AA", "AB", "BA", "BB"):
                row = triples(state, old, z)
                require(total(row.values()) == ONE and min(row.values()) > ZERO, "row")
                for w in row.values():
                    require(w.b == 0 and (w.a*8).denominator == 1, "at most 3 fair bits")
                if state == "R":
                    released = total(v for (u, _), v in row.items() if u[0] == "A")
                    require(released == first(old+z[0]), "causal release")
                for key, v in row.items():
                    aggregate[key] = aggregate.get(key, ZERO)+mu*scale(length(z))*v
        horizon = 3 if state == "R" else 2
        desired = {}
        for w in words(horizon):
            end = "R" if length(w) == horizon else "O"
            for new, mu in reserve[end].items():
                desired[w, new] = scale(length(w))*mu
        require(aggregate == desired, ("all three ticks", state))


def sources(h):
    return 0 if not h else 2*h//3+1


def live(h):
    return 0 if not h else (2*h+2)//3+1


def source_budget():
    block_identity()
    for h in range(1, 150):
        k = sources(h)
        q = G(fib(h+1))*scale(-h)+G(fib(h))*scale(-h-1)
        require(3*(k-1) <= 2*h < 3*k, "integer threshold")
        require(scale(-2*h) < q <= scale(-3*k), "signed budget")
        m, delta = divmod(h, 3)
        require(1+2*m+int(delta == 2) == k, "known final depth")
        require(live(h)-k == int(delta != 0), "online premium")
        require(0 <= live(h)-live(h-1) <= (2 if h == 1 else 1), "fresh calls")
    # For the last 1 or 2 ticks use the ready mark, then one fresh letter.
    for state in reserve:
        for d in (1, 2):
            remaining = d-int(state == "O")
            out = {}
            for old, prob in reserve[state].items():
                for raw in ("A", "B"):
                    w = prefix((old if state == "R" else "") + raw, remaining)
                    out[w] = out.get(w, ZERO)+prob*scale(length(raw))
            require(out == {w: scale(length(w)) for w in words(remaining)}, "suffix")
    # At a record with all early answers A, a single golden input is forced:
    # q_A p + q_B (1-p) = p with rational q_A,q_B.
    require([sources(h) for h in (1, 2, 3, 4)] == [1, 2, 3, 3], "first plateau")
    return [sources(h) for h in range(1, 10)], [live(h) for h in range(1, 10)]


if __name__ == "__main__":
    print("OK recovery and independent pairs:", comparison())
    clocks()
    print("OK fair input blocks (guaranteed horizon, bits):", blocks())
    print("OK exact block machine and schedules (known, online):", source_budget())
