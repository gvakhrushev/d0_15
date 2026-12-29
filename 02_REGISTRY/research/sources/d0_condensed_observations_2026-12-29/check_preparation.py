#!/usr/bin/env python3
"""Exact checks for PREPARATION_RU.md over Q and Q[p], no simulation."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import isqrt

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


def dyadic_deadlines(n):
    """Smallest b(h) with 2^b >= phi^h, exactly, via Lucas integers."""
    luc0, luc1 = 2, 1
    widths = [0]
    for h in range(1, n+1):
        whole = luc1 - int(h % 2 == 0)
        widths.append(whole.bit_length())
        luc0, luc1 = luc1, luc0+luc1
    return widths


def demand(plan):
    """Initial prefix counts at each paid time for full coverage."""
    H = len(plan)-1
    d = [1 << (v-u) for u, v in zip(plan, plan[1:])] + [1]
    r = [1]*(H+2)
    for h in reversed(range(H)):
        b = (r[h+2]+d[h+1]-1)//d[h+1]
        r[h] = (r[h+1]+b+d[h]-1)//d[h]
    return r


def direct(n, plan, h=0, cells=1):
    """Independent enumeration of the split amounts for tiny trees."""
    if h >= n:
        return cells >= 1
    now = cells << (plan[h+1]-plan[h])
    extra = plan[h+2]-plan[h+1] if h+1 < n else 0
    return any(direct(n, plan, h+1, j) and direct(n, plan, h+2, (now-j) << extra)
               for j in range(1, now))


def source_depth():
    horizons = (1, 2, 3, 4, 8, 16, 32, 64, 128, 256, 1024, 4096, 16384, 65536)
    plan = dyadic_deadlines(horizons[-1])
    for h in range(1, 80):
        require(G(2**(plan[h]-1))*scale(h) < ONE <= G(2**plan[h])*scale(h), "integer plan")
    small = 0
    for H in range(1, 7):
        for shifts in product(range(2), repeat=H):
            b = [0]
            for step in shifts:
                b.append(b[-1]+step)
            needed = demand(b)[0]
            for stock in {needed-1, needed}:
                require(direct(H, b, cells=stock) == (stock >= needed), "exact start stock")
                small += 1
    table = {h: (demand(plan[:h+1])[0]-1).bit_length() for h in horizons}
    return small, table


def round_count(m):
    # Nearest integer to p*m using a single exact integer square root.
    # p*m+1/2 = (sqrt(5)*m - m + 1)/2.
    return (isqrt(5*m*m)-m+1)//2


def online_dyadic(limit=16):
    base = dyadic_deadlines(limit+2)
    b = [3+v+2*i.bit_length() for i, v in enumerate(base)]
    stack = [("", 1 << b[0])]
    splits = 0
    while stack:
        w, cells = stack.pop()
        s = length(w)
        density = G(F(cells, 1 << b[s]))*scale(-s)
        require(G(F(3, 4)) <= density <= G(F(5, 4)), "uniform relative accuracy")
        if s >= limit:
            continue
        M = cells << (b[s+1]-b[s])
        j = round_count(M)
        err = G(j)-P*G(M)
        require(0 < j < M and -half < err < half, "both children available")
        require(abs(j*j+j*M-M*M) >= 1, "nonzero norm")
        for letter, count in (("A", j), ("B", M-j)):
            t = s+length(letter)
            d = 1 << (b[t+1]-b[s+1])
            next_m = d*count
            nearest = round_count(next_m)
            err2 = G(nearest)-P*G(next_m)
            if letter == "A":
                require(err2 == G(nearest-d*(M-j))-G(d)*scale(-1)*err, "A carry")
            else:
                require(err2 == G(nearest-d*(2*j-M))+G(d)*scale(-2)*err, "B carry")
            stack.append((w+letter, count << (b[t]-b[s+1])))
        splits += 1
    return splits


def coincidence(limit=10):
    # Probability of a binary "same" reply, with neither names nor lengths
    # reported. The carry coefficient is kept in Q[p] throughout.
    def z(h):
        return G(fib(h+1))*scale(2*h)+G(fib(h))*scale(2*h+2)
    kappa = G(F(2, 5), F(4, 5))
    def tau(h):
        return kappa+(ONE-kappa)*G((-1)**h)*scale(2*h)
    for h in range(limit+1):
        require(z(h)*scale(-h) == tau(h), "renewal coefficient")
    require(z(2) < square(P), "B cannot have probability p")
    for a in (P, square(P), half, ONE, ZERO):
        first_ok = square(a)+square(ONE-a) == z(1)
        require((first_ok and square(ONE-a) < square(P)) == (a == P), "two verdicts")
    def unknown(w):
        return G(F(1, 2**len(w)))
    def first_only(w):
        return half*scale(length(w[1:])) if w else ONE
    def swapped(w):
        return scale((2 if w[0] == "A" else 1)+length(w[1:])) if w else ONE
    def full_a(w):
        return ONE if "B" not in w else ZERO
    cases = 0
    for mu in (lambda w: scale(length(w)), unknown, first_only, swapped, full_a):
        for n in range(1, limit+1):
            wn = words(n)
            require(total(mu(w) for w in wn) == ONE, "consistent cut")
            mn = total(square(mu(w))*scale(-length(w)) for w in wn)
            tn = total(square(mu(w))*scale(-n) for w in wn)
            require(P*mn <= tn <= mn, "carry factor")
            for h in range(n):
                mh = total(square(mu(u))*scale(-length(u)) for u in words(h))
                proj = total(square(mu(u))*scale(-length(u))*tau(n-length(u)) for u in words(h))
                dist = ZERO
                cross = ZERO
                for w in wn:
                    u = prefix(w, h)
                    parent = mu(u)*scale(-length(u))
                    cross += mu(w)*parent
                    dist += scale(length(w))*square(mu(w)*scale(-length(w))-parent)
                require(cross == mh and mn-mh == dist, "projection of the old answers")
                require(square(proj-tn) <= G(4)*mn*dist, "raw collision bound")
                if h >= 1 and mu in (first_only, swapped):
                    require(mh > ONE and dist == ZERO and proj == tn, "persistent initial error")
                cases += 1
    # Dependent pair. N leading A's are shared, then AB or BA, with arbitrary tails.
    # Aggregate the unbounded tail at 'limit' for all verified depths.
    law = [(n, z(n)-z(n+1)) for n in range(limit)]+[(limit, z(limit))]
    require(total(a for _, a in law) == ONE and all(a > ZERO for _, a in law), "proper law")
    for h in range(limit+1):
        same = total(a for n, a in law if prefix("A"*n+"AB", h) == prefix("A"*n+"BA", h))
        require(same == z(h), "shared source fakes all binary verdicts")
    require(half*(ONE+z(1)) != P, "wrong marginal")
    return cases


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
    print("OK full-coverage schedules, startup bits:", source_depth())
    print("OK positive online cylinders and integer rounding:", online_dyadic())
    print("OK raw equality, coarse projections and dependent-pair controls:", coincidence())
    print("OK fair input blocks (guaranteed horizon, bits):", blocks())
    print("OK exact block machine and schedules (known, online):", source_budget())
