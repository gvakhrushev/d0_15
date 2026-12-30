#!/usr/bin/env python3
"""Finite witnesses and hostile controls for PRICE_OF_ORDER_RU §§6а–6д."""
from collections import Counter, deque
from fractions import Fraction as F
from itertools import product

from check_order_price import walks
from check_precision_cost import G, ONE, P, ZERO, code, length, require, scale, total
from origin_test import address, width


def duplicate_route(graph, label):
    """Two synchronized walks, remembering even a parallel-edge split."""
    queue = deque((s, s, False, (), ()) for s in graph)
    seen = set()
    while queue:
        s, t, split, left, right = queue.popleft()
        if (s, t, split) in seen:
            continue
        seen.add((s, t, split))
        if s == t and split:
            return left, right
        for i, (q, _) in graph[s].items():
            for j, (r, _) in graph[t].items():
                if label[s, i] == label[t, j]:
                    queue.append((q, r, split or (s, i) != (t, j),
                                  left+((s, i, q),), right+((t, j, r),)))
    return None


def hidden():
    count = failures = projected = longest = parallel = 0
    # Two possible actual edges per source. Hidden edge identities remain distinct.
    for dests in product(range(2), repeat=4):
        graph = {s: {i: (dests[2*s+i], i+1) for i in (0, 1)} for s in (0, 1)}
        for outputs in product(range(2), repeat=4):
            label = {(s, i):outputs[2*s+i] for s in graph for i in graph[s]}
            pair = duplicate_route(graph, label)
            count += 1
            if pair is not None:
                left, right = pair
                require(left != right and left[0][0] == right[0][0] and
                        left[-1][-1] == right[-1][-1], "same endpoints")
                require(tuple(label[s, i] for s, i, _ in left) ==
                        tuple(label[s, i] for s, i, _ in right), "different answers")
                failures += 1
                parallel += len(left) == 1
                longest = max(longest, len(left))
            # Independent check by listing all paths up to the proved bound.
            first = None
            for n in range(1, 2*len(graph)**2):
                fibres = Counter()
                sizes = Counter()
                for s in graph:
                    for path in walks(graph, s, n):
                        tag = tuple(label[q, i] for q, i, _, _ in path)
                        fibres[s, path[-1][2], tag] += 1
                        sizes[tag] += 1
                if max(fibres.values()) > 1:
                    first = n
                    break
                require(max(sizes.values()) <= len(graph)**2, "unbounded fibre")
                projected += max(sizes.values()) > 1
            require(first == (len(pair[0]) if pair else None), "wrong first repeated path")
    require(0 < parallel < failures < count and longest > 1 and projected, "controls")
    print(f"{count} labelled graphs | {failures} hidden choices | {parallel} parallel | "
          f"last first failure {longest} | {projected} bounded ambiguous outputs")


def old_queue():
    """Display time is the price of the current packet. It may be much
    shorter than the next packet. Neither an early read nor a size hint is used.
    """
    examples = large = 0
    for d in range(1, 6):
        for packets in product(range(1, d+1), repeat=6):
            # Prior payments saturate the lower bound at every group end.
            paid, decoded, spent = 2*d, d, 0
            for j, price in enumerate(packets):
                require(spent+price <= decoded, "not ready at release")
                large += j+1 < len(packets) and price < packets[j+1]
                for _ in range(price):
                    require(decoded < paid, "parsing an unreceived bit")
                    decoded += 1
                spent += price
                paid += price
                require(decoded-spent == d and paid-spent == 2*d, "reserve lost")
            examples += 1
    require(large, "no upward price jumps")
    print(f"{examples} packet schedules | {large} next packets larger than display budgets")


def local_prices():
    checked = tight = spare = 0
    for target in ((1, 2), (1, 3, 4), (2, 2, 3)):
        mu = list(map(scale, target))
        require(total(mu) == ONE, "reference code")
        for fees in product(range(1, 9), repeat=len(target)):
            capacity = total(scale(f) for f in fees)
            if capacity > ONE:
                continue
            excess = total(p*G(f-d) for p, f, d in zip(mu, fees, target))
            require(excess >= ZERO and (excess == ZERO) == (fees == target), "wrong local law")
            spare += capacity < ONE
            tight += excess == ZERO
            checked += 1
    # Only one side can lose access. Adding a mandatory header on the other
    # side leaves the verification law unchanged but increases its credit.
    require(scale(2)+scale(3) == P and total((P, scale(2))) == ONE, "asymmetry")
    # One unsettled zero: phases 0 ready and 1 pending.
    for s, t, d in [(0, 0, 1), (0, 1, 2), (1, 0, 0)]:
        require(1+t-s == d, "residual correction")
        require((2-d == d) == (s == t), "gain not corrected by normalization")
    # Independent calibration in #583. The proposed unit is a hypothesis.
    gap = ONE-G(5)*scale(4)-G(10)*scale(8)
    require(scale(6) < gap < scale(5) and G(7)*scale(4) > ONE, "joint price gate")
    require(all(scale(q) < gap for q in (11, 20)), "neither joint price saturates")
    print(f"{checked} instantaneous tariffs | {spare} incomplete | {tight} at equality")


ZONES = (9, 11, 13)


def targets(i):
    return [(j, v) for j, size in enumerate(ZONES) if i != j for v in range(size)]


def completions(limit):
    rows = [(1, 1, 1)]
    for _ in range(limit):
        old = rows[-1]
        rows.append(tuple(sum(old[j] for j, _ in targets(i)) for i in range(3)))
    return rows


def floor_log(m):
    """floor(log_phi m) for m > 0, with no floating decisions."""
    t, a, b = 0, ONE, ONE+P
    while b <= G(m):
        t, a, b = t+1, b, a+b
    require(a <= G(m) < b, "log bracket")
    return t


def scene():
    def cubic(x):
        return x**3-359*x-2574

    for l, u in [(-13, -12), (-10, -9), (21, 22)]:
        require(cubic(l)*cubic(u) < 0, "cubic must have no integer root")
    require(scale(-6) < G(21) < G(22) < scale(-7), "irrational clock bracket")
    rows = completions(80)
    require(rows[:3] == [(1, 1, 1), (24, 22, 20), (502, 476, 458)], "scene")
    increments = Counter()
    held = Counter()
    checks = 0
    for n in range(1, len(rows)):
        ticks = width(max(rows[n]))
        previous = width(max(rows[n-1]))
        increments[ticks-previous] += 1
        require((ticks == 8 if n == 1 else ticks-previous in (6, 7)), "order growth")
        for m in rows[n]:
            d = width(m)-floor_log(m)
            held[d] += 1
            require(d in (1, 2), "old launch overhead")
            checks += 1
    require(len(held) == 2, "need both integer controls")
    # Test rank/decode at full depth independently for every scene path of length two.
    ranks = 0
    for i in range(3):
        leaves = [(a, b) for a in targets(i) for b in targets(a[0])]
        words = [code(address(len(leaves), j)) for j in range(len(leaves))]
        require(words == sorted(set(words)) and all(len(w) == width(rows[2][i]) for w in words),
                "old order rank")
        ranks += len(words)
    print(f"{checks} order budgets | {ranks} path addresses | "
          f"withheld {sorted(held.items())} | increments {sorted(increments.items())}")


def issue(first, count, total_size):
    """Assign a golden cylinder strictly within an integer subinterval.
    Integer endpoints are compared after multiplication by 2*total_size.
    """
    lower, upper = G(2*first), G(2*(first+count))
    middle = G(2*first+count)
    left, right = ZERO, G(2*total_size)
    out = []
    while right-left > G(count):
        boundary = left+(right-left)*P
        if middle < boundary:
            out.append("A")
            right = boundary
        else:
            out.append("B")
            left = boundary
    word = "".join(out)
    ticks = length(word)
    require(lower <= left <= middle < right <= upper, "bad cylinder")
    require(right-left == G(2*total_size)*scale(ticks), "price of emitted signs")
    return word


def charges():
    """All next tuples for two joint orders on three finite horizons.
    No law is used to construct the capacities or measure the saved work.
    """
    rows = completions(4)
    count = partial = corrected = 0
    for h in (1, 2, 4):
        for initial in ((0, 0), (0, 1), (2, 1)):
            possible = list(product(*(targets(i) for i in initial)))
            before = rows[h][initial[0]]*rows[h][initial[1]]
            choices, first, weights = [], 0, ZERO
            for a, b in possible:
                after = rows[h-1][a[0]]*rows[h-1][b[0]]
                word = issue(first, after, before)
                first += after
                fee = length(word)
                credit = width(before)-width(after)
                net = 2*fee-credit
                pi = G(F(after, before))
                require(pi <= scale(4), "zone size check")
                # J=-log_phi(pi), measured by testing the two thresholds.
                require(scale(credit+2) < pi < scale(credit-2), "credit error")
                require(scale(fee) <= pi < scale(fee-4), "interval overhead")
                require(scale(net+10) < pi < scale(net-10), "net error")
                require(scale(fee-4) >= pi, "available old pressure")
                choices.append(code(word))
                weights += scale(fee)
                partial += pi != scale(credit)
                corrected += pi != scale(net)
                count += 1
            require(first == before and weights <= ONE, "mass")
            choices.sort()
            require(all(not v.startswith(u) for u, v in zip(choices, choices[1:])), "delimiters")
    require(partial and corrected, "rounding controls")
    print(f"{count} joint issues | {partial} nonintegral savings | {corrected} raw net mismatches")


def repeated_savings():
    """Powering integer capacities approximates a fixed order.
    Compare the bracket with exact large integer powers, without logarithms.
    """
    rows = completions(9)
    count = 0
    for h in range(1, len(rows)):
        for i in range(3):
            for j in range(3):
                if j == i:
                    continue
                for k in (1, 2, 5, 16, 64):
                    before, after = rows[h][i]**k, rows[h-1][j]**k
                    paid = width(before)-width(after)
                    require(G(before)*scale(paid+2) < G(after) < G(before)*scale(paid-2),
                            "per-instance 2/k bracket")
                    count += 1
    print(f"{count} completion ratios up to 64 simultaneous orders")


def tail_control():
    """Exact multiplicative form of the conditional positive-part inequality.
    The actual joint law is arbitrary; include zero entries and both signs.
    """
    examples = positive = negative = 0
    masses = (F(11, 24), F(13, 24))
    for a, b in product(range(1, 6), repeat=2):
        if scale(a)+scale(b) > ONE:
            continue
        for n in range(1, 10):
            for j in range(n+1):
                left = ONE
                right = G(2**n)
                for fee, num, p in zip((a, b), (j, n-j), masses):
                    for _ in range(num):
                        left *= max(G(p), scale(fee))
                        right *= G(F(num, n))
                    positive += num > 0 and G(p) < scale(fee)
                    negative += num > 0 and G(p) > scale(fee)
                require(left <= right, "relative entropy underestimation bound")
                examples += 1
    require(positive and negative, "missing signed cases")
    print(f"{examples} conditional shortfall tests")


if __name__ == "__main__":
    hidden()
    old_queue()
    local_prices()
    scene()
    charges()
    repeated_savings()
    tail_control()
