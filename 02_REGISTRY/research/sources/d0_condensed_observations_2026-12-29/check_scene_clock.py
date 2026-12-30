#!/usr/bin/env python3
"""Exact tests of the scene clock and terminal receipts, PRICE_OF_ORDER_RU §§6к–6я."""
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


if __name__ == "__main__":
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
