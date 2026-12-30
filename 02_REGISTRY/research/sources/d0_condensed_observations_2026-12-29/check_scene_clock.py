#!/usr/bin/env python3
"""Exact checks of the clock, PRICE_OF_ORDER_RU §§6к–6я and PRECISION_COST_RU §§6г–6ф."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product

from check_precision_cost import G, PHI, require, scale
from order_stream import SIZES, VERTICES, ZONE, counts, enclosure, fib, width, write_tape

ZONES = range(3)


def logarithm(x):
    """Two rational bounds on ln x for 1 <= x <= 2."""
    require(1 <= x <= 2, "log domain")
    t = (x-1)/(x+1)
    lower = sum(2*t**(2*j+1)/(2*j+1) for j in range(16))
    return lower, lower+2*t**33/(33*(1-t*t))


def constants():
    r, R, p, P = enclosure(72)
    a, b = logarithm(F(2))
    l, h = logarithm(p)[0], logarithm(P)[1]

    def bounds(low, high):
        base = 10**12
        return F((base*low)//1, base), F((base*high)//1+1, base)

    k = bounds((4*a+logarithm(r/16)[0])/h, (4*b+logarithm(R/16)[1])/l)
    # Shift V by a common constant so that the first component vanishes.
    v = tuple(bounds(-logarithm((r+s)/(r+9))[1]/l,
                     -logarithm((R+s)/(R+9))[0]/h) for s in SIZES)
    return k, v


K, V = constants()


def down(x):
    return x//1


def up(x):
    return -down(-x)


def clock(n, phase=F(0)):
    lo, hi = (up(t*n-phase) for t in K)
    require(lo == hi, "ambiguous mechanical clock")
    return lo


def windows(count=512):
    paths = [(1, 1, 1)]
    for _ in range(3*count):
        paths.append(tuple(sum(SIZES[j]*paths[-1][j] for j in ZONES if j != i) for i in ZONES))
    require(paths[2] == (502, 476, 458), "two steps")
    require(all(width(x) == 14 for x in paths[2]) and 2*K[1] < 13, "one sign insufficient")
    require(F(6408037, 10**6) < K[0] < K[1] < F(6408038, 10**6), "calibration")
    # Bases for the exact Fibonacci inequalities; recurrence handles all m.
    for m in (6, 7):
        phi = G(fib(m+1), fib(m))
        require(G(30*fib(m+3)) >= G(34)*phi*PHI, "two signs")
        require(G(6*fib(m+2)) >= G(7)*phi, "alternative duration")
    require(PHI < G(F(7*30, 6*34)**50), "short-phase interval")

    def near(observed, low, high, name):
        require(max(abs(observed-low), abs(observed-high)) < F(1, 24),
                (name, observed, low, high))

    # A_1=6 in the cheaper state. A_1=7 buys a different terminal state.
    th = F(53, 125)
    require(clock(1, th) == 6 and
            F(1, 100) <= th+6-K[1] <= th+6-K[0] <= F(1, 50), "one-step alternative")
    prices = [tuple(width(x) for x in row) for row in paths[:count+2]]
    extras = [[[0]*3 for _ in ZONES] for _ in range(count+1)]
    tests = 0
    for i in range(1, count+1):
        lo, hi = (down(i*t) for t in K)
        require(lo == hi and max(prices[i]) <= lo+2, "reserve at every interruption")
        if i*K[0]-lo <= F(1, 50):
            require(max(prices[i]) <= lo+1, "one-tick fork")
        target = paths[3*i][0]
        for x, power in product(ZONES, range(3)):
            cells = paths[i][x]**power
            d = width((target+cells-1)//cells)
            require(cells*fib(d) < target <= cells*fib(d+1), "joint service threshold")
            extras[i][x][power] = d
            tests += 1
    counter = 0
    for x, y in product(ZONES, repeat=2):
        if x == y:
            continue
        a, b = V[x][0]-V[y][1], V[x][1]-V[y][0]
        gain = F(sum(prices[j+1][x]-prices[j][y] for j in range(1, count+1)), count)
        near(gain, K[0]+a, K[1]+b, "single old claim")
        for power in range(3):
            total = sum(2*(clock(j+1)-clock(j))+extras[j][y][power]-extras[j][x][power]
                        for j in range(1, count+1))
            full = F(total, count)
            near(full, 2*K[0]+power*a, 2*K[1]+power*b, "full price")
            if power == 2:
                require(abs(full-2*gain) < F(1, 15), "two independent next orders")
            else:
                require(abs(full-2*gain) > F(1, 15), "wrong capacity passed")
                counter += 1
    require((prices[2][0]-prices[1][1], prices[2][0]-prices[1][2]) == (6, 7),
            "single terminal integer cut")
    print(f"{count} deadlines | {tests} joint capacities | {counter} failed controls as expected")


@dataclass(frozen=True)
class Q:
    """An element of Q[rho] in the ordered power basis."""
    a: F = F(0)
    b: F = F(0)
    c: F = F(0)

    def __add__(self, r):
        return Q(self.a+r.a, self.b+r.b, self.c+r.c)

    def __sub__(self, r):
        return Q(self.a-r.a, self.b-r.b, self.c-r.c)

    def __mul__(self, r):
        x, y, z = self.a, self.b, self.c
        u, v, w = r.a, r.b, r.c
        k, l = y*w+z*v, z*w
        return Q(x*u+2574*k, x*v+y*u+359*k+2574*l, x*w+y*v+z*u+359*l)


def inv_plus(t):
    """1 / (rho+t), including t=0."""
    d = 2574+t**3-359*t
    x = Q(F(t*t-359, d), F(-t, d), F(1, d))
    require(x*Q(t, 1) == Q(1), "inverse")
    return x


def transition(i, j):
    # All vertices of the same target zone have identical future bills.
    if i == j:
        return Q()
    return Q(SIZES[j])*Q(SIZES[i], 1)*inv_plus(0)*inv_plus(SIZES[j])


ROW = tuple(tuple(transition(i, j) for j in ZONES) for i in ZONES)


@dataclass(frozen=True)
class Form:
    """Symbolic linear expression in 1, kappa, V_9, V_11, V_13."""
    terms: tuple

    def __add__(self, r):
        return Form(tuple(a+b for a, b in zip(self.terms, r.terms)))

    def __sub__(self, r):
        return Form(tuple(a-b for a, b in zip(self.terms, r.terms)))

    def __mul__(self, scalar):
        factor = scalar if isinstance(scalar, Q) else Q(scalar)
        return Form(tuple(a*factor for a in self.terms))


U, RATE, *VALUES = [Form(tuple(Q(int(i == j)) for i in range(5))) for j in range(5)]
ZERO = U*0


def average(x, row):
    return sum((a*b for a, b in zip(row, ROW[x])), ZERO)


def tree(power, horizon, varying):
    """Check every conditional row, and compare the two whole-tree laws."""
    raw = [[U*(clock(i)+clock(i, F(53, 125))+int(varying and i == 1 and x == 1))
            for x in ZONES] for i in range(horizon+1)]
    # Actual costs may differ by a bounded state term. First and second
    # menus are priced separately. Only the differences of V enter.
    future = [None]*horizon+[[RATE*(2*horizon)-VALUES[x]*power-raw[-1][x] for x in ZONES]]
    bell = [None]*horizon+[[ZERO]*3]
    quote = [dict() for _ in range(horizon)]
    for i in reversed(range(horizon)):
        future[i] = [average(x, future[i+1]) for x in ZONES]
        bell[i] = []
        for x in ZONES:
            gain, entropy, rhs = [], [], []
            for y in ZONES:
                work = raw[i+1][y]-raw[i][x]
                j = RATE+VALUES[x]-VALUES[y]
                info = j+future[i][x]-future[i+1][y]
                quote[i][x, y] = info
                gain.append(info)
                entropy.append(j)
                rhs.append(j*2-work+bell[i+1][y])
            require(average(x, gain) == average(x, entropy), "conditional GAIN")
            bell[i].append(average(x, rhs))
            if power == 2:
                for y in ZONES:
                    cost = raw[i+1][y]-raw[i][x]
                    require(gain[y] == cost-entropy[y]+bell[i][x]-bell[i+1][y],
                            "mismatch with the owned Bellman solution")
    seen = 0
    for start in ZONES:
        constants = set()
        prefixes = [(start, ZERO)]
        for i in range(horizon):
            prefixes = [(y, credit+quote[i][x, y]) for x, credit in prefixes
                        for y in ZONES if x != y]
        for end, credit in prefixes:
            surprise = RATE*horizon+VALUES[start]-VALUES[end]
            difference = raw[horizon][end]-credit-surprise
            constants.add(difference)
            if power == 2:
                require(difference == ZERO-bell[0][start], "path normalization")
            seen += 1
        require((len(constants) == 1) == (power == 2), "whole-tree BORN")
    return seen, quote[0]


def settlement():
    for row in ROW:
        require(sum(row, Q()) == Q(1), "transition masses")
    histories = rows = 0
    for varying, power in product((False, True), range(3)):
        first = []
        for depth in range(1, 7):
            n, initial = tree(power, depth, varying)
            histories += n
            rows += 3*depth
            first.append(initial)
        if power == 2:
            require(any(first[0][x, y] != first[1][x, y] for x, y in product(ZONES, repeat=2)
                        if x != y), "first payment frozen across horizons")
    print(f"{rows} conditional rows | {histories} terminal zone histories | two clock conventions")


def origin_receipts(count=384):
    """One name. Test the same prefix with no link, a unique link, a
    second prefix in the same zone, or just one extraneous whole path."""
    paths = [(1, 1, 1)]
    for _ in range(3*count+1):
        paths.append(tuple(sum(SIZES[j]*paths[-1][j] for j in ZONES if j != i) for i in ZONES))
    lo, hi = logarithm(F(2))
    _, _, a, b = enclosure(72)
    lo, hi = lo/logarithm(b)[1], hi/logarithm(a)[0]
    tests = coincident = 0
    for x, z in product(ZONES, repeat=2):
        start = (x+1) % 3  # the tested one-edge prefix really can end in zone x
        sums = [0]*4
        for n in range(1, count+1):
            room = paths[n][z]**2
            known = paths[3*n][x]
            for i, size in enumerate((paths[3*n+1][start], known, 2*known, known+1)):
                d = width((size+room-1)//room)
                require(room*fib(d) < size <= room*fib(d+1), "old question price")
                sums[i] += d
                tests += 1
                if i == 1:
                    single = d
                if i == 3:
                    coincident += d == single
        extra = F(sums[2]-sums[1], count)
        require(lo-F(1, 30) < extra < hi+F(1, 30), "cost of one extra origin")
        require(0 <= sums[3]-sums[1] <= 2, "a single extra path")
        gain = F(sums[0]-sums[1], count)
        require(K[0]+V[start][0]-V[x][1]-F(1, 30) < gain
                < K[1]+V[start][1]-V[x][0]+F(1, 30), "one-order gain")
    print(f"{tests} individual receipts | {coincident} unchanged costs despite a false path")


def equality():
    # Local encodings can be arbitrary functions of a three-element order.
    # Check whether a verdict on a pair of records can decide equality.
    accepted = 0
    sample = tuple(product(range(3), repeat=3))
    for a, b in product(sample, repeat=2):
        yes = {(a[i], b[i]) for i in range(3)}
        no = {(a[i], b[j]) for i, j in product(range(3), repeat=2) if i != j}
        require(yes.isdisjoint(no) == (len(set(a)) == len(set(b)) == 3), "two encoders")
        accepted += yes.isdisjoint(no)
    require(accepted == 36, "local equality")
    print(f"{len(sample)**2} preparations of local letters | {accepted} valid pairs")


def stopped(limit=48):
    # At the start of every pair the old reader must already have the
    # whole packet. BA = a particular return. BB = any other two-edge rank.
    def packet(start, path, index):
        if path == (VERTICES[ZONE[start]][0], start):
            return "100"
        return "1010"+write_tape(14, 0, 0, index)

    labelled = 0
    for start in (0, 9, 20):
        pairs = [(i, j) for i in VERTICES[ZONE[start]] for j in VERTICES[ZONE[i]]]
        code = sorted(packet(start, pair, i) for i, pair in enumerate(pairs))
        require(not any(t.startswith(s) for s, t in zip(code, code[1:])), "prefix collision")
        require(all("11" not in w and w.endswith("0") for w in code), "invalid word")
        require(code[0] == "100" and all(len(w) == 18 for w in code[1:]), "prices")
        require(scale(3)+G(len(code)-1)*scale(18) <= scale(2), "active mass")
        labelled += len(code)

    # Start vertex 0. Public v=(9,). All clocks share initial phase zero.
    # Split the exact path multiplicities by current zone and unspent signs.
    # No event is assigned a probability by sampling.
    current = {(1, clock(1)): 1}
    cuts = regions = previous = 0
    for j in range(1, limit+1):
        n = 1+2*j
        step = clock(n)-clock(n-2)
        following = {}
        stopped_now = all_extensions = 0
        for (zone, available), number in current.items():
            regions += 1
            for last in ZONES:
                special = int(zone == last)
                size = counts(2)[zone][last]
                all_extensions += number*size
                for fee, k in ((3, special), (18, size-special)):
                    if available < fee:
                        stopped_now += k*number
                    elif k:
                        key = (last, available-fee+step)
                        following[key] = following.get(key, 0)+k*number
                    base = 33
                    q, r = divmod(available, base)
                    require((q == 0 and r < fee) == (available < fee), "stack verdict")
                    if available >= fee:
                        signed = r-fee+step
                        require(abs(signed//base) <= 1, "more than one stack operation")
                        require((q+signed//base)*base+signed%base == available-fee+step,
                                "lost time")
        require(stopped_now+sum(following.values()) == all_extensions, "missed paths")
        require(following.get((1, clock(n)-3*j)) == 1, "lost infinite repetition")
        # r nonreturn packets have price 3*j+15*r. The admissible
        # maximum grows by zero or one at each step, and always is attained.
        maximum = (clock(n-2)-3*j)//15
        require(maximum-previous in (0, 1), "budget growth")
        require({clock(n)-3*j-15*k for k in range(maximum+1)}
                == {v for _, v in following}, "prefix budget set")
        require((stopped_now > 0) == (maximum == previous), "stopping levels")
        previous = maximum
        # Test the exponential bound with the upper estimate
        # 2 * count / 21^n for actual mass and 4 * (2/5)^j for the envelope.
        require(2*sum(following.values())*5**j <= 4*2**j*21**n, "tail envelope")
        cuts += stopped_now > 0
        current = following
    print(f"{labelled} sealed addresses | {regions} stack states | "
          f"{limit} surviving levels | {cuts} levels with a new certificate")


def first_branch():
    """Certify every published decimal for one step from a fixed vertex of zone 9."""
    r, R, _, _ = enclosure(72)

    def rounded(lo, hi, places):
        x = down(10**places*lo+F(1, 2))
        require(x == down(10**places*hi+F(1, 2)), "rounding disagreement")
        return x

    measures = []
    for x in (1, 2):
        low = (R+9)/(R*(R+SIZES[x]))
        high = (r+9)/(r*(r+SIZES[x]))
        measures.append((low, high, K[0]-V[x][1], K[1]-V[x][0]))
    h = sum(n*a*j for n, (a, _, j, _) in zip(SIZES[1:], measures))
    H = sum(n*b*k for n, (_, b, _, k) in zip(SIZES[1:], measures))
    got = [(rounded(a, b, 9), rounded(j, k, 6), rounded(2*h-k, 2*H-j, 6))
           for a, b, j, k in measures]
    require(got == [(43003955, 6538624, 6668112), (40535115, 6661488, 6545248)]
            and rounded(h, H, 6) == 6603368, "first-step prices")
    print("early price order reversed at fixed terminal time")


def suffixes():
    # x is paid work less the length of a sealed packet. If a suffix
    # has no negative prefix sum, an open initial group can preload it.
    tested = positive = 0
    for n in range(7):
        for x in product(range(-2, 3), repeat=n):
            level = [0]
            for v in x:
                level.append(level[-1]+v)
            witness = [all(k >= s for k in level[i:]) for i, s in enumerate(level[:-1])]
            demand = count = 0
            for i in range(n-1, -1, -1):
                demand = max(0, demand-x[i])
                require(witness[i] == (demand == 0), "wrong compatibility")
                count += witness[i]
            require(level[-1]+demand <= 2*count, "suffix pressure")
            positive += level[-1] > 0
            tested += 1
    print(f"{tested} samples with individual suffixes | {positive} positive total surpluses")


def causal_packets(size=6):
    # Two answers per row. A public bit is given before each decision.
    # The finite register is the last answer. Verify that timing can be
    # used as side information, but the unseen next timing is not needed.
    from collections import Counter
    from math import comb
    from origin_test import encode_group, ticks

    forms = {w: encode_group((0, 1), w) for n in range(size+1)
             for w in product(range(2), repeat=n)}
    codes = sorted(forms.values())
    require(all(not b.startswith(a) for a, b in zip(codes, codes[1:])), "ambiguous header")
    rows_for = {}
    answers = {}
    runs = 0
    for signs in product(range(2), repeat=size):
        for letters in product(range(2), repeat=size):
            groups = [[] for _ in range(4)]
            memory = 0
            for s, e in zip(signs, letters):
                groups[2*memory+s].append(e)
                memory = e
            rows = tuple(map(tuple, groups))
            packet = "B"+"".join(forms[w] for w in rows)
            require(rows_for.setdefault(packet, rows) == rows, "row collision")
            # Multinomial upper bound on the ranks, with no logarithmic rounding.
            for w in rows:
                tot = len(w)
                k = sum(w)
                require(comb(tot, k)*k**k*(tot-k)**(tot-k) <= tot**tot,
                        "row entropy")
            memory = 0
            cursor = Counter()
            for i, s in enumerate(signs):
                row = 2*memory+s
                memory = rows_for[packet][row][cursor[row]]
                cursor[row] += 1
                require(memory == letters[i], "causal address")
                require(answers.setdefault((packet, signs[:i+1]), memory) == memory,
                        "future price leaked into the current response")
            runs += 1
    require(sum((scale(ticks(w)) for w in rows_for), G(0)) <= scale(2), "packet mass")
    require(len(rows_for) < runs, "no test of shared packets")
    print(f"{runs} causal histories | {len(rows_for)} packets | {len(answers)} partial observations")


def schedule_audit(depth=128):
    # Each threshold belongs to the phase interval on its right.
    # Rigorous rational enclosure makes the sorting independent of floats.
    path_count = (1, 1, 1)
    cutoffs = []
    totals = []
    failed = [None]*3
    samples = 0
    for n in range(1, depth+1):
        path_count = tuple(sum(SIZES[j]*path_count[j] for j in ZONES if j != i)
                           for i in ZONES)
        low, high = n*K[0], n*K[1]
        m = down(low)
        require(m == down(high), "phase outside certified interval")
        cutoffs.append((low-m, high-m, n))
        ordered = sorted(cutoffs)
        require(ordered[0][0] > 0 and ordered[-1][1] < 1 and
                all(x[1] < y[0] for x, y in zip(ordered, ordered[1:])), "ambiguous phase")
        counts_by_total = {m: 0, m+1: 0}
        for r, entry in enumerate(ordered):
            if entry[-1] == n:
                counts_by_total = {m: n-r, m+1: r+1}
                break
        words = set()
        if n <= 16 or n in (32, 64, depth):
            intervals = [(F(0), F(0), 0)]+ordered+[(F(1), F(1), 0)]
            for x, y in zip(intervals, intervals[1:]):
                phase = (x[1]+y[0])/2
                sums = [clock(i, phase) for i in range(n+1)]
                w = tuple(b-a for a, b in zip(sums, sums[1:]))
                require(set(w) <= {6, 7}, "wrong actions")
                words.add(w)
            require(len(words) == n+1 and
                    all(sum(sum(w) == d for w in words) == k for d, k in counts_by_total.items()),
                    "nonseparating clocks")
            samples += len(words)
        reserve_needed = 0
        for i in ZONES:
            for budget, how_many in counts_by_total.items():
                need = width(path_count[i]*how_many)-budget
                require(width(path_count[i]) <= budget+2, "fixed clock failed")
                if need > 2 and failed[i] is None:
                    failed[i] = n
                reserve_needed = max(reserve_needed, need)
        totals.append(reserve_needed)
        if n == 2:
            require(counts_by_total == {12: 1, 13: 2} and
                    path_count[0]*2 == 1004 > fib(16) == 987, "same total")
    require(failed == [2, 3, 3], "clock obstruction")
    print(f"{samples} mechanical words | first missed deadlines {failed} | "
          f"joint reserve at 2,4,8,...,{depth}: {[totals[2**j-1] for j in range(1, depth.bit_length())]}")


def past_clock(depth=64, past=512):
    """Separate past and future cuts. Count actual timing words on the same past."""
    from bisect import bisect_right

    def cut(j):
        lo, hi = sorted((j*K[0], j*K[1]))
        i = down(lo)
        require(i == down(hi), "ambiguous floor")
        return lo-i, hi-i

    bounds = {j: cut(j) for j in range(-past, depth+1)}
    ordered = sorted(bounds, key=bounds.get)
    require(ordered[0] == 0 and all(bounds[i][1] < bounds[j][0]
            for i, j in zip(ordered, ordered[1:])), "overlapping timing cuts")
    # Use only these certified ranks in the combinatorial part of the decoder.
    ranks = {j: i for i, j in enumerate(ordered)}

    def read(theta, start, end):
        sums = []
        for i in range(start, end+1):
            lo, hi = sorted((i*K[0], i*K[1]))
            require(up(lo-theta) == up(hi-theta), "timing sample outside cell")
            sums.append(up(lo-theta))
        return tuple(y-x for x, y in zip(sums, sums[1:]))

    counts_by_start = (1, 1, 1)
    plans = []
    first = None
    cells = 0
    for n in range(1, depth+1):
        counts_by_start = tuple(sum(SIZES[j]*counts_by_start[j] for j in ZONES if j != i)
                                for i in ZONES)
        future = sorted(ranks[i] for i in range(1, n+1))
        for ell in range(past+1):
            old = sorted(ranks[-i] for i in range(ell+1))
            keys = [bisect_right(old, w) for w in future]
            if len(set(keys)) == n:
                break
        else:
            raise AssertionError("past too short")
        plans.append(ell)
        cells += ell+1
        base = down(n*K[0])
        # Crossing a nonterminal future cutoff in the same past interval
        # produces two words with the same total. Both must fit the report.
        for w in future:
            if w == ranks[n]:
                continue
            total = base+(w < ranks[n])
            required = width(2*max(counts_by_start))-total
            require(required <= 4, "two schedules exceed bound")
            if required > 3 and first is None:
                first = n
        if n == 19:
            amount = 2*counts_by_start[0]
            require(ranks[2] > ranks[19] and base == 121 and
                    amount == 59_458_892_697_430_456_578_092_700 and
                    amount > fib(125) == 59_425_114_757_512_643_212_875_125, "19-step deficit")
            # Even a very long common past leaves two distinct answers.
            prev, nxt = ordered[ranks[2]-1], ordered[ranks[2]+1]
            a = (bounds[prev][1]+bounds[2][0])/2
            b = (bounds[2][1]+bounds[nxt][0])/2
            u, v = read(a, 0, n), read(b, 0, n)
            require(read(a, -past, 0) == read(b, -past, 0) and
                    sum(u) == sum(v) == base and
                    [k for k, (x, y) in enumerate(zip(u, v), 1) if x != y] == [2, 3],
                    "clock fork")
        # For selected horizons reconstruct both observed parts of each
        # joint word, independently of the ranking test.
        if n in (2, 3, 19, depth):
            points = sorted([*old, *future])
            groups = {}
            for a, b in zip(points, points[1:]+[len(ordered)]):
                left = bounds[ordered[a]][1]
                right = bounds[ordered[b]][0] if b < len(ordered) else F(1)
                theta = (left+right)/2
                previous = read(theta, -ell, 0)
                groups.setdefault(previous, set()).add(read(theta, 0, n))
            require(len(groups) == ell+1 and sum(map(len, groups.values())) == ell+n+1
                    and max(map(len, groups.values())) == 2, "mistaken past refinement")
    require(first == 19, "first four-tick obstruction")
    print(f"{cells} past cells | first four-tick deadline {first} | "
          f"past lengths for 2,3,19,{depth}: {[plans[i-1] for i in (2, 3, 19, depth)]}")


def phase_receipts(depth=12, horizon=128):
    """Count possible clock extensions and compare the same order before/after proof."""
    from bisect import bisect_left

    top = 3*horizon+depth
    floor = [down(j*K[0]) for j in range(top+1)]
    require(all(floor[j] == down(j*K[1]) for j in range(top+1)), "uncertain phase count")
    lower = [i*K[0]-n for i, n in enumerate(floor)]+[F(1)]
    upper = [i*K[1]-n for i, n in enumerate(floor)]+[F(1)]
    last = top+1
    rank = sorted(range(last+1), key=lower.__getitem__)
    require(all(upper[a] < lower[b] for a, b in zip(rank, rank[1:])), "clock gap")
    inverse = {j: k for k, j in enumerate(rank)}
    full = []
    prev = []
    paths = [(1, 1, 1)]
    for i in range(top+1):
        prev = sorted([*prev, inverse[i]])
        full.append(prev)
        paths.append(tuple(sum(SIZES[j]*paths[-1][j] for j in ZONES if i != j)
                           for i in ZONES))

    def count(length, a, b):
        return bisect_left(full[length], inverse[b])-bisect_left(full[length], inverse[a])

    def old_cost(amount, modes):
        t = width((amount+modes-1)//modes)
        require((t == 0 or modes*fib(t) < amount) and
                amount <= modes*fib(t+1), "old order capacity")
        return t

    def check_cells(d):
        out = [rank[i] for i in full[d]]+[last]
        return list(zip(out, out[1:]))

    pair_counts = bills = cuts = 0
    for d in range(depth+1):
        for a, b in check_cells(d):
            lo, hi = lower[b]-upper[a], upper[b]-lower[a]
            require(0 < lo <= hi <= 1, "bad gap")
            for n in range(1, horizon+1):
                h = 3*n+depth
                m = count(n+d, a, b)
                old = count(h, a, b)
                # The exact discrepancy is bounded by the distance between
                # the endpoint indices, with 1 identified with index 0.
                gap = abs((0 if b == last else b)-a)
                for length, val in ((n+d, m), (h, old)):
                    require(1 <= val <= length-d+1, "extension count")
                    if gap:
                        require((length+1)*hi-gap < val < (length+1)*lo+gap,
                                "phase discrepancy")
                    else:
                        require(val == length+1, "root cell")
                # At absolute depth d+n the worst clock is at the left end.
                latest = floor[n+d-a]+1+floor[a]
                allowed = floor[n+d]+1
                require(allowed-latest == int(inverse[n+d] < inverse[a]),
                        "released time")
                if n <= 12:
                    # Sample each refinement between two successive cuts.
                    order = [rank[i] for i in full[n+d] if inverse[a] <= i < inverse[b]]+[b]
                    durations = [clock(n+d, (upper[i]+lower[j])/2)
                                 for i, j in zip(order, order[1:])]
                    require(len(durations) == m and max(durations) == latest,
                            "worst time not attained")
                cuts += 1
                if n in (1, 7, 16, 32, 64, horizon):
                    for zone in ZONES:
                        if (d == 0 and zone != 0) or (d == 1 and zone == 0):
                            continue
                        total = (h+1)*paths[h][0]
                        certified = old*paths[h-d][zone]
                        for channels in (1, 2):
                            modes = paths[n][zone]**2*m**channels
                            high = old_cost(total, modes)
                            low = old_cost(certified, modes)
                            require(low <= high, "claim increases cost")
                            bills += 1
    require(check_cells(1) == [(0, 1), (1, last)] and
            check_cells(2) == [(0, 1), (1, 2), (2, last)], "first two partitions")
    for m in range(2, top+1):
        parent = count(m, 1, last)
        u, v = count(m, 1, 2), count(m, 2, last)
        require(parent == u+v and parent**2-u**2-v**2 == 2*u*v > 0, "mixed pairs")
        pair_counts += 1
    f, g = lower[1], upper[1]
    require(F(2, 5) < f < g < F(41, 100) and PHI < G(F(13, 8)), "refund range")
    require((1-g)**2*F(8, 13)-g**2-(1-2*f)**2 > F(3, 500), "additive clock model")
    a, b = 2*f*(1-2*g)/(1-f)**2, 2*g*(1-2*f)/(1-g)**2
    require(F(42833448, 10**8) < a < b < F(42833449, 10**8), "independent phase share")
    print(f"{cuts} phase refinements | {bills} paired receipts | {pair_counts} mixed counts "
          "| distinct phase pairs 42.833448% to 42.833449%")


def retained_stock(depth=128, sample=512):
    """Finite witnesses for compulsory stock and the exact expiry of a refund."""
    # Compare affine forms at certified bounds on kappa. Equality is
    # used at the sharp deadline, so approximate sorting is insufficient.
    def evaluate(pair, v=K[0]):
        return pair[0]*v+pair[1]

    def sub(a, b):
        return a[0]-b[0], a[1]-b[1]

    def add(a, b):
        return a[0]+b[0], a[1]+b[1]

    def negative(pair):
        a, b = (evaluate(pair, v) for v in K)
        require((a < 0) == (b < 0) and (a == 0) == (b == 0), "ambiguous comparison")
        return a < 0

    last = 2*depth+sample
    base = [down(i*K[0]) for i in range(last+1)]
    require(all(base[i] == down(i*K[1]) for i in range(last+1)), "floor envelope")
    point = [(i, -x) for i, x in enumerate(base)]
    zero, one = (0, 0), (0, 1)
    blocks = {}
    for d in range(1, depth+1):
        a = max(range(1, d+1), key=lambda i: evaluate(point[i]))
        j = next(i for i in range(d+1, last+1) if negative(sub(point[a], point[i])))
        blocks[a] = j
    require(blocks == {1: 2, 2: 7, 7: 12, 12: 17, 17: 22, 22: 49, 49: 174},
            "wrong record sequence")

    def gaps(length):
        order = sorted(point[:length+1], key=evaluate)+[one]
        return [sub(y, x) for x, y in zip(order, order[1:])]

    def refunded(parts, threshold):
        value = zero
        for gap in parts:
            delta = sub(gap, sub(one, threshold))
            if not negative(delta):
                value = add(value, delta)
        return value

    windows = rows = 0
    for q, j in blocks.items():
        after, before = gaps(j-1), gaps(j-2)
        require(refunded(after, point[q]) == zero and
                negative(sub(zero, refunded(before, point[q]))), "look-ahead threshold")
        for i in range(j):
            # Explicit later cut no farther than 1 - {q*kappa} clockwise.
            k = i-q if i >= q else i+j-q
            require(0 <= k < j and i != k, "rank range")
            diff = sub(point[k], point[i])
            step = add(diff, one) if negative(diff) else diff
            require(not negative(sub(sub(one, point[q]), step)), "record gap")
        for i in range(q, q+sample):
            # The reserve is needed for any irreversible payment which
            # leaves the next j deadlines attainable. Compare actual sums.
            ordinals = range(i, i+j)
            cap = min(2*(base[m]+1-(base[m-q]+1+base[q])) for m in ordinals)
            require(cap == 0, "permanent transfer")
            windows += 1

    # For a check begun at d-1, compare the old packet budget with
    # the actual clock on the compatible path, without resetting phase.
    def spent(pos, index):
        diff = pos-index
        if diff <= 0:
            return base[index]-base[-diff]
        return base[index]+base[diff]+1

    protected = fresh_extra = 0
    for start in range(33):
        chosen = VERTICES[ZONE[start]][0]
        via = VERTICES[ZONE[chosen]][0]
        require(chosen in VERTICES[ZONE[via]] and len(VERTICES[ZONE[chosen]]) > 1,
                "unavailable late test")

    # Reconstruct the actual stock on both sides of every finite cut.
    for d in range(1, depth+1):
        q = max(t for t in blocks if t <= d)
        j = blocks[q]
        for index in range(d+1):
            word_cost = 0 if index == d else base[d-index]+1
            used = word_cost+base[index]
            stock = base[d]+1-used
            require(stock in (0, 1) and not negative(sub(point[q], point[index])),
                    "initial stock")
            future = base[j-index]+1+base[index]
            require(future == base[j]+1 and
                    future-used == stock+(base[j]-base[d]), "wrong tight continuation")
            # Each BA must already be present before its first reply.
            opening = spent(d-1, index)
            require(spent(d, index) == used and used-opening in (6, 7), "late start")
            for group, end in enumerate(range(d, j, 2), 1):
                require(spent(end, index)-opening >= 3*group, "failed open return")
                protected += 1
            if used-opening == 7 and base[d]-base[d-1] == 6 and d > 1:
                require(base[d-1]+1-opening == 1, "missing stock from late reset")
                fresh_extra += 1
            rows += 1

    require(fresh_extra > 0 and protected >= rows, "no late reset witness")
    print(f"{protected} open packets at late starts | {fresh_extra} hidden restarts")

    # Independent finite integration over rotation cells through level 2.
    intervals = []
    for length in range(7):
        threshold = point[2]
        expected = refunded(gaps(length), threshold)
        # Breakpoints are {-i*kappa} and {2*kappa-i*kappa}. Use both
        # types, including a wrap at zero.
        cuts = {zero, one}
        for i in range(length+1):
            for edge in (zero, threshold):
                offset = sub(edge, point[i])
                cuts.add(add(offset, one) if negative(offset) else offset)
        edges = sorted(cuts, key=evaluate)
        mass = zero
        for a, b in zip(edges, edges[1:]):
            def test(v):
                x = (evaluate(a, v)+evaluate(b, v))/2
                return all((x+i*v) % 1 < evaluate(threshold, v) for i in range(length+1))
            keep = test(K[0])
            require(keep == test(K[1]), "cut location")
            if keep:
                mass = add(mass, sub(b, a))
        require(mass == expected, "wrong mean refund")
        intervals.append(mass)
    require(intervals[0] == point[2] and intervals[1] == point[4] and
            intervals[5] == point[5] and intervals[6] == zero, "two-step receipt")
    phase = F(21, 25)
    require([clock(i, phase) for i in (1, 2, 7)] == [6, 12, 45] and
            [clock(i) for i in (1, 2, 7)] == [7, 13, 45], "next service misses one step")
    # A single old address through seven pairs. On the eighth pair
    # the price of that same prefix cannot be reached by its deadline.
    first = 9
    pairs = [(i, j) for i in VERTICES[ZONE[first]] for j in VERTICES[ZONE[i]]]
    require(pairs[0][0] == 0 and (0, first) in pairs and (1, first) in pairs,
            "choice of return")
    long_packet = "1010"+write_tape(14, 0, 0, pairs.index((1, first)))
    address = ""
    margins = []
    for j in range(1, 9):
        address += "100" if j <= 3 else long_packet
        require("11" not in address and address.endswith("0"), "debt on next packet")
        margins.append(clock(2*j-1, phase)-len(address))
    require(margins == [3, 13, 23, 18, 12, 7, 2, -3] and
            len(address) == 99 and clock(15, phase) == 96, "finite decision")
    print(f"issued through 7 | first failed group 8 at edge 17 | margins {margins}")
    print(f"{rows} stock witnesses | {windows} future menus | rightmost cut -> next {blocks}")


def indispensable_last_letters():
    """All possible last-letter tables up to 4 by 4 and an actual old equality."""
    from collections import Counter

    def exposed(table):
        rows = Counter(i for i, _ in table)
        cols = Counter(j for _, j in table)
        return [(i, j) for i, j in table if rows[i] >= 2 and cols[j] >= 2]

    cases = 0
    for r, s in product(range(2, 5), repeat=2):
        grid = tuple(product(range(r), range(s)))
        best = 0
        for mask in range(1 << len(grid)):
            edges = [e for k, e in enumerate(grid) if mask >> k & 1]
            joint = len(exposed(edges))
            require(len(edges)-joint <= r+s-2, "two independent erasures")
            if not joint:
                best = max(best, len(edges))
            cases += 1
        require(best == r+s-2, "sharp star bound")

    # An order of length five, already authenticated through its return to 0.
    orders = [(9, 0, a, b, c) for a in VERTICES[0] for b in VERTICES[ZONE[a]]
              for c in VERTICES[ZONE[b]]]
    require(len(set(orders)) == len(orders) == 11190 == sum(counts(3)[0]),
            "distinct old labels")
    # I_(6,6) = [x_2,1). No extra clock subcell through edge five.
    pts = [(j*K[0]-down(j*K[0]), j*K[1]-down(j*K[0])) for j in range(1, 6)]
    require(all(0 < lo <= hi < 1 for lo, hi in pts)
            and all(hi < pts[1][0] for i, (_, hi) in enumerate(pts) if i != 1),
            "clock labels at cut")
    q = len(VERTICES[0])
    size = len(orders)
    limit = 2*q-2
    ordinary, one_early, fixed_early = [width((size+k-1)//k)
                                        for k in (q*q, limit, q)]
    require((ordinary, one_early, fixed_early) == (7, 13, 14), "price to lose a reader")
    for cost, lower in [(7, 10224), (9, 8660)]:
        require(size-fib(cost+1)*limit == lower, "indispensable pairs")

    # Fill actual Golden addresses. Fix the very same successful label
    # and reference for both separate false comparisons.
    pages = tuple(write_tape(7, 0, 0, k) for k in range(fib(8)))
    require(len(set(pages)) == 21 and all(len(p) == 7 and p.endswith("0")
            and "11" not in p for p in pages), "common address format")
    rows = list(product(pages, VERTICES[0], VERTICES[0]))
    assigned = dict(zip(rows, orders))
    require(len(assigned) == size, "lost label")
    matched = []
    for page in pages:
        table = [(a, b) for a, b in product(VERTICES[0], repeat=2)
                 if (page, a, b) in assigned]
        for a, b in exposed(table):
            alt_a = next(c for c in VERTICES[0] if a != c and (page, c, b) in assigned)
            alt_b = next(c for c in VERTICES[0] if b != c and (page, a, c) in assigned)
            reference = assigned[page, a, b]
            require(len({reference, assigned[page, alt_a, b],
                         assigned[page, a, alt_b]}) == 3, "wrong false pair")
            matched.append((reference, a, b))
    require(len(matched) >= 10224, "indispensability in actual code")
    # Start the future comparison at its entry (edge 3), with either
    # pre-installed reply. It is the last edge of this n=1 transmission.
    phase = F(21, 25)
    require((clock(2, phase), clock(3, phase), clock(7, phase)) == (12, 19, 45)
            and (clock(3), clock(7)-clock(3), clock(4)) == (20, 25, 26),
            "one missing unit even after the last report")
    # Price 3 for two selected returns, then price 18 each. The old
    # script has only the time since entry; no earlier ticks are reused.
    margins = [clock(3+2*i, phase)-clock(2, phase)-3*min(i+1, 2)-18*max(0, i-1)
               for i in range(12)]
    failure = next(i for i, v in enumerate(margins) if v < 0)
    require(failure == 4 and margins[:failure+1] == [4, 14, 9, 3, -2],
            "separation after deadline")
    for origin in VERTICES[0]:
        pairs = [(a, b) for a in VERTICES[ZONE[origin]] for b in VERTICES[ZONE[a]]]
        returns = [pair for pair in pairs if pair[1] == origin]
        require(len(returns) >= 2 and len(pairs) <= fib(15), "missing returns")
        expensive = "1010"+write_tape(14, 0, 0, pairs.index(returns[1]))
        tape = "100"*2+expensive*3
        require("11" not in tape and tape.endswith("0") and len(tape) == 60,
                "precommitted packet schedule")
    print(f"{cases} erasure tables | {size} labels | costs {ordinary}/{one_early}/"
          f"{fixed_early} | {len(matched)} exposed in one code | "
          f"old margins {margins[:failure+1]}")


def late_message_capacity():
    """A short address may share a prefix with a more expensive, sparser page."""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def choices(left):
        # Compare a leaf and a split, allowing a two-tick overrun.
        if left < 0:
            return frozenset({(0, 0)})
        out = {(int(left >= 2), int(left < 2))}
        if left:
            out.update((a+c, b+d) for a, b in choices(left-1)
                       for c, d in choices(left-2))
        return frozenset(out)

    for q in (4, 20, 22, 24, 458):
        for t in range(7):
            best = max(a*q*q+b*(2*q-2) for a, b in choices(t+2))
            require(best == fib(t+1)*q*q+fib(t)*(2*q-2), "adaptive page bound")
    require(11190-fib(7)*576-(fib(8)+fib(9))*46 == 1172, "two late rivals")

    # Second preparation: 0 -> 20, w = (6,), n = 2, T = 1. Timings
    # are visible independently of any loss of the order on one port.
    pts = [(j*K[0]-down(j*K[0]), j*K[1]-down(j*K[0])) for j in range(1, 8)]
    rank = sorted(range(7), key=lambda i: pts[i][0])
    require(all(0 < lo <= hi < 1 for lo, hi in pts) and
            all(pts[i][1] < pts[j][0] for i, j in zip(rank, rank[1:])), "phase order")
    active = [int(rank.index(i) >= rank.index(0)) for i in range(7)]
    cells = sum(active[:3])
    paths = [(a, b) for a in VERTICES[ZONE[20]] for b in VERTICES[ZONE[a]]]
    q = len(set(paths))
    labels = sum(active)*sum(counts(6)[ZONE[20]])
    require((q, cells, sum(active), active[2], labels) == (458, 2, 5, 0, 513078070),
            "second price inputs")
    require(pts[2][1] < pts[0][0], "spare unit not common to the two schedules")
    modes, single = (q*cells)**2, (2*q-2)*cells**2
    t = width((labels+modes-1)//modes)-1
    short = {write_tape(t, 0, 0, i) for i in range(fib(t+1))}
    long = {write_tape(t-1, 0, 0, i)+"10" for i in range(fib(t))}
    require(t == 14 and (len(short), len(long)) == (610, 377)
            and all(w[:t] not in short for w in long), "free end marker")
    require(all("11" not in w and w.endswith("0") for w in short | long), "invalid address")
    stars = {(0, i) for i in range(1, q)} | {(i, 0) for i in range(1, q)}
    require(len(stars)*cells**2 == single and
            all((x == 0) != (y == 0) for x, y in stars), "which order to read")
    require(labels-len(short)*modes == 1253910 and len(long)*single == 1378312 and
            fib(t)*modes+fib(t-1)*single < labels <= len(short)*modes+len(long)*single,
            "adaptive one-tick saving")
    print(f"adaptive pages | {len(short)} ordinary + {len(long)} sparse | "
          f"{labels} labels | net price {t} instead of {t+1}")


def cut_accounts(depth=48):
    """Rounding, real restarts, and a physically different shifted supply."""
    b = [clock(i) for i in range(3*depth+1)]
    lo = [i*K[0]-down(i*K[0]) for i in range(len(b))]
    hi = [i*K[1]-down(i*K[0]) for i in range(len(b))]
    require(all(v < 1 for v in hi), "upper clock")
    order = sorted(range(len(b)), key=lo.__getitem__)
    require(all(hi[i] < lo[j] for i, j in zip(order, order[1:])), "clock defect")
    excess = 0
    for m, k in product(range(1, depth+1), repeat=2):
        e = b[m]+b[k]-b[m+k]
        excess += e
        require(e == int(hi[m] < lo[m+k]), "independent rounding")
        for l in range(1, depth+1):
            require(e+b[m+k]+b[l]-b[m+k+l] ==
                    b[m]+b[k+l]-b[m+k+l]+b[k]+b[l]-b[k+l], "three cuts")
    for q in range(1, depth+1):
        for r in range(1, 3*depth//q+1):
            require(0 <= r*(1-hi[q])-(r*b[q]-b[r*q]) < 1, "repeated fresh calendar")

    # Same 6/7 work, different actual supply. Use rational eta strictly
    # between 0 and x_1. Both start from 1, including at time zero.
    eta = F(1, 5)
    supply = [1+clock(i, eta) for i in range(len(b))]
    require(all((hi[i] < eta or eta < lo[i]) and
                supply[i]-b[i] == int(i == 0 or eta < lo[i]) for i in range(len(b))),
            "supply surplus")
    for i in range(len(b)):
        for j in range(i+1, len(b)):
            require(b[j-i]-1 <= supply[j]-supply[i] <= b[j-i], "funding clock rate")
    require(eta < lo[1], "first clock witness")
    for m in range(1, depth+1):
        for a in range(m+1):
            # Exact worst expenditure in a cell with left endpoint x_a.
            slack = [supply[j]-(b[j]-int(hi[j] < lo[a] or j == a))
                     for j in range(m, len(b))]
            threshold = int(eta < lo[a])
            require(min(slack) >= threshold, "permanent outside option")
            if any(hi[a] < lo[j] and hi[j] < eta for j in range(m, len(b))) or (
                    threshold and any(hi[a] < lo[j] for j in range(m, len(b)))):
                require(min(slack) == threshold, "wrong deadline infimum")
            if a < 2:
                require(min(slack) == a, "first branch subsidy")
    print(f"{depth**2} cuts | {excess} extra ticks from separate starts | "
          f"{depth**3} triples | shifted funding refunds 0/1 per line")


def financing_profiles(depth=24, tail=19):
    """Check the two phase thresholds against a direct deadline-by-deadline budget."""
    end = depth+tail
    lo = [j*K[0]-down(j*K[0]) for j in range(end+1)]
    hi = [j*K[1]-down(j*K[0]) for j in range(end+1)]
    ids = sorted(range(end+1), key=lo.__getitem__)
    require(all(x < 1 for x in hi) and all(hi[i] < lo[j] for i, j in zip(ids, ids[1:])),
            "phase order for funding")
    rank = [ids.index(i) for i in range(end+1)]
    b = [clock(j) for j in range(end+1)]
    shifted = [1]+[7+x for x in b[:-1]]  # 1 + ceil(j*kappa - {kappa})
    require(all(shifted[i]-b[i] == int(i == 0 or rank[i] > rank[1])
                for i in range(end+1)), "wrong shifted supply")
    require((shifted[3], shifted[7], shifted[7]-shifted[3]) == (20, 46, 26),
            "shifted calendar at the old test")
    for i in range(end+1):
        for j in range(i+1, end+1):
            require(b[j-i]-1 <= shifted[j]-shifted[i] <= b[j-i],
                    "shifted calendar outside window")
    # h = 0, one shared tick, two coincident or separate thresholds,
    # a constant stock and two nonmonotone general controls.
    schedules = [[0]*(end+1), [3]*(end+1),
                 [shifted[i]-b[i] for i in range(end+1)],
                 [2*(shifted[i]-b[i]) for i in range(end+1)],
                 [int(r > rank[1])+int(r > rank[2]) for r in rank],
                 [(i*i+3) % 7 for i in range(end+1)],
                 [1+(i % 3) for i in range(end+1)]]
    pairs = grouped = 0
    for idx, q in enumerate(schedules):
        require(all(2*b[i]+q[i] <= 2*b[i+1]+q[i+1] for i in range(end)),
                "supply decreases")
        for m in range(1, depth+1):
            dates = range(m, m+tail+1)
            r = min(q[i] for i in dates)
            a, c = [max(rank[i] for i in dates if q[i] <= r+k) for k in (0, 1)]
            direct = {}
            for x, y in product(rank[:m+1], repeat=2):
                amount = min(q[i]+int(x >= rank[i])+int(y >= rank[i]) for i in dates)
                levels = int(max(x, y) >= a)+int(min(x, y) >= a and max(x, y) >= c)
                require(amount == r+levels, "finite funding criterion")
                if idx == 3 and m >= 2:
                    # For the two branches, a valid witness below the first
                    # cut suffices on (7,), but is not always in a short menu.
                    require(amount >= int(x >= rank[1])+int(y >= rank[1]),
                            "loss of shifted reserve")
                direct[x, y] = levels
                pairs += 1
            for d in range(min(4, m)+1):
                edges = sorted(rank[:d+1])+[end+1]
                for left, right in zip(edges, edges[1:]):
                    cells = [x for x in rank[:m+1] if left <= x < right]
                    L = len(cells)
                    first = sum(x < a for x in cells)
                    last = sum(x >= c for x in cells)
                    freq = [first**2, 0, (L-first)**2-(L-first-last)**2]
                    freq[1] = L**2-freq[0]-freq[2]
                    actual = [0, 0, 0]
                    for x, y in product(cells, repeat=2):
                        actual[direct[x, y]] += 1
                    require(actual == freq, "credits after restriction")
                    # Each paired clock knows its own supplementary length.
                    t = 7
                    total = sum(freq[k]*fib(t+r+k+1) for k in range(3))
                    require(total == sum(fib(t+r+direct[x, y]+1)
                                         for x, y in product(cells, repeat=2)),
                            "supplementary pages")
                    grouped += 1

    def greater(f, target):
        top = G(1-f)*PHI*PHI
        return G(target)*(G(f)+top) < top

    require(greater(hi[1], F(79158549, 10**8)) and
            not greater(lo[1], F(79158550, 10**8)),
            "normalized shifted weight")
    print(f"{pairs} deadline minima | {grouped} restricted price tables | "
          "shifted weight (6) 79.158549% to 79.158550%")


def equality_probe(depth=8, horizon=96):
    """The old list and both meters are fixed before opening the reference."""
    b = [clock(i) for i in range(horizon+1)]
    lo = [i*K[0]-down(i*K[0]) for i in range(horizon+1)]
    hi = [i*K[1]-down(i*K[0]) for i in range(horizon+1)]
    order = sorted(range(horizon+1), key=lo.__getitem__)
    require(all(t < 1 for t in hi) and all(hi[i] < lo[j] for i, j in zip(order, order[1:])),
            "probe order")
    rank = [order.index(i) for i in range(horizon+1)]
    ids = sorted(range(1, depth+1), key=rank.__getitem__)
    accepted = 0
    for q in product(range(3), repeat=depth):
        calibrated = all(2*(b[j-i]-1) <= 2*(b[j]-b[i])+q[j-1]-q[i-1] <= 2*b[j-i]
                         for j in range(2, depth+1) for i in range(1, j))
        ordered = [q[i-1] for i in ids]
        require(calibrated == (ordered == sorted(ordered)), "phase versus funding order")
        accepted += calibrated
    require(accepted == (depth+1)*(depth+2)//2, "funding histories")

    # Distinct phase intervals have certified positive lengths. Test
    # both one and two steps in the pooled income, including equality
    # at the cut, and the no-switch case.
    thresholds = [rank[i] for i in ids]+[horizon+1]
    checks = 0
    for x, y in product(thresholds, repeat=2):
        if x > y:
            continue
        q = [int(t > x)+int(t > y) for t in rank]
        for m in range(1, depth+1):
            cells = rank[:m+1]
            price = {}
            for a, c in product(cells, repeat=2):
                worst = [q[j]+int(a >= rank[j])+int(c >= rank[j])
                         for j in range(m, horizon+1)]
                slack = min(worst)
                require(worst[0]-slack <= 2 and slack == int(max(a, c) >= x) +
                        int(min(a, c) >= x and max(a, c) >= y), "late price witness")
                price[a, c] = 2-slack
                checks += 1
            right = max(cells)
            require(price[0, 0]-price[right, right] == int(right >= x)+int(right >= y),
                    "paired probe")
    for start in (0, 1):
        receipt = [2*b[i]+(start if i <= 1 else 1-start) for i in range(horizon+1)]
        lower = all(receipt[j]-receipt[i] >= 2*(b[j-i]-1)
                    for j in range(2, horizon+1) for i in range(1, j))
        upper = all(receipt[j]-receipt[i] <= 2*b[j-i]
                    for j in range(1, horizon+1) for i in range(j))
        require((lower, upper) == (start == 0, start == 1), "missing one window bound")
    paths = sum(counts(1)[0])
    require(all(5*(2*i-2) < i*i for i in (9, 20, 22, 24)), "sparse address pages")
    full = 4*sum(counts(3)[0])
    d = width((full+paths**2-1)//paths**2)
    short = fib(d)*paths**2
    sparse = (fib(d+1)+fib(d+2))*(2*paths-2)
    require((2*paths**2, full, d, full-short-sparse) == (1152, 44760, 10, 2362),
            "full old list")
    # Independently encode all values at both two-clock settings.
    for n, t in [(2*paths**2, 2), (full, d)]:
        addresses = [write_tape(t, 0, 0, i) for i in range(fib(t+1))]
        messages = list(product(addresses, VERTICES[0], VERTICES[0]))[:n]
        require(len(set(messages)) == n, "distinct full identifiers")
        prices = []
        for income in (b, [1]+[7+v for v in b[:-1]]):
            for a in (0, rank[1]):
                # Same initial receipt, transferable amount certified by
                # a concrete deadline and a lower bound from the phase order.
                grant = min(2*(income[j]-b[j]+int(a >= rank[j]))
                            for j in range(1, horizon+1))
                prices.append(t-grant)
        require(prices == [t, t, t, t-2], "two different bills")
        print(f"old equality {n} | new payments {prices}")
    print(f"{3**depth} funding histories | {accepted} calibrated | {checks} paired probes")


def earlier_receipts():
    """Two old work windows cap new *recognized* income once. No new principal."""
    from itertools import combinations

    b = [clock(j) for j in range(85)]
    shifted = [1]+[7+z for z in b[:-1]]
    lo = [j*K[0]-down(j*K[0]) for j in range(len(b))]
    hi = [j*K[1]-down(j*K[0]) for j in range(len(b))]
    order = sorted(range(len(b)), key=lo.__getitem__)
    require(all(x < 1 for x in hi) and all(hi[i] < lo[j] for i, j in zip(order, order[1:])),
            "calendar phases")
    rank = [order.index(i) for i in range(len(b))]
    # Within each of the following elementary cells every reading is fixed.
    phases = [(hi[i]+lo[j])/2 for i, j in zip(order, order[1:])]+[(hi[order[-1]]+1)/2]
    prices = [[clock(i, f) for i in range(len(b))] for f in phases]

    def between(a, b=None):
        return range(rank[a], len(prices) if b is None else rank[b])

    def bill(first, second):
        return [x+y for x, y in zip(first, second)]

    # Only the indicated cell boundaries occur through 22, so these
    # are actual measured words, not narrower subsets of their phases.
    cells = sorted(range(23), key=rank.__getitem__)
    require(cells[cells.index(1)+1] == 6 and cells[-1] == 22 and
            lo[22]-hi[6] > F(1, 2), "mixed phase words")
    mixed = 0
    for x, y in product(between(1, 6), between(22)):
        w = bill(prices[x], prices[y])
        require(prices[x][35]-prices[x][33] == prices[y][39]-prices[y][37] == 12,
                "independent positions at 33 and 37")
        require(w[34]-w[33] == w[39]-w[38] == 12, "two earlier work receipts")
        require((w[40], w[41], w[42]) == (512, 525, 538), "mixed deadline costs")
        due = 2*shifted[40]
        require((due, 2*shifted[41], 2*shifted[42]) == (514, 528, 540), "actual income")
        require((due+12-w[41], due+24-w[42]) == (1, 0), "one versus two receipts")
        mixed += 1
    # The single-window obstruction for every intervening phase cut in
    # a finite menu. If the past had two short bills and the new prefix
    # was short on both sides, the new part cannot be long on both.
    singles = 0
    for x, y in product(range(len(prices)), repeat=2):
        if phases[y]-phases[x] < F(1, 2):
            continue
        w = bill(prices[x], prices[y])
        for k in range(1, len(w)//2):
            prior_min = w[k]
            for j in range(k, len(w)-k):
                prior_min = min(prior_min, w[j]-w[j-k])
                if w[j] != 2*(b[j]-1):
                    continue
                require(w[j+k]-w[j] <= prior_min+1, "one old joint receipt")
                singles += 1

    # Left-hand calibration. The same two old bills can be chosen
    # before the selected deadline. The two relevant phase types are
    # independently prepared under the *same* first reading, 7.
    sample = [F(3, 8), F(1, 32)]
    flags = tuple(product(range(2), repeat=2))
    left = {}
    for a, c in flags:
        w = [clock(i, sample[a])+clock(i, sample[c]) for i in range(16)]
        require(w[1] == 14 and w[13] == 166+a+c and w[15]-w[13] == 26, "flags")
        old = [w[i+1]-w[i] for i in range(1, 13)]
        minimum = min(x+y for x, y in combinations(old, 2))
        require(minimum == 24 and 2*shifted[13] == 2*b[13] == 168, "old pair")
        left[a, c] = 2*shifted[13]+minimum-w[15]
        require(left[a, c] == -a-c, "charge on left word")
    no_change = []
    for mask in range(1 << len(flags)):
        allowed = [f for i, f in enumerate(flags) if mask >> i & 1]
        if min([0]+[left[f] for f in allowed]) == 0:
            no_change.append(allowed)
    require(no_change == [[], [(0, 0)]], "independent calibration")
    # On the right word a real late trial is needed to distinguish the
    # two possible rules surviving a scalar left-price measurement.
    w = [2*clock(i, F(21, 25)) for i in range(8)]
    require((w[2]-w[1], w[4]-w[3], w[5], w[7]) == (12, 12, 64, 90),
            "right-hand receipts")
    for income in (b, shifted):
        available = min(2*income[7], 2*income[5]+(w[2]-w[1])+(w[4]-w[3]))
        require(available == w[7], "late release still possible")
    # Reprice the *whole* original list. At each cut both possible
    # stale scripts can still deliver the short returns, even if the
    # two held signs were withheld on one side. No label can be dropped.
    full, q = 4*sum(counts(3)[0]), len(VERTICES[0])
    width_all = width((full+q*q-1)//(q*q))
    for t, end in [(sample[0], 15), (sample[1], 15), (F(21, 25), 7), (F(21, 25), 17)]:
        for step in range(2, end+1):
            need = 3*((step-2)//2+1)
            require(clock(step, t)-clock(1, t)-2*int(step == end) >= need,
                    "premature proof from a missed scripted return")
    results = {f: width_all-left[f] for f in flags}
    # For a payment one below the claim, the initial spare and the
    # charge together are <= 2; thus only widths d,d+1 can be long.
    short = fib(width_all)*q*q
    single = sum(fib(k+1) for k in (width_all, width_all+1))*(2*q-2)
    require(full-short-single == 2362 and width_all == 10, "two-rival floor lost")
    require(results == {(0, 0): 10, (0, 1): 11, (1, 0): 11, (1, 1): 12},
            "full left price range")
    right = width_all-(min(2*shifted[7], 2*shifted[5]+24)-w[7])
    require(right == 10 and 2*shifted[7]-w[7] == 2, "right price after holding funds")
    print(f"all {full} old labels | shifted 10/8 -> {results[0, 0]}/{right} | "
          f"unrestricted left {max(results.values())}")
    print(f"two paid receipts | {mixed} mixed refinements | {singles} single windows | "
          f"left unchanged {no_change} | mixed prices 0/1/2")


def displaced_readers(depth=384):
    """Find two real old windows separately, followed by a jointly tight due date."""
    lo = [j*K[0]-down(j*K[0]) for j in range(depth+1)]
    hi = [j*K[1]-down(j*K[0]) for j in range(depth+1)]
    order = sorted(range(depth+1), key=lo.__getitem__)
    require(all(x < 1 for x in hi) and all(hi[i] < lo[j] for i, j in zip(order, order[1:])),
            "shift order")
    rank = [order.index(i) for i in range(depth+1)]
    b = [clock(j) for j in range(depth+1)]
    phases = [F(1, 32), F(3, 8), F(43, 100), F(21, 25), F(99, 100)]
    cost = [[clock(i, f) for i in range(depth+1)] for f in phases]

    def shifted(j):
        return 2*(7+b[j-1])

    def test(i, j, stop, length, m, left, right):
        first, second = cost[i], cost[j]
        mid = stop+length
        one = first[left+length]-first[left]
        two = second[right+length]-second[right]
        require(m <= left and left+length <= right and right+length <= stop,
                "overlapping, reversed or future receipt")
        require(one == two == b[length]-1, "not two real short receipts")
        old = first[stop]+second[stop]
        new = first[mid]+second[mid]
        require(shifted(stop) == 2*b[stop] and new-old == 2*b[length],
                "uncertified trial")
        cap = shifted(stop)+one+two
        require(shifted(mid-1) <= cap <= shifted(mid) and shifted(mid)-cap <= 2,
                "more than two signs held")
        return min(cap, shifted(mid))-new

    # m=1 left, four independently chosen flags. m=1 right and m=22 mixed.
    for i, j in product(range(2), repeat=2):
        require(test(i, j, 13, 2, 1, 5 if i == 0 else 1, 10 if j == 0 else 11)
                == -(2-i-j), "left calibration")
    require(test(3, 3, 15, 2, 1, 7, 12) == test(2, 4, 40, 2, 22, 33, 37) == 0,
            "no discount after transfer")
    # For all pairs of the 23 clock cells, test a repeated *single*
    # nonzero displacement. Use a real late cut; never replay a credit.
    start = 22
    cuts = sorted(range(start+1), key=rank.__getitem__)
    reps = [(hi[i]+(lo[j] if j is not None else 1))/2
            for i, j in zip(cuts, cuts[1:]+[None])]
    traces = [[clock(i, t) for i in range(depth+1)] for t in reps]
    step, length = 3, 22
    cold = [[] for _ in traces]
    hot = [[] for _ in traces]
    for a, row in enumerate(traces):
        for j in range(start, depth-length+1):
            if row[j+length]-row[j] == b[length]-1:
                cold[a].append(j)
            if rank[j] <= rank[1] and row[j] == b[j]-1 and row[j+length]-row[j] == b[length]:
                hot[a].append(j)
    count = 0
    maximum = [0, 0]
    for a, c in product(range(len(traces)), repeat=2):
        dates = set(hot[a]).intersection(hot[c])
        options = [(j, t-s, s, t) for s in cold[a] for t in cold[c]
                   if t > s and (t-s) % step == 0
                   for j in dates if j >= t+length]
        require(options, f"no displaced old witnesses on cells {a},{c}")
        j, delay, s, t = min(options)
        first, second = traces[a], traces[c]
        quote = first[s+length]-first[s]+second[t+length]-second[t]
        due = first[j+length]+second[j+length]
        require(shifted(j)+quote == due and
                shifted(j+length-1) <= due <= shifted(j+length), "wrong held income")
        maximum[0] = max(maximum[0], j+length)
        maximum[1] = max(maximum[1], delay//step)
        count += 1
    print(f"{count} displaced pairs | stride {step}, repeated up to {maximum[1]} times | "
          f"last due date {maximum[0]}")


def settlement_areas():
    """Integrate (141) by clipping rational polygons in each orientation."""
    def clip(poly, a, b, c):
        out = []
        for (x, y), (s, t) in zip(poly, poly[1:]+poly[:1]):
            first, last = a*x+b*y+c, a*s+b*t+c
            if first >= 0:
                out.append((x, y))
            if (first < 0 < last) or (last < 0 < first):
                ratio = first/(first-last)
                out.append((x+ratio*(s-x), y+ratio*(t-y)))
        return out

    def area(f, shifts, lo, hi):
        total = F(0)
        for sign in (-1, 1):
            marks = sorted({(sign*i*f) % 1 for i in shifts} | {F(1)})
            require(marks[0] == 0, "these tests include the common position")
            for left, right in zip(marks, marks[1:]):
                for k, bias, half in [(1, F(0), -1), (0, f, 1)]:
                    # Work in u <= v. The threshold is 1-v+k*u+bias.
                    poly = [(lo, lo), (hi, lo), (hi, hi), (lo, hi)]
                    for constraint in [(-1, 1, 0), (0, 1, -f), (half, 0, -half*f),
                                       (-1-k, 2, -left-1-bias), (1-k, 0, right-1-bias)]:
                        poly = clip(poly, *constraint)
                    total += abs(sum((x*t-y*s for (x, y), (s, t)
                                     in zip(poly, poly[1:]+poly[:1])), F(0)))/2
        return total

    f0, f1 = (v-6 for v in K)
    for f in (f0, F(49, 120), F(2, 5), f1):
        require(area(f, [0], f, F(1)) == 2*(F(1, 2)-f)**2, "one-position area")
        require(area(f, [0, 1], F(0), F(1)) == ((1-f)**2+f**2)/8, "root triangles")
        for shifts in ([0], [0, 1]):
            require(area(f, shifts, F(0), f) == 0, "low cell")
        require(area(f, [0, 1], f, F(1)) == 0, "high cell")
        require(0 < area(f, [0, 1, 2, 3, 4], F(0), F(1))
                < area(f, [0, 1], F(0), F(1)), "finite offsets")
    # At f < 1/2 the area, relative area and normalized weight decrease
    # as f increases. Bound the price shift by rational logarithms.
    for f in (f0, f1):
        shared = G(1)+(PHI-G(1))*G(2*((F(1, 2)-f)/(1-f))**2)
        mass = shared*G(1-f)
        require(G(F(59904336, 10**8))*(mass+G(f)) < mass <
                G(F(59904337, 10**8))*(mass+G(f)), "one-position normalized weight")
        factor = G(1)+(PHI-G(1))*G(((1-f)**2+f**2)/8)
        require(G(F(103993382, 10**8)) < factor < G(F(103993383, 10**8)), "hidden factor")
        _, _, p, P = enclosure(72)
        lo, hi = 1+((1-f)**2+f**2)*(p-1)/8, 1+((1-f)**2+f**2)*(P-1)/8
        require(F(8137182, 10**8) < logarithm(lo)[0]/logarithm(P)[1] <=
                logarithm(hi)[1]/logarithm(p)[0] < F(8137183, 10**8), "initial charge")
    print("24 exact polygon areas | one-position weight 0.59904336 to 0.59904337 | "
          "two-position initial charge 0.08137182 to 0.08137183")


def direct_settlements():
    """Compare (141) with actual earlier and later windows, also without offset zero."""
    phases = [F(i, 20) for i in (1, 3, 5, 6, 9, 12, 15, 17, 19)]
    groups = [(0,), (1,), (0, 1), (0, 3), (0, 1, 2, 3, 4), (1, 3, 30)]
    horizon, split, stop = 125, 900, 1660
    last = stop+horizon+1
    b = [clock(j) for j in range(last)]
    earlier = (1 << (split-horizon-30))-2
    future = (1 << stop)-(1 << split)

    def mask(values):
        return sum(1 << j for j, yes in enumerate(values) if yes)

    bills = {t: [clock(j, t) for j in range(last)] for t in phases}
    short = {t: mask(x < y for x, y in zip(row, b)) for t, row in bills.items()}
    long_parts = {t: [mask(row[s+h]-row[s] == b[h] for s in range(stop))
                      for h in range(1, horizon+1)] for t, row in bills.items()}
    count = spare = 0
    for alpha in (F(1, 8), F(2, 5), F(7, 10)):
        minimum = future & mask(1+clock(j, alpha) == b[j] for j in range(last))
        for x, y, shifts in product(phases, phases, groups):
            low = minimum & short[x] & short[y]
            other = minimum & (short[x] | short[y])
            direct = 0 if other != minimum else (1 if low != minimum else 2)
            for p, q in zip(long_parts[x], long_parts[y]):
                if direct == 0:
                    break
                if not low:
                    continue
                need = 2 if low & p & q else int(bool(low & (p | q)))
                for l in shifts:
                    # At old start s the second reader uses s+l. Only
                    # earlier completed windows can enter this quote.
                    z = q >> l
                    fee = 0 if earlier & ~p & ~z else (1 if earlier & ~(p & z) else 2)
                    direct = min(direct, 2+fee-need)
            u, v = sorted((x, y))
            threshold = 1-v+min(u, alpha)
            # Circular distance is 1-Lipschitz. Do not decide by sampling
            # the endpoints alone: at offset zero equality is possible.
            distances = []
            for l in shifts:
                delta = min((y-x-l*K[0]) % 1, (x-y+l*K[0]) % 1)
                err = l*(K[1]-K[0])
                require(delta-err >= threshold or delta+err < threshold,
                        "ambiguous distance to an allowed offset")
                distances.append(delta)
            prediction = int(v >= alpha and min(distances) >= threshold)
            if (alpha, x, y, shifts) == (F(1, 8), F(3, 4), F(3, 5), (1, 3, 30)):
                # The small menu genuinely misses this witness. Bound the
                # circular distance using the Lipschitz estimate at K[0].
                require(direct == 1, "small menu changed")
                delta, err = min(distances), max(shifts)*(K[1]-K[0])
                s, l, j, h = 2955, 3, 21192, 4756
                for length in range(1, h+1):
                    lower = length*K[0] % 1
                    upper = lower+length*(K[1]-K[0])
                    require(upper < 1, "window straddles zero")
                    if length < h:
                        require(upper <= v-alpha or lower >= 1-delta+err, "earlier length")
                    else:
                        require(v-alpha < lower <= upper < 1-delta-err, "wrong crossing")
                require(l in shifts and s+l+h <= j, "old choice made too late")
                old = [clock(k+h, t)-clock(k, t) for k, t in [(s, x), (s+l, y)]]
                new = [clock(j+h, t)-clock(j, t) for t in (x, y)]
                require(old == [30476, 30476] and new == [30477, 30477], "long trial")
                start = 2+2*clock(j, alpha)
                cap = start+sum(old)
                end = clock(j+h, x)+clock(j+h, y)
                require(start == 271600 == 2*clock(j) and
                        clock(j, x) == clock(j, y) == clock(j)-1 and
                        2+2*clock(j+h-1, alpha) <= cap == 332552 == end and
                        2+2*clock(j+h, alpha) == cap+2, "deadline witness")
                direct = min(direct, cap-end)
            require(prediction == direct,
                    f"missed deadline or wrong area {alpha,x,y,shifts,direct,prediction}")
            count += 1
            spare += direct
    print(f"{count} old-vs-new menus | {spare} retain one transferable unit")


def restricted_windows():
    """Falsify bounded settlement access and check the joint-receipt alternative."""
    def phase(j):
        lo = j*K[0] % 1
        hi = lo+j*(K[1]-K[0])
        require(hi < 1, "uncertain position on the circle")
        return lo, hi

    checked = hits = 0
    for limit in (1, 2, 3, 6, 7, 12, 22, 49, 100):
        eta = (1-max(phase(h)[1] for h in range(1, limit+1)))/4
        j = next(s for s in range(1, 10000)
                 if eta/2 < phase(s)[0] and phase(s)[1] < eta)
        # At this minimum the left pair cannot surrender even one unit.
        first, second = (1-eta/2, 1-eta/3)
        require(1+clock(j, eta) == clock(j, eta/2) == clock(j),
                "left clock must exhaust both units")
        times = range(j, j+limit+128)
        budget = {s: 2*(1+clock(s, eta)) for s in times}
        work = {s: clock(s, first)+clock(s, second) for s in times}
        require(all(budget[s]-work[s] >= 2 for s in times), "ordinary return lost")
        for cut in range(j, j+128):
            if work[cut] != 2*(clock(cut)-1):
                continue
            at_min = budget[cut] == 2*clock(cut)
            for h in range(1, limit+1):
                old_floor = 2*(clock(h)-1)
                # Even using the cheapest conceivable pair, not necessarily
                # available, cannot consume either unit on this high word.
                cap = min(budget[cut+h], budget[cut]+old_floor)
                require(cap-work[cut+h] >= 2, "right clock released a unit too early")
                if at_min:
                    require(work[cut+h]-work[cut] == old_floor, "long future at minimum")
                    hits += 1
                checked += 1
    pairs = 0
    for k in (1, 3, 5, 6, 11, 33, 60):
        lo, hi = phase(k)
        n = 2*up(1/(1-2*hi))
        require(hi < F(1, 2) and 2*up(1/(1-2*lo)) == n and 2*up(n*hi) <= n-2,
                "disjoint receipt bound")
        for x, y in product((F(1, 32), F(3, 8), F(43, 100), F(21, 25), F(99, 100)), repeat=2):
            work = [clock(s, x)+clock(s, y) for s in range(22, 23+n*k, k)]
            parts = [b-a for a, b in zip(work, work[1:])]
            low = 2*(clock(k)-1)
            require(min(parts) >= low and sum(parts) <= n*low+n-2 and
                    parts.count(low) >= 2 and 2*low == 2*(clock(2*k)-1), "two joint bills")
            pairs += 1
    print(f"{checked} bounded trials ({hits} at minima) | {pairs} disjoint receipt tests")


def necessary_carry():
    """Same old equality, three supported futures; allow adaptive income."""
    from itertools import combinations
    a, b, c = F(43, 100), F(21, 25), F(93, 100)
    marks = range(9)
    trace = {t: [clock(j, t) for j in marks] for t in (a, b, c)}
    require([trace[x][1] for x in trace] == [6]*3 and
            trace[b][:7] == trace[c][:7], "earlier answer or clock revealed a fork")
    work = [2*(trace[t][j]-trace[t][i])
            for t, i, j in [(a, 1, 2), (b, 2, 7), (c, 7, 8)]]
    require(work == [14, 66, 14] and 2*(trace[c][8]-trace[c][1]) == 2*clock(7) == 90,
            "three different required intervals")
    for row in trace.values():
        for j in range(2, 9):
            require(row[j]-row[1] >= 3*(j//2), "old script could not stay live")
    # All old values even at variable width, then an actual width-ten
    # allocation with a row and a column alternative for every legal label.
    q, old = len(VERTICES[0]), 4*sum(counts(3)[0])
    sparse = sum(fib(k+1) for k in range(13))*(2*q-2)
    require(old-sparse == 16746, "two rivals without assuming a long address")
    sizes = [min(q*q, old-k) for k in range(0, old, q*q)]
    require(len(sizes) <= fib(11) and all(x % q == 0 and x >= 2*q for x in sizes),
            "incomplete rival rows")
    # The shared receipts through the instant before each distinguishing
    # charge reduce the three budgets to these nonnegative increments.
    plans, best = 0, 100
    for first in range(91):
        for middle in range(91-first):
            for last in range(91-first-middle):
                best = min(best, max(work[0]-first, work[1]-middle, work[2]-last))
                plans += 1
    require((plans, best) == (129766, 2), "an unbacked continuation")

    def fund(x, y):
        cash = [2+trace[x][j]+trace[y][j] for j in marks]
        require(all(2*(clock(j-i)-1) <= cash[j]-cash[i] <= 2*clock(j-i)
                    for j in range(1, 9) for i in range(j)), "wrong calendar")
        return cash

    def needed(t, cash):
        return max(2*(trace[t][j]-trace[t][i])-cash[j]+cash[i]
                   for j in range(1, 9) for i in range(1, j+1))

    for x, y in combinations(trace, 2):
        cash = fund(x, y)
        require(max(needed(t, cash) for t in (x, y)) <= 1, "two futures force two units")
    ab, ac = fund(a, b), fund(a, c)
    require(ab[1:] == [14, 27, 40, 53, 66, 79, 92, 104] and
            all(2*clock(j) <= 13*j+1 for j in range(1, 7)) and needed(c, ab) == 2,
            "sharp length of the trial")
    # Advance knowledge of the charge at step 7 changes just one receipt.
    require(ab[:7] == ac[:7] and ab[7]-ac[7] == 1 and ab[8] == ac[8] and
            max(needed(a, ab), needed(b, ab), needed(c, ac)) == 1,
            "the first extra funding signal really matters")
    require(sum(work)-91 == 3 and 14-13 == 66-65 == 1,
            "one extra sign at the end of the window would suffice")
    # No estimate on the income increments individually: an earlier
    # cheap true history and a more expensive partner at each split.
    records = []
    for t in (F(1, 2), b, c):
        lower = F(0)
        dates = []
        for j in range(1, 1001):
            lo = j*K[0] % 1
            hi = lo+j*(K[1]-K[0])
            require(hi < 1 and (hi < t or lo > t), "uncertain true phase")
            if lo > t or hi <= lower:
                continue
            require(lower < lo, "unresolved earlier interval")
            partner = (lower+lo)/2
            require(all(clock(i, partner) == clock(i, t) for i in range(j))
                    and clock(j, partner) == clock(j, t)+1, "prior receipt mismatch")
            lower = hi
            dates.append(j)
        records.append(dates)
    require(records == [[1, 6, 11, 87, 734], [1, 2, 29, 154, 627],
                        [1, 2, 7, 12, 39, 115, 240, 887]], "concealed phase splits")
    print(f"one retained equality | {plans} receipt triples | required {work} vs 90 | "
          f"at least {old-sparse} dual rivals | carry {best} (one unit with advance signal)")


def one_initial_stock(depth=22):
    """Same two clocks on every cut; test exact phase endpoints as well."""
    last = 512
    lo = [j*K[0] % 1 for j in range(last+1)]
    hi = [v+j*(K[1]-K[0]) for j, v in enumerate(lo)]
    order = sorted(range(last+1), key=lo.__getitem__)
    require(max(hi) < 1 and all(hi[a] < lo[b] for a, b in zip(order, order[1:])),
            "phase order not certified")
    rank = [order.index(j) for j in range(last+1)]
    b = [clock(j) for j in range(last+1)]
    latest = visits = 0
    # The same calendar supports any two actual service clocks. Comparing
    # ranks implements exact ties at theta = {i*kappa} with no rounding.
    cells = rank[:depth+1]
    for i in range(depth+1):
        before = rank[i] if i else last+1
        for left, right in product(cells, repeat=2):
            low = max(p for p in (0, left, right) if p < before)
            j = next(n for n in range(depth+1, last+1) if low < rank[n] < before)
            require((rank[j] <= left, rank[j] <= right) ==
                    (before <= left, before <= right), "charge signature changed")
            require(b[j-i] == b[j]-b[i], "incoming difference exceeds the earlier clock")
            visits += 1
            latest = max(latest, j)
    # Include identical and unequal calendars, and the case of no offset.
    # Compare the actual minimum from every cut with the conditional
    # reserve at time zero. The upper income bound is exact for each.
    tests = carries = 0
    for a, c in product([1, 2, 5, 7, 22, None], repeat=2):
        pa, pc = (last+1 if i is None else rank[i] for i in (a, c))
        cash = [2*b[j]+int(rank[j] > pa)+int(rank[j] > pc) for j in range(last+1)]
        cash[0] = int(a is not None)+int(c is not None)
        for i in (a, c):
            if i is not None:
                require(all(b[i]+clock(j-i) == b[j]+int(rank[j] > rank[i])
                            for j in range(1, depth+1)), "shifted mechanical origin")
        for j in range(2, depth+1):
            for i in range(1, j):
                extra = cash[j]-cash[i]-2*(b[j]-b[i])
                if extra <= 0:
                    continue
                due = next(k for k in range(j+1, last+1) if rank[k] < rank[i])
                require(1 <= extra <= 2 and
                        2*(b[due]-b[j])-(cash[due]-cash[j]) >= extra, "unrepaid advance")
                carries += 1
        for left, right in product(cells, repeat=2):
            u, v = sorted((left, right))
            one, two = sorted((pa, pc))
            grant = int(v >= one)+int(u >= one and v >= two)
            tight = min(cash[j]-2*b[j]+int(rank[j] <= left)+int(rank[j] <= right)
                        for j in range(depth+1, last+1))
            require(tight == grant <= cash[0], "wrong initial guarantee")
            for j in range(depth, 0, -1):
                tight = min(tight, cash[j]-2*b[j]+int(rank[j] <= left)+int(rank[j] <= right))
                require(tight == grant, "fresh principal at a later cut")
                tests += 1
    # At j=2 exactly two extra units arrive, both needed again at j=3.
    cash = [2]+[2*(7+b[j-1]) for j in (1, 2, 3)]
    require(cash == [2, 14, 28, 40] and [2*b[j] for j in (1, 2, 3)] == [14, 26, 40],
            "repayment at third deadline")
    # An actual extra unit delivered once breaks the upper income bound
    # and the conclusion while leaving the long-run rate unchanged.
    cash = [2*b[j]+int(j >= 2) for j in range(depth+1)]
    require(cash[2] > 2*b[2] and min(cash[j]-2*b[j] for j in range(2, depth+1)) == 1,
            "missing real payment")
    print(f"{visits} later challenges by {latest} | {tests} fixed-pair cuts | "
          f"{carries} advances fully reclaimed")


def automatic_invoices(limit=821):
    """Test recognition of the two lowest invoice levels on the full old list."""
    sizes = [(1, 1, 1)]
    for _ in range(3*limit):
        sizes.append(tuple(sum(SIZES[k]*sizes[-1][k] for k in ZONES if k != i)
                           for i in ZONES))
    misses, sharp, seen = [], [], {}
    for m in range(1, limit+1):
        for i in ZONES:
            q, old = sizes[m][i], (3*m+1)*sizes[3*m][i]
            d = width((old+q*q-1)//(q*q))
            gap, sparse = old-fib(d)*q*q, 2*q-2
            require(d > 0 and 0 < gap and old <= fib(d+1)*q*q, "nominal width")
            # Arbitrary self-delimiting pages per pair, at premium 0 or 1.
            if gap <= (fib(d+1)+fib(d+2))*sparse:
                misses.append((i, m, gap))
            # If only width d is affordable, cut each individual pair's
            # tree at d-1. The only extra branch ends in B across this cut.
            if gap <= fib(d-1)*sparse:
                sharp.append((i, m, gap))
            if i == 0 and m in (1, 2, 22, 49, 174):
                seen[m] = (d, 2*clock(m)+d)
    require(misses == [(2, 1, 3416)] and not sharp and 3416-55*38 == 1326,
            "exception to the coarse page count")
    require(seen == {1: (10, 24), 2: (18, 44), 22: (151, 433),
                     49: (325, 953), 174: (1129, 3359)}, "full invoices")
    for q in (20, 22, 24):
        require((fib(3)+fib(4))*(2*q-2) < q*q, "binary calibration")
    # A smaller, deliberately bad list. A handles Q^2 values, B is
    # assigned to just one value. B can be checked without either line.
    q = sizes[1][0]
    row = {("0", a, b) for a, b in product(range(q), repeat=2)} | {("10", 0, 0)}
    require(len(row) == 577 and width(2) == 2, "small old list")
    eta = F(1, 4)
    cash = [1+clock(j, eta)+clock(j) for j in range(6)]
    require(cash[1] == 15 and cash[3] == 2*clock(3), "one unit tied up")
    require(all(2*clock(1)+len(page) <= cash[1]+1 for page, _, _ in row) and
            all(2*clock(j)+1 <= cash[j]+1 for j in range(1, len(cash))) and
            2*clock(3)+2 > cash[3]+1, "one sparse value escapes the long obligation")
    print(f"{3*limit} full lists | coarse exceptions {misses} | "
          f"zero-premium exceptions {sharp} | full prices {seen} | hostile list {len(row)}")


def passive_continuations(depth=8):
    """Append an automatic calendar without changing the observed incoming cash."""
    # Put each admissible finite income in front of an ordered tail.
    # K encloses every rank and ceiling used below.
    last = 3*depth+7
    lo = [j*K[0] % 1 for j in range(last+1)]
    hi = [v+j*(K[1]-K[0]) for j, v in enumerate(lo)]
    order = sorted(range(last+1), key=lo.__getitem__)
    require(max(hi) < 1 and all(hi[a] < lo[b] for a, b in zip(order, order[1:])),
            "ambiguous phase positions")
    rank = [order.index(j) for j in range(last+1)]
    b = [clock(j) for j in range(last+1)]
    n = pairs = holds = 0

    def extend(prefix, r, a, c):
        nonlocal pairs
        # Both crossings can be raised. Allow an inherited large balance
        # to mask the ordered tail, so the whole invoice never decreases.
        cash = list(prefix)
        step = []
        for j in range(len(prefix), last+1):
            future = 2*b[j]+r+int(rank[j] > a)+int(rank[j] > c)
            step.append(future)
            cash.append(max(prefix[-1], future))
        require(cash[-1] == step[-1], "stock has not run down")
        for j in range(len(prefix), last+1):
            require(cash[j] >= 2*b[j]+r and cash[j] >= cash[j-1], "lost coverage")
            require(all(cash[j]-cash[i] <= 2*b[j-i] for i in range(j)), "extra funding")
            pairs += j
        return cash

    for word in product(range(4), repeat=depth):
        cash = [3]+[2*b[j]+v for j, v in enumerate(word, 1)]
        if any(cash[j]-cash[i] > 2*b[j-i] for j in range(2, depth+1) for i in range(1, j)):
            continue
        n += 1
        # At the two ends of the admissible threshold range compare a
        # direct budget test to the low-price flags from the first eight cuts.
        marks = []
        for i in (0, 1):
            marks.append(max([1]+[rank[j] for j, v in enumerate(word, 1) if v <= i]))
        for a, c in [marks, (last, last)]:
            bill = extend(cash, 0, a, c)
            for j, excess in enumerate(word, 1):
                # The added minimum really occurs by the last simulated
                # date for this phase grid.
                ask = next(p for p in range(4) if all(
                    2*b[j]+2+p + bill[t]-bill[j] >= 2*b[t]+2 for t in range(j, last+1)))
                require(ask == excess, "wrong full left price")
                if ask == 0:
                    require(all(bill[t] == 2*b[t] for t in range(j+1, last+1)
                                if rank[t] < rank[j]), "unpaid future rise")
                    holds += 1
    extended = extend([45, 2*b[1]+45], 0, last, last)
    require(extended[1] == extended[2] == extended[3] == extended[4] and
            extended[5] == 2*b[5], "large initial stock")
    # A late drop can invalidate any finite series of apparent no-charge
    # trials. Both streams include exactly two initial signs.
    eta = min(lo[1:depth+1])/2
    hidden = [2+2*clock(j, eta) for j in range(200)]
    late = next(j for j in range(1, 200) if hidden[j] == 2*clock(j))
    require(late > depth and all(hidden[j] == 2*b[j]+2 for j in range(depth+1)) and
            hidden[late]-hidden[depth] == 2*(clock(late)-b[depth])-2, "false short trial")
    print(f"{n} upper-bound histories | {pairs} windows on extensions | "
          f"{holds} tight invoices | apparent free trial fails at {late}")


def passive_weights():
    """Compute the variation directly from pair rectangles, without sampling paths."""
    one, zero = G(1), G(0)
    phi2 = PHI*PHI
    turns = scale(2)
    require(phi2 == PHI+one and turns*PHI*PHI == one, "golden maximum")

    def knot(a, b, first, last):
        cuts = sorted({first, last} | {u for u in (a, b) if first < u < last})
        lengths = list(zip(cuts, cuts[1:]))
        value = zero
        for (x, y), (s, t) in product(lengths, repeat=2):
            # Direct minimum when both income steps are attained or
            # approached from below. Skip empty ranges at 0 and 1.
            low = min(q+int(x >= right)+int(s >= right)
                      for q, left, right in [(0, 0, a), (1, a, b), (2, b, 1)] if left < right)
            value += G((y-x)*(t-s)/(last-first)**2)*[one, PHI, phi2][low]
        return value

    checked = exact = 0
    grid = [F(i, 10) for i in range(11)]
    for a, b in product(grid[1:], repeat=2):
        if b < a:
            continue
        for depth in (1, 2, 3, 5, 7, 10):
            factors = [knot(a, b, F(i, depth), F(i+1, depth)) for i in range(depth)]
            raw = sum(factors, zero)*G(F(1, depth))
            tv_mass = sum((max(zero, k-raw) for k in factors), zero)*G(F(1, depth))
            require(one <= raw <= one+PHI*G(1-a), "mean outside the phase envelope")
            for x in grid[1:]:
                if x > a:
                    continue
                u = min(turns, G(1-x))
                diff = raw*PHI*u*(one-u)-tv_mass*(one+PHI*u)
                require(diff >= zero, "variation bound")
                if x == a == b and (depth*a) % 1 == 0 and G(1-a) <= turns and a < 1:
                    require(diff == zero, "sharp concentration on isolated cells")
                    exact += 1
                checked += 1

    # Enclose the sharp bound at actual record phases. The extremizer
    # uses the translated mechanical ceiling, so equality at m is exact.
    for m, digit in [(22, 35313578), (49, 9832614), (174, 2452961)]:
        for k in K:
            u = G(1-m*k % 1)
            require(u < turns and 1-m*k % 1 > m*(K[1]-K[0]), "wrong side of maximum")
            top, scale_tv = PHI*u*(one-u), one+PHI*u
            require(G(F(digit, 10**9))*scale_tv < top < G(F(digit+2, 10**9))*scale_tv,
                    "uncertified bound")
        last = 822
        income = [2*(clock(m)+clock(j-m)) for j in range(last)]
        require(income[0] == 2 and income[m] == 2*clock(m), "equality at threshold")
        for j in range(1, last):
            higher = j*K[0] % 1 > m*K[1] % 1
            require(j == m or higher or j*K[1] % 1 < m*K[0] % 1, "ambiguous phase order")
            require(income[j]-2*clock(j) == 2*int(higher),
                    "income sign disagrees with the phase order")
        split = next(j for j in range(1, last) if income[j] > 2*clock(j))
        require(split == {22: 49, 49: 174, 174: 821}[m], "finite alias")
    print(f"{checked} normalized variations | {exact} nonzero equalities | "
          "49-step guarantee between 0.009832614 and 0.009832616")


def timing_origin():
    """(159) by integration on constant pieces and by repricing whole words."""
    one, zero = G(1), G(0)
    two = PHI*PHI
    checked = finite = 0
    for f in (K[0]-6, F(2, 5), K[1]-6):
        grid = sorted({F(i, 8) for i in range(1, 9)} | {f})
        for a, b in product(grid, repeat=2):
            if a > b:
                continue
            cuts = sorted({F(0), a, b, f, F(1)})
            raw, high = zero, zero
            for left, right in zip(cuts, cuts[1:]):
                mass = G(right-left)*[one, PHI, two][int(left >= a)+int(left >= b)]
                raw += mass
                if right <= f:
                    high += mass
            first = G(min((1-f)*a, f*(1-a)))
            second = G(min((1-f)*b, f*(1-b)))
            require(raw == one+(PHI-one)*G(1-a)+G(1-b) and
                    G(f)*raw-high == (PHI-one)*first+second, "wrong initial mark")
            require((high == G(f)*raw) == (a == 1) and high <= G(f)*raw,
                    "false temporal equality")
            checked += 1
            if a == b == f and f != F(2, 5):
                require(G(F(20841450, 10**8))*raw < high < G(F(20841451, 10**8))*raw,
                        "shifted probability of a long first command")
            # For an ordered shift exactly at x1, every nonempty cell
            # lies wholly on one side of it. Recompute the table on the
            # actual word partitions and price the two marks separately.
            if a != f or b != f or f == F(2, 5):
                continue
            for depth in (1, 2, 7, 12, 22, 49, 174):
                knots = sorted({(i*f) % 1 for i in range(depth+1)} | {F(1)})
                total, initial, across = zero, zero, zero
                for left, right in zip(knots, knots[1:]):
                    theta = (left+right)/2
                    # Count all long steps by telescoping the elapsed work.
                    longs = up(depth*f-theta)
                    weight = G(right-left)*(one if theta < f else two)
                    total += weight
                    initial += weight*G(up(f-theta))
                    across += weight*G(F(longs, depth))
                err = across-G(f)*raw
                require((initial, total) == (high, raw) and
                        -G(F(1, depth))*raw < err < G(F(1, depth))*raw, "timing projection")
                finite += 1
    print(f"{checked} time-origin identities | {finite} priced word partitions | "
          "shifted first 7 between 0.20841450 and 0.20841451")


def forecast_cells(n, horizon, first=1):
    """One open subinterval per n-word, with a late maximal bill from each cut."""
    lo = [(j*K[0]) % 1 for j in range(horizon+1)]
    hi = [x+j*(K[1]-K[0]) for j, x in enumerate(lo)]
    order = sorted(range(horizon+1), key=lo.__getitem__)
    require(hi[order[-1]] < 1 and all(hi[i] < lo[j] for i, j in zip(order, order[1:])),
            "overlapping enclosures of rotation points")
    start = max(lo[:first+1])
    keys = [j for j in order if j <= n and lo[j] >= start]
    turns, paths = [], []
    for a, b in zip(keys, keys[1:]+[0]):
        right = lo[b] if b else 1
        t = next(j for j in range(n+1, horizon+1) if hi[a] < lo[j] < right)
        turns.append(t)
        phase = (hi[a]+lo[t])/2
        path = [clock(j, phase) for j in range(horizon+1)]
        require(all(path[i] == clock(i)-1 for i in range(1, first+1)) and
                all(path[t]-path[i] == clock(t-i) for i in range(first, n+1)),
                "missed a cut or changed the initial preparation")
        require(all(path[j]-path[first] >= 3*((j-first+1)//2)
                    for j in range(first+1, horizon+1)), "cheap return needs more time")
        paths.append(path)
    end = turns[-1]
    require(max(turns) == horizon and all(a[end]-a[first] == clock(end-first) for a in paths),
            "missing common final bill")
    return keys, paths


def early_payments():
    """An adaptive payer can follow past answers. Compare only first divergences."""
    from itertools import combinations, combinations_with_replacement

    def difference(x, y):
        return next(j for j, (a, b) in enumerate(zip(x, y)) if a != b)

    def debt(a, b, u, v, first=1):
        # B = C(u)+C(v), subtract A(a)+A(b). Include the zero-length cut.
        high, largest = 2, 0
        for j in range(first, len(a)):
            balance = 2+u[j]+v[j]-a[j]-b[j]
            require(balance >= 0, "initial coverage")
            high = max(high, balance)
            largest = max(largest, high-balance)
        return largest

    def offer(size, x, y):
        # Fixed payments for the whole plan. The label also has a short
        # self-delimiting description when two independent indices separate.
        start, code = 0, ""
        while size > 1:
            left = 2*(size//4)
            mark = start+left+1
            if x == start or x <= mark <= y:
                return start, mark, code+"00"
            if y < mark:
                start, size, code = start+1, left, code+"10"
            else:
                start, size, code = mark+1, size-2-left, code+"010"
        require(size == 1 and x == y == start, "lost singleton")
        return start, start, code+"00"

    diagonal = unordered = ordered = 0
    for m, n, horizon, size in ((1, 8, 29, 5), (1, 12, 34, 8), (1, 28, 77, 17),
                                (1, 40, 88, 24), (1, 55, 180, 33), (2, 78, 203, 15)):
        keys, paths = forecast_cells(n, horizon, m)
        require(len(keys) == size, "wrong number of n-words")
        cap = [clock(j) for j in range(horizon+1)]
        for a in paths:
            require(all(cap[j-i]-1 <= a[j]-a[i] <= cap[j-i]
                        for j in range(1, horizon+1) for i in range(j)), "funding windows")
        for a, b in combinations(paths, 2):
            j = difference(a, b)
            require(m < j <= n and a[j]-b[j] == 1, "not a two-unit fork")
            diagonal += 1
        # The sum history has to identify BOTH ordered histories after sorting.
        seen = set()
        for a, b in combinations_with_replacement(paths, 2):
            cost = tuple(a[i]+b[i] for i in range(m, n+1))
            require(cost not in seen, "two pairs with identical totals")
            seen.add(cost)
            unordered += 1
        prices, data, total = set(), set(), 0
        for x, y in product(range(size), repeat=2):
            i, j, bits = offer(size, min(x, y), max(x, y))
            a, b = paths[x], paths[y]
            require(debt(a, b, a, b, m) == 0 and
                    debt(a, b, paths[i], paths[j], m) <= 1 and
                    debt(a, b, paths[0], paths[-1], m) <= 2, "advance funding")
            require("11" not in bits and bits.endswith("0"), "invalid label")
            prices.add((i, j))
            data.add(bits)
            total += len(bits)
            ordered += 1
        codes = sorted(data)
        require(len(prices) == len(data) == (size+1)//2 and
                not any(b.startswith(a) for a, b in zip(codes, codes[1:])) and
                total <= 5*size*size, "label price or count")
    print(f"advance plans | {diagonal} diagonal forks | {unordered} unordered sums | "
          f"{ordered} ordered pairs | mean length at most 5")

    # All six cells of level ten; step ten does not introduce a new one.
    keys, paths = forecast_cells(10, 31)
    paths = [row[:11] for row in paths]
    require(keys == [1, 6, 4, 9, 2, 7] and
            all(row[10]-row[1] == clock(9) == 58 for row in paths) and
            all(row[9]-row[2] == clock(7) == 45 for row in paths[:3]), "two return dates")
    cuts = {(x, y): difference(paths[x], paths[y]) for x, y in combinations(range(6), 2)}
    require(cuts == {(0, 1): 6, (2, 3): 9, (4, 5): 7,
                     **{(x, y): 4 for x in (0, 1) for y in (2, 3)},
                     **{(x, y): 2 for x in range(4) for y in (4, 5)}}, "six time profiles")
    right = [(x, 4, 5) for x in range(4)]+[(0, 2, 3)]
    left = [(x, y, z) for x, y in combinations(range(3), 2) for z in (4, 5)]
    for x, y, z in right+left:
        p, q = sorted({cuts[x, y], cuts[y, z]})
        require(1 < p < q < 10, "collapsed split")
        if (x, y, z) in left:
            require(p == 2 and q < 9 and cuts[x, y] == q, "wrong left split")
        else:
            require(cuts[y, z] == q, "wrong right split")
    for bit in product(range(2), repeat=6):
        require(any(bit[x] == bit[y] == bit[z] for x, y, z in left+right),
                "one bit could survive")
    # Drop any one diagonal word: there are then two fixed calendars.
    trials = list(combinations_with_replacement(range(6), 2))
    enough = [{x for x, a in enumerate(paths) if debt(a, a, paths[i], paths[j]) <= 1}
              for i, j in trials]
    require(all(any(set(range(6))-(p | q) == {x} for p, q in combinations(enough, 2))
                for x in range(6)), "nonminimal diagonal witness")

    calendars = [[2+a+b for a, b in zip(paths[x][:10], paths[y][:10])]
                 for x, y in [(0, 2), (4, 5)]]
    require(calendars == [[2, 14, 28, 40, 53, 66, 79, 92, 104, 118],
                          [2, 14, 26, 40, 52, 66, 78, 91, 104, 116]], "nine commands")
    short = 0
    for x, y in product(range(6), repeat=2):
        a, b = paths[x], paths[y]
        bill = calendars[int(max(x, y) >= 4)]
        require(all(bill[j] >= a[j]+b[j] for j in range(10)) and
                all(2*(clock(j-i)-1) <= bill[j]-bill[i] <= 2*clock(j-i)
                    for i, j in combinations(range(10), 2)), "unfunded early calendar")
        for i, j in combinations(range(1, 10), 2):
            require(a[j]+b[j]-a[i]-b[i]-(bill[j]-bill[i]) <= 1, "nine-step witness")
            short += 1
    print(f"one early bit | {short} windows through step 9 | "
          "64 refuted assignments at step 10 | 6 genuine deletions")


def priced_forecasts():
    """One common cap at the first cut, including a possible paid forecast."""
    from itertools import combinations_with_replacement

    def leaves(w):
        return [write_tape(w, 0, 0, i) for i in range(fib(w+1))] if w >= 0 else []

    def check_prefix(code):
        data = sorted(code)
        require(all("11" not in a and not a.endswith("1") for a in data) and
                not any(b.startswith(a) for a, b in zip(data, data[1:])), "free terminator")

    def plans(size):
        w = width(size)-1
        p = min(size//2, fib(w))
        r = size-2*p
        singles = list(range(0, 2*r, 2))
        rest = [i for i in range(size) if i not in singles]
        short = [(x, y, code) for (x, y), code in zip(zip(rest[:p], rest[p:]), leaves(w-1))]
        long = [(x, x, code+"10") for x, code in zip(singles, leaves(w-2))]
        require(len(short) == p and len(long) == r and fib(w+1) < size <= fib(w+2),
                "first sufficient cap")
        check_prefix(code for _, _, code in short+long)
        return w, short+long

    def choose(x, y, options):
        for u, v, code in options:
            if ((u == v and u == x == y) or
                    (u < v and (u <= x <= v <= y or x <= u <= y <= v))):
                return u, v, code
        raise ArithmeticError("uncovered pair")

    def work(balance, first, bound):
        peak = balance[first]
        for s in balance[first:]:
            peak = max(peak, s)
            require(s >= 0 and peak-s <= bound, "unpaid continuation")

    # Compare the tariff with the complete recursion on prefix trees,
    # separately from constructing addresses for the mixed pairs.
    capacities = [1]
    for w in range(1, 20):
        split = capacities[w-1]+(capacities[w-2] if w >= 2 else 0)
        capacities.append(max(2, split))
        require(capacities[-1] == fib(w+2), "variable-price strategy count")
    pairs = covered = fresh = 0
    for size in range(2, 90):
        w, options = plans(size)
        for x, y in combinations_with_replacement(range(size), 2):
            choose(x, y, options)
            pairs += 1

    for m, n, horizon, size in ((1, 21, 43, 13), (1, 26, 53, 16), (1, 43, 92, 26),
                                (1, 53, 178, 32), (2, 61, 186, 12)):
        keys, rows = forecast_cells(n, horizon, m)
        require(len(keys) == size, "receipt menu")
        w, options = plans(size)
        dates = range(horizon+1)
        shifted = [2*(rows[0][m]+clock(j-m)) for j in dates]
        require(shifted[0] >= 0 and shifted[m] == 2*rows[0][m] and
                all(2*(clock(j-i)-1) <= shifted[j]-shifted[i] <= 2*clock(j-i)
                    for i, j in combinations_with_replacement(dates, 2)), "shifted income")
        for x, y in product(range(size), repeat=2):
            a, b = rows[x], rows[y]
            u, v, code = choose(min(x, y), max(x, y), options)
            balance = [w+rows[u][j]+rows[v][j]-a[j]-b[j]-len(code) for j in dates]
            work(balance, m, 1)
            work([shifted[j]-a[j]-b[j] for j in dates], m, 2)
            # A single new observation at m+1 giving any of size answers
            # for one tick. Actual cash is 1+A(x)+A(min), including this tick.
            work([1+rows[0][j]-b[j]-int(j > m) for j in dates], m, 1)
            covered += 1
    # Integer implications for a paid step at, before, or after a fork.
    # s(m)=0 here after normalization, s(t) is the later minimum.
    for end, at, spent, by_fork in product(range(-3, 4), range(-3, 4), range(4), range(4)):
        if not (end <= min(0, at) and by_fork <= spent and
                spent-end <= 1 and at-end+spent-by_fork <= 1):
            continue
        require(spent <= 1 and -1 <= at <= 1 and
                (not spent or (end == 0 and 0 <= at <= by_fork)), "late signal")
        fresh += 1
    print(f"common first receipt | {pairs} price assignments | {covered} mixed trials | "
          f"{fresh} admissible normalized forks | sharp one-tick forecast")


def forecast_addresses():
    """The old address and all later paid forecasts use the same first receipt."""
    result = []
    for m, modes, choices in ((1, 1, 13), (2, 2, 12)):
        q = sum(counts(m)[0])
        old = (3*m+1)*sum(counts(3*m)[0])
        d = width((old+q*q-1)//(q*q))
        w = d+2
        surviving = old-modes*(2*q-2)*sum(fib(j+1) for j in range(w+1))
        demanded = surviving*choices
        limit = modes*q*q*fib(w+2)
        require(0 < demanded-surviving <= limit < demanded, "common bill could lose both rivals")
        result.append((q, old, d, surviving, demanded, limit))
    require(result == [(24, 44760, 10, 16746, 217698, 217152),
                       (502, 809752342, 18, 752325718, 9027908616, 8926485688)],
            "old answer capacity")
    for q in (3, 4, 24):
        stars = [{(x, k) for k in range(q) if k != y} |
                 {(k, y) for k in range(q) if k != x}
                 for x, y in product(range(q), repeat=2)]
        require(all(a & b for i, a in enumerate(stars) for b in stars[:i]),
                "two maximal stars use disjoint cells")
    # Comparable pages cannot both contain 46 exceptional cells.
    require([44760-45*(fib(w+3)-1)-fib(w+1) for w in (12, 13)] == [17122, 13],
            "largest incomparable pages")
    totals = []
    for w, modes in ((12, 2), (14, 1)):
        used, count = {}, 0
        for k in range(w+1):
            centre = w-k
            arms = [(centre, i) for i in range(centre+1, 24)]
            page = arms+[(y, x) for x, y in arms]
            words = [write_tape(k, 0, 0, i) for i in range(fib(k+1))]
            for x, y in page:
                require((x, y) not in used and min(x, y) == centre, "address length overlap")
                used[x, y] = k
                require(sum(a == x for a, _ in page) == 1 or
                        sum(b == y for _, b in page) == 1, "two rivals remain")
            require(len(set(words)) == len(words), "duplicate word")
            count += modes*len(page)*len(words)
        totals.append(count)
    require(totals == [52140, 68282], "price of a discriminating label")
    print(f"joint budget | {result[0][-2:]} and {result[1][-2:]} | "
          f"single-rival tables {totals}")


def three_prices():
    """Count all old values by page, then check every mixed forecast on each page."""
    keys, paths = forecast_cells(66, 191, 3)
    size, first = len(keys), 3
    q, old = sum(counts(3)[0]), 10*sum(counts(9)[0])
    pages = (old+q*q-1)//(q*q)
    require((size, q, old, pages) == (13, 11190, 12056513000460, 96286), "third experiment")
    required = []
    for carry, multiplicity, cap in [(0, 91, 34), (1, 13, 29), (2, 1, 25)]:
        trial = cap-1
        free = (2*q-2)*(fib(trial+3)-1) if carry < 2 else 0
        available = q*q*fib(trial+(2 if carry == 1 else 1))
        required.append((old-free)*multiplicity-available)
    require(required == [352645277245462, 52158216953028, 2662175097960],
            "one sign cheaper")
    require(pages*91 <= fib(35) and pages*5 <= fib(29) and pages*3 <= fib(28)
            and pages <= fib(26), "a quoted allocation does not fit")
    singles = [0, 2, 4]
    rest = [j for j in range(size) if j not in singles]
    plan = list(zip(rest[:5], rest[5:]))
    dates = range(192)
    shifted = [38+2*clock(j-first) for j in dates]
    cap = [clock(j) for j in dates]
    require(all(2*(cap[j-i]-1) <= shifted[j]-shifted[i] <= 2*cap[j-i] and
                all(cap[j-i]-1 <= a[j]-a[i] <= cap[j-i] for a in paths)
                for j in dates for i in range(j)), "window spanning handover")
    checked = 0
    for x, y in product(range(size), repeat=2):
        a, b = paths[x], paths[y]
        if x == y and x in singles:
            u, v, cost = x, y, 29
        else:
            u, v = next((i, k) for i, k in plan if x in (i, k) or y in (i, k) or
                        min(x, y) <= i <= max(x, y) <= k)
            cost = 28
        for h, bill, paid, price in [
                (0, [34+i+j for i, j in zip(a, b)], 34, 72),
                (1, [29+i+j for i, j in zip(paths[u], paths[v])], cost, 67),
                (2, [25+i for i in shifted], 25, 63)]:
            require(bill[first] == price and all(bill[j] >= a[j]+b[j]+paid for j in dates),
                    "first receipt fails to cover the actual address")
            highest = bill[first]-38
            for j in range(first, len(bill)):
                margin = bill[j]-a[j]-b[j]
                highest = max(highest, margin)
                require(highest-margin <= h, "too much work before a cut")
                checked += 1
    print(f"{old} old values | {pages} pages | first receipts 72, 67, 63 | "
          f"{checked} worst prior cuts")


def common_prefixes():
    """Retarget only after the first unequal step. Check every straddling window."""
    from itertools import combinations
    keys, rows = forecast_cells(12, 34)
    size = len(keys)
    require(size == 8, "common paths")
    # The table of all early words also gives the readings of both
    # one-sided limits: adjacent subcells on the finer partition.
    knots = [(j*K[0]) % 1 for j in range(35)]
    order = sorted(range(35), key=knots.__getitem__)
    representatives = [(knots[i]+i*(K[1]-K[0])+(knots[k] if k else 1))/2
                       for i, k in zip(order, order[1:]+[0])]
    words = [[clock(j, x) for j in range(35)] for x in representatives]
    words = [a for a in words if a[1] == 6]
    require(all(a in words for a in rows), "missed finite direction")
    costs = [clock(i) for i in range(35)]
    checked = crossings = 0
    cases = set()
    for a, b in combinations(rows, 2):
        t = next(i for i in range(2, 13) if a[i] != b[i])
        parent = [v for v in words if v[:t] == a[:t]]
        left = [v for v in parent if v[t] == a[t]]
        right = [v for v in parent if v[t] == b[t]]
        require(a in left and b in right and left+right == parent, "split orientation")
        for v, u in product(parent, words):
            # Keep the charge through t. Move v to the cut, u to the exterior.
            at_cut = left[-1] if v[t] == a[t] else right[0]
            other = u
            if u in parent:
                other = parent[0] if u[t] == a[t] else parent[-1]
            cases.add((v in left, u in left, u in right))
            require(at_cut[:t+1] == v[:t+1] and other[:t+1] == u[:t+1],
                    "a paid receipt changed")
            bill = [p+q for p, q in zip(at_cut, other)]
            extra = [p-x-y for p, x, y in zip(bill, a, b)]
            require(max(extra)-min(extra) <= 1 and (u != words[0] or min(extra) == 0),
                    "interlacing failure or uncovered single path")
            for j in range(t+1, len(bill)):
                for i in range(t+1):
                    require(2*(costs[j-i]-1) <= bill[j]-bill[i] <= 2*costs[j-i],
                            "window across the change")
                    crossings += 1
            checked += 1
    require(len(cases) == 6, "unexplored reassignment case")
    # Two uniform marginal clocks, separated by exactly half a turn.
    # For all x_1 = f, x_2 = 2f, with these rational bounds, both first
    # commands cost six only in [f,1/2) and [1/2+f,1).
    require(F(1, 4) < K[0]-6 < K[1]-6 < F(1, 2), "half-turn example")
    require(len({tuple(a[:7]) for a in rows}) < size and
            len({tuple(a[:13]) for a in rows}) == size, "earlier equal prefix missing")
    print(f"common histories | {checked} causal changes | {crossings} crossing windows | "
          "6 positions of the two charges")


def freed_work(horizon=4096):
    """Past-only withdrawals and the overlap bound without a stationary payer."""
    from collections import Counter
    from itertools import accumulate

    valid = 0
    for changes in product((-1, 0, 1, 2), repeat=7):
        raw = list(accumulate(changes, initial=2))
        peak = list(accumulate(raw, max))
        if any(x-y > 1 for x, y in zip(peak, raw)):
            continue
        released = [max(x-1, 0) for x in peak]
        require(all(0 <= s-y <= 1 for s, y in zip(raw, released)) and
                all(0 <= y-x <= max(z, 0) for x, y, z in zip(released, released[1:], changes)),
                "a unit was reissued")
        require(all(sum(x < y for x, y in zip(peak, peak[b:])) <= b*(peak[-1]-peak[0])
                    for b in range(1, len(raw))), "overlap of growth windows")
        valid += 1

    # Same rule on all eligible shifts. A step after a long step always
    # costs six, otherwise pay seven. No upper window bound on receipts.
    base = F(43, 100)
    first = [clock(i, base) for i in range(horizon+1)]
    minima = []
    for gap in (F(0), F(1, 100), F(1, 20), F(9, 50)):
        second = [clock(i, base+gap) for i in range(horizon+1)]
        steps = [(x-u, y-v) for x, y, u, v in zip(first[1:], second[1:], first, second)]
        pay = [14]+[26-x-y for x, y in steps[:-1]]
        raw = list(accumulate((cash-x-y for cash, (x, y) in zip(pay, steps)), initial=0))
        peak = list(accumulate(raw, max))
        require(peak == raw, "counterexample did not finance the work")
        records = Counter()
        stable = set()
        for i in range(1, horizon-2):
            if steps[i-1] != (6, 6) or any(x != y for x, y in steps[i:i+3]):
                continue
            word = tuple(x for x, _ in steps[i:i+3])
            records[word] += 1
            if peak[i+3] == peak[i]:
                stable.add(word)
        require(len(records) == 3 and len(stable) <= 2 and
                0 < min(records.values()) <= 3*(peak[-1]-peak[0]), "growth on one history")
        minima.append(min(records.values()))
    require(1-2*(K[1]-6) > F(183, 1000), "coincident phase bound")
    print(f"freed work | {valid} one-carry histories | {horizon} steps | "
          f"least frequent eligible windows {minima}")


def independent_forks():
    """Independent variable on every revealed past. Difference constraints
    allow a signed receipt and use only (127) and the one-carry bound."""
    _, paths = forecast_cells(10, 31)

    def feasible(mask, last):
        # An edge x -> y of weight c means B(y) <= B(x)+c. Identifying
        # the variables through the first differing step enforces causality.
        edges, nodes = set(), {}

        def allocate(history):
            return nodes.setdefault(tuple(history), len(nodes))

        for k, row in enumerate(paths):
            if not mask & (1 << k):
                continue
            idx = [allocate(row[:j]) for j in range(last+1)]
            for j in range(2, last+1):
                for i in range(1, j):
                    edges.add((idx[i], idx[j], 2*clock(j-i)))
                    edges.add((idx[j], idx[i], 1-2*(row[j]-row[i])))
        levels = [0]*len(nodes)
        for _ in nodes:
            step = False
            for x, y, cap in edges:
                if levels[y] > levels[x]+cap:
                    levels[y] = levels[x]+cap
                    step = True
            if not step:
                return True
        return not edges

    results = []
    for stop in (9, 10):
        allowed = {mask for mask in range(64) if feasible(mask, stop)}
        results.append((len(allowed), sum(63-mask in allowed for mask in allowed)))
    require(results == [(33, 2), (30, 0)], "a causal two-label schedule survived")
    print(f"adaptive receipt differences | (valid sets, ordered splits) {results}")


def two_level_clock():
    """Allow arbitrary silence, and one paid change even at a hidden time."""
    from itertools import combinations

    _, rows = forecast_cells(24, 51)
    cells = sorted({tuple(r[:5]) for r in rows})
    blocks = [[a for a in rows if tuple(a[:5]) == c] for c in cells]
    require(len(blocks) == 3 and all(len(g) == 5 for g in blocks), "nested words")
    for p, q in combinations(rows, 2):
        t = next(i for i in range(2, 25) if p[i] != q[i])
        require((t <= 4) == (p[:5] != q[:5]) and p[t]-q[t] == 1, "fork mismatch")
    # For every choice of the trajectories on which a change has already
    # been paid by step four, either three first words are still accessible
    # with one setting and no change, or a complete five-word group needs
    # another payment. Later dates of changes are unrestricted.
    late = early = 0
    for mask in range(1 << len(rows)):
        changed = [sum((mask >> (5*i+j)) & 1 for j in range(5)) for i in range(3)]
        if all(n < 5 for n in changed):
            early += 1
        else:
            require(any(n > 2*2 for n in changed), "two later settings suffice")
            late += 1
    require((early, late) == (29791, 2977), "unclassified time of change")
    print(f"two levels | {len(cells)} by {len(blocks[0])} words | "
          f"{early} early and {late} late obstructions")


def rotation_ranks(last):
    """Verify all the clock floors and the full rotation order without logs."""
    from order_stream import rho_power

    low_p, low_q = 75743, 11820
    high_p, high_q = 71597, 11173
    r, R, p, P = enclosure(40)
    a, b, c = rho_power(low_q)
    require(a+b*r+c*r*r > fib(low_p)*P+fib(low_p-1), "lower rational time")
    a, b, c = rho_power(high_q)
    require(a+b*R+c*R*R < fib(high_p)*p+fib(high_p-1), "upper rational time")
    numerator, denominator = low_p+high_p, low_q+high_q
    require(high_p*low_q-low_p*high_q == 1 and last < denominator, "Farey interval")
    # Changing the order of two fractional parts would cross a rational
    # with denominator at most last, which these adjacent bounds exclude.
    grid = [divmod(i*numerator, denominator) for i in range(last+1)]
    return ([i+int(x > 0) for i, x in grid],
            sorted(range(last+1), key=lambda j: grid[j][1]))


def nested_addresses():
    """Complete old dictionary with variable address, no priced timing delimiter."""
    from bisect import bisect_right

    middle, fine, last = 43, 2332, 13505
    base = 10**12
    a, b = int(K[0]*base), int(K[1]*base)
    require(a == K[0]*base and b == K[1]*base, "scaled enclosure")
    lo = [(a*j) % base for j in range(last+1)]
    hi = [x+j*(b-a) for j, x in enumerate(lo)]
    order = sorted(range(last+1), key=lo.__getitem__)
    require(hi[order[-1]] < base and all(hi[i] < lo[j] for i, j in zip(order, order[1:])),
            "a rotation boundary was not separated")
    coarse = [lo[i] for i in order if i <= middle and lo[i] >= lo[1]]
    points = [lo[i] for i in order if i <= fine and lo[i] >= lo[1]]
    hits = [[] for _ in coarse]
    visited = set()
    for t in range(fine+1, last+1):
        if lo[t] < lo[1]:
            continue
        left = points[bisect_right(points, lo[t])-1]
        if left in visited:
            continue
        visited.add(left)
        group = hits[bisect_right(coarse, left)-1]
        if len(group) < 40:
            group.append((left, t))
    numbers = [t for group in hits for _, t in group]
    require(len(coarse) == 26 and all(len(g) == 40 for g in hits)
            and max(numbers) == last, "unfilled subtrees")
    ceiling, order2 = rotation_ranks(last)
    require(order == order2 and ceiling == [(a*i+base-1)//base for i in range(last+1)],
            "independent order or clock height disagrees")
    checked = 0
    for group in hits:
        for left, t in group:
            # Pick the immediate right subcell of the level-fine left
            # endpoint on the final partition. It is strictly below x_t.
            require(left < lo[t] and all(ceiling[t]-ceiling[i]+int(lo[i] <= left)
                                        == ceiling[t-i] for i in range(1, fine+1)),
                    "the late return did not cover every earlier cut")
            checked += fine
    q, w = len(VERTICES[0]), 12
    old = 4*sum(counts(3)[0])
    both = old-(2*q-2)*(fib(w+3)-1)
    needed = 26*40*both
    # Maximum over all prefix trees. A leaf of remaining price 0 can
    # serve one coarse word, a shorter one can also fund one new change.
    limit = [40]
    for remaining in range(1, w+1):
        split = limit[-1]+(limit[-2] if remaining > 1 else 0)
        limit.append(max(2*40+2*2*26, split))
    have = q*q*limit[w]
    require(limit[w] == 40*fib(w+2)+2*2*26*fib(w) and
            (needed, have, needed-have) == (17415840, 17312256, 103584),
            "old record could hide every switch")
    print(f"nested dictionary | {len(numbers)} returns | {checked} cuts | {needed} vs {have}")


def pending_packets():
    """(77) after a long, feasible sequence. The substitute uses the same
    balance and the same commands. No new initial allowance is provided."""
    checks = 0
    results = []
    levels = (1, 6, 32, 256, 1024, 4096, 6199)
    limit = 2*(levels[-1]+64)+1
    for phase in (F(93, 100), F(999999, 1000000)):
        ticks = [clock(j, phase) for j in range(limit+1)]
        # All earlier phases with the same prefix are still possible.
        # Charge the largest duration among them, before the next tick.
        left, right = K[0] % 1, F(1)
        surplus = [0, 0]
        for i in range(2, limit+1):
            low, high = K[0]*i % 1, K[0]*i % 1+(K[1]-K[0])*i
            require(high < 1 and (low > phase or high < phase), "phase endpoint")
            require(high < left or low > right or left < low <= high < right,
                    "uncertified phase order")
            possible = left < low < right
            gap = ticks[i]-ticks[i-1]
            require(gap in (6, 7) and (not possible or (gap == 6) == (high < phase)),
                    "forked clock")
            surplus.append(surplus[-1]+2*int(possible and gap == 6))
            if possible:
                if high < phase:
                    left = high
                else:
                    right = low
        require(all(surplus[i]-surplus[i-2] <= 2 for i in range(3, limit+1)),
                "simultaneous excess")
        paid = 0
        have = ticks[1]
        require(have == 6, "initial packet")
        for j in range(levels[-1]+1):
            i = 2*j+1
            if j in levels:
                # Every packet costs at most 18. Repeating the other
                # return of price 18 realizes the earliest possible hit.
                for u in range(1, 65):
                    k = i+2*(u-1)
                    if paid+18*u > ticks[k]+surplus[k]:
                        require(u > surplus[i]//6 and
                                18*u > have+surplus[k]+ticks[k]-ticks[i],
                                "unpaid preloading or a second start")
                        results.append((j, have, surplus[i], u))
                        break
                    require(18*u <= have+surplus[k]+ticks[k]-ticks[i],
                            "failure of a shorter word")
                else:
                    raise AssertionError("no successful word")
            cost = 3 if have < 18 else 18
            paid += cost
            duration = ticks[i+2]-ticks[i]
            require(duration in (12, 13) and paid <= ticks[i], "late packet")
            have += duration-cost
            require(12 <= have <= 27 and have == ticks[i+2]-paid, "balance")
            checks += 1
    print(f"pending packets | {checks} paid groups | {results}")


def price_register():
    """Integer register in (41)-(43) of #513, including price ties.
    The stream for B is the unsigned magnitude after signed addition."""
    seen = 0
    for h in range(1, 33):
        for j in range(24*h+1):
            reg = 0
            for bit in bin(j)[2:]:
                reg = (2*reg+int(bit)) % (4*h)
            b = (j+h)//(2*h) % 2
            require(b == int(h <= reg < 3*h), "rounded parity")
            if j % (2*h) != h:
                require(b == int(h < (-reg) % (4*h) < 3*h), "signed update")
            seen += 1
    h, cap = 4**16, 5148
    outcomes = set()
    censored = {}
    for base, s, t in product((0, 12288), (1, -1), (1, -1)):
        j = abs(base+s-t)*h
        y, b = int(j > cap), (j+h)//(2*h) % 2
        require(b == (s != t) and y == int(b or base != 0), "two physical places")
        outcomes.add((y, b))
        censored.setdefault((s, min(j, cap), y), set()).add(t)
    require(outcomes == {(0, 0), (1, 0), (1, 1)}
            and censored[1, cap, 1] == {-1, 1}, "hard refusal")
    # (47) at the end of the left step with slope -1/4 on the right.
    prices = [abs((h//4 if s == -1 else 0)+(s-t)*h)
              for s, t in product((1, -1), repeat=2)]
    require([int(j > cap) for j in prices] == [0, 1, 1, 1] and
            [int(j > h) for j in prices] == [0, 1, 1, 0], "wrong comparison scale")
    print(f"finite price register | {seen} unsigned totals | {len(outcomes)} profiles")


def message_cost():
    """Find the least number of colors of the actual conflicts, without
    using the formula for the maximum number of second signs."""
    def colors(vertices):
        conflicts = [[j for j, (a, b, c) in enumerate(vertices[:i])
                      if y != a or (s == b and t != c)]
                     for i, (y, s, t) in enumerate(vertices)]
        def works(prefix, count):
            if len(prefix) == len(vertices):
                return True
            avoid = {prefix[j] for j in conflicts[len(prefix)]}
            return any(works(prefix+(color,), count) for color in range(count)
                       if color not in avoid)
        return next(c for c in range(1, 5) if works((), c))

    all_rows = list(product(range(2), repeat=3))
    hist = [0]*5
    for mask in range(1, 256):
        rows = [row for i, row in enumerate(all_rows) if (mask >> i) & 1]
        size = colors(rows)
        predicted = sum(max(sum((y, s, t) in rows for t in range(2))
                            for s in range(2)) for y in range(2))
        require(size == predicted, "late question palette")
        hist[size] += 1
        if len({y for y, _, _ in rows}) == 2:
            require((size < 3) == (len({(y, s) for y, s, _ in rows}) == len(rows)),
                    "refusal alone")
    old = 4*sum(counts(3)[0])
    q = len(VERTICES[0])
    pages = {w: tuple(write_tape(w, 0, 0, i) for i in range(fib(w+1)))
             for w in (11, 12, 13)}
    capacity = {w: q*q*len(set(words)) for w, words in pages.items()}
    require(capacity[11] < 2*old <= capacity[12] < 3*old < 4*old <= capacity[13]
            and 3*old-capacity[12] == 72, "old orders and paid address")
    # A complete code with a 3-state comparison except on 72 old replies.
    # Its two order letters and its page must by themselves recover the
    # old answer, spending result and rank at the correct private sign.
    inverse = {word: i for i, word in enumerate(pages[12])}
    cutoff = old-72
    used = 0
    for r in range(old):
        for y, b in ([(0, 0), (1, 1), (1, 0)] if r < cutoff else [(0, 0), (1, 1)]):
            page, cell = divmod(used, q*q)
            left, right = divmod(cell, q)
            word = pages[12][page]
            z = (inverse[word]*q+left)*q+right
            if z < 3*cutoff:
                recovered, rank = divmod(z, 3)
            else:
                offset, rank = divmod(z-3*cutoff, 2)
                recovered = cutoff+offset
            require((recovered, rank != 0, rank == 1) == (r, y, b),
                    "colliding old answers or signs")
            used += 1
    require(used == capacity[12], "incomplete mixed code")
    # Old bit epsilon in (77). The old answer is read independently of
    # the private sign, and there is no channel after the paid pair.
    collision = set()
    for r, y, negative in product(range(old), range(2), range(2)):
        e = r % 2
        page, cell = divmod(2*r+y, q*q)
        code = inverse[pages[12][page]]*q*q+cell
        recovered, verdict = divmod(code, 2)
        t_plus = (e if negative else 1) ^ y
        require(recovered == r and verdict == y and
                ((recovered % 2 if negative else 1) ^ verdict) == t_plus,
                "retained old sign")
        if negative and not y:
            collision.add(t_plus)
    require(collision == {0, 1}, "a public old bit became a function of the refusal")
    require(width(2*7) == width(3*7) == 7, "rounding at fixed price")
    print(f"late profiles | {hist[1:]} inputs | {capacity} slots | {cutoff} ternary, 72 binary")


def crossed_tests():
    """Every possible support of paired local observations on two lines."""
    cases = connected = 0
    for m in (2, 3):
        pairs = list(product(range(m), range(m, 2*m)))
        for mask in range(1 << (m*m)):
            edges = [(i, j) for k, (i, j) in enumerate(pairs) if mask & (1 << k)]
            if len({i for e in edges for i in e}) < 2*m:
                continue
            reached = {0}
            for _ in range(2*m):
                reached.update(i for e in edges if any(j in reached for j in e) for i in e)
            same = all(len(set(v)) == 1 for v in product(range(2), repeat=2*m)
                       if all(v[i] == v[j] for i, j in edges))
            require(same == (len(reached) == 2*m), "disconnected views")
            cases += 1
            connected += int(same)
    # Reversible exchange between encodings of a*x*x on [0,1].
    def shift(m, value):
        return 3-m, value*F(m*m, (3-m)**2)
    for a in range(-4, 5):
        left = 1, F(a)
        right = shift(*left)
        require(shift(*right) == left and right[0]**2*right[1] == a, "changed field")
    require(F(1, 2) < F(3, 4) < 1, "step-dependent reading")
    print(f"paired verification | {cases} supports | {connected} connected")


def future_letters():
    """At t=ln 2 use exact integer evaluations of the harmonic polynomial.
    The grid has N samples and the first d derivatives at each are fixed."""
    from math import comb

    cases = 0
    for size, d in product((3, 5, 11, 32), range(7)):
        for multiple in (8, 16, 32):
            n = size*multiple
            coeff = [(-1)**(d+1-j)*comb(d+1, j) for j in range(d+2)]
            terms = [n*(j+1) for j in range(d+2)]
            for order in range(d+1):
                require(sum(a*k**order for a, k in zip(coeff, terms)) == 0,
                        "initial jet visible")
            den = 2**n*(2**n-1)**(d+1)
            require(all(k % size == 0 for k in terms)
                    and sum(a*2**k for a, k in zip(coeff, terms)) == den,
                    "failed to prescribe the new letter")
            require(2**(d+1)*(n*(d+2))**d*2**20 < den
                    and sum(abs(a)*2**k for a, k in zip(coeff, terms)) < 2*den,
                    "past or future bound")
            # The coefficient at the same roots for -H_xixi/2 has a
            # positive sign. Evaluate twice its value before division.
            tide = sum(a*k*k*2**k for a, k in zip(coeff, terms))
            exponent = n*(d+2)
            require(tide > den and abs(tide-exponent**2*den)*1024 < den*exponent**2,
                    "tidal readout or sign")
            cases += 1
    # Oscillatory answers with a nonzero frequency along the second time.
    require(all((3*k)**2+(4*k)**2 == (5*k)**2 for k in range(1, 129)),
            "wrong sign of the stable cone")
    print(f"local prediction | {cases} equal initial jets, distinct futures")


def signed_settings(bits):
    """All nondegenerate binary quadratic parts, all linear parts, (220).
    Return one normalized row per instruction. No reading enters the choice."""
    from itertools import combinations

    size = 1 << bits
    terms = [(1 << u, 1 << v) for u, v in combinations(range(bits), 2)]
    for index in range(1 << len(terms)):
        pairs = [uv for i, uv in enumerate(terms) if (index >> i) & 1]
        # Test the kernel directly, independently of the sum of signs.
        image = []
        for x in range(size):
            y = 0
            for a, b in pairs:
                if x & a:
                    y ^= b
                if x & b:
                    y ^= a
            image.append(y)
        if len(set(image)) < size:
            continue
        base = [(-1)**sum(bool(x & a and x & b) for a, b in pairs)
                for x in range(size)]
        for b in range(size):
            row = tuple(base[x]*(-1)**bin(b & x).count("1") for x in range(size))
            sign = 1 if sum(row) > 0 else -1
            require(sum(row)**2 == size, "unbalanced unit marker")
            yield tuple(sign*v for v in row)


def signed_moments():
    """Independent fourth-moment census including every degree-four monomial."""
    from itertools import combinations_with_replacement

    masks = terms = probes = 0
    for m, expected in ((0, 1), (2, 4), (4, 448)):
        size = 1 << m
        settings = list(signed_settings(m))
        require(len(settings) == len(set(settings)) == expected, "mask census")
        masks += len(settings)
        for i, j in product(range(size), repeat=2):
            require(sum(row[i]*row[j] for row in settings) == expected*(i == j),
                    "second moment of the signed instrument")
        for i, j, k, l in combinations_with_replacement(range(size), 4):
            count = sum(row[i]*row[j]*row[k]*row[l] for row in settings)
            if i ^ j ^ k ^ l:
                require(count == 0, "uncancelled fourth moment")
            elif len({i, j, k, l}) < 4:
                require(count == expected, "paired indices")
            else:
                require((size-2)*count == -2*expected, "signed parallelogram")
            terms += 1
        for v in ([1]*size, [int(i == 0) for i in range(size)],
                  [i % 5-2 for i in range(size)], *settings[:min(8, expected)]):
            s2 = sum(x*x for x in v)
            dots = [sum(a*b for a, b in zip(row, v)) for row in settings]
            fourth = sum(x**4 for x in dots)
            require(sum(x*x for x in dots) == expected*s2, "lost response")
            # m=2 tests the identity too, though production cubes use m=0 or m>=8.
            if size > 1:
                diag = 3*s2*s2-2*sum(x**4 for x in v)
                square = sum(sum(v[i]*v[i ^ j] for i in range(size))**2
                             for j in range(size))
                require((size-2)*fourth == expected*(size*diag-2*square),
                        "fourth moment reduction")
            if size != 4:
                require(fourth <= 4*expected*s2*s2, "fourth moment bound")
                # Square the comparison with |v|_2 only when |v|_2 is
                # larger than the chosen integer scale.
                for scale in (1, 2, 5, 8, 17, 64):
                    left = 4*sum(min(scale, abs(x)) for x in dots)
                    require(left**2 >= expected**2*min(scale**2, s2),
                            "lost the quarter in (222)")
            probes += 1

    # Keep exactly one quadratic part. All pairwise checks pass;
    # an old signal depends on the high-order address bits only.
    def mask(x):
        return (-1)**bin(x & (x >> 1) & 0x55555555).count("1")

    losses = []
    for coarse, fine in ((2, 4), (4, 8), (8, 10)):
        n = 1 << fine
        old = [mask(x >> (fine-coarse)) for x in range(n)]
        new = [mask(x) for x in range(n)]
        # Independently compute every projection by successive sums/differences.
        w = [(x-y)*y for x, y in zip(old, new)]
        for j in range(fine):
            for i in range(n):
                k = i ^ (1 << j)
                if i < k:
                    w[i], w[k] = w[i]+w[k], w[i]-w[k]
        norm = sum((x-y)**2 for x, y in zip(old, new))
        require(sum(x*x for x in w) == n*norm and
                norm == 2*n-2*(n >> ((fine-coarse)//2)), "missing norm")
        lost = sum(x != 0 for x in w)
        require(lost == n >> coarse, "missing rare commands")
        losses.append(f"{lost}/{n}")
    print(f"calibrated signs | {masks} rows | {terms} fourth moments | {probes} fields"
          f" | incomplete family {', '.join(losses)}")


def shifted_pulse(L, z, a, b, r, left, right):
    """(218), including the physical half step at the boundary of refusal."""
    x = (z+left*a-right*b+r)*F(2*L+1, 2)
    k = (2*x.numerator+x.denominator)//(2*x.denominator)
    return max(-4*L, min(4*L, k))


def paid_influence():
    """Try every first move on both sides. Never assume which pair will pass."""
    cases = tables = partial = 0
    R = 8
    for L in (1, 2, 3, 5, 17, 128):
        for a, b in product((0, 1, 4, 7, 8, 9, 12, 16, 24), repeat=2):
            for z in range(-3*R, 3*R+1):
                dead = risk = 0
                levels = [2*(z+s*a-t*b) for s, t in product((1, -1), repeat=2)]
                for r in range(-2*R+1, 2*R, 2):
                    # Inputs are in units 1/(2*R). Only integer arithmetic here.
                    codes = [((2*L+1)*(r+v)+2*R)//(4*R) for v in levels]
                    y = tuple(abs(max(-4*L, min(4*L, k))) > L for k in codes)
                    require(y == tuple(abs(r+v) > 2*R for v in levels),
                            "rounding changed the physical refusal")
                    blocked = any(y[i] and y[i ^ d] for i in range(4) for d in (1, 2))
                    require(blocked == (y[0] or y[3]), "available continuation")
                    require(any(y) == (y[1] or y[2]), "no outside refusal")
                    if all(y[i] != y[i ^ d] for i in range(4) for d in (1, 2)):
                        require(y == (False, True, True, False), "flipped decoder")
                    dead += int(blocked)
                    risk += int(any(y))
                    partial += int(sum(y) == 1 and not blocked)
                    tables += 1
                def count(w):
                    return min(2*R, max(2*w, w+abs(z)))
                require((dead, risk) == (count(abs(a-b)), count(a+b)),
                        "old margin and first commands")
                require(risk-dead <= 4*min(a, b) and
                        dead >= max(min(2*R, 2*abs(a-b)), min(R, abs(z))),
                        "a missing gain")
                cases += 1
    require(partial > 0, "false requirement of four nonconstant rows and columns")
    # Same central trial for 0 and 1/2, positive failure at the margins.
    require(all((abs(shifted_pulse(128, F(1, 2), 1, 1, 0, s, t)) > 128) == (s != t)
                for s, t in product((1, -1), repeat=2)), "central control")
    # Both arms can be attenuated to hide 1/2 in the unconditional count.
    # e=scale/4 and f=2*scale, so e/f=1/8 at every scale.
    for j in range(1, 21):
        scale = F(1, 2**j)
        x = scale/2
        def rate(w):
            return min(1, max(w, (w+x)/2))
        require(rate(0)/rate(2*scale) == F(1, 8), "shrinking opportunities")
    print(f"two commands | {tables} full tables | {cases} calibrations"
          f" | {partial} with three feasible pairs | 20 scale changes")


def charged_shortfall():
    """All eight openings in (228), taking the cheaper answer each time."""
    count = 0
    R = 8
    for L in (1, 2, 3, 5, 17, 128):
        for a, b in product((0, 1, 4, 7, 8, 9, 12, 16, 24), repeat=2):
            for z in range(-3*R, 3*R+1):
                need = peak = 0
                for r in (-2*R+1, 2*R-1):
                    totals = [r+2*(z+s*a-t*b) for s, t in product((1, -1), repeat=2)]
                    codes = [((2*L+1)*x+2*R)//(4*R) for x in totals]
                    loss = [min(3*L, max(0, abs(k)-L)) for k in codes]
                    for i, j in ((0, 1), (2, 3), (0, 2), (1, 3)):
                        peak = max(peak, min(abs(totals[i]), abs(totals[j])))
                        need = max(need, min(loss[i], loss[j]))
                d = 2*(abs(z)+abs(a-b))-1
                require(peak == 2*R+d and 0 <= need <= 3*L
                        and min(3*L*2*R, L*max(d, 0)) <= 2*R*need
                        and 4*R*need <= (2*L+1)*max(0, d)+4*R,
                        "edge control failed after clipping")
                count += 1
    print(f"additional compensation | {count} games with both choices of opening")


def volume_input(j, ratios):
    """Both roundings of (231) and its one signed input in the old unit."""
    n = 4**j
    T, d = 1+j, F(2**j, n**6)
    values = [int((min(q-1, T)/(16*T*d)+F(1, 2))//1) for q in ratios]
    require(all(abs(v)*d <= F(1, 16) for v in values), "oversized volume input")
    mean = F(sum(values), len(values))
    return 16*T*d*mean, int((mean/(2**j)+F(1, 2))//1)*2**j


def signed_volumes(grid, signed_row):
    count = 0
    for j, varying, t in product((3, 4, 5, 8, 9), (False, True), (F(0), F(1, 4))):
        n = 4**j
        ratios, space = [], []
        for parity in (0, 1):
            read = grid(j, (parity, 0, 0), True)
            tick = int(2*t*n) if varying else 0
            a = read((tick, 0, 0, 0))[64]
            for axis in range(4):
                offset = [tick, 0, 0, 0]
                if axis or varying:
                    offset[axis] += 2
                r = F(read(tuple(offset))[64], a)
                ratios.append(r)
                if axis:
                    space.append(r)
        b = (1+t)/8 if varying else F(1, 8)
        chi, digits = volume_input(j, ratios)
        expected = 1/(1-b*b)
        require(chi > 0 and abs((1+F(4, 3)*chi)**2-expected) < F(1, n)
                and abs((sum(space)/6)**2-expected) < F(16, n**6),
                "measured neighbor mean")
        for units, wanted in ((digits, j >= 8),
                              (volume_input(j, [1+F(1, n)])[1], False)):
            pair, cap = signed_row(n, units)
            require(all((abs(z) > cap) == wanted for z in pair), "one pulse at volume")
            count += 2
    print(f"one directed mean | {count} signed readings with two amplitudes and a smooth control")


def issued_influence(signed_row, full_addresses):
    """Compare (218) to the original paid integer core on actual #513 data."""
    from math import isqrt

    count = gates = words = 0
    for n in (64, 256, 1024):
        L = 3*n**4//2
        root = isqrt(n)
        for unit in (-4*L, -2*L, -L-1, -L, -L+1, -1, 0, 1, L-1, L, L+1, 2*L, 4*L):
            pair, cap = signed_row(n, unit*root)
            G0 = 192*24*(n//16)**4*(16*n**12*root)**3
            require(cap == 2*G0 and (abs(pair[0])//2-G0)*L == G0*(abs(unit)-L),
                    "whole charge and last slots")
            require(pair[0]*L == unit*cap and pair[1] == -pair[0]
                    and (abs(pair[0]) > cap) == (abs(unit) > L),
                    "original control price")
            gates += 2
        for arm in ("straight", "hidden0", "hidden1"):
            old, new, _ = full_addresses(n, arm, 0)["M", 1, 0, 5]
            require(old == new == (0 if arm == "straight" else -1), "wrong M entry")
            def measured(ticks, raw):
                root = isqrt(ticks)
                m = ticks**6
                val = max(-F(1, 16), min(F(1, 16), raw))
                units = (val*m/root+F(1, 2))//1
                pilot, _ = signed_row(ticks, m//ticks)
                base, _ = signed_row(ticks, units*root)
                for side in (1, -1):
                    extra, _ = signed_row(ticks, units*root+side*m//ticks)
                    require([x+side*y for x, y in zip(base, pilot)] == extra,
                            "the two physical pilot calibrations")
                return F(base[0], pilot[0])
            z = measured(n, old)-measured(4*n, new)
            require(z == (0 if arm == "straight" else F(3*n, 16)),
                    "paid contrast from the clipped inputs")
            M = 3*(4*n)**4//2
            for r in (F(-7, 8), F(1, 8), F(7, 8)):
                table, pulses = [], []
                for s, t in product((1, -1), repeat=2):
                    pulse = shifted_pulse(M, z, 1, 1, r, s, t)
                    pair, cap = signed_row(4*n, pulse*2*root)
                    require(all(abs(x)*M == abs(pulse)*cap for x in pair),
                            "amount of both paid responses")
                    deficit = max(0, abs(pair[0])//2-cap//2)
                    require(deficit == (0 if pulse <= M and pulse >= -M else
                                        (abs(pulse)-M)*(cap//2)//M)
                            and (arm == "straight" or deficit == 3*(cap//2)),
                            "fixed deficit in the actual slots")
                    pulses.append(pulse)
                    table.append(abs(pair[0]) > cap)
                    count += 2
                if arm == "straight":
                    require(table == [False, True, True, False], "constant world")
                else:
                    require(all(table) and set(pulses) == {4*M},
                            "a receipt distinguishes the two hidden settings")
                words += 1
    print(f"registered influence | {gates} capacity checks | {count} signed outcomes"
          f" | {words} tables, directly on three #513 records")


def trace_polarization():
    """Polarize each original commutator on every skew generator and covector.
    Use both diagonal forms and the permutation E_ij -> E_ji."""
    from itertools import combinations

    count = 0
    for s in (2, 3, 4):
        d, axes = s*s, range(s*s)
        q = s*(s-1)//2
        transpose = [i % s*s+i//s for i in axes]
        for p, eps in ((transpose, [1]*d), (list(axes), [1]*q+[-1]*(d-q))):
            # g_ij = eps_i [j=p(i)], also g^{-1}.
            for r in axes:
                C = []
                trace = [0]*d
                for i in axes:
                    a = {(i, r): 1}
                    key = p[r], p[i]
                    a[key] = a.get(key, 0)-eps[r]*eps[i]
                    C.append(a)
                    for (row, col), value in a.items():
                        if row == i:
                            trace[col] += value
                require(trace == [(d-1)*int(j == r) for j in axes], "torsion trace")
                for u, v in combinations(axes, 2):
                    B = {(p[u], v): eps[u], (p[v], u): -eps[v]}
                    for m in axes:
                        # Differentiate [C_i,B_m] and [B_m,C_i] separately.
                        total = 0
                        for i, A in enumerate(C):
                            for (a, b), x in A.items():
                                for (c, e), y in B.items():
                                    if b == c:
                                        total += x*y*((a == i and e == p[m])*eps[m]
                                                      -(a == m and e == p[i])*eps[i])
                                    if e == a:
                                        total += x*y*((c == m and b == p[i])*eps[i]
                                                      -(c == i and b == p[m])*eps[m])
                        expected = -2*(d-2)*eps[r]*B.get((m, p[r]), 0)
                        require(total == expected, "missed an independent rotation")
                        count += 1
    print(f"scalar from affine rotations | {count} polarized entries at d=4,9,16")


def signal_record(n, sign, centre, bend=True):
    """A compact pulse in t-z. Every input at a site or link is rational."""
    from functools import lru_cache
    from itertools import combinations

    axis = range(4)
    m = n**6
    alpha = F(1, 8)
    k, v, eta = (1, 0, 0, -1), (1, 0, 0, 1), (1, -1, -1, -1)
    d = F(1, 8)

    @lru_cache(None)
    def profile(u):
        q = (u/d)**2
        if q >= 1:
            return F(1), F(0), F(0)
        a = 1 + alpha*u*(1-q)**12
        w = alpha*(1-q)**11*(1-25*q)/a
        dw = -24*alpha*u/d**2*(1-q)**10*(3-25*q)/a - w*w
        return a**sign, w, dw

    @lru_cache(None)
    def read(offset):
        t, x, y, z = (b+F(i, 2*n) for b, i in zip(centre, offset))
        ell, w, dw = profile(t-z)
        r2 = x*x + y*y
        H = F(3, 2)*w*w*r2 if bend else F(0)
        dH = [3*w*(dw*r2*ki + w*xi) if bend else F(0)
              for ki, xi in zip(k, (0, x, y, 0))]
        data = [F(i == j) + H*v[i]*k[j]/2 for i in axis for j in axis]
        for c in (sign*w, 0):
            for mu in axis:
                for j, i in combinations(axis, 2):
                    value = k[mu]*(v[i]*dH[j]-eta[i]*dH[i]*k[j])/2
                    value += c*((i == mu)*k[j]-v[i]*(j == mu)*eta[j])
                    data.append(value/n)
        data.extend([ell, 1, 4*sign*w, 0, 0, 4*sign*w, 0, 0, 0, 0])
        return tuple(round(m*z) for z in data)

    return read


def pulse_geometry():
    """Compute Ricci and both divergence terms with w(u) left arbitrary."""
    import sympy as s

    u, x, y = s.symbols("u x y")
    w = s.Function("w")(u)
    a = range(4)
    k = s.Matrix([1, 0, 0, -1])
    eta = s.diag(1, -1, -1, -1)
    v = eta*k
    H = s.Rational(3, 2)*w**2*(x*x+y*y)
    e = s.eye(4)+H*v*k.T/2
    g = (e.T*eta*e).applyfunc(s.expand)
    gi = eta-H*v*v.T
    require(e.det().expand() == 1 and (g*gi).applyfunc(s.expand) == s.eye(4) and gi*k == v, "pulse frame")

    def D(i, f):
        return (1 if i < 3 else -1)*s.diff(f, (u, x, y, u)[i])

    grad = s.Matrix([D(i, H) for i in a])
    gamma = [s.Matrix(4, 4, lambda p, j:
             s.expand(sum(gi[p, l]*(D(i, g[l, j])+D(j, g[l, i])-D(l, g[i, j]))
                          for l in a)/2)) for i in a]
    for i in a:
        omega = k[i]*(v*grad.T-eta*grad*k.T)/2
        require((omega*e+D(i, e)-e*gamma[i]).applyfunc(s.expand) == s.zeros(4),
                "midpoint connection")
    ric = s.zeros(4)
    for i, j in product(a, repeat=2):
        R = D(i, gamma[j])-D(j, gamma[i])+gamma[i]*gamma[j]-gamma[j]*gamma[i]
        for q in a:
            ric[j, q] += R[i, q]
    require(ric.applyfunc(s.expand) == 3*w**2*k*k.T
            and (gi*ric).trace().expand() == 0
            and sum(D(i, (gi*k*w)[i]) for i in a) == 0,
            "wrong source or wave sign")


def issued_pulse(issued, markers):
    pulse_geometry()
    count = 0
    outside = (0, 0, 0, F(1, 4))
    inside = ((0, 0, 0, 0), (0, F(1, 4), F(1, 8), F(1, 64)))
    for sign in (-1, 1):
        n = 4**6
        _, _, _, missed = issued(n, markers, signal_record(n, sign, inside[0]))
        require(missed == [[18, 22, 26, 29, 33, 36]]*2, "coarse grid did not fail")
    for n in (4**10, 4**11):
        m = n**6
        exterior = []
        for sign in (-1, 1):
            at = signal_record(n, sign, outside)
            rows, _, _, _ = issued(n, markers, at)
            require(not any(v for pair in rows for v in pair), "disturbed outside")
            exterior.append(at((0,)*4))
            count += 148
            for centre, bend in product(inside, (True, False)):
                read = signal_record(n, sign, centre, bend)
                data = read((0,)*4)
                rows, cap, gain, missed = issued(n, markers, read)
                require(64*sign*data[66] > m and data[66] == data[69]
                        and data[70:] == (0,)*4, "incorrect independent sign")
                if centre == inside[0]:
                    require(data[66]*2 == sign*m, "central sign lost")
                if bend:
                    require(not any(missed)
                            and all(2*abs(v) < cap for pair in rows for v in pair),
                            "pulse not admitted")
                else:
                    require(missed == [[0, 3, 12, 15]]*2
                            and all(abs(v) > 10*cap for v in rows[0]),
                            "flat metric with a nonzero source")
                    if centre == inside[0]:
                        require(all(abs(64*abs(v)-3*gain)*n < gain for v in rows[0]),
                                "wrong omitted curvature")
                count += 148
        require(exterior[0] == exterior[1], "observed exterior bit")
    print(f"independent sign | {count} signed readings | common exterior"
          " | removing curvature fails 0,3,12,15 on both sides")


def rounded_power(m, coefficient, base, num, den):
    """Round m*coefficient*base^(num/den) by integer comparisons at half-steps."""
    if not coefficient:
        return 0
    value = (m*abs(coefficient))**den * base**num
    lo, hi = 0, 8*m
    require(value < hi**den, "out of range")
    while hi-lo > 1:
        k = (lo+hi)//2
        if k**den*value.denominator <= value.numerator:
            lo = k
        else:
            hi = k
    tie = (2*lo+1)**den*value.denominator - (2**den)*value.numerator
    return (lo+int(tie < 0 or (tie == 0 and lo % 2)))*(1 if coefficient > 0 else -1)


def cell_record(n, sign, gravity, when=F(0)):
    """At the centres of the plateaux, using the actual conformal time t."""
    from functools import lru_cache

    m, b = n**6, F(1, 8)
    exponents = (5, 5) if not sign else (3+4*sign, 3-4*sign)

    @lru_cache(None)
    def slice_at(tick):
        t = when+F(tick, 2*n)
        P = 1+2*gravity*b*t
        data = [0]*74
        data[0] = rounded_power(m, 1, P, 1, 2)
        data[5] = data[10] = data[15] = data[0]
        for side, k in enumerate(exponents):
            speed = b*k/5
            if gravity:
                direction = 1 if gravity > 0 else -1
                ell = rounded_power(m, 1, P, k*direction, 10*abs(gravity))
            else:
                # Flat control. Bound the omitted exponential tail strictly.
                z = t*speed
                term = val = F(1)
                for i in range(1, 22):
                    term *= z/i
                    val += term
                error = abs(term*z)/11
                ell = round(m*val)
                require(abs(z) < 1 and ell == round(m*(val-error))
                        == round(m*(val+error)), "unresolved half-integer")
            data[64+side] = ell
            data[66+4*side] = rounded_power(m, 4*speed, P, -3, 2)
            for i in (1, 2, 3):
                data[16+24*side+6*i+i-1] = round(m*(b*gravity+speed)/(P*n))
        return tuple(data)

    return lambda x: slice_at(x[0])


def cell_control(s):
    """Rational local rotations before forming the two meter velocities."""
    return (1-s*s+2*s)/(1+s*s), (1-s*s-2*s)/(1+s*s)


def cell_switches():
    states = 0
    for i in range(-120, 121):
        h = F(i, 80)
        first, second = cell_control(h)
        require(first*first+second*second == 2 and
                cell_control(-h) == (second, first), "constraint changed")
    for m in range(1, 10):
        prices, words = set(), set()
        reference = cell_control(F(1, 2))
        for signs in product((-1, 1), repeat=m):
            pairs = [cell_control(F(sign, 2)) for sign in signs]
            # Use inner products with the old reference, invariant even
            # under a common change of the two scalar coordinates.
            word = tuple(sum(x*y for x, y in zip(reference, p)) for p in pairs)
            require(all((a == 2) == (b == 1) for a, b in zip(word, signs)),
                    "orientation recovered only up to a common flip")
            words.add(word)
            prices.add(tuple(x*x+y*y for x, y in pairs))
            states += 1
        require(len(prices) == 1 and len(words) == 2**m, "lost a local bit")
        # Price of recovering any one coordinate with a late free choice.
        k = next(i for i in range(2*m+1) if fib(i+1) >= 2**m)
        require(fib(k) < len(words) <= fib(k+1), "address lower bound")
        # Whole packet versus any of its prefix-free stopping cuts.
        for cut in range(m):
            sizes = [2**(m-i) for i in range(1, cut+1)]+[2**(m-cut)]
            require(sum(sizes) == len(words) and
                    sum(F(n, len(words)) for n in sizes) == 1, "incomplete cut")
            if cut:
                # Each stopping leaf counted once even when it has
                # several completions. A uniform distribution on these
                # leaves would change the first sign at depths > 1.
                require((2 == len(sizes)) == (cut == 1), "lost old odds")
    print(f"independent cells | 241 rotations | {states} words recovered with one reference")


def issued_cells(issued, markers):
    b = F(1, 8)
    count = swaps = 0

    def swap(i):
        if 16 <= i < 64:
            return i+24 if i < 40 else i-24
        if 64 <= i < 66:
            return 129-i
        if i >= 66:
            return i+4 if i < 70 else i-4
        return i

    for n, c, t in product((4**7, 4**8), (-1, 0, 1, 2), (F(0), F(1, 2048))):
        P = 1+2*c*b*t
        a = F(rounded_power(n**6, 1, P, 1, 2), n**6)
        debt = 3*b*b*(c*c-1)
        for sign in (-1, 0, 1):
            read = cell_record(n, sign, c, t)
            rows, cap, gain, missed = issued(n, markers, read)
            expect = [] if abs(c) == 1 else [0, 5, 10, 15]
            require(missed == [expect, expect], "failed gravity control")
            for i in (0, 5, 10, 15):
                target = (debt if i == 0 else -debt)/a**3
                require(all(abs(F(v, gain)-s*target)*n*n < 1
                            for v, s in zip(rows[i], (1, -1))),
                        "wrong density or omitted sign")
            data = read((0,)*4)
            j = F(data[5]*data[10]*data[15]*(data[66]-data[70]), n**24)
            require(abs(j-32*b*sign/5)*n**6 < 16, "rational flux")
            if sign < 0:
                negative = rows
            if sign > 0:
                require(all(rows[i] == negative[swap(i)] for i in range(74)),
                        "exchanging the two meters did not preserve issued rows")
                swaps += 148
            count += 148
    print(f"two-meter source | {count} signed outcomes | {swaps} under exact interchange"
          " | c/b=-1,+1 pass, 0,2 fail")


def plane_ricci(s, t, x, lam, B2, C2):
    """Start with two unrelated positive transverse scales."""
    f = s.exp(2*lam)
    g, inv = s.diag(f, -f, -B2, -C2), s.diag(1/f, -1/f, -1/B2, -1/C2)
    a = range(4)

    def D(i, value):
        return s.diff(value, (t, x)[i]) if i < 2 else s.S.Zero

    def gamma(i, j, k):
        return inv[i, i]*(D(j, g[k, i])+D(k, g[i, j])-D(i, g[j, k]))/2

    Gv = [[[gamma(i, j, k) for k in a] for j in a] for i in a]
    ric = s.Matrix(4, 4, lambda i, j: s.simplify(
        sum(D(k, Gv[k][i][j])-D(j, Gv[k][i][k]) for k in a)
        +sum(Gv[k][k][l]*Gv[l][i][j]-Gv[k][j][l]*Gv[l][i][k]
             for k, l in product(a, repeat=2))))
    return D, g, inv, ric


def paired_products():
    """Extract all the rows used in (157) from the 48 oriented loops."""
    import sympy as s
    from check_symbol import loop_matrix, pairs

    a, b, c = s.symbols("a b c", nonzero=True)
    metric = s.diag(a**2, -a**2, -b**2, -c**2)
    phase = s.symbols("q:4", nonzero=True)
    loops = loop_matrix(metric, phase)
    axes = range(4)
    sine = [(q**-2-q**2)/(2*s.I) for q in phase]
    cosine = [(q**-2+q**2)/2 for q in phase]
    half = [(1/q+q)/2 for q in phase]
    odd = [(1/q-q)/(2*s.I) for q in phase]
    D = [(1+v)/2 for v in cosine]
    unit = s.eye(4)
    line = s.Matrix([sine])
    rows = []
    for i, j in product(axes, repeat=2):
        rows.append((4*i+j, 1, -s.I*D[j]*(sine[i]*unit[j, :]-int(i == j)*line)))
    rows.append((16, 1, s.Matrix([[s.I*(sum(D)-D[i])*sine[i] for i in axes]])))
    for r, i in product(axes, repeat=2):
        if r == i:
            continue
        pos = 17+6*r+pairs.index((min(i, r), max(i, r)))
        row = (cosine[i]*half[r]*metric[i, i]*unit[i, :]
               -sine[i]*odd[r]*metric[r, r]*unit[r, :]/2)
        rows.append((pos, 1 if r < i else -1, row))
    for index, factor, value in rows:
        diff = loops[index, 1:]*factor-value
        require(all(s.expand(d) == 0 for d in diff), "weak product row")
    missing = loop_matrix(metric, phase, True)
    require(any(any(s.expand(a-b) != 0 for a, b in
                    zip(loops[index, 1:], missing[index, 1:])) for index, *_ in rows),
            "one loop missing")
    # Adversarial modes in the frozen algebra. These are not lifts.
    def control(name, cs, g, z):
        sn = [s.sqrt(1-t*t) for t in cs]
        co = [s.sqrt((1+t)/2) for t in cs]
        si = [s.sqrt((1-t)/2) for t in cs]
        shift = [cs[i]+s.I*sn[i] for i in axes]
        d = [t-1 for t in shift]
        avg = [(1+t.conjugate())/2 for t in shift]
        Q = {}
        if name == "cube":
            zero = s.zeros(4, 1)
            for i, j in product(axes, repeat=2):
                Q[i, j] = {(0, 1): unit[:, 0], (1, 0): -unit[:, 0],
                           (3, 1): -unit[:, 3], (1, 3): unit[:, 3]}.get((i, j), zero)
        else:
            p = unit[:, 0] if name == "origin" else unit[:, 0]-unit[:, 2]
            W = [p, s.zeros(4, 1), p if name != "origin" else s.zeros(4, 1), s.zeros(4, 1)]
            for i, j in product(axes, repeat=2):
                Q[i, j] = d[i]*W[j]-d[j]*W[i]
        S = {(i, j): avg[i]*avg[j]*Q[i, j] for i, j in Q}
        require(s.simplify(S[0, 1][0]*z[1]) != 0, "no hostile pairing")
        checks = {}
        checks["origin"] = all(s.simplify(sum(S[i, j][i] for i in axes)) == 0 for j in axes)
        checks["cube"] = all(all(s.simplify(y) == 0 for y in
            d[i]*Q[j, k]+d[j]*Q[k, i]+d[k]*Q[i, j]) for i, j, k in product(axes, repeat=3))
        if name == "cube":
            require(all(t == 0 for t in sn), "sum row")
        else:
            checks["meter"] = s.simplify(sum((sum(t*t for t in co)-co[i]**2)*sn[i]*z[i]
                                               for i in axes)) == 0
            checks["angle"] = all(s.simplify(
                co[r]*cs[i]*g[i]*z[i]-sn[i]*si[r]*g[r]*z[r]/2) == 0
                for r, i in product(axes, repeat=2) if r != i)
            checks["metric"] = g[0] == -g[1]
        require([key for key in checks if not checks[key]] == [name], "not an isolated failure")
    z0, z1 = s.S.Zero, s.S.One
    third = z1/3
    eta = [1, -1, -1, -1]
    control("cube", (z1, z1, -z1, z1), eta, [0, 1, 0, 0])
    control("origin", (third, third, -z1, -z1), eta, [1, -1, 0, 0])
    control("meter", (z1, z0, z1, z1), eta, [0, 1, 0, 0])
    control("angle", (z0, z0, z0, z1), eta, [1, -1, 0, 0])
    control("metric", (third, third, third, -z1), [1, -2, -2, -2], [2, -1, -1, 0])
    # The quadratic Cayley coefficient of a cyclically based square.
    # Record each ordered noncommuting monomial separately.
    A, B, C, D = s.symbols("A B C D", commutative=False)
    path = [A, B, -C, -D]
    def coefficient(word):
        ordered = sum(p*q for i, p in enumerate(word) for q in word[i+1:])
        return ordered+sum(z*z/2 for z in word)
    total = sum(coefficient(path[k:]+path[:k]) for k in range(4))/4
    predicted = ((A+C)*(B+D)-(B+D)*(A+C))/4
    require(s.expand(total-sum(path)**2/2-predicted) == 0 and
            s.expand(coefficient(path)-sum(path)**2/2-predicted) != 0,
            "one or four cyclic bases")
    print(f"paired products | 48 paths, {len(rows)} rows x 4 entries | 5 hostile modes, cyclic, missing")


def sampled_stops():
    """Count all old answers in one signed column by an independent
    scan of threshold numbers. Include equality and the extreme levels."""
    tested = boundaries = 0
    for W, p, length in product((1, 2, 4), (1, 2, 4, 8, 16), (16, 32, 64)):
        width = W*length
        for H in range(-width, width+1):
            for side in (1, -1):
                def answer(q):
                    old = side*(1 if q < H else -1)
                    two = sum(1 for version in (0, 1) for _ in (0, 1) if version == 1)
                    one = sum(1 for version, b in product((0, 1), repeat=2) if
                              version == 1 and (b ^ (old == 1) ^ 1) == b)
                    return 2*one//two-1
                total = sum(answer(q) for q in range(-width, width))
                sparse = sum(answer((2*l+1)*width//p-width) for l in range(p))
                error = abs(width*sparse-p*side*H)
                require(total == 2*side*H and error <= width, "signed threshold count")
                boundaries += int(error == width)
                tested += 1
    require(boundaries > 0, "no midpoints exercised")
    print(f"occupied stops | {tested} full and sampled counts | {boundaries} sharp bounds")


def plane_response():
    """Check (146) before imposing P, beta or the scalar data."""
    import sympy as s

    t, x = s.symbols("t x")
    lam, P, z, U, V = [s.Function(k)(t, x) for k in ("lam", "P", "beta", "U", "V")]
    B, C = s.sqrt(P)*s.exp(z), s.sqrt(P)*s.exp(-z)
    D, g, inv, ric = plane_ricci(s, t, x, lam, B**2, C**2)

    def box(a):
        return D(0, D(0, a))-D(1, D(1, a))

    def dot(a, b):
        return D(0, a)*D(0, b)-D(1, a)*D(1, b)

    # Scalar curvature, including the divergence and BOTH transverse axes.
    density = g[0, 0]*P*(inv*ric).trace()/2
    require(s.simplify(density+P*box(lam)+C*box(B)+B*box(C)+dot(B, C)) == 0,
            "unequal transverse scales")
    source = 3*P*sum(dot(v, v) for v in (U+V, U-V))/2
    reduced = -P*box(lam)+dot(P, P)/(4*P)-P*(dot(z, z)+3*dot(U, U)+3*dot(V, V))
    require(s.simplify(density+box(P)-source-reduced) == 0,
            "boundary term or source weight")
    require(s.simplify(dot(P, P)/(4*P)-dot(B, C)) != 0, "beta is independent")

    # Exact finite choices in (151).  Even the worst admissible bound
    # K from the old block can be used.  No convergence modulus is input.
    b = F(1, 8)
    trials = 0
    for j in range(1, 13):
        K = F(16**j, 3)
        tick = F(1)
        while tick*K > F(1, 4) or 2*tick*K*K >= b*b/128:
            tick /= 2
        eps = F(1, 4)
        while 4*eps/tick >= b*b/128:
            eps /= 2
        gap = b*b/64 - 4*eps/tick - 2*tick*K*K
        require(gap > 0 and tick*K <= F(1, 4), "insufficient stop precision")
        h = F(1, 4**(j+1))
        while 2*K*h*h >= gap*tick:
            h /= 4
        loss = 4*eps/tick + 2*tick*K*K + 2*K*h*h/tick
        require(8*loss < b*b/8 and h*h < tick and
                (4*eps/tick+2*tick*K*K+32*K*h*h/tick >= b*b/64),
                "central address margin or preceding level")
        trials += 1
    print(f"plane | two free scales, full Ricci and divergence | {trials} old resolutions")


def collision_geometry():
    """Differentiate the metric independently before using the PDE."""
    import sympy as s

    t, x, b = s.symbols("t x b")
    P = 1+2*b*t
    lam = s.Function("lambda")(t, x)
    f = s.exp(2*lam)
    D, g, inv, ric = plane_ricci(s, t, x, lam, P, P)
    a = range(4)
    require(s.simplify(ric[0, 0]+ric[1, 1]-2*b*b/P**2-4*b*D(0, lam)/P) == 0
            and s.simplify(ric[0, 1]-2*b*D(1, lam)/P) == 0, "two constraints (149)")
    require(all(ric[i, j] == 0 for i, j in product(a, repeat=2) if max(i, j) > 1),
            "transverse equation")
    wave = D(0, D(0, lam))-D(1, D(1, lam))
    R = 2/f*(b*b/P**2-wave)
    require(s.simplify((inv*ric).trace()-R) == 0, "scalar curvature")
    phi = [s.Function(k)(t, x) for k in ("phi0", "phi15")]
    dt, dx = ([D(i, v) for v in phi] for i in (0, 1))
    pt = 3*P/(4*b)*sum(z*z for z in dt+dx)-b/(2*P)
    px = 3*P/(2*b)*sum(v*w for v, w in zip(dt, dx))
    rules = {D(0, D(0, v)): D(1, D(1, v))-2*b*D(0, v)/P for v in phi}
    require(s.simplify((D(1, pt)-D(0, px)).subs(rules)) == 0, "mixed derivatives")
    branch = {D(0, D(0, lam)): D(0, pt), D(1, D(1, lam)): D(1, px),
              D(0, lam): pt, D(1, lam): px}
    for i, j in product((0, 1), repeat=2):
        value = ric[i, j].xreplace(branch).subs(rules)
        target = 3*sum(D(i, v)*D(j, v) for v in phi)
        require(s.simplify(value-target) == 0, "Einstein equation on the collision")
    # First and last components of the two-dimensional boost.
    # Keep the affine connection, then test its translational part.
    for v in phi:
        H = s.exp(2*v)*g
        invH = s.exp(-2*v)*inv
        matrices = [s.Matrix(4, 4, lambda i, k:
                    s.simplify(invH[i, i]*(D(j, H[k, i])+D(k, H[i, j])-D(i, H[j, k]))/2))
                    for j in (0, 1)]
        a0, a1 = matrices
        require(a0[:, 1] == a1[:, 0], "affine shift")
        curv = s.simplify(D(0, a1)-D(1, a0)+a0*a1-a1*a0)
        ell = wave + D(0, D(0, v))-D(1, D(1, v))
        require(s.simplify(curv[0, 1]-ell) == s.simplify(curv[1, 0]-ell) == 0 and
                s.simplify((curv*inv)[0, 1]*s.exp(2*lam)+ell) == 0, "01 price sign")
    print("collision | Ricci 4x4, scalar, both quadratures, affine 01 term verified")


def interaction_bounds():
    """Enclose the actual continuum solution, not a discretized wave equation.
    All estimates hold simultaneously for every n in the tail."""
    b = F(1, 8)
    P = F(33, 32)
    # |lambda| <= 1/32. Both e^(2 lambda) and its inverse are in [lo,hi].
    require(F(3, 2)*P**3/64 < F(1, 32), "lost metric margin")
    lo, hi = F(15, 16), F(16, 15)
    err = P*P-1
    # The input vectors, the scalar signatures and the four-point ratios
    # are computed independently. Sign +1 means that the signs disagree.
    bounds = {}
    for i, j in product((-1, 1), repeat=2):
        ci, si, cj, sj = F(3, 5), F(4*i, 5), F(3, 5), F(4*j, 5)
        dot = ci*cj+si*sj
        sign = 1 if i != j else -1
        for q, y0, pt in product((dot-err, dot+err), (ci-F(1, 32), ci+F(1, 32)), (1, P)):
            for s in (-1, 1):
                velocity = y0 if i != j else y0+s*(F(4, 5)+F(1, 32))
                curvature = 1/pt-3*pt*q-2*velocity
                require(sign*curvature > F(1, 3), "one old column is not separated")
        least = 6*lo*(-sign*dot-err)
        require(least > (1 if sign == 1 else 5), "scalar not separated")
        margins = [sign*(term-3*(dot+e))
                   for term, e in product((1/P**2, F(1)), (-err, err))]
        require(min(margins) > F(3, 2) and max(margins) < 5,
                "the causal diamond missed a corner")
        # Product of two observed lengths, allowing four independent
        # rounding errors. Units b^2/n^2, maximum for n >= 64.
        lost = 5/(64**4*b*b)
        bounds[sign] = (lo*min(margins)-lost, hi*max(margins)+lost)
        require(1 < bounds[sign][0] < bounds[sign][1] < 6,
                "old coframe cannot determine the sign")
    # The first nonzero rank contrast at the front has a finite gap for
    # every positive penetration. Constants bound it in units b^4 S^2.
    require(72*lo**2*(F(3, 5)-F(1, 32))**2*(1-F(1, 32))**2 > 16
            and 72*hi**2*P**4 < 96, "front estimate")
    return bounds


def interaction_addresses():
    """A path of 2N pulses, measurements made before and after adjacent
    pairs meet. Count equivalence classes, not detector samples."""
    bounds = interaction_bounds()
    profiles = samples = 0
    for N in range(1, 9):
        D = F(1, 2**((128*N-1).bit_length()))
        centres = [0]
        for i in range(2*N-1):
            centres.append(centres[-1]+(2 if i % 2 == 0 else 4)*D)
        for n in (4**7, 4**8, 4**9):
            h = F(1, n)
            require(h <= D/8 and all((x*n).denominator == 1 for x in centres)
                    and centres[-1]+2*(2*D+h+D/2) < F(1, 16)
                    and 2*F(1, 8)*(2*D+h) <= F(1, 32), "window or timing")
            for j, (x, y) in enumerate(zip(centres, centres[1:])):
                t, c = (y-x)/2, (y+x)/2
                require((t*n).denominator == 1 and (c*n).denominator == 1
                        and all(abs(c-q) > t+h+D/2 for q in centres if q not in (x, y)),
                        "third incoming meter")
                require((t+h <= D+D/8) == (j % 2 == 0), "premature edge")
                samples += 1
            L = 3*n**4//2
            for sign in (-1, 1):
                for margin in bounds[sign]:
                    z = sign*margin/(64*n*n)
                    code = L+int((L*z+F(1, 2))//1)
                    require(0 < code < 2*L and (code > L) == (sign > 0),
                            "zero slack at the integer price")
        first, second = {}, {}
        for word in range(1 << (2*N)):
            all_pairs = (word ^ (word >> 1)) & ((1 << (2*N-1))-1)
            one = all_pairs & 0x55555555
            first[one] = first.get(one, 0)+1
            second[all_pairs] = second.get(all_pairs, 0)+1
            require((word ^ one) & 0x55555555 == (word >> 1) & 0x55555555,
                    "late recovery with the first signs")
            profiles += 1
        require(set(first.values()) == {2**N} and set(second.values()) == {2},
                "nonuniform continuation over accepted profiles")
        require(len(first) == 2**N < 3**N and len(second) == 2**(2*N-1)
                and (len(second) > 3**N) == (N >= 3), "width for this deadline")
    print(f"future curvature | {profiles} signed histories | {samples} isolated diamonds"
          " | N=3 gives 8 then 32")


def issued_collision(signed_row):
    """Every possible rounded quadruple lies inside the proved margins.
    Test both ends of their monotone image on the old control copy."""
    from math import isqrt

    count = 0
    for n in (4**7, 4**8, 4**9):
        L = 3*n**4//2
        for sign, interval in interaction_bounds().items():
            for margin in interval:
                z = sign*margin/(64*n*n)
                val = L+int((L*z+F(1, 2))//1)
                pair, cap = signed_row(n, val*isqrt(n))
                require(pair[0]*L == val*cap and pair[1] == -pair[0]
                        and all((abs(v) > cap) == (sign > 0) for v in pair),
                        "wrong delayed price")
                count += 2
    print(f"registered collision | {count} signed bounds for every admissible rounding")


def collision_integrals():
    """Polynomial integration on characteristics, in units D/4.
    The initial profile here has C=3/5 even outside the two packets.
    The sign on the left is +; the other sign is supplied to solve().
    No time stepping, numerical quadrature or floating point rounding.
    """
    from functools import lru_cache
    from math import comb, gcd

    b = F(1, 8)
    a = F(1, 4096)  # b*D/4
    p, degree, depth = 16, 24, 9
    eps = F(1, 10**45)

    # Polynomials in s=p+q, with q fixed. Keep a common denominator
    # during convolution. All definite integrals have rational endpoints.
    def common(poly):
        d = 1
        for v in poly:
            d = d//gcd(d, v.denominator)*v.denominator
        return d, [v.numerator*(d//v.denominator) for v in poly]

    def mul(x, y):
        d, i = common(x)
        e, j = common(y)
        r = [0]*(len(i)+len(j)-1)
        for u, t in enumerate(i):
            if t:
                for v, w in enumerate(j):
                    r[u+v] += t*w
        return [F(t, d*e) for t in r]

    def at(poly, x):
        d, a1 = common(poly)
        x, y = x.numerator, x.denominator
        z, h = a1[-1], 1
        for v in reversed(a1[:-1]):
            h *= y
            z = x*z+v*h
        return F(z, d*h)

    def add_into(dst, poly, factor=1, start=0):
        for j, c in enumerate(poly, start):
            dst[j] += c*factor

    def primitive(poly):
        return [F(0)]+[F(v, i) for i, v in enumerate(poly, 1)]

    def patch(origin, direction):
        # Beta(p,p) cumulative polynomial at direction*(s-origin).
        w = [F(0)]*(2*p)
        for j in range(p):
            k = j+p
            coeff = F(p*comb(2*p-1, p)*comb(p-1, j)*(-1)**j*direction**k, k)
            for l in range(k+1):
                w[l] += coeff*comb(k, l)*(-origin)**(k-l)
        require(at(w, origin) == 0 and at(w, origin+direction) == 1, "pulse ramp")
        return w

    T = [[1]]+[[comb(j+l-1, l)*(-a)**l for l in range(degree+1)]
               for j in range(1, depth+2)]
    z = F(1, 200)
    tail = 2*comb(degree+depth+1, degree+1)*z**(degree+1)
    y = z*z/4
    require(17*a < z and 100*tail < eps and
            1000*y**(depth+1) < eps, "kernel truncation")
    coeffs = [(-1)**j*F(comb(2*j, j), 4**j)**2*a**(2*j)
              for j in range(depth+1)]

    @lru_cache(None)
    def line(d, q, sign):
        # The queried endpoint lies on the right plateau, while
        # the initial point -q is inside the left plateau.
        require(abs(d-q) < 1 and d in (4, 8), "left plateau")
        pieces = [(q-d+1, [1]), (q-d+2, patch(q-d+2, -1)),
                  (q+d-2, [0]), (q+d-1, patch(q+d-2, 1)), (q+d+1, [1])]
        s0 = F(0)
        moments = [F(0)]*(2*depth+1)
        integral = F(0)
        for k, (s1, step) in enumerate(pieces):
            polys = []
            for i in range(2*depth+1):
                c = primitive([F(0)]*i+step)
                c = [F(4, 5)*(sign if k >= 3 else 1)*v for v in c]
                c[0] = moments[i]-at(c, s0)
                moments[i] = at(c, s1)
                polys.append(c)
            value = [F(0)]*(2*p+2*depth+degree+1)
            flux = value.copy()
            for j, factor in enumerate(coeffs):
                # I_j(s) = integral_0^s [(s-u)u]^j S(u-q) du
                v = [F(0)]*(len(step)+2*j+1)
                for i in range(j+1):
                    add_into(v, polys[j+i], (-1)**i*comb(j, i), j-i)
                dv = [(i+1)*c for i, c in enumerate(v[1:])]
                add_into(value, mul(v, T[j]), factor)
                add_into(flux, mul(dv, T[j]), factor)
                add_into(flux, mul(v, T[j+1]), -factor*(j+F(1, 2))*a)
            charge = primitive(mul(flux, flux))
            integral -= at(charge, s0)
            if k == 4:
                charge[0] += integral
                return value, flux, charge
            integral += at(charge, s1)
            s0 = s1
        raise AssertionError("no right plateau")

    @lru_cache(None)
    def small_exp(x):
        require(abs(x) < F(1, 10), "large exponential")
        term = val = F(1)
        for i in range(1, 25):
            term *= x/i
            val += term
        require(abs(term*x)*2/25 < eps, "exponential error")
        return trim(val)

    def trim(x):
        return F(round(10**50*x), 10**50)

    @lru_cache(None)
    def solve(d, left, right, sign):
        s = left+right
        require(0 < s <= 17 and abs(left-d) < 1, "observation point")
        P = 1+a*s
        low, high = logarithm(P)
        require(high-low < eps, "logarithm error")
        logP = trim(low)
        ip, xp, rp = (at(v, s) for v in line(d, right, sign))
        iq, xq, rq = (at(v, s) for v in line(d, left, sign))
        require(abs(ip-sign*iq) < eps and abs(rp-rq) < eps, "opposite characteristic")
        lam = trim(logP/50+3*a*rp/4)
        A, B = small_exp(lam), small_exp(logP/2)
        U, V = 3*logP/10, trim(a*ip/(2*B))
        Ut = 3*b/(5*P)
        Vt, Vx = (trim(b*(xp+k*sign*xq)/(2*B)) for k in (1, -1))
        lt = trim(3*P*(Ut*Ut+Vt*Vt+Vx*Vx)/(2*b)-b/(2*P))
        lx = trim(3*P*Vt*Vx/b)
        data = [F(0)]*74
        data[0] = data[5] = A
        data[10] = data[15] = B
        for side, k in enumerate((1, -1)):
            v, w = Ut+k*Vt, k*Vx
            base = 16+24*side
            data[base] = lx+w
            data[base+6] = lt+v
            for i in (2, 3):
                data[base+6*i+i-1] = B/A*(b/P+v)
                data[base+6*i+i+1] = B/A*w
            data[64+side] = small_exp(U+k*V)
            data[66+4*side], data[67+4*side] = 4*v/A, -4*w/A
        return tuple(data)

    def issued_values(n, d, first, second):
        m = n**6
        @lru_cache(None)
        def read(offset):
            t, x, _, _ = offset
            u, v = (d+F(256*(t+i), n) for i in (x, -x))
            vals = list(solve(d, u, v, first*second))
            if first < 0:
                for i, j in ((16, 40), (64, 65), (66, 70)):
                    vals[i:j], vals[j:2*j-i] = vals[j:2*j-i], vals[i:j]
            scaled = [m*z/n if 16 <= i < 64 else m*z for i, z in enumerate(vals)]
            out = tuple(round(x) for x in scaled)
            require(all(abs(x-y)+m*F(1, 10**38) < F(1, 2)
                        for x, y in zip(scaled, out)), "unresolved collision letter")
            return out
        return read

    return issued_values


def old_determinant(L, compare, readings=None):
    """Only use two-contact answers. Do not read a physical column here."""
    from itertools import permutations
    from math import prod

    at_zero = {}
    count = 0
    for route in permutations(range(4)):
        at_zero[route] = compare(route, 0, 0)
        count += 1
    weights = {}
    for place, axis in product(range(4), repeat=2):
        route = next(order for order in at_zero if order[place] == axis)
        a, b = 1, L
        while a < b:
            mid = (a+b)//2
            count += 1
            if compare(route, place, mid) == at_zero[route]:
                a = mid+1
            else:
                b = mid
        weights[place, axis] = 2*a-L
    if readings is not None:
        readings.update(weights)
    return sum(v*prod(weights[j, i] for j, i in enumerate(route))
               for route, v in at_zero.items()), count


def two_contact_reader(original, table, L, orientation, lost):
    def compare(route, one_place, rank):
        # Independent old numbers. Return the physical sign
        # only through the two meetings, unknown version and b.
        labels = []
        for j, i in enumerate(route):
            q = rank if j == one_place else 0
            old = 1 if q < L//2 + table[i, j] else -1
            labels.append((orientation if j == lost else 1)*(i+1)*old)
        f, other = original.missing(labels, lost)
        require(f == -other and abs(f) == abs(labels[lost]), "missing name")
        hits = []
        for c in range(-4, 5):
            flipped = (labels[lost] == c) != (f == c)
            hits.append(sum(1 for version, b in product((0, 1), repeat=2)
                            if version == 1 and (b ^ flipped) == b))
        most = max(hits)
        return 1-sum(1-v//most for v in hits)
    return compare


def relabelled_meetings(original, markers, reader, report):
    from functools import lru_cache
    from math import isqrt
    import numpy as np

    # Two reflections. The one with normal (1,1,1,1) mixes the old time
    # with each spatial axis. Both matrices are integral, also on K.
    eta = np.diag([1, -1, -1, -1]).astype(object)
    eye = np.eye(4, dtype=object)
    U = (eye+np.ones((4, 4), dtype=object) @ eta) @ np.diag([1, -1, 1, 1])
    inv = eta @ U.T @ eta
    require(np.array_equal(inv @ U, eye) and original.adjugate4(tuple(U.flat))[1] == 1,
            "not a change of frame")
    basis = original.scene.old.bases.astype(int).astype(object)
    change = []
    for generator in basis:
        G = U @ generator @ inv
        coords = [G[i, j] for i in range(1, 4) for j in range(i)]
        coords[2], coords[3] = coords[3], coords[2]
        require(np.array_equal(sum(z*B for z, B in zip(coords, basis)), G), "Cayley axes")
        change.append(coords)
    change = np.array(change, dtype=object)
    n = 4**7
    m, T = n**6, n**12*isqrt(n)
    L = 16*T
    slots = 16*192*3*L**3*(n//16)**4
    comparisons = sums = 0
    for first, second in product((-1, 1), repeat=2):
        raw = reader(n, 4, first, second)

        @lru_cache(None)
        def trial(x):
            z = np.array(raw(x), dtype=object)
            z[:16] = (U @ z[:16].reshape(4, 4)).flatten()
            z[16:64] = (z[16:64].reshape(8, 6) @ change).flatten()
            z[66:] = (z[66:].reshape(2, 4) @ U.T).flatten()
            require(max(map(abs, z)) < 8*m, "lost range")
            return tuple(z)

        paths = {}
        rows = original.issued_differences(n, trial, markers, widths=(m, T), delivery=paths)
        require(len(rows) == 74 and all(len(r) == 2 and
                all(abs(x) < slots and x % 16 == 0 for x in r) for r in rows),
                "relabelled center did not pass")
        root = trial((0,)*4)
        adj, det = original.adjugate4(root[:16])
        for side in (0, 1):
            total = 0
            for u, v in product((-1, 1), repeat=2):
                _, _, col = report(paths[side, 0, u, 1, v], paths[side, 1, v, 0, u],
                                   side, adj, det, root, m, T)
                table = (T//m)*np.array(root[:16], dtype=object).reshape(4, 4)
                table[:, 0] = col[:, 1]
                require(max(map(abs, table.flat)) < L//2, "threshold clipped")
                compare = two_contact_reader(original, table, L, u*v, 0)
                compressed, work = old_determinant(L, compare)
                check = u*v*2*(2*T//m)**3*(adj[0] @ col[:, 1])
                require(compressed == check and work <= 24+16*(L-1).bit_length(),
                        "two-contact reconstruction")
                comparisons += work
                total += compressed
                sums += 1
            require(F(1, 4) < first*second*F(64*n*n*total, 4*(2*T)**4) < 8,
                    "wrong response in a moving frame")
    print(f"relabelled meeting | {4*148} signed readings | {sums} determinants"
          f" | {comparisons} two-contact settings at L=2^{(L-1).bit_length()}")


def read_angles(original, markers, reader, report):
    """(174)-(177). Do not give the inverse solver the input letters."""
    from math import isqrt
    import numpy as np
    from sympy import Matrix, eye, zeros

    n = 4**9
    m, T = n**6, n**12*isqrt(n)
    L = 16*T
    raw = reader(n, 4, 1, -1)
    root, link = (0,)*4, (1, 0, 0, 0)
    basis = [Matrix(g.tolist()) for g in original.scene.old.bases.astype(int).astype(object)]
    counts = []

    def column(side, index=None, lost=0):
        def trial(x):
            z = list(raw(x))
            if index is not None and x == (link if index < 64 else root):
                z[index] += 1
            return tuple(z)
        paths = {}
        original.issued_differences(n, trial, markers, together={}, widths=(m, T),
                                     delivery=paths)
        base = trial(root)
        adj, det = original.adjugate4(base[:16])
        path, reverse = paths[side, 0, 1, 1, 1], paths[side, 1, 1, 0, 1]
        _, _, col = report(path, reverse, side, adj, det, base, m, T)
        j, orientation = markers[(0, 1), (1, 1), lost]
        require(j == 1-lost, "different original column")
        table = (T//m)*np.array(base[:16], dtype=object).reshape(4, 4)
        table[:, lost] = col[:, j]
        require(max(map(abs, table.flat)) < L//2, "missing a threshold endpoint")
        read = two_contact_reader(original, table, L, orientation, lost)
        numbers = {}
        _, cost = old_determinant(L, read, numbers)
        counts.append(cost)
        values = Matrix(4, 4, lambda r, c: numbers[int(c), int(r)]/F(2*T))
        require(2*T*values == 2*Matrix(table.tolist()), "incorrect old number")
        actual = Matrix(path.tolist())*Matrix(reverse.tolist()).inv()
        return values, actual[:4, 4]/actual[4, 4]

    def system(steps):
        rows, rhs = [], []
        for d, X in zip(steps, basis):
            rows.append(Matrix.hstack(*[-g*d/2 for g in basis], -X))
            rhs.append(-d+X*d/(2*m))
        return Matrix.vstack(*rows), Matrix.vstack(*rhs)

    # Include a null column. A vanished column must not pass.
    for q in (Matrix([1, 1, 0, 0]), zeros(4, 1)):
        A, _ = system([(eye(4)-X/(2*m)).inv()*X*q for X in basis])
        require(A.rank() == (10 if q[0] else 4), "lightlike/wiped rank")

    for side in (0, 1):
        first, actual = column(side)
        second, _ = column(side, lost=1)
        e = Matrix.hstack(second[:, 0], first[:, 1:])
        require(m*e == Matrix(4, 4, raw(root)[:16]), "frame not recovered")
        v = first[:, 0]
        k = 16+24*side
        steps = [m*(column(side, k+i)[0][:, 0]-v) for i in range(6)]
        A, rhs = system(steps)
        left = (A.T*A).inv()*A.T
        require(left*A == eye(10), "not a left inverse")
        norm = max(sum(map(abs, left.row(i))) for i in range(10))
        require(32*m*m*norm < T, "no proof of unique rounding")
        solution = left*rhs
        decoded = tuple(int((2*m*q+1)//2) for q in solution[:6])
        require(any(decoded) and decoded == raw(link)[k:k+6], "wrong angle letter")
        p = max(range(4), key=lambda i: abs(e.inv()[1, i]))
        shifted, _ = column(side, 66+4*side+p)
        s = m*(shifted[:, 0]-v)/e.inv()[1, p]
        require(any(actual) and any(s) and T*max(map(abs, s-actual)) <= 32*m,
                "translation outside (177)")
    require(all(c <= 24+16*(L-1).bit_length() for c in counts), "training overhead")
    print(f"old angles | {len(counts)} columns | {sum(counts)} settings"
          " | 12 exact letters | 2 translations | null and erased controls")


def paired_units(original, markers, reader, report):
    """Two separate frame probes. The reported column is read only from
    two-contact extrema. The exact old links are the output of (176)."""
    from math import isqrt
    import numpy as np
    from sympy import Matrix, eye, zeros

    basis = [Matrix(g.tolist()) for g in original.scene.old.bases.astype(int).astype(object)]
    counts = []
    exact = 0
    root = (0,)*4
    e, f = (2, 0, 0, 0), (2, 2, 0, 0)

    def case(n, read):
        nonlocal exact
        m, T = n**6, n**12*isqrt(n)
        inp = read(root)
        adj, det = original.adjugate4(inp[:16])

        def rotation(site, offset):
            data = read(site)
            k = sum((g*data[j+offset] for j, g in enumerate(basis)), zeros(4))
            return (2*m*eye(4)-k).inv()*(2*m*eye(4)+k)

        def columns(site, col, row, change):
            def trial(x):
                z = list(read(x))
                if x == site:
                    z[4*row+col] += change
                return tuple(z)

            paths = {}
            original.issued_differences(n, trial, markers, together={}, widths=(m, T),
                                        delivery=paths)
            v = []
            for side in (0, 1):
                top, den, r = report(paths[side, 0, 1, 1, 1], paths[side, 1, 1, 0, 1],
                                     side, adj, det, inp, m, T)
                table = (T//m)*np.array(inp[:16], dtype=object).reshape(4, 4)
                table[:, 0] = r[:, 1]
                L = 16*T
                require(max(map(abs, table.flat)) < L//2, "clipped unit response")
                answers = {}
                compare = two_contact_reader(original, table, L, markers[(0, 1), (1, 1), 0][1], 0)
                _, count = old_determinant(L, compare, answers)
                counts.append(count)
                got = Matrix([F(answers[0, j], 2*T) for j in range(4)])
                v.append((got, Matrix(list(top[:, 1]))/den))
            return v

        prior = columns(e, 0, 0, 0)
        for row, sign in product((0, 3), (1, -1)):
            one, two = columns(e, 0, row, sign), columns(f, 1, row, sign)
            for side in (0, 1):
                k = 16+24*side
                R = rotation((1, 0, 0, 0), k)
                P = R*rotation((2, 1, 0, 0), k+6)
                j = 64+side
                y = Matrix(inp[66+4*side:70+4*side])
                Y = (Matrix(4, 4, inp[:16]).inv()*y)[1]
                target = Y*(read(e)[j]+read(f)[j])/(2*n*inp[j])
                require(target != 0, "no contrast on tested column")
                rowsum = sum(abs(x) for A in (R, P) for x in A.inv().row(row))
                for i in (0, 1):
                    v = prior[side][i]
                    result = sign*m*(R.inv()*(one[side][i]-v) + P.inv()*(two[side][i]-v))
                    goal = eye(4)[:, row]*target
                    if i:
                        require(result == goal, "paired frame derivative")
                    else:
                        require(T*abs(result[row]-target) <= rowsum*m,
                                "rounded pair outside interval")
                exact += 1

    n = 4**4
    m = n**6
    def unequal(x):
        v = [0]*74
        for j in (0, 5, 10, 15):
            v[j] = m
        v[64:66] = (m, m//2) if sum(x)//2 % 2 else (2, 3)
        v[67], v[71] = -2, 6
        return tuple(v)

    case(n, unequal)
    case(4**7, reader(4**7, 4, 1, -1))
    print(f"paired units | {exact} secants | {sum(counts)} settings"
          f" | largest adjacent ratio {m//2}")


def staggered_units():
    """Contract all four orientations before passing to the weak limit.
    W represents one derivative of a prefix, including the endpoint
    contribution of the current edge."""
    from itertools import permutations
    import numpy as np

    E = np.array([[3, 1, -2, 4], [2, 4, 0, 3], [7, -1, -3, 2],
                  [1, 1, 1, 2]], dtype=object)
    signs = corners = changed = 0
    for i, j in permutations(range(4), 2):
        for scalar in (False, True):
            W = {k: (k+1)*(np.eye(4, dtype=object) if scalar else
                           np.roll(E.T, k, axis=0)) for k in (i, j)}
            cross = W[i] @ E[:, j]-W[j] @ E[:, i]
            diag = W[i] @ E[:, i]-W[j] @ E[:, j]
            for a, b in ((3, 3), (1, 7), (7, 1), (2, 2**48), (2**48, 2)):
                total = np.zeros(4, dtype=object)
                for u, v in product((-1, 1), repeat=2):
                    y = np.zeros(4, dtype=object)
                    g = np.zeros((4, 4), dtype=object)
                    L, R = a, b
                    for axis, side in ((i, u), (j, v), (i, -u), (j, -v)):
                        old = g
                        g = g+side*W[axis]
                        y += side*((L*old+R*g) @ E[:, axis])
                        L, R = R, L
                    require(not g.any() and np.array_equal(y, u*v*(a+b)*cross+(b-a)*diag),
                            "wrong endpoint in a signed pair")
                    changed += int(not np.array_equal(y, u*v*(a+b)*cross))
                    total += u*v*y
                    signs += 1
                require(np.array_equal(total, 4*(a+b)*cross), "bias after orientation sum")
                corners += 1
    require(changed and changed < signs, "alternating input did not affect raw readings")
    print(f"paired orientations | {signs} paths | {changed} altered"
          f" | {corners} unchanged signed averages")


def hidden_meters(issued, markers):
    """Same 148 signed answers. An old scale ratio separates the records."""
    n = 4**3
    m = n**6
    def record(u, v):
        def read(x):
            z = [0]*74
            for k in (0, 5, 10, 15):
                z[k] = m
            z[64:66] = (u, v) if sum(x)//2 % 2 else (m, m)
            return tuple(z)
        return read

    stages = ((m, m), (m, 2*m), (2*m, 2*m), (2*m, m), (m, m+m//n))
    prior = None
    for u, v in stages:
        values, _, _, missed = issued(n, markers, record(u, v))
        require(not any(missed), "board not admissible")
        if prior is not None:
            require(values == prior, "board revealed by old total")
        prior = values
        for first, second in product((-1, 1), repeat=2):
            for r in (F(m, u), F(u, m), F(m, v), F(v, m)):
                a = (1+r)*first
                b = (1+1/r)*second*r
                require((a, b) == ((1+1/r)*first*r, (1+r)*second),
                        "two orders failed to close")
    exchange = [(1+F(i, n))**(n//2) for i in range(n+1)]
    require(all(4*b >= 5*a for a, b in zip(exchange, exchange[1:])),
            "hidden meter comparison has insufficient gap")
    ticks = width(len(exchange))
    require(fib(ticks) < len(exchange) <= fib(ticks+1), "price of a hidden label")
    print(f"old scale | {len(stages)*148} signed readings | same old responses"
          f" | {len(exchange)} separated exchange rates | {ticks} ticks")


def precision_deliveries(original, issued, markers, report):
    """(182)-(187) through the D8 paths, both senses and all old prices."""
    from math import isqrt
    from check_record import matrix_reader

    n = 4**8
    m, T = n**6, n**12*isqrt(n)
    half = isqrt(n)
    e = (0, 0, 0, 0)
    far, centre = (2, 2, 0, 0), (2, 0, 0, 0)
    def measured(bit, shape, change=0):
        def read(x):
            z = [0]*74
            for i in (0, 5, 10, 15, 64, 65):
                z[i] = m
            if shape == "square":
                z[65] += int(x == far)*bit
            elif (sum(x)//2) % 2:
                # Translate the even peak of (187) to the odd node centre.
                dist = max(abs(a-b) for a, b in zip(x, centre))//2
                z[65] += bit*(half//8)*max(0, 64-dist)
            if x == e:
                z[71] = change
            return tuple(z)
        return read

    rows, _, _, missed = issued(n, markers, measured(0, "square"))
    require(not any(missed), "unavailable reference")
    count = 0
    for bit, shape in product((0, 1), ("square", "tent")):
        read = measured(bit, shape)
        values, _, _, missed = issued(n, markers, read)
        require(not any(missed) and values == rows, "one of 148 old costs disclosed a bit")
        root = read(e)
        adj, det = original.adjugate4(root[:16])
        for alteration in (-1, 0, 1):
            trial = measured(bit, shape, alteration)
            paths = {}
            original.issued_differences(n, trial, markers, together={}, widths=(m, T),
                                         delivery=paths)
            _, _, col = report(paths[1, 0, 1, 1, 1], paths[1, 1, 1, 0, 1],
                               1, adj, det, trial(e), m, T)
            require(tuple(col[:, 1]) == (0, -T, 0, 0), "old threshold caught")
            count += 1
        path = matrix_reader(n, read)
        if shape == "square":
            # Use the actual affine orders including their translations.
            left, right = (paths[1, 0, 1, 1, 1], paths[1, 1, 1, 0, 1])
            shift = tuple(F(left[i, 4], left[4, 4])-F(right[i, 4], right[4, 4])
                          for i in range(4))
            require(shift == (F(-bit, 2*n*m), F(bit, 2*n*m), 0, 0), "far corner")
        else:
            unit = path(e, 0, ((0, 1),))
            other = path(e, 1, ((0, 1),))
            require(unit == unit.eye(4) and m*other == (m+8*half*bit)*unit,
                    "exchange ratio")
    print(f"old hidden lifts | {4*148} matching readings | {count} old y columns")


def collision_receipts(original, markers, issued):
    """Recover a particular occupied answer from issued half paths
    at a meeting, before summing the two meters or the other planes."""
    from math import isqrt
    import numpy as np

    reader = collision_integrals()
    def report(path, reverse, side, adj, det, root, m, T):
        # Read the reverse order from the very same run. Invert
        # the second affine matrix projectively, keeping integers.
        inv, den = original.adjugate4(tuple(reverse[:4, :4].flat))
        gi = np.zeros((5, 5), dtype=object)
        gi[:4, :4] = inv*reverse[4, 4]
        gi[:4, 4] = -inv @ reverse[:4, 4]
        gi[4, 4] = den
        require(np.array_equal(reverse @ gi, np.eye(5, dtype=object)*den*reverse[4, 4]),
                "order inverse")
        loop = path @ gi
        y = np.array(root[66+4*side:70+4*side], dtype=object)
        inlet = np.vstack([m*np.diag([1, -1, -1, -1]).astype(object) @ adj.T,
                           y @ adj.T])
        top = loop[:4] @ inlet
        den = det*loop[4, 4]
        column = (2*T*top+den)//(2*den)
        return top, den, column

    relabelled_meetings(original, markers, reader, report)
    read_angles(original, markers, reader, report)
    paired_units(original, markers, reader, report)
    precision_deliveries(original, issued, markers, report)
    early = {}
    for n, first in product((4**7, 4**8), (-1, 1)):
        read = cell_record(n, first, 1)
        m, T = n**6, n**12*isqrt(n)
        deliveries = {}
        rows = original.issued_differences(n, read, markers, widths=(m, T),
                                           delivery=deliveries)
        root = read((0,)*4)
        adj, det = original.adjugate4(root[:16])
        offset = 3*T//(64*n*n)
        require(offset*64*n*n == 3*T and len(rows) == 74, "old threshold missing")
        for side in (0, 1):
            top, den, column = report(deliveries[side, 0, 1, 1, 1],
                                      deliveries[side, 1, 1, 0, 1], side, adj, det, root, m, T)
            high = 2*T*top[0, 1] >= (2*offset+1)*den
            require(high == (column[0, 1] > offset) == ((first > 0) != bool(side)),
                    "unresolved orientation in previous paid addresses")
            if side == 0:
                early[n, first] = high
    profiles = {}
    cases = columns = decisions = 0
    for n, d, first, second in product((4**7, 4**8), (4, 8), (-1, 1), (-1, 1)):
        read = reader(n, d, first, second)
        m, T = n**6, n**12*isqrt(n)
        width0 = 16*T
        slots = 16*192*3*width0**3*(n//16)**4
        deliveries = {}
        rows = original.issued_differences(n, read, markers, widths=(m, T),
                                           delivery=deliveries)
        require(len(rows) == 74 and len(deliveries) == 16 and
                all(len(row) == 2 and all(x % 16 == 0 and 10000*abs(x) < slots for x in row)
                    for row in rows), "a collision missed an original gate")
        sgn = first*second
        root = read((0,)*4)
        # Ratio of length products from four other issued cells.
        aN, aS, aE, aW = (read(x)[5] for x in
                          ((2, 0, 0, 0), (-2, 0, 0, 0), (0, 2, 0, 0), (0, -2, 0, 0)))
        z = F(aN*aS-aE*aW, m*m)
        require(1 < -sgn*z*64*n*n < 6, "wrong sign from the four lengths")
        adj, det = original.adjugate4(root[:16])
        checks = 0
        bill = 0
        for (side, r, s, t, u), path in deliveries.items():
            top, den, column = report(path, deliveries[side, t, u, r, s],
                                      side, adj, det, root, m, T)
            for i in (r, t):
                j, orient = markers[(r, s), (t, u), i]
                tilted = orient*column[i, j]
                # One retained term of (Sk24), not a new total fee.
                delta = 2*(2*T//m)**3*orient*(adj[i] @ column[:, j])
                require(sgn*tilted*256*n*n > T and
                        0 < sgn*delta < 24*width0**4, "missing price polarity")
                bill += delta
                columns += 1
                if (r, s, t, u, i) != (0, 1, 1, 1, 0):
                    continue
                require((j, orient) == (1, 1), "wrong corner")
                # k=L/2 in each of the four old questions. The other
                # three names are independently read on the diagonal.
                trigger = 2*T*top[0, 1] >= den
                labels = [1 if trigger else -1]
                for l in (1, 2, 3):
                    require(2*T*root[5*l] >= m, "surviving role inverted")
                    labels.append(l+1)
                f, other = original.missing(labels, 0)
                require((f, other) == (1, -1), "wrong order prediction")
                old = labels[0]
                for bit in (0, 1):
                    changed = set()
                    for c in range(-4, 5):
                        after = bit ^ (c == old) ^ (c == f)
                        require((bit == (c == old)) == (after == (c == f)),
                                "old statement changed")
                        if bit != after:
                            changed.add(c)
                        decisions += 1
                    require(changed == ({1, -1} if z > 0 else set()) and
                            ((1 in changed) == (first != second)), "return of the old answer")
                profiles.setdefault((n, d), set()).add((early[n, first], 1 in changed))
                checks += 1
        price = F(bill*n*n, 32*(2*T)**4)*64
        require(checks == 2 and (3 < price < 4 if sgn > 0 else -1 < price < -F(1, 2)),
                "full contribution of one plane")
        cases += 1
    require(all(len(v) == 4 for v in profiles.values()), "two paid answers did not suffice")
    print(f"actual meeting | {cases*148} original signed readings | {columns} old columns"
          f" | {decisions} earlier comparisons on two meters | {len(early)*2} early orientations")

    # (152) on its plateau.  Offsets are in HALF steps.  The value of K
    # at the midpoint belongs to the outgoing edge of its left vertex.
    def perturbed(read, n, phase=1):
        def revised(x):
            v = list(read(x))
            if x[0] % 2:
                parity = 1-2*((x[0]//2+x[1]//2) % 2)
                step = phase*parity*(15*n**4//2048)
                for pos in (16, 40):
                    v[pos] -= step
            return tuple(v)
        return revised

    upper = 1+3*F(33, 32)*(F(7, 25)+F(65, 1024))-2*(F(3, 5)-F(1, 32))
    require(upper/64 < F(15, 1024) and F(15, 1009) < F(1, 65), "boost margins")
    changed = totals = controls = 0
    for n, d, first in product((4**7, 4**8), (4, 8), (1, -1)):
        read = reader(n, d, first, -first)
        m, T = n**6, n**12*isqrt(n)
        slots = 16*192*3*(16*T)**3*(n//16)**4
        root = read((0,)*4)
        adj, det = original.adjugate4(root[:16])
        for phase in (1, -1):
            altered = perturbed(read, n, phase)
            paths = {}
            rows = original.issued_differences(n, altered, markers, widths=(m, T),
                                               delivery=paths)
            require(len(rows) == 74 and all(len(r) == 2 and
                    all(x % 16 == 0 and 1000*abs(x) < slots for x in r) for r in rows),
                    "a staggered variation escaped the price test")
            require(all(read(x) == altered(x) for x in
                        ((0,)*4, (2, 0, 0, 0), (-2, 0, 0, 0), (0, 2, 0, 0), (0, -2, 0, 0))),
                    "changed old lengths")
            for side in (0, 1):
                net = 0
                for u, v in product((-1, 1), repeat=2):
                    top, den, col = report(paths[side, 0, u, 1, v], paths[side, 1, v, 0, u],
                                           side, adj, det, root, m, T)
                    j, sign = markers[(0, u), (1, v), 0]
                    require((j, sign) == (1, u*v), "oriented name")
                    name = sign*(1 if 2*T*top[0, 1] >= den else -1)
                    f, other = original.missing([name, 2, 3, 4], 0)
                    require((f, other) == (1, -1), "price prediction")
                    flip = (name == 1) != (f == 1)
                    expected = F(15*sign*phase, 1024)
                    require(flip == (sign*phase < 0) and
                            F(9, 1000) < expected-F(sign*col[0, 1]*n*n, T) < F(11, 1000),
                            "unresolved response of the shifted center")
                    net += sign*col[0, 1]
                    if u == v == 1:
                        if phase == 1:
                            require(not flip, "the single bit did not reverse")
                            changed += 1
                        else:
                            require(flip, "opposite phase")
                            controls += 1
                require(-F(11, 1000) < F(net*n*n, 4*T) < -F(9, 1000),
                        "the old signed sum changed sign")
                totals += 1
    print(f"staggered correction | {74*totals} signed readings | {changed} reversed bits"
          f" | {controls} opposite phases | {totals} preserved sums on one meter")


def protected_returns():
    """Continue by the first 2N successful AB/BA tests, without dropping
    the other words. Compare raw price weights, binomial counts and all
    conditional products. Old receiver errors include refusals."""
    from math import comb

    zero, one, p = G(0), G(1), scale(1)
    hit, fail = G(2)*scale(3), scale(2)+scale(4)
    require(hit+fail == one, "pair weights")
    require(G(8)*sum((G(comb(8, j))*(-scale(3*j) if j % 2 else scale(3*j))
                      for j in range(9)), zero) < one, "Chernoff factor")
    collected = profiles = cases = 0
    for n in range(1, 6):
        # (r,s) records r successful pairs capped at 2n and the
        # orientation word s. Apply actual four cylinder weights.
        slots = 8*n
        current = {(0, 0): scale(2)}
        for _ in range(slots):
            later = {}
            for (r, s), amount in current.items():
                for u, v in product(range(2), repeat=2):
                    point = (r+1, 2*s+u) if u != v and r < 2*n else (r, s)
                    later[point] = later.get(point, zero)+amount*scale(2+u+v)
            current = later
        require(sum(current.values(), p) == one, "first receipt or B")
        collected += len(current)
        lost = sum((v for (r, _), v in current.items() if r < 2*n), zero)
        independent = zero
        for j in range(2*n):
            term = G(comb(slots, j))*scale(2+3*j)*G(2**j)
            for _ in range(slots-j):
                term = term*fail
            independent = independent+term
        require(lost == independent and G(2**(n+1))*lost < scale(2),
                "unconditional failure mass")
        alpha = scale(2)-lost
        groups = {}
        for s in range(4**n):
            v = current[2*n, s]
            require(G(4**n)*v == alpha, "swap one occupied pair")
            signs = [(s >> i) & 1 for i in range(2*n)]
            answers = tuple(a ^ b for a, b in zip(signs, signs[1:]))
            g, z = answers[::2], answers[1::2]
            group = groups.setdefault(g, {})
            group[z] = group.get(z, zero)+v
        require(len(groups) == 2**n, "early products")
        for group in groups.values():
            total = sum(group.values(), zero)
            require(G(2**n)*total == alpha and len(group) == 2**(n-1)
                    and all(G(2**(n-1))*x == total for x in group.values()),
                    "conditional distribution after all failed preparations")
            profiles += len(group)
            if n >= 3:
                leaves = [zero]*3
                for z, x in group.items():
                    j = 0 if not z[0] else 1+z[1]
                    leaves[j] = leaves[j]+x
                require([G(d)*x for d, x in zip((2, 4, 4), leaves)] == [total]*3,
                        "unequal stopping leaves")
        pow3 = 3**n
        limit = (4**n//pow3)*pow3
        counts3 = [zero]*pow3
        for s in range(limit):
            counts3[s % pow3] = counts3[s % pow3]+current[2*n, s]
        require(len(set(counts3)) == 1 and
                G(4**n)*sum(counts3, zero) == G(limit)*alpha,
                "ternary command loss")
        if n == 3:
            require(G(100)*alpha > G(34), "unadjusted refusal rate")
            # Compare the positive fixed-mass amplitude with sqrt(4/5)
            # by eliminating sqrt(1/2) without a floating point step.
            c = one-alpha
            gap = G(4)-G(5)*c*c-G(F(5, 2))*alpha*alpha
            require(gap > zero and gap*gap > G(50)*c*c*alpha*alpha,
                    "calibrated refusal rate <= 20 percent")
            require(G(37921980) < G(10**8)*alpha < G(37921982),
                    "first loss interval")
            for base, multiplier, inside, low in (
                    (p, scale(2), one-alpha*PHI*PHI*G(F(1, 2)), 20951197),
                    (c, alpha, G(F(1, 2)), 20980507)):
                # Compare 1-(base+multiplier*sqrt(inside))^2
                # against consecutive rational mesh points.
                for j in (low, low+1):
                    v = one-G(F(j, 10**8))-base*base-multiplier*multiplier*inside
                    require(v > zero and
                            (v*v > G(4)*base*base*multiplier*multiplier*inside) == (j == low),
                            "calibrated loss interval")
    for k in (2, 4):
        for gains in product((0, 1, 2, 5), repeat=k):
            z = F(sum(t*t for t in gains), k)
            if not z:
                continue
            q = F(sum(gains), k)
            tv = sum(abs(F(t*t, k)/z-F(1, k)) for t in gains)/2
            require(1-q*q/z >= tv*tv, "class fidelity")
            for g in (0, 1, 3, z/q):
                den = p*G(g*g)+scale(2)*G(z)
                amp = p*G(g)+scale(2)*G(q)
                gap = (den-amp*amp)*G(z)-den*scale(2)*G(z-q*q)
                require(gap == scale(3)*G((z-g*q)**2) and gap >= zero,
                        "early/late overlap identity")
                cases += 1
    require(width(4) == 4 and width(16) == 7, "carry one paid position")
    for n in range(1, 257):
        small = fib(2*n+1)
        require(2**n <= small < 3**n and width(3**n) > 2*n,
                "ternary witnesses on the same paid line")
        require(width(2**(n-1)) <= 2*n and
                width(4**(n-1)) <= 2*width(2**(n-1)), "joint vs separate")
    print(f"old return | {collected} word classes | {profiles} profiles |"
          f" {cases} gain tests | N=3 loss 18.960990%, 20.951197%, 20.980507% (truncated)")


def kept_spaces():
    """An explicit message on the first L rows of the real Walsh
    basis. The other, orthogonal reader outputs are retained."""
    projections = 0
    for K in (2, 4, 8, 16):
        rows = [[1-2*(bin(i & j).count("1") % 2) for j in range(K)]
                for i in range(K)]
        for L in range(1, K+1):
            # K*Q is integral. The trace is K*L after scaling.
            q = [[sum(v[i]*v[j] for v in rows[:L]) for j in range(K)]
                 for i in range(K)]
            require(all(q[i][i] == L for i in range(K)), "unequal projection")
            require(all(sum(q[i][t]*q[t][j] for t in range(K)) == K*q[i][j]
                        for i, j in product(range(K), repeat=2)), "not a projection")
            # For old slot j use its own column on the received
            # register. The good amplitude is L/sqrt(K*L).
            require(all(sum(r[j]**2 for r in rows[:L]) == L for j in range(K))
                    and all(sum(r) == 0 for r in rows[L:]), "wrong old origin")
            projections += 1
    cases = 0
    for masses in product(range(4), repeat=4):
        total = sum(masses)
        if not total:
            continue
        delta = sum(abs(F(x, total)-F(1, 4)) for x in masses)/2
        for L in range(1, 5):
            kept = sum(sorted(masses, reverse=True)[:L])
            require(1-F(kept, total)+delta >= 1-F(L, 4), "arbitrary relabelling")
            cases += 1
    print(f"return space | {projections} exact projections |"
          f" {cases} distributions with arbitrary sector changes")


def two_contacts():
    """A reduced reversible orbit with all assignments of the version,
    old check and answer. Count pairs directly in both directions.
    Invalid pair formats are kept, and do not contribute to changes."""
    words = list(product(range(8), repeat=4))
    # Three AB/BA places out of all three-pair inputs per slot.
    # A wrong format is stationary. With one invalid slot, a fixed
    # cycle has that same letter on each of the four slots.
    invalid = sum((scale(8*(6+bin(x).count("1"))) for x in range(64)
                   if any(((x >> k) & 3) in (0, 3) for k in (0, 2, 4))), G(0))
    elementary = scale(72)
    contacts = 0
    for version in range(2):
        for sign in (-1, 1):
            paid = {}
            for c in (1, 2):
                toggle = (c == sign) ^ (c == 1)
                # The last two moves use old lambda and an actual
                # correction to z. Wrong versions do not coincide.
                g = (lambda x: x ^ (version << 1),
                     lambda x: x ^ ((x & 1) << 1),
                     lambda x: x ^ 4,
                     lambda x: x ^ 4 ^ (int(toggle) << 2))
                count = rev = 0
                for w in words:
                    forward = tuple(g[i-1](w[i-1]) for i in range(4))
                    back = tuple(g[i](w[(i+1) % 4]) for i in range(4))
                    count += forward == w
                    rev += back == w
                require(count == rev == (0 if toggle else 4), "second appointment")
                paid[c] = invalid+elementary*G(count)
                contacts += 2*len(words)
            require(paid[2]-paid[1] == G(4*int(sign < 0))*elementary,
                    "failed unweighting")
    print(f"two consecutive deliveries | {contacts} directional trials"
          " | common mass per binary orbit p^72")


def half_reports(issued, markers):
    """Two distinct failed experiments in (141). Use the original
    integer delivery, all perturbations, both meters, all directions."""
    from functools import lru_cache
    from check_record import matrix_reader, zero
    from check_m1 import C as cycle, I, code, register

    flips = []
    for i in range(4):
        D = I.copy()
        if i:
            D[i, i] = D[1+i % 3, 1+i % 3] = -1
        flips.append(D)

    def letters(n, common, phase):
        m = n**6
        base = register(n, "hidden1", (0, phase, 0, 0))

        @lru_cache(None)
        def read(raw):
            U = cycle**((phase+sum(a//2 for a in raw)) % 3)
            v = [int(a)*m for a in U]
            for side, i in product((0, 1), range(4)):
                D = flips[i] if side or common else I
                R = U*D*(U*cycle).T
                require(R**3 == I, "pole")
                v.extend(int(x)*m for x in code(tuple(R)))
            # Reuse the independently rounded exp(t) from #513.
            return tuple(v)+base(raw)[64:]

        return read

    cases = meetings = 0
    for n, common, phase in product((4**3, 4**5, 4**7), (False, True), range(3)):
        read = letters(n, common, phase)
        rows, _, _, missed = issued(n, markers, read)
        require(missed == [[], []] and all(not x for r in rows for x in r),
                "nonzero old signed charge")
        path = matrix_reader(n, read)
        for i in (1, 2, 3):
            first = path(zero, 0, ((i, 1),))
            second = path(zero, 1, ((i, 1),))
            require(first == (flips[i] if common else I) and second == flips[i],
                    "incorrect old delivery")
            mixed = second*first.inv()
            require(first**2 == mixed**2 == I and (mixed == I) == common
                    and (first == I) != common, "not exactly one failed test")
            for j in range(4):
                if i == j:
                    continue
                for a in (0, 1):
                    require(path(zero, a, ((i, 1), (j, 1))) ==
                            path(zero, a, ((j, 1), (i, 1))), "spurious angle")
                    meetings += 1
        cases += 1
    print(f"half threshold | {cases*148} zero signed changes | {meetings} pairs"
          " | inaccessible mixed or straight return")


def hidden_levels():
    """(166)-(173). Two laws of the delivered name, with integer weights.
    Do not assign frequencies to unknown physical continuations."""
    totals = 0
    for p, q in product(range(13), repeat=2):
        overlap = min(p, q)+min(12-p, 12-q)
        for left, right in product(range(13), repeat=2):
            # Same old answer distribution on each of the two names.
            no = p*(12-left)+(12-p)*(12-right)
            yes = q*left+(12-q)*right
            require(12*overlap <= no+yes, "incompatible answers with common mass")
            require((p != q) or max(no, yes) >= 72, "secret coin disclosed")
            totals += 1
    bessel = 0
    for N in range(1, 5):
        digits = tuple(product((-1, 1), repeat=N))
        # Collapse equal signs. Each word has 2**N preimages.
        from collections import Counter
        copies = Counter(tuple(1-2*((r//(4**j)) % 2) for j in range(N))
                         for r in range(4**N))
        require(set(copies) == set(digits) and set(copies.values()) == {2**N},
                "hidden levels are not balanced")
        k = len(digits)
        signs = tuple(zip(*digits))
        for f in product((-1, 1), repeat=k):
            corr = [sum(x*y for x, y in zip(f, row)) for row in signs]
            require(sum(c*c for c in corr) <= k*k, "sign projections")
            bessel += 1
    # Empty name or distinct disjoint names. Posteriors are uniform
    # or point masses, so the fraction of the logarithm is exact.
    erasures = 0
    for N, take in product((2, 3, 7, 16, 27), range(17)):
        table = [[16-take]+[take*int(j == i) for i in range(N)] for j in range(N)]
        columns = [tuple(c) for c in zip(*table) if sum(c)]
        hidden = sum(sum(c) for c in columns if len(set(c)) == 1)
        known = sum(sum(c) for c in columns if sum(x > 0 for x in c) == 1)
        require(known+hidden == 16*N and F(known, known+hidden) ==
                1-2*F(16-take, 32), "erasure price")
        erasures += 1
    print(f"hidden levels | {totals} two-law tests | {bessel} complete sign tables"
          f" | {erasures} erasure prices")


def old_precision():
    """The same bit verdict and one duration, chosen before each trial."""
    from math import isqrt

    def check_bit(lower, upper, eps, bit):
        if bit:
            require(lower > eps, "missed a one")
        else:
            require(upper <= eps/4, "false one")

    def ceiling(value):
        return -((-value.numerator)//value.denominator)

    checksum = visits = tents = 0
    # All prefixes, suffixes and signed decisions of the old scale example.
    for j in range(2, 9):
        n = 4**j
        for word in product((0, 1), repeat=j//2):
            code = sum(c*16**i for i, c in enumerate(word))
            for i, c in enumerate(word):
                step = 16**(i+1)
                prefix = code-code % step
                delta = F(n+code, n+prefix)**(n//step)-1
                check_bit(delta, delta, F(1, 32), c)
                checksum += 1

    # Independent products of the four edges of one square. For positive
    # directions in two axes all weighted corners are active.
    def two_orders(n, base, a, b, far):
        u, v, w, s = (n**6+x for x in (base, a, b, far))
        e = F(1, 2*n)
        return (e*((1+F(v, u))-F(w, u)*(1+F(s, w))),
                e*(F(v, u)*(1+F(s, v))-(1+F(w, u))))

    for j in (7, 9, 12, 16, 22):
        n = 4**j
        m, half = n**6, isqrt(n)
        for eps in (F(1, m), F(n, 64*m), F(n*half, 1024*m)):
            r = ceiling(16*eps*m/n)
            weights = []
            while 8*r <= half:
                weights.append(r)
                r *= 32
            require(weights and sum(weights) < half//4, "digit width")
            for word in product((0, 1), repeat=len(weights)):
                value = sum(c*w for c, w in zip(word, weights))
                for i, (c, w) in enumerate(zip(word, weights)):
                    old = value-value % (32*w)
                    repeats = ceiling(4*eps*n*m/w)
                    require(1 <= repeats < n*n, "inadmissible square duration")
                    for base, a, b in product((0, half//4), repeat=3):
                        actual = two_orders(n, base, a, b, value)
                        sample = two_orders(n, base, a, b, old)
                        gap = repeats*max(abs(x-y) for x, y in zip(actual, sample))
                        require(gap == F(repeats*(value-old), 2*n*(m+base)),
                                "square composition")
                        check_bit(gap, gap, eps, c)
                        require(4*m*half*max(map(abs, actual)) <= 1,
                                "disclosed by an old threshold")
                        visits += 1
        for x in (F(1, 512), F(1, 32), F(1), F(n, 16384)):
            R = ceiling(64*x)
            eps = x*F(n*half, m)
            require(R <= n//32 and half % 8 == 0, "tent geometry")
            # Rational lower bound avoids materializing huge powers.
            gain = F(n*R*half, 16*m)
            check_bit(gain, None, eps, 1)
            for i in (-R, -1, 0, 1, R, 2*R, 3*R, 4*R):
                for p, q in product((0, 1), repeat=2):
                    def at(a, b):
                        if (a+b) % 2:
                            return 0
                        t = p*max(0, R-max(abs(a), abs(b)))
                        u = q*max(0, R-max(abs(a-4*R), abs(b)))
                        return max(t, u)*(half//8)
                    square = two_orders(n, at(i, 0), at(i+1, 0), at(i, 1), at(i+1, 1))
                    require(8*m*half*max(map(abs, square)) <= 1, "revealed tent")
                    tents += 1
    print(f"old precision | {checksum} exchange digits | {visits} square digits"
          f" | {tents} tent corners")


def late_word_rates():
    """Only zero words on the old level, with binary durations.
    Integer controls for (188)-(198), not an infinite-stream simulation."""
    lengths = fine = 0
    for a in (2, 4):
        for k in range(1, 18):
            for p in range(k):
                n, old = 2**(a*k), 2**(a*p)
                trial = [(old//(2**l), n//(2**l)) for l in range(a*p+1, a*k+1)]
                require(all(u == 0 for u, _ in trial) and
                        sorted(v for _, v in trial) == [2**i for i in range(a*(k-p))],
                        "missing a binary duration")
                # A single wrong spatial sign gives a late objection even
                # though every longer even power restores it exactly.
                require(sum(v % 2 for _, v in trial) == 1, "lost the single edge")
                lengths += len(trial)
    for r in range(9):
        for q in range(-96, 97):
            B = 1+F(q, 96*2**r)
            powers = [abs(B**(2**i)-1) for i in range(r+1)]
            if max(powers) <= F(1, 4):
                require(all(2*(u+u*u) <= v+v*v for u, v in zip(powers, powers[1:]))
                        and 16*2**r*abs(B-1) <= 5, "binary rate")
                fine += 1
    # The cell containing a boundary can be read from both ends.
    # Affine scale w = 1 + t/16. Its maximal relative increment on
    # one coarse cell is attained at the initial endpoint.
    for b in range(33):
        start = next(p for p in range(24) if F(2**b, 16*4**p) <= F(1, 32))
        require(start == (b+2)//2 and
                31*2**b*logarithm(F(17, 16))[1] <= 4**start, "level of a unit change")
        for p in range(6):
            ratio = F(1)
            worst = F(0)
            for i in range(4**p):
                u = F(16*4**p+i+1, 16*4**p+i)
                ratio *= u
                worst = max(worst, abs(u-1))
            require(ratio == F(17, 16) and (32*2**b*worst <= 1) == (p >= start),
                    "lost an interval or admitted one too soon")
    print(f"late words | {lengths} binary durations | {fine} small power lists"
          " | 33 exact unit depths")


def rechecks():
    """Full transcripts, including a refused second input.
    The real amplitudes in the construction are Pythagorean rationals.
    The AB threshold and the literal receiver use the actual golden weights."""
    P, Q = scale(1), scale(2)
    require(P+Q == G(1), "origin weights")
    for j in range(1, 33):
        x = scale(j)
        for u, v in ((P, Q), (Q, P)):
            for a in range(17):
                prob = G(F(a, 16))
                # Compare unnormalised joint masses on e and one late name.
                require((u*prob)*(v*x) == u*((v*x)*prob), "old receiver")
        require(x < P+Q and Q*x+P*x == x, "unreported refusals")
        # Reassign the entire complement of the origin plane to the
        # first answer. Both coherent origins still pass. The complement
        # can certify a late delivery that the fixed receiver rejects.
        extra = G(1)-x
        require(Q*x+extra > Q*x and Q*x+extra+P*x == G(1) and P*extra > G(0),
                "accepted counterexample after changing the receiver")
    checks = 0
    for m in range(1, 12):
        # Different expansions of the full public tree must give the
        # same fidelity squared. Exact square roots need not be rounded.
        counts = [(3**sum(w), 3**(m-sum(w))) for w in product(range(2), repeat=m)]
        require(sum(a for a, _ in counts) == sum(b for _, b in counts) == 4**m,
                "AB transcript masses")
        overlaps = {a*b for a, b in counts}
        require(len(overlaps) == 1, "squared geometric means of transcripts")
        t = F(len(counts)**2 * overlaps.pop(), 16**m)
        require(t == F(3, 4)**m and
                (G(t) >= scale(3)) == (m <= 5), "AB repeat threshold")
        checks += 1

    def dot(a, b):
        require(len(a) == len(b), "matching outputs")
        return sum(u*v for u, v in zip(a, b))

    # The overlap bound compares two possible continuations only at the
    # same observed prefix. Relabel the binary outputs adaptively.
    pairs = ((F(3, 5), F(4, 5)), (F(5, 13), F(12, 13)), (F(8, 17), F(15, 17)))
    nodes = trees = 0
    for depth in range(5):
        for sequence in product(pairs, repeat=depth):
            path = [(F(1), F(1))]
            c = F(1)
            for u, v in sequence:
                dist = v*v-u*u
                extended = []
                for i, (a, b) in enumerate(path):
                    right = [(a*u, b*v), (a*v, b*u)]
                    if i % 2:
                        right.reverse()
                    require(sum(abs((s/a)**2-(t/b)**2) for s, t in right) == 2*dist,
                            "conditional distance")
                    extended.extend(right)
                    nodes += 1
                path = extended
                c *= 1-dist**2
            A, B = zip(*path)
            require(dot(A, A) == dot(B, B) == 1 and dot(A, B)**2 == c,
                    "overlap of leaf laws")
            O = (F(0),)*len(A)
            left, right = A+O+(0,), O+A+(0,)
            for a, b in pairs:
                early = tuple(a*v-b*w for v, w in zip(left, right))
                for good, refusal in ((F(1), F(0)), *pairs):
                    tagged = (tuple(b*good*z for z in B) + tuple(a*good*z for z in B)
                              + (refusal,))
                    mu = good**2*c
                    require(dot(early, early) == dot(tagged, tagged) == 1 and
                            dot(early, tagged) == 0 and dot(left, right) == 0 and
                            dot(left, tagged)**2 == b*b*mu and
                            dot(right, tagged)**2 == a*a*mu,
                            "joint isometry")
                    actual = sum(z*z for z in tagged[:-1])
                    require(mu == actual*c and (not depth or actual > mu),
                            "saturated receipt budget with refusals")
                    trees += 1
    print(f"origin and repeated checks | {trees} isometries | {nodes} common prefixes"
          f" | {checks} AB horizons, 5 permitted, 6 excluded")


def stopped_trials():
    """Two independent comparisons can remove unknown baseline rates.
    Compare the literal AB/BA decisions to the overlap of the two origins
    on the retained part. No amplitude is rounded."""
    p, q, c = scale(1), scale(2), scale(3)
    names = ("AA", "AB", "BA", "BB")
    weights = tuple(scale(2+w.count("B")) for w in names)
    zero, one = G(0), G(1)
    require(sum(weights, zero) == one and weights[1] == weights[2] == c,
            "occupied names for conditional stopping")
    side = 4
    levels = range(side+1)
    table = {}
    for rates in product(levels, repeat=4):
        a, b, a0, b0 = rates
        retained = [0]*4
        for i, j, i0, j0 in product(range(2), repeat=4):
            count = 1
            for rate, bit in zip(rates, (i, j, i0, j0)):
                count *= rate if bit else side-rate
            first, second = i-i0, j-j0
            # AB admits all pairs except two equal nonzero signs.
            # BA admits the two opposite nonzero signs only.
            if first == 0 or second == 0 or first != second:
                retained[1] += count
            if first == -second and first != 0:
                retained[2] += count
        mass = sum((mu*G(F(u, side**4)) for mu, u in zip(weights, retained)), zero)
        require(mass == c*G(1-F((a-a0)*(b-b0), side**2)),
                "signed reference pair, including strong biases")
        table[rates] = mass

    checks = cancelled = separated = 0
    for base, *rates in product(levels, repeat=5):
        early = table[base, base, base, base]
        late = sum((mu*table[r, r, base, base] for mu, r in zip(weights, rates)), zero)
        gap = sum((mu*G(F((r-base)**2, side**2)) for mu, r in zip(weights, rates)), zero)
        require(early == c and early-late == c*gap, "two lines at fixed input")
        a, b = p*early+q*late, q*early+p*late
        # Compute the squared overlap from the Gram determinant, and
        # compare to the independent weighted squared differences.
        cross = a*b-early*late
        require(a+b == c*(G(2)-gap) and cross == c*c*c*gap*gap and
                (cross == zero) == all(r == base for r in rates), "origin after stopping")
        # Sample receiver: guess zero for e and one for all late names.
        # It saturates the bound precisely on complete veto of the latter.
        err = q*(early+late)
        rhs = err*(a+b-err)
        require(cross <= rhs and (cross == rhs) == (late == zero),
                "joint error budget on continued trials")
        single = sum((mu*G(r-base) for mu, r in zip(weights, rates)), zero)
        cancelled += (single == zero and cross > zero)
        separated += (cross > zero)
        checks += 1
    require(cancelled > 0 and separated == checks-side-1, "lost hostile words")

    # Duplicating one observed bit, even with two independent references,
    # makes the gate insensitive: at baseline 1/2 the product averages 1/4.
    for rate in levels:
        total = 0
        for i, u, v in product(range(2), repeat=3):
            total += (rate if i else side-rate)*(i-u)*(i-v)
        require(F(total, 4*side) == F(1, 4), "copy was mistaken for an independent line")
    # Same signed probabilities, different continuation effect. In the
    # AB,BA block remove one half of the antisymmetric projector.
    # The old coherent vector is symmetric and loses no mass there.
    diag, off = G(F(3, 4))*c, G(F(1, 4))*c
    require(diag == table[2, 2, 0, 0] and zero < diag-off < diag+off == c and
            (weights[1]+weights[2])*(c-diag) == G(2)*c*off,
            "signed trials do not certify diagonality")
    print(f"stopped origin | {len(table)} paired comparisons | {checks} four-name sources"
          f" | {cancelled} single-rate cancellations | {separated} nonzero overlaps")


def outside_reader():
    """Origin recovery versus a separate holder with no origin label.
    Check the sharp binary construction in the formal quadratic
    extension by D, D^2=1-4pq mu. No division by small probabilities."""
    p, q, c = scale(1), scale(2), scale(3)
    zero, one, two, four = G(0), G(1), G(2), G(4)
    count = 0
    for k in range(33):
        mu = scale(k)
        rad = one-four*p*q*mu
        require((p-q)*(p-q) <= rad < one and rad > zero, "binary margin")
        # Represent real numbers as a + b D. Split probabilities in
        # this check are multiplied throughout by the same 2D.
        def mul(pair, other):
            a, b = pair
            j, l = other
            return (a*j+b*l*rad, a*l+b*j)

        def add(pair, other):
            return (pair[0]+other[0], pair[1]+other[1])

        hi, lo = (G(F(1, 2)), G(F(1, 2))), (G(F(1, 2)), G(-F(1, 2)))
        pos, neg = (p-q, one), (q-p, one)
        require(mul(hi, lo) == (c*mu, zero) and add(pos, neg) == (zero, two),
                "unconditioned error threshold")
        for i in range(2):
            z, t = (pos, neg) if i == 0 else (neg, pos)
            E = (mul(hi, z), mul(lo, t))
            X = (mul(lo, z), mul(hi, t))
            require(add(*E) == (zero, two*(p if i == 0 else q)) and
                    add(*X) == (zero, two*(q if i == 0 else p)),
                    "squared amplitudes at each origin output")
            for a, b, split in zip(E, X, (z, t)):
                require(mul(a, b) == mul((c*mu, zero), mul(split, split)),
                        "squared cross terms with opposite output signs")
                count += 1
        # Trigger on exactly this late name. Apply the unchanged final
        # projector to the two exclusive parts and count all refusals.
        old = zero
        for weight in (q, p):
            hit = weight*mu
            fail = one-(one-hit)*(one-hit)-hit*hit
            require(fail == two*hit*(one-hit) and fail > zero, "physical disturbance")
            old += fail
        # The extra error over q mu is at least the smaller root of
        # x(2-mu-x)=pq mu^2. Test the lower bound by squaring only on
        # the increasing part, including both extremes.
        left, total = old-q*mu, two-mu
        require(left > zero and (two*left >= total or left*(total-left) >= c*mu*mu),
                "impossible improvement after a perfect named report")
        if k == 3:
            lo_r, hi_r = G(F(97659, 10**6)), G(F(97660, 10**6))
            def test(r):
                x = r-q*mu
                return x*(total-x)-c*mu*mu
            require(zero < lo_r-q*mu < hi_r-q*mu and two*(hi_r-q*mu) < total and
                    test(lo_r) < zero < test(hi_r) and
                    G(F(413302, 10**6)) < old < G(F(413303, 10**6)),
                    "AB disturbance with free and fixed receivers")
    thresholds = 0
    for m in range(1, 12):
        require((G(F(3, 4)**m) >= four*c*c) == (m <= 5),
                "outside reader has no access to the origin")
        thresholds += 1
    print(f"outside reader | {count} joint entries | {thresholds} AB horizons"
          " | certified disturbance intervals for both receivers")


def majority_checks():
    """Search over good stops, including an advantage of just one.
    At equality rotations and straight paths can alternate forever."""
    sets = shifts = 0
    for n in range(2, 17, 2):
        mask = (1 << n)-1
        for word in range(1 << n):
            if 2*bin(word).count("1") <= n:
                continue
            require(word & (word >> (n//2)), "missing half interval")
            for r in range(n+1):
                moved = ((word << r) | (word >> (n-r))) & mask
                require(moved & word, "missing cyclic difference")
                shifts += 1
            sets += 1
    starts = pairs = 0
    for ratio in (4, 16, 64, 256):
        for x in range(-ratio, ratio+1):
            for left in {x//ratio, (x-1)//ratio}:
                same = 0
                for y in range(2*ratio, 4*ratio):
                    same += ((y-x) - (y//ratio-left)) % 2 == 0
                require(same == ratio, "straight helix alias")
                starts += 1
        for j in (1, 4, 16):
            good = sum(((t//ratio)^t) % 2 == 0 for t in range(j*ratio))
            require(2*good == j*ratio, "mixed helix alias")
            pairs += 1
    require((1+F(2, 31))**3-1 < F(1, 4), "norm gap")
    print(f"strict majority | {sets} stop sets | {shifts} shifts"
          f" | {starts} straight and {pairs} mixed exact ties")


def tilted_wave(n, freq):
    """Local data for (143), b=c sin(freq*u). Work in z=freq*u.
    The power series for D and the unit have coefficients bounded
    by one. Round only the final 74 values."""
    from functools import lru_cache
    from itertools import combinations
    from math import factorial

    N = 32
    m = n**6
    k = (F(1), F(1, 3), F(2, 3), F(2, 3))
    eta = (1, -1, -1, -1)
    v = [a*b for a, b in zip(k, eta)]
    require(sum(a*b for a, b in zip(k, v)) == 0 and all(k), "blind axis")
    c = F(1, 16)
    s = [F((-1)**(i//2), factorial(i)) if i % 2 else F(0) for i in range(N+1)]
    b2 = [3*(c/freq)**2*F(-(-4)**(i//2), 2*factorial(i))
          if i and i % 2 == 0 else F(0) for i in range(N+1)]
    D, E = [F(1), F(0)], [F(1)]
    for i in range(N):
        E.append(c/freq*sum(s[j]*E[i-j] for j in range(i+1))/(i+1))
        if i+2 <= N:
            D.append(sum(b2[j]*D[i-j] for j in range(i+1))/((i+1)*(i+2)))
    require(len(D) == len(E) == N+1 and max(map(abs, D+E)) == 1, "series")

    @lru_cache(None)
    def values(z):
        def poly(series):
            out = F(0)
            for x in reversed(series):
                out = out*z+x
            return out
        # |tail| <= 2 |z|^(N+1), |tail'| <= 2(N+2)|z|^N.
        # D >= 1 on the real line. 256 covers inverse, products,
        # the derivative and conversion from z to u.
        require(abs(z) <= F(1, 16) and
                256*(N+2)*freq*m*abs(z)**N < F(1, 8), "tail unresolved")
        d = poly(D)
        q = -freq*poly([i*D[i] for i in range(1, N+1)])/d
        require(F(3, 4) <= d <= F(5, 4) and abs(q) <= 1, "singular wave")
        return 1/d, poly(E), q, c*poly(s)

    @lru_cache(None)
    def read(x):
        z = F(freq, 2*n)*sum(a*b for a, b in zip(x, k))
        R, ell, q, b = values(z)
        result = [R*int(i == j) for i, j in product(range(4), repeat=2)]
        for _ in (0, 1):
            for mu in range(4):
                for j, i in combinations(range(4), 2):
                    result.append((q+b)*((i == mu)*k[j]-v[i]*(j == mu)*eta[j])/n)
        result.extend([ell, ell]+[4*b*t/R for t in v]*2)
        return tuple(round(m*x) for x in result)

    return read


def tilted_receipts(issued, markers):
    """At u=0 the curvature slope in the 01 plane is c*k.
    The comparison uses a loop recovered from issued integer letters."""
    from check_record import matrix_reader, zero
    waves = []
    for freq in (2, 8, 32):
        for n in (4**7, 4**8):
            read = tilted_wave(n, freq)
            rows, slots, _, missed = issued(n, markers, read)
            require(missed == [[], []] and all(max(map(abs, r)) <= slots for r in rows),
                    "tilted wave outside original price")
            route = matrix_reader(n, read)
            P = route(zero, 0, ((0, 1), (1, 1)))
            Q = route(zero, 0, ((1, 1), (0, 1)))
            require(P == route(zero, 1, ((0, 1), (1, 1))) and
                    Q == route(zero, 1, ((1, 1), (0, 1))), "different meters")
            probe = (P*Q.inv())[1, 2]*n*n
            value = F(int(probe.p), int(probe.q))
            target = F(freq, 24)
            require(abs(value-target) < target/1000, ("loop missed wave", n, freq))
            waves.append(value)
    print(f"tilted wave | {148*len(waves)} signed readings |"
          f" {len(waves)} independently scaled curvature values")


def signed_word_tests(original):
    """Read one old signed return, not the permutation of whole histories."""
    from itertools import permutations

    tables = []
    old = original.issued
    def inspect(words, one, sign, mul):
        domain = tuple(words)
        require(len(domain) == len(set(domain)) and sign != one and
                mul(sign, sign) == one and all(
                    mul(one, g) == g == mul(g, one) and mul(sign, g) == mul(g, sign)
                    for g in domain), "old signed unit")
        read = lambda g: int(g == one)-int(g == sign)
        require(all(mul(g, h) in domain and read(mul(g, h)) == read(mul(h, g))
                    for g, h in product(domain, repeat=2)), "cut not forgotten")
        require(all(mul(mul(g, h), i) == mul(g, mul(h, i))
                    for g, h, i in product(domain, repeat=3)), "wrong assembly")
        inverse = {g: next(h for h in domain if mul(g, h) == one) for g in domain}
        # Count the signature through signed inverse pairs of names.
        used = set()
        plus = minus = passes = 0
        for x in domain:
            if x not in used:
                y = inverse[x]
                used.update((x, y, mul(sign, x), mul(sign, y)))
                plus += int(read(mul(x, x)) >= 0)
                minus += int(read(mul(x, x)) <= 0)
        require(2*(plus+minus) == len(domain), "missed a name")
        failed = set()
        for x, y in product(domain, repeat=2):
            tests = (read(mul(x, x)) != 1, read(mul(y, y)) != 1,
                     read(mul(x, y)) == 0, read(mul(y, inverse[x])) == 0)
            if sum(tests) == 3:
                failed.add(tests.index(False))
            if not all(tests):
                continue
            passes += 1
            if min(plus, minus) > 1:
                continue
            images = {1: one, 2: x, 3: y, 4: mul(x, y)}
            images.update({-k: mul(sign, v) for k, v in images.items()})
            require(set(images.values()) == set(domain) and len(domain) == 8 and all(
                images[old.mul(i, j)] == mul(images[i], images[j])
                for i, j in product(old.OCTET, repeat=2)), "lost an old product")
        tables.append((plus, minus, passes))
        return failed

    inspect(old.OCTET, 1, -1, old.mul)
    # r^n=1, t r t^-1=r^-1, t^2=r^f. Do not give the checker the group name.
    for n, f in ((4, 0), (8, 4)):
        def times(x, y):
            i, a = x
            j, b = y
            return ((i+(-1)**a*j+f*a*b) % n, a ^ b)
        missing = inspect(product(range(n), (0, 1)), (0, 0), (n//2, 0), times)
        if not f:
            require(missing == {0, 1}, "missing a split control")
    # Independent central sign over S3. Only one inverse pair survives.
    e = (0, 1, 2)
    def compose(x, y):
        return tuple(x[0][i] for i in y[0]), x[1]*y[1]
    missing = inspect(product(permutations(e), (1, -1)), (e, 1), (e, -1), compose)
    require(missing == {0, 1, 2, 3} and tables[0] == (1, 3, 24) and
            tables[1] == (3, 1, 0) and tables[2] == (2, 6, 160) and tables[3] == (5, 1, 0), "inertia controls")
    print(f"signed returns | (positive, negative, accepted pairs) {tables}"
          " | four independent failures | 1536 old products")


def two_meter_terms():
    """(201)-(203). Keep h^2 on both sides of a signed square,
    twice its coefficient to avoid fractions. Differentiate actual
    positive edges on the left and negative edges on the right."""
    import numpy as np
    from itertools import combinations
    count = 0
    for d in (4, 6, 9, 16):
        eye = np.eye(d, dtype=object)
        eta = np.diag([1]*(d//3)+[-1]*(d-d//3)).astype(object)
        def skew(i, shift):
            u, v = (i+shift) % d, (i+shift+1) % d
            return eta @ (eye[:, [u]] @ eye[[v]] - eye[:, [v]] @ eye[[u]])
        for i, l in combinations(range(d), 2):
            W = {i: skew(i, 0)+skew(l, 2), l: skew(l, 0)-skew(i, 2)}
            J = {i: skew(l, 1), l: -skew(i, 1)}
            wi, wl = 1+i % 3, -1-l % 4
            for s, t in product((-1, 1), repeat=2):
                altered = []
                for side in (0, 1):
                    A = np.zeros((d+1, d+1), dtype=object)
                    a, b, da, db = (A.copy() for _ in range(4))
                    for n, (j, sign) in enumerate(((i, s), (l, t), (i, -s), (l, -t))):
                        omega = skew(j, -1) + side*(W[j]+(wi if j == i else wl)*eye)
                        u, v, du, dv = (A.copy() for _ in range(4))
                        u[:d, :d] = sign*omega
                        u[:d, d] = sign*eye[:, j]
                        v[:d, :d] = omega @ omega
                        # The two arbitrary endpoint corrections enter only
                        # in the common part of the two translations.
                        v[:d, d] = omega[:, j]+sign*(n+1)*eye[:, (j+n) % d]
                        du[:d, :d] = sign*J[j]
                        dv[:d, :d] = 2*(J[j] @ omega if sign > 0 else omega @ J[j])
                        dv[:d, d] = J[j][:, j]
                        db += dv+2*(a @ du+da @ u)
                        b += v+2*(a @ u)
                        a += u
                        da += du
                    require(not a.any() and not da.any(), "open word")
                    require(np.array_equal(db[:d, d], 2*s*t*(J[i][:, l]-J[l][:, i])),
                            "missing signed shift variation")
                    altered.append((b, db))
                top = altered[1][0][:d, d]-altered[0][0][:d, d]
                expected = W[i][:, l]-W[l][:, i]+wi*eye[:, l]-wl*eye[:, i]
                require(np.array_equal(top, 2*s*t*expected), "difference of shifts")
                delta = (altered[1][1]-altered[0][1])[:d, :d]
                comm = J[i] @ W[l]-W[l] @ J[i]+W[i] @ J[l]-J[l] @ W[i]
                require(np.array_equal(delta, 2*s*t*comm), "wrong inverse variation")
                count += 1
    print(f"two meters | {count} oriented affine differences at d=4,6,9,16")


def registered_meters():
    """Run the old integer program on the two branches of (205).
    Keep both signs before averaging or extracting the credit."""
    import sys
    from pathlib import Path

    if not __debug__:
        raise RuntimeError("Run the original D8 comparisons with assertions enabled")
    d8 = Path(__file__).resolve().parents[1]/"d0_theory_closure_2026-12-25"/"work"/"D8"
    sys.path.insert(0, str(d8))
    sys.path.insert(0, str(d8/"M1"))
    from check_energy import grid
    from check_record import issued, original
    from check_m1 import full_addresses, old_knot_centres, signed_row

    issued_influence(signed_row, full_addresses)
    signed_volumes(grid, signed_row)

    markers = original.late_marker_table()
    signed_word_tests(original)
    two_meter_terms()
    staggered_units()
    issued_pulse(issued, markers)
    paired_products()
    plane_response()
    collision_geometry()
    issued_cells(issued, markers)
    issued_collision(signed_row)
    collision_receipts(original, markers, issued)
    hidden_meters(issued, markers)
    half_reports(issued, markers)
    tilted_receipts(issued, markers)
    count = 0
    for j in (3, 4, 5):
        n, m = 4**j, 4**(6*j)
        for varying in (False, True):
            profiles = []
            for t in (F(0), F(1, 4)):
                factors, raw, direct = [], [], []
                for parity in (0, 1):
                    read = grid(j, (parity, 0, 0), True)

                    def at(x):
                        tick = x[0]+int(2*t*n) if varying else 0
                        return read((tick,)+tuple(x[1:]))

                    rows, slots, gain, missed = issued(n, markers, at)
                    require(len(rows) == 74 and all(len(pair) == 2 for pair in rows)
                            and all(abs(v) <= slots for pair in rows for v in pair)
                            and not any(missed) and F(slots, gain) == F(9, 8*2**j),
                            "old two-sided readings")
                    count += 2*len(rows)
                    data = at((0, 0, 0, 0))
                    require(data[0] == data[5] == data[10] == data[15] and
                            data[64] == data[65], "frame or meter")
                    factors.append(F(data[0]**2, m*m))
                    raw.append(F(data[64], m))
                    direct.append(F(data[0]*data[65], m*m))
                f0, f1 = factors
                mean = (f0+f1)/2
                credit = mean**2/(f0*f1)  # exp(4 I)
                scalar = (raw[0]*raw[1])**2
                billed = (direct[0]*direct[1]/mean)**2
                b = (1+t)/8 if varying else F(1, 8)
                target = 1/(1-b*b)
                require(scalar/credit == billed and
                        all(abs(x-y)*m < 64 for x, y in
                            ((credit, target), (scalar, target), (billed, 1))),
                        "determinant or sign of volume credit")
                profiles.append(credit)
            require((profiles[0] < profiles[1]) == varying
                    and (profiles[0] == profiles[1]) != varying,
                    "constant and varying discrepancies merged")
    for knots in ((), (F(0),)):
        old_knot_centres(knots, 13, (-1, 0, 1))
    print(f"registered comparisons | {count} signed outcomes at n=64,256,1024"
          " | 888 signed outcomes at old knots, two meters")


def mixed_volume():
    """Rational check of log identities by exponentiation.
    A group of n sites contributes exp(2*n*I) = mean(f)**n/prod(f)."""
    from math import prod
    cases = 0
    for size in range(2, 7):
        for values in product((F(3, 4), F(1), F(3, 2)), repeat=size):
            m = sum(values)/size
            measured = m**size/prod(values)
            require((measured == 1) == (min(values) == max(values)) and measured >= 1,
                    "lost dispersion")
            for cut in range(1, size):
                a, b = values[:cut], values[cut:]
                u, v = sum(a)/len(a), sum(b)/len(b)
                first = m**size/(u**len(a)*v**len(b))
                inner = u**len(a)/prod(a) * (v**len(b)/prod(b))
                scaled = [F(9, 7)*x for x in values]
                require(first*inner == measured ==
                        (sum(scaled)/size)**size/prod(scaled), "charged twice")
                cases += 1
    print(f"volume credit | {cases} cuts and common frame changes")


def both_readers():
    """A single threshold query, calibrated by one of the two finite values.
    Count threshold outcomes and compare with the actual squared distance."""
    from math import gcd

    def compare(x, y):
        w = 1+x*x
        ratio = (y-x)**2/w
        # Midpoint choice v=(2k+1)/(2d). Test all k and both signs
        # of the threshold x +/- sqrt(v*w), before doing any averaging.
        d = ratio.denominator
        hits = 0
        for k in range(d):
            square = F(2*k+1, 2*d)*w
            for side in (-1, 1):
                if side > 0:
                    other = y > x and (y-x)**2 > square
                else:
                    other = y >= x or (y-x)**2 < square
                hits += int(other != (side < 0))
        return w*F(hits, 2*d)

    values = sorted({F(i, j) for i in range(-5, 6) for j in range(1, 4)
                     if gcd(i, j) == 1})
    for x, y in product(values, repeat=2):
        d = (x-y)**2
        a, b = compare(x, y), compare(y, x)
        require(2*a == min(1+x*x, d) and 2*b == min(1+y*y, d)
                and d <= 4*(a+b), "two orders of the experiment")
    for j in range(1, 33):
        # Old aperture of volume h, new sub-aperture h/4, heights 2**j
        # and 2**(j+1). The unweighted test misses these eventually.
        h, v = F(1, 4**j), 2**j
        sample = [(h/4, v, 2*v), (3*h/4, v, 0), (1-h, 0, 0)]
        def paid(trials):
            m = sum(p*(1+x*x) for p, x, _ in trials)
            return sum(p*min(1+x*x, (x-y)**2) for p, x, y in trials)/(2*m)
        require(paid(sample) == F(1, 4) and
                paid([(p, y, x) for p, x, y in sample]) == (1+3*h)/16
                and sum(p*(x-y)**2 for p, x, y in sample) == 1, "rare mass")
        # New disjoint shells leave every old value alone. Asking
        # only from the old side hides the growing total squared norm.
        old = j
        new = 2*j
        volume = sum(F(1, 4**s) for s in range(old+1, new+1))
        # f_j has unit squared mass on each of its j occupied shells.
        unoccupied = 1-volume-sum(F(1, 4**s) for s in range(1, old+1))
        shells = [(unoccupied, 0, 0)]
        shells.extend((F(1, 4**s), 2**s if s <= old else 0, 2**s)
                      for s in range(1, new+1))
        require(paid(shells) == volume/(2*(1+old)) and
                paid([(p, y, x) for p, x, y in shells]) == F(new-old, 2*(1+new)),
                "one-sided loss")
    print(f"blind threshold | {len(values)**2} ordered pairs | 32 rare and 32 growing cases")


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["--registered"]:
        registered_meters()
        raise SystemExit(0)
    if sys.argv[1:]:
        raise SystemExit("check_scene_clock.py [--registered]")
    windows()
    settlement()
    equality()
    origin_receipts()
    stopped()
    first_branch()
    suffixes()
    causal_packets()
    schedule_audit()
    past_clock()
    phase_receipts()
    retained_stock()
    indispensable_last_letters()
    late_message_capacity()
    cut_accounts()
    financing_profiles()
    equality_probe()
    earlier_receipts()
    displaced_readers()
    settlement_areas()
    direct_settlements()
    restricted_windows()
    necessary_carry()
    one_initial_stock()
    automatic_invoices()
    passive_continuations()
    passive_weights()
    timing_origin()
    early_payments()
    priced_forecasts()
    forecast_addresses()
    three_prices()
    common_prefixes()
    freed_work()
    independent_forks()
    two_level_clock()
    nested_addresses()
    pending_packets()
    price_register()
    mixed_volume()
    both_readers()
    message_cost()
    crossed_tests()
    future_letters()
    trace_polarization()
    cell_switches()
    interaction_addresses()
    protected_returns()
    kept_spaces()
    two_contacts()
    majority_checks()
    hidden_levels()
    old_precision()
    late_word_rates()
    rechecks()
    stopped_trials()
    outside_reader()
    sampled_stops()
    signed_moments()
    paid_influence()
    charged_shortfall()
