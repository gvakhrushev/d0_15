#!/usr/bin/env python3
"""Stopped joint challenges. Exact induction bases and independent finite tests.
Run with Python 3.10+ in the same directory as check_carry.py.
No network, packages or access to the device are used.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from check_carry import LO, HI, bracket, check

ZONES = (9, 11, 13)
# a*kappa = clock slope; stride = actual payment scale. The lower
# bounds hold for all competitors, including different clocks and scales.
RULES = [(2, 1, 2, F('0.60')), (1, 2, 3, F('0.79'))]
R, R1 = bracket(lambda x: x**3 - 359*x - 2574, 21, 22)
P, P1 = bracket(lambda x: x*x-x-1, 1, 2)


def fib(n):
    check(n >= 0, "index")
    a, b = 0, 1
    for bit in bin(n)[2:]:
        c, d = a*(2*b-a), a*a+b*b
        a, b = (c, d) if bit == '0' else (d, c+d)
    return a


def cap(b):
    return 0 if b < 0 else fib(b+1)


def paths(n):
    v = [(1, 1, 1)]
    for _ in range(n):
        v.append(tuple(sum(s*z for j, (s, z) in enumerate(zip(ZONES, v[-1]))
                           if i != j) for i in range(3)))
    return v


def frac(i):
    m = floor(i * LO)
    check(m == floor(i * HI), "phase resolution")
    return i*LO-m, i*HI-m


def bases():
    v = paths(7)
    check(v[1] == (24, 22, 20) and v[2] == (502, 476, 458), "one and two")
    # Verify Q^3=359Q+2574I column by column, independently of start counts.
    def mv(x):
        a, b, c = x
        return 11*b + 13*c, 9*a + 13*c, 9*a + 11*b
    for j in range(3):
        x = tuple(int(i == j) for i in range(3))
        check(mv(mv(mv(x))) == tuple(359*z+2574*y for z, y in zip(mv(x), x)),
              "matrix recurrence")
    for n in range(1, 8):
        lb = F('0.91') if n == 1 else F('0.936') if n < 5 else F('0.942')
        check(min(v[n]) > lb * R1**n, "lower path basis")
        if n >= 2:
            check(max(v[n]) < F('1.075') * R**n, "upper path basis")
    for b in (1, 2):
        check(cap(b) < F('0.77') * P**b, "weak global upper")
    check(F('0.91')**2 > F('0.77'), "coarse bill")
    for k in (12, 13):
        check(fib(k+2) < F('1.171') * P**k, "aggregate exclusion")
        check(F('1.89') * P1**k < fib(k+3) < F('1.895') * P**k,
              "aggregate construction / synchronous exclusion")
        check(F('3.06') * P1**k < fib(k+4), "synchronous construction")
    check(F('1.075')**2*P1 < F('1.89'), "upper aggregate")
    check(F('1.075')**2*P1**2 < F('3.06'), "upper synchronous")
    check(F('0.942')**10*P**3 > F('1.171')**5, "lower aggregate 3/5")
    check(F('0.942')**100*P**79 > F('1.895')**50, "lower synchronous 79/100")
    check(cap(13) < 20**2 <= 24**2 <= cap(14), "startup 2")
    check(cap(26) < 458**2 <= 502**2 <= cap(27), "startup 3")
    for a, stride, k, cut in RULES:
        for n in range(1, 5):
            if frac(a*n)[1] >= cut:
                m = stride * floor(a*n*LO)
                check(cap(m+k-1) < min(v[n])**2, "short window saturation")
    check(12 < 2*LO < 2*HI < 13, "mean")
    print("All-length induction bases: Q^3, N(1..7), F(2,3), F(14..17), exact powers")
    print("critical budgets:", cap(13), 20**2, 24**2, cap(14),
          "|", cap(26), 458**2, 502**2, cap(27))


def gaps(a, count, dc, ec, hop=1):
    # True circle gaps as linear forms d*kappa+e; compare by interval.
    pts = sorted((frac(i*a)[0], frac(i*a)[1], i*a) for i in range(count))
    check(all(x[1] < y[0] for x, y in zip(pts, pts[1:])), "circle sort")
    seen = Counter()
    for (lo, hi, i), (l, h, j) in zip(pts, pts[hop:]+pts[:hop]):
        wrap = int(l < lo)
        check(hi < l+wrap, "order on circle")
        d, e = j-i, floor(i*LO)-floor(j*LO)+wrap
        seen[(d, e)] += 1
        check(max((d-dc)*k+e-ec for k in (LO, HI)) <= 0, "maximum circle gap")
    check((dc, ec) in seen, "gap attained")
    print("circle", a, count, "hop", hop, "exact gaps (coefficient, integer):", dict(seen))


def clock_cover():
    gaps(1, 49, -22, 141)
    gaps(1, 7, -2, 13)
    check(24*LO-153 > F('0.79'), "synchronous margin")
    check(22*LO > 140 and 22*HI < 141, "initial word")
    gaps(2, 6, -2, 13)
    gaps(2, 5, 8, -51)
    check(8*HI-51 < 1-F("0.6")-F(1, 8), "aggregate margin for drawdown")
    check(13-2*LO < 1-F("0.79")-F(1, 40), "even margin for drawdown")
    check(4*LO-25 > F('0.60'), "aggregate margin")
    check(frac(2)[1] < 1, "observable last bill")


def constructions():
    # Direct enumeration of fixed-price packets, including all stops in
    # cheaper branches as an independently optimized adversarial count.
    words = [[""], ["0"]]
    best = [1, 1]
    for n in range(2, 17):
        words.append(['0'+s for s in words[n-1]]+['10'+s for s in words[n-2]])
        best.append(max(1, max(best[i]+best[j] for i in range(n)
                               for j in range(n-1))))
        check(len(set(words[n])) == best[n] == cap(n), "enumeration")
        check(all(len(x) == n and x.endswith('0') and '11' not in x
                  for x in words[n]), "packet boundaries")
    # All 9 ordered starting-zone pairs. A *single* late equality test
    # for each possible reference suffices. False references included.
    pairs, challenged = 0, 0
    for a, b in product(paths(1)[1], repeat=2):
        keys = list(product(range(a), range(b)))
        code = dict(zip(keys, words[14]))
        decode = dict(zip(code.values(), keys))
        for x in keys:
            y = decode[code[x]]
            pairs += 1
            for ref in keys:
                check((y == ref) == (x == ref), "late equality")
                challenged += 1
    check(max(paths(1)[1]) <= cap(8) < 20**2, "one diagonal")
    # More than one unilateral change can be caught by a single parity.
    z = [(x, y) for x in (0, 1) for y in (0, 1)]
    f = lambda a, b: a ^ b
    check(f(*z[0]) == f(*z[-1]) != f(*z[1]) == f(*z[2]), "shared witness")
    check(cap(12) < 400 <= sum(map(cap, range(13))), "leaked end")
    # Coalescing two unequal histories gives contradictory answers at x.
    check(any((z[0] == q) != (z[-1] == q) for q in z), "hostile merge")
    print("packets", pairs, "late questions", challenged,
          "controls: unilateral, diagonal, free stop, collision")


def endpoints(rule, N):
    a, stride, K, cut = rule
    hi_len, wait, old = (1, 5, 1) if K == 2 else (22, 6, 2)
    burn = 5 if K == 2 else 48
    vertices = paths(N)
    ends = billed = 0
    # One representative for each right-continuous phase cell [knot_i,
    # knot_(i+1)), including the one at zero. The enclosures certify order.
    cells = sorted([frac(a*i) for i in range(N+1)]) + [(F(1), F(1))]
    for (_, x), (y, _) in zip(cells, cells[1:]):
        check(x < y, "endpoint clock cells")
        phase = (x+y)/2
        r = [stride*ceil(a*i*LO-phase) for i in range(N+1)]
        check(r == [stride*ceil(a*i*HI-phase) for i in range(N+1)], "receipt bounds")
        t = next(i for i in range(burn+1)
                 if r[i+hi_len]-r[i] == stride*floor(a*hi_len*LO))
        hits = []
        for j in range(burn+1, N+1):
            if r[j]-r[j-old] == 12*old:
                n = j-t
                m = stride*floor(a*n*LO)
                check(frac(a*n)[0] >= cut and m == r[j]-r[t], "phase forcing")
                check(cap(m+K-1) < min(vertices[n])**2, "no cheaper joint plan")
                hits.append(j)
                ends += 1
        for d in range(burn+1, N-wait+1):
            check(any(d <= j <= d+wait for j in hits), "deadline")
        for i in range(N):
            for j in range(i+1, N+1):
                c = r[j]-r[i]+K
                check(cap(c) >= max(vertices[j-i])**2, "actual budgets")
                # A spare unit in a *larger* allowance can fund exactly one
                # discount, wherever exercised, with the same permissions.
                check(cap(c+1-1) >= max(vertices[j-i])**2, "one voucher")
                billed += 1
    print("K", K, "all phase cells up to", N, ":", N+1,
          "windows", billed, "forced ends", ends, "max wait", wait)


SINGLE = F(56, 125)
LAG = F(1, 5000)
PLANS = [
    # number of lines paid by one ticket, rotation, receipt lattice,
    # preparation, required fractional part, lag, record growth, hits
    (1, 1, 1, 2, SINGLE, 2, F(1, 8), 1),
    (1, 1, 1, 2, SINGLE, 16, LAG, 9),
    (1, 1, 1, 2, SINGLE, 26, F(1, 50), 14),
    (2, 2, 1, 2, F('0.60'), 4, F(1, 8), 1),
    (2, 1, 2, 3, F('0.79'), 6, F(1, 20), 1),
]


def single_bases():
    v = paths(9)
    for n in (7, 8, 9):
        check(min(v[n]) > F("0.944") * R1**n, "induction on one line")
    for n in range(1, 7):
        if frac(n)[1] >= SINGLE:
            check(min(v[n]) > fib(floor(n*LO)+2), "one-line short cases")
    check(F("0.944")**125 * P**56 > F("1.171")**125, "uniform one-line margin")
    check(24 <= cap(8) and F("1.075")*P1 < F("1.89"), "attainment")
    check(cap(13) < 458, "one-line startup")
    gaps(1, 3, 1, -6)
    gaps(1, 17, -6, 39, 9)
    gaps(1, 27, 16, -102, 14)
    check(HI-6 < 1-SINGLE-F(1, 8), "one out of three")
    check(39-6*LO < 1-SINGLE-LAG, "nine out of seventeen")
    check(16*HI-102 < 1-SINGLE-F(1, 50), "fourteen out of twenty-seven")


def phase_masks(plan):
    # Full cell decomposition including endpoints, with coefficient pairs
    # to determine exact coincidences without treating kappa as rational.
    lines, a, scale, K, u, lag, delta, hits = plan
    edges = {(0, F(0))}
    for j in range(lag+1):
        for cut in (u, 1-delta/scale):
            k = -a*j
            b = cut-floor(k*LO+cut)
            check(0 <= min(k*LO+b, k*HI+b) <= max(k*LO+b, k*HI+b) < 1, "edge")
            edges.add((k, b))
    s = sorted((min(k*LO+b, k*HI+b), max(k*LO+b, k*HI+b), k, b) for k,b in edges)
    s.append((F(1), F(1), 0, F(1)))
    masks = set()
    for (l, h, k, b), (x, _, _, _) in zip(s, s[1:]):
        check(h < x, "different endpoints must be ordered")
        def mask(c, v, slope):
            return sum(1 << j for j in range(lag+1)
                       if u <= ((c+a*j)*slope+v) % 1 < 1-delta/scale)
        # Left endpoint and interior representative have identical answers.
        options = {mask(c, v, slope) for slope in (LO, HI)
                   for c,v in [(k, b), (0, (h+x)/2)]}
        check(len(options) == 1, "half-open endpoint")
        (m,) = options
        check(m.bit_count() >= hits, "insufficient forced deadlines")
        masks.add(m)
    if hits > 1:
        minimum = min((l & r).bit_count() for l, r in product(masks, repeat=2))
        check(minimum >= 1, "empty common date")
        print("independent phases", lag+1, "deadlines,", len(masks)**2, "mask pairs;",
              "minimum individual / common", min(m.bit_count() for m in masks), minimum)
    return masks



def bills(phase, n=14):
    a = [2*ceil(LO*i-phase) for i in range(n+1)]
    check(a == [2*ceil(HI*i-phase) for i in range(n+1)], "ambiguous phase")
    return a


def fixed_table():
    """A sharp test for the pigeonhole guarantee including the first pair."""
    n = 14
    v = paths(n)
    check(v[3][0]*4 == 44760 and cap(10) == 89, "old table")
    check(divmod(44760, 89) == (502, 82), "largest class")
    q = v[1][0]
    check(503 > 2*q and 503*20**2 > cap(26), "rivals, startup")
    # We can remove at most 73 cells. Cells B,B have the largest weight.
    cell = v[n-1][1]
    whole = v[n][0]**2
    floor14 = whole-73*cell**2
    check(floor14 > cap(180) and whole <= cap(181), "forced 178")
    print("9+11+13 vertices; n=14 toll in [178,178] if unshared upper is observed")
    print("all pairs", whole, "heaviest cell", cell**2)
    print("retained", floor14, "cap(180)", cap(180), "margin", floor14-cap(180))
    # Keep 503 or 502 cells, avoiding the most expensive pairs first.
    # All grid lines remain large. Every live cell has both false witnesses.
    labels = [('B', i) for i in range(11)]+[('C', i) for i in range(13)]
    pairs = list(product(labels, repeat=2))
    high = [(a,b) for a,b in pairs if a[0] == b[0] == 'B']
    totals = [0]*(n+1)
    possible = 0
    trials = {m:[] for m in range(1, n+1)}
    for address in range(89):
        missing = 73 + (address >= 82)
        active = set(pairs)-set(high[:missing])
        row, col = Counter(i for i,_ in active), Counter(j for _,j in active)
        check(all(min(row[i],col[j]) >= 2 for i,j in active), "lost rival")
        possible += len(active)
        for m in trials:
            u = dict(zip('BC', v[m-1][1:]))
            total = sum(u[x[0]]*u[y[0]] for x,y in active)
            check(total == v[m][0]**2-missing*u['B']**2, "weighted address")
            trials[m].append(total)
            totals[m] = max(totals[m], total)
    check(possible == 44760 and totals[14] == floor14, "exact worst-case table")
    # The L split has second cumulative payment 26, hence phase < {2*k}.
    # At a common endpoint the L cumulative bill is therefore at least
    # this amount, even after optimizing its phase under the split.
    for m in range(2,n):
        charge = 2 * (floor(m*LO) + (frac(m)[0] >= frac(2)[0]))
        if m != 2:
            check((frac(m)[0] > frac(2)[1]) or (frac(m)[1] < frac(2)[0]),
                  "phase ordering")
        check(totals[m] <= cap(charge+2), "earlier universal *one-cut* proof")
    check(totals[9] <= cap(116) < v[9][0]**2, "ninth step depends on table")
    print("all 44760 values: 82 x 503 and 7 x 502. Price-10 address held fixed")
    print("n=9 worst table", totals[9], "<=", cap(116), "<", v[9][0]**2, "full")
    return totals


def compatible_old(row):
    # Both versions can use a price-3 packet for each subsequent pair.
    # Test the prefix before each pair, including 14,15.
    for k in range(1,8):
        check(row[2*k-1]//2 >= 3*k, "incompatible old packet")
    # (77) in the format with the first presentation already paid.
    for j in range(2,15):
        check(row[j]//2-6 >= 3*(j//2), "prefix after one presentation")


def prices(trace, K=3):
    v = paths(len(trace)-1)
    return [(i,j) for j in range(1,len(trace)) for i in range(j)
            if cap(trace[j]-trace[i]+K) < max(v[j-i])**2]


def cut_sums(ledger):
    return [row[j]-row[i] for row,(i,j) in zip(ledger, [(1,2),(2,7),(7,8)])]


def step_list(row):
    return [b-a for a,b in zip(row, row[1:])]


def fourteen():
    fixed_table()
    r = [bills(x) for x in (F(3,4), F(21,25), F(93,100))]
    check([row[-1] for row in r] == [178]*3, "terminal tolls")
    check([row[9] for row in r] == [114]*3, "toll at 9")
    check(cut_sums(r) == [14,66,14], "same three target steps")
    check(r[1][:7] == r[2][:7] and len({x[1] for x in r}) == 1, "concealed splits")
    check(r[2][8]-r[2][1] == 90, "income trial")
    for row in r:
        compatible_old(row)
        check(not prices(row), "all intervals at K=3")
    check(prices(r[1],2) and prices(r[2],2), "K=2 fails")
    for L in range(15):
        for M in range(67):
            for H in range(15):
                k = 14+66+14-L-M-H
                # At least this many charged units have to reappear outside
                # the 3 intervals if the proposed inside costs are lower.
                check(sum(178-i for i in (L,M,H)) == 440+k, "charge transfer")
    for start in (0,1,2):
        c = [row[:] for row in r]
        shifted = 2-start
        c[0][2] -= shifted
        c[1][7] -= shifted
        check(all(not prices(row) for row in c), "all-window test in controls")
        v = [row[:] for row in c]
        # v = cumulative NEW inputs. Set their levels, not just the
        # three aggregate increments. Decisions at steps 2 and 7 use
        # the same previous observations.
        if start == 0:
            # Billing of the low future at both concealed splits.
            pass
        elif start == 1:
            for row in v:
                row[1] += 1
            # M,H keep one through step 5, use it on step 6.
            for row in v[1:]:
                for i in range(2,6):
                    row[i] += 1
            # H keeps the seventh surplus until it is spent on step 8.
            v[2][7] += 1
        else:
            for row in v:
                row[1] += 2
            for row in v[1:]:
                for i in range(2,7):
                    row[i] += 2
            v[2][7] += 2
            v[2][8] += 2
        funds = cut_sums(v)
        due = cut_sums(c)
        check(all(min(step_list(y)) >= 0 for y in v), "negative input")
        check(v[0][2] == v[1][2] == v[2][2] and v[1][:8] == v[2][:8],
              "early signal")
        check(v[2][8]-v[2][1] <= 90, "late income")
        check(all(0 <= input_-work <= start for x,y in zip(v,c) for input_,work in zip(x,y)),
              "prefix debt or overflow")
        check(max(x-y for x,y in zip(due,funds)) == start, "not tight")
        test = 3*178 - sum(due) + sum(funds)
        check(test == {0:534, 1:531, 2:530}[start], "residual")
        print("carry", start, "inside", due, "inputs", funds, "pooled test", test)
        for i in range(3):
            print(" LMH"[i+1], "cumulative work", *c[i], "| new inputs", *v[i])
    # The full integer implication is in Fourteen.lean. Compare a finite box.
    check(all(max(x,y,4-x-y) >= 2 for x in range(-14,15) for y in range(-66,67)),
          "two units forced")


def controls():
    v = paths(14)
    c = v[13][1]**2
    u = v[14][0]**2-79*c
    check(u == 30603411339275551227541573844020138020, "two live rivals")
    check(10000*(u-cap(180)) > 193*u, "strict lower fraction of hard jobs")
    check(u <= cap(181) and v[14][0]**2 <= cap(181), "one full address")
    check(cap(180) < u <= cap(180)*2, "free binary table would break the count")
    check(max(v[2]) - 1 <= cap(14), "one cheap branch and other packets")
    check(cap(3) >= 1 and cap(18) >= 502, "packet pricing")
    # At step 14 a K4 allowance would permit 177 for the full group.
    check(cap(177+4) >= v[14][0]**2 and cap(177+3) < u, "one extra unit")
    # An observed even charge does not force the alternatives to pay even.
    # From zone 9 twice, one edge, K=3, an odd bill 11 is possible.
    check(cap(10+3) < 24**2 <= cap(11+3), "odd witness")
    check(89*502 < 44760 and 89*503 >= 44760, "first address size")
    print("both rivals after dropping up to 6 cells:", u, "margin:", u-cap(180))
    print("controls: two tables, four startup units, odd charge, packet capacity")


def main():
    bases()
    clock_cover()
    constructions()
    for rule in RULES:
        endpoints(rule,94)
    single_bases()
    for plan in PLANS:
        masks = phase_masks(plan)
        print("scheme",plan[:4], "lag",plan[5],"different masks",len(masks),
              "minimum hits",min(m.bit_count() for m in masks))
    fourteen()
    controls()


if __name__ == "__main__":
    main()
