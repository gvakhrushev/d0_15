"""Peak statistic and hostile integer prefix recodings (ONE_SCORE_RU).

The full 4097-name clock and the 16-letter local map are distinct
fixtures. We never identify their spaces. On the latter we explicitly
tensor a spectator with both of its occupied values.
"""
from itertools import permutations, product

import numpy as np

from late import close, need


H = (1, 2, 4)
L = (3, 5)


def recode(rich, i, j):
    words = [format(k, "03b") for k in range(8)]
    code = words.copy()
    other = next(k for k in L if k != j)
    if rich:
        # Collapse a pair of siblings. Two other H cylinders, including
        # the one vacated by i if necessary, hold all three losers.
        need(j-1 in H and words[j-1][:-1] == words[j][:-1], "siblings")
        code[i] = words[j][:-1]
        left, right = [words[k] for k in H if k != j-1]
        a, b = [k for k in H if k != i]
        code[a], code[b], code[j] = left+"0", right+"0", left+"1"
    else:
        code[i], code[j] = words[j], words[i]
        code[other] += "0"
    need(all(not b.startswith(a) for x, a in enumerate(code)
             for y, b in enumerate(code) if x != y), "actual prefix code")
    charge = lambda s: len(s)+s.count("1")
    shift = [charge(a)-charge(b) for a, b in zip(code, words)]
    delta = [0]*8
    delta[i if rich else j] = -1
    for k in ([v for v in H if v != i]+[j] if rich else [i, other]):
        delta[k] = 1
    need(delta == shift, "specified positive integral lengths")
    return delta


def rebill(loc, arithmetic, p, z):
    add, scale, power, mul = arithmetic
    need(loc["issue"] == 13, "occupied positions")
    order = np.argsort(loc["start"]@loc["key"])+1
    k = 17
    group = order[8:16]
    need(np.all(loc["at"][k-1, group] & ~loc["at"][k, group]),
         "all eight move from a retained position to a wait")
    need(len(np.unique(loc["addr"][k, group])) == 8, "eight actual arrows")
    d = np.array([3+format(i, "03b").count("1") for i in range(8)])
    old = loc["gross"][k, group]
    need(np.array_equal(old, 14+d), "the same old prefix and three letters")
    mu = loc["mu"]
    close(mu[group], p**(12+d), "actual conditional masses")
    zero, unit = (0, 0), (1, 0)
    mixture = [zero]*8
    shifts, scores = {}, []
    j1 = -np.log1p(-z)
    base = loc["determinant"](loc["step"])
    for rich, i, j in product([False, True], H, L):
        cost = recode(rich, i, j)
        charges = np.zeros_like(loc["gross"])
        charges[k, group] = cost
        # Exact conditional probability and Kraft sums on this one cylinder.
        new = [power(int(h)+2*t) for h, t in zip(d, cost)]
        need(add(*new) == unit, "Z=1 without an individual bound")
        cap = add(*(power(int(h)+t) for h, t in zip(d, cost)))
        need(cap == add(unit, scale(-1, power(6 if rich else 7))),
             "exact unused Kraft space")
        for x, h in enumerate(d):
            change = add(new[x], scale(-1, power(int(h))))
            want = zero if not cost[x] else (
                power(int(h)-1) if cost[x] < 0 else scale(-1, power(int(h)+1)))
            need(change == want, "these are the displacements in Shift.extra")
            mixture[x] = add(mixture[x], mul(power(1 if rich else 2), change))
        Z, overlap, v = loc["compare"](charges)
        close([Z, overlap], [1., 0.], "both ordinary clock rates unchanged")
        # Actually propagate through the original sparse operator and Rg.
        price = loc["read_price"](charges, v)
        loss = 3 if rich else 2
        jcost = lambda x: -np.log1p(-z*x)
        expected = 33*(jcost(p**-2)+loss*jcost(p**2)-(1+loss)*j1)
        close(price-base, expected, "determinant on the very same charged command")
        need((price < base) == rich and price != base, "the two signs are real")
        shifts["H" if rich else "L"] = round(float((price-base)/j1), 8)
        # The full early input (first column) and the old e receipt.
        b = p*p
        ref = np.r_[p, b*mu]
        trial = v[:, 0]**2
        close(trial, np.r_[p, b*mu*p**(2*charges[k])], "true early weights")
        # A fixed nontrivial late event constant across the changed eight.
        yes = np.r_[True, False, loc["start"][:, 0] < 2]
        close(ref[yes].sum(), p+b*b*p, "one occupied leading letter on the active part")
        close(ref[yes].sum(), trial[yes].sum(), "coarse late question unchanged")
        # Evaluate the actual randomized win rule, without enumerating X².
        win = 1-ref@ref+ref@trial+trial@ref+1-trial@trial
        diff = (p*b)**2*p*(2-win)
        close(diff, (p*b)**2*p*np.sum((ref-trial)**2), "pair comparison")
        need(diff > 0., "the two-draw criterion detects every assignment")
        scores.append(float(diff))
    need(mixture == [zero]*8, "not even one classical payoff strictly separates them")
    return {"schedules": len(scores), "shift_in_j1": shifts, "min_pair_gap": min(scores)}

def effects(p):
    # Rotate e_1 through the calibration error in a real plane.
    # The exact threshold and the bound for every contraction are in BornLimit.
    c, d = np.sqrt(p), p
    e = np.array([c, d])
    boundary = (c-d)**2/2
    for q in (0., boundary/2, boundary, 2*boundary):
        w = np.array([np.sqrt(1-q), -np.sqrt(q)])
        f = np.outer(w, w)
        close(f@f, f, "actual rank-one projection")
        g = np.eye(2)-f
        close([f[0, 0], g[0, 0]], [1-q, q], "one-input calibration")
        gap = e@(f-g)@e
        close(gap, 2*(c*w[0]+d*w[1])**2-1, "saturating effects")
        if q == boundary:
            close(gap, 0., "no guaranteed separation from this point")
        else:
            need((gap > 0) == (q < boundary), "both sides of threshold")
    return float(boundary)


def occupied_pair(p):
    wt = np.array([p**2, p**3, p**3, p**4])
    maps = list(permutations(range(4)))
    exposed, invisible, gap = 0, 0, 1.
    for a, b in product(maps, repeat=2):
        # B^{-1} A and A^{-1} B are inverses on the whole occupied alphabet.
        u = np.argsort(b)[list(a)]
        v = np.argsort(a)[list(b)]
        need(np.array_equal(v[u], np.arange(4)), "off-shell undo on every value")
        diff = wt[0]-wt[v[0]]
        if a[0] != b[0]:
            exposed += 1
            gap = min(gap, diff)
            need(diff > 0., "one exposed input suffices")
        elif a != b:
            close(diff, 0., "a changed reader need not separate the peak")
            invisible += 1
    close(gap, p**4, "optimal one-pair lower bound")
    need(exposed == 432 and invisible == 120, "all pairs of permutations")
    return {"exposed": exposed, "peak_blind": invisible, "minimum": float(gap)}


def statistic(p, correct, R):
    # Coarse yes and no events of the long task, and the old e branch.
    b = p**2
    target = p*b+b*(p+b*R)
    ideal = 2*(p*b)**2
    cases = 0
    for one, two, g in product((1., p*p, p**4), repeat=3):
        y = one*correct
        z = y+two*(1-correct)
        direct = p*b*z/(p+b*z)+b*(p*g+b*y)/(p*g+b*z)
        margin = ((b**3*(1-R)*(1-z)+b*b*(R-y))/(p+b*z) +
                  p*b*b*(1-g)*(z-y)/((p+b*z)*(p*g+b*z)))
        close(target-direct, margin, "one-draw identity")
        law = np.array([p, b*correct, b*(1-correct)])
        act = np.array([p, b*y, b*(z-y)])/(p+b*z)
        old = p+b*R
        fresh = (p*g+b*y)/(p*g+b*z)
        pair = ideal-(p*b)**2*(p*np.sum((law-act)**2)+2*b*(old-fresh)**2)
        ok = one == two == g == 1. and correct == R
        need((abs(target-direct) < 1.e-13) == ok, "single query")
        need((abs(ideal-pair) < 1.e-14) == ok, "paired query")
        cases += 1
    return cases


def check(probe, tables):
    p = probe.p
    b = p**2
    x = np.arange(probe.old*probe.width)
    good = np.logical_and.reduce([np.isin((x >> k) & 3, (1, 2)) for k in (2, 4, 6)])
    z = (x >> 2) & 3
    scores, visits = 0, 0
    for m, interior, wrong, claim, out, _ in tables:
        seen = good & interior & (z == 1)
        before = seen & (((x >> (6-2*m)) & 3) == 2)
        after = before[out]
        change = before ^ after
        a, c = x >> 8 & 1, x & 1
        mid = x ^ ((before & (a != c))*257)
        reply = good & ((z ^ (3*((mid >> 8 == 11) != claim))) == 1)
        need(np.array_equal(change, seen & reply & ((x >> 1 & wrong) == 1)),
             "the actual returned marker")
        # The new occupied spectator is not used to choose out.
        # Track provenance of its length too, including after the first V.
        dest = out[out]
        need(np.array_equal(dest, x), "actual second pass")
        counts = np.zeros_like(x, dtype=float)
        for h in range(2):
            sent = before ^ h
            first = sent ^ after
            final = first ^ before[out] ^ before[dest]
            need(np.all(final == h), "the same reversible contact twice")
            need(np.all((first ^ h) == change), "observed first receipt")
            # At each occupied output the length belongs to its
            # unique incoming path, not to the transient visible value.
            carried = (first ^ before[out] ^ before) + 1
            need(np.all(carried == 1+h), "invert to the old length")
            if np.any(change):
                need(np.all((1+first)[change] != carried[change]), "a current-bit fee fails")
            counts += p**(1+h)*(first == 0)
            visits += len(x)
        r = float(probe.weights[change].sum())
        yes = float(np.sum(probe.weights*counts))
        close(yes, p-p**3*r, "loss on the very same histories")
        need((r > 0.) == (interior and wrong), "both kinds of centre")
        # Include the complete idle A of the long call.
        R = b*p
        scores += statistic(p, R-b*p**3*r, R)
    return {"return_score": {"visits": visits, "cases": scores, "pair": occupied_pair(p),
                             "critical_error": effects(p)}}
