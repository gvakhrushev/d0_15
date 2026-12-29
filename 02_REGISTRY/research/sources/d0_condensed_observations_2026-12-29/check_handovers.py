#!/usr/bin/env python3
"""Exact controls for HANDOVERS_RU.md in Q[p]. No fitted log weights."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product

from check_precision_cost import G, ONE, P, ZERO, code, length, prefix, require, scale, total, words
from check_balance import mixture, biased, gold


def switched_cost(w):
    # First letter only is encoded in the opposite order.
    return length(w)+((1 if w[0] == "A" else -1) if w else 0)


def rename(w):
    return ("A" if w[0] == "B" else "B")+w[1:] if w else w


def switched(w):
    return scale(switched_cost(w))


def single_error(n=11):
    for h in range(1, n+1):
        require(total(switched(w) for w in words(h)) == ONE, "switched law")
        for w in words(h):
            d = 1 if w.startswith("B") else -1
            for j in range(1, h+1):
                u = prefix(w, j)
                require(length(u)-switched_cost(u) == d, "same old excess")
                require(switched(u) == scale(-d)*gold(u), "literal ratio")
            require(rename(rename(w)) == w and length(rename(w)) == switched_cost(w),
                    "recoding cancels the credit")
        addresses = {rename(w) for w in words(h)}
        require(len(addresses) == len(words(h)) and not any(
            w[:j] in addresses for w in addresses for j in range(len(w))), "prefix addresses")
        for schedule in (range(1, h+1), [h], [j for j in range(1, h+1) if j & (j-1) == 0]):
            m = len(schedule)
            def bill(w):
                return length(w)+sum(length(prefix(w, j))-switched_cost(prefix(w, j))
                                     for j in schedule)
            mean = total(switched(w)*G(bill(w)-length(w)) for w in words(h))
            require(mean == G(m)*scale(3), "exact linear loss")
    # An old state with a pre-existing side signal can omit the first word.
    require(total(switched(w) for w in words(n) if w.startswith("B")) == P, "old asymmetry")
    require(all(switched(w) == switched(w[0])*gold(w[1:]) for w in words(n)), "side signal")


@lru_cache(maxsize=None)
def recurrent(w):
    # Distinct, nonzero, history-dependent failures of the golden law.
    if not w:
        return ONE
    if w.startswith("A"):
        return G(F(1, 4))*mixture(w[1:])
    return G(F(3, 4))*recurrent(w[1:])


def first_hit(h=9):
    endpoints = words(h)
    # Restrict each word once. Crossings lead to equal consecutive restrictions.
    lines = {w: tuple(dict.fromkeys(prefix(w, i) for i in range(h+1))) for w in endpoints}
    cases = 0
    for mu in (gold, mixture, biased, switched, recurrent):
        require(total(mu(w) for w in endpoints) == ONE, "endpoint")
        for k in range(1, h+1):
            for c in (ONE, G(F(101, 100)), G(F(5, 4)), scale(-1), G(2)):
                low = defaultdict(set)
                high = defaultdict(list)
                for w, line in lines.items():
                    u = prefix(w, k)
                    for v in line[line.index(u):]:
                        if mu(v) < c*gold(v):
                            low[u].add(v)
                            break
                    else:
                        high[u].append(w)
                for u in words(k):
                    first = low[u]
                    require(not any(x != y and x.startswith(y)
                                    for x, y in product(first, repeat=2)), "disjoint hits")
                    survive = total(mu(w) for w in high[u])
                    require(survive+total(mu(v) for v in first) == mu(u), "mass partition")
                    require(survive >= mu(u)-c*gold(u), "persistent excess")
                    cases += 1
    return cases


def telescoping(n=10):
    # Both effective and raw costs are integral here. Exact expected KL
    # losses are sums of log_phi p-powers with integer exponents.
    for h in range(1, n+1):
        leaves = words(h)
        cold_total = ZERO
        for j in range(1, h+1):
            cold_total += total(switched(u)*G(length(u)-switched_cost(u)) for u in words(j))
        require(cold_total == G(h)*scale(3), "cold divergence sum")
        for k in range(h+1):
            # X is the coarsened old answer. X|Y has zero entropy, while
            # Y|X is generally nontrivial. Move k to vary the fresh part.
            hx = total(switched(x)*G(switched_cost(x)) for x in words(k))
            new = total(switched(w)*G(switched_cost(w)-switched_cost(prefix(w, k)))
                        for w in leaves)
            # Withhold one unit of credit on every B-initial word, plus
            # a genuinely paid extra tick on each A-initial word at the end.
            spent = ZERO
            for w in leaves:
                handovers = 0
                for j in range(1, h+1):
                    u = prefix(w, j)
                    credit = switched_cost(u)-int(u[0] == "B")
                    handovers += length(u)-credit
                spent += switched(w)*G(length(w)+handovers+int(w[0] == "A"))
            leakage = G(h)*P+scale(2)
            require(spent-hx == new+scale(3)+cold_total+leakage, "old plus fresh accounting")
        # Another disclosure convention pays only the last credit over the
        # entire sequence. The cold addresses are still physically transmitted.
        for w in leaves:
            distinct = sum(length(prefix(w, j)) for j in range(1, h+1))
            require(distinct >= h*(h+1)//2, "gross lower bound")


def old_obligation(limit=9):
    """A prior answer x is due, with or without the resolution upgrade."""
    rows = 0
    for h in range(limit+1):
        for H in range(h, limit+1):
            for a in range(h, limit+1):
                # Build compatibility from actual joint prefixes, not a product
                # of two independent sources. An overshoot can finish both tasks.
                compatible = defaultdict(set)
                for s in words(max(H, a)):
                    compatible[prefix(s, H)].add(prefix(s, a))
                paid = defaultdict(lambda: ZERO)
                for k in words(H):
                    i = prefix(k, h)
                    old = compatible[k]
                    r = prefix(k, min(a, H))
                    require(old and all(x.startswith(r) for x in old), "old cylinder")
                    suffixes = {x[len(r):] for x in old}
                    require(suffixes == words(a-length(r)), "executable residual code")
                    require(total(gold(v) for v in suffixes) == ONE, "residual Kraft")
                    v = total(gold(x) for x in old)
                    require(v == gold(r), "old class capacity")
                    L = length(k)-length(i)
                    C = L+length(k)
                    S = L+length(k)-length(r)
                    require(scale(S)*v == scale(L)*gold(k), "price certificate")
                    require(scale(S-1)*v > scale(L)*gold(k), "a cheaper common price fails")
                    for x in old:
                        c = length(x[len(r):])
                        require(C+c-length(x) == S, "realized old saving")
                        rows += 1
                    paid[i] += scale(S)
                for i in words(h):
                    # Compare to the closed form, including free forced zeros.
                    z = ZERO
                    for r in words(min(a, H)):
                        if prefix(r, h) == i:
                            d = max(0, H-length(r))
                            z += scale(length(r)-length(i))*total(gold(y)*gold(y) for y in words(d))
                    require(paid[i] == z <= ONE, "absolute sum at old input")
                    require((z == ONE) == (a >= H or length(i) >= H), "every branch covered")
    # No old obligation beyond the empty input. A compulsory zero ensures
    # that B already terminates both horizons, while A still has descendants.
    m1 = scale(2)+scale(4)
    m2 = G(2)*scale(4)+scale(6)
    require(ZERO < m2 < m1 < ONE, "different normalized B fractions")
    # Remove class-capacity bound: A only from old B, B from both old inputs.
    require(scale(2) < P and ONE+scale(4) > ONE, "incomplete overlap")
    # A hidden recoding inside one class can change both prices with no
    # change to the capacity-weighted mean of the scalar weight.
    require(P*scale(1)+scale(2)*scale(-1) == ONE, "permuted residual")
    return rows


def old_stock(limit=11):
    cases = 0
    for n in range(1, limit+1):
        bills = []
        for x in words(n):
            costs = [length(prefix(x, j)) for j in range(1, n+1)]
            extra = sum(costs) - length(x)
            # Each owed completion can be shortened once, no renewal.
            require(extra == n*(n-1)//2+code(x)[:n-1].count("1"), "carry terms")
            bills.append(extra)
            for j in range(1, n+1):
                u = prefix(x, j)
                capacity = ONE
                for m in range(1, 6):
                    capacity *= gold(u)
                    B = (m-1)*length(u)
                    require(scale(B)*gold(u) == capacity, "one stock for m fresh readers")
                    require(scale(B-1)*gold(u) > capacity, "one tick short")
                    cases += 1
        require(min(bills) == n*(n-1)//2 and max(bills) == n*(n-1)//2+n//2,
                "attained simultaneous price range")
    # A and B are equiprobable. One immediate prefix message has minimum
    # mean length 3/2, strictly larger than log_phi(2).
    require(G(4)*scale(3) < ONE, "one-shot optimal work exceeds entropy")
    return cases


def whole_information():
    """An exact one-visit realization, not an identification with a hold."""
    fib = [0, 1]
    for _ in range(164):
        fib.append(sum(fib[-2:]))
    require(P+P*P == ONE, "golden base")
    for k in range(161):
        x = scale(k)
        require((k*(x.a+2*x.b)-2*x.b) % 5 == 0, "derivative in the integer basis")
        require((fib[k] % 5 == 0) == (k % 5 == 0), "Fibonacci slice")
        if k > 0:
            require(G(fib[k+1])*scale(k) < ONE, "tight serial stock")
    for b in range(5, 161, 5):
        d = fib[b]//5
        counts = {b-1: 2*d, b: fib[b+1]-3*d, b+1: 4*d, b+2: d}
        # Unused nodes of cost j in the *actual* unequal-clock tree.
        free = {-1: 0, 0: 1}
        for j in range(1, b+5):
            free[j] = free[j-1]+free[j-2]-counts.get(j, 0)
            require(free[j] >= 0, "no oversubscribed depth")
        require(free[b+1] == free[b+2] == 0, "all cylinders used")
        mass = total(G(n)*scale(k) for k, n in counts.items())
        moment = total(G(k*n)*scale(k) for k, n in counts.items())
        require(mass == ONE and moment == G(b), "gain and probability law")
        require(total(G(n)*scale(k-b) for k, n in counts.items()) == scale(-b),
                "one common normalization")
        # At peak b+1 each below-mean element would have a strictly
        # positive irrational coefficient after scaling by phi^(b+1).
        require(all((G(b-i)*scale(i-b-1)).b > 0 for i in range(b)), "one tick fails")
    sample = ["A"+"".join(w) for w in product("AB", repeat=3)]
    sample += ["B"+"".join(w) for w in product("AB", repeat=2)]
    require([sum(length(w) == k for w in sample) for k in range(4, 8)] == [2, 5, 4, 1],
            "twelve outcomes, one declared visit")
    require(total(gold(w) for w in sample) == ONE, "literal sample")
    require(total(G(length(w))*gold(w) for w in sample) == G(5), "entropy five")
    require(G(11) < scale(-5) < G(12), "fewer than twelve cannot work")
    # In the readiness problem both consecutive tests have full settlement.
    for H in range(7, 36):
        for a in range(9):
            for t in range(24):
                old = t+H+1+a
                require(old % 5 or (old+1) % 5, "consecutive credits")
    return (32, len(sample))


def paired_laws():
    """Same leaf law on each complete preparation. Only log Z is needed."""
    from check_continuation import release
    cases = 0
    for r in (1, 3, 5, 7, 9):
        for h in (8, 9):
            data = []
            for x in words(r+h):
                y = prefix(x, r)
                j, rest = release(y)
                v = x[len(y):]
                early = 4+length(y)+2*length(v)
                timed = 2*(j+2+length(v))+length(rest)
                last = y == "B"*((r+1)//2)
                data.append((gold(x), G(length(x)), G(early), G(timed), G(int(last))))
            mass = total(w for w, *_ in data)
            H = total(w*l for w, l, *_ in data)
            alpha = total(w*last for w, _, _, _, last in data)
            require(mass == ONE and alpha == scale(r+1), "common archive measure")
            require(ZERO < alpha < ONE, "both conditional comparisons exist")
            z0 = H+H-total(w*c for w, _, c, _, _ in data)
            z1 = H+H-total(w*c for w, _, _, c, _ in data)
            g0, g1 = ZERO, ZERO
            for w, l, C0, C1, last in data:
                I0, I1 = C0-l+z0, C1-l+z1
                require(C1-C0 == last-ONE, "measured displacement")
                require((C1-I1)-(C0-I0) == alpha-ONE, "price contrast")
                require(I1-I0 == last-alpha, "redistribution")
                g0 += w*I0
                g1 += w*I1
                cases += 1
            require(g0 == g1 == H, "conditional gain summed over the entire tree")
            # Same imposed pauses on every stored answer.
            for idle, level, free in ((0, 0, 0), (1, 2, 0), (2, 4, 0), (1, 2, 1)):
                shift = G(level+(free-1)*idle)
                z2 = H+H-total(w*(c+shift) for w, _, c, _, _ in data)
                require(z0-z2 == shift, "uniform shift transmitted exactly")
    return cases


if __name__ == "__main__":
    print("OK matched complete records:", paired_laws())
    print("OK settled golden codes and explicit witness:", whole_information())
    print("OK directly priced residual witnesses:", old_obligation())
    print("OK shared-stock bounds and separate-visit control:", old_stock())
    single_error()
    print("OK exact linear loss p^3 per full handover, sparse releases and side signal")
    print("OK persistent first-hit bounds:", first_hit())
    telescoping()
    print("OK full-account decomposition, separate charged losses and gross bound")
