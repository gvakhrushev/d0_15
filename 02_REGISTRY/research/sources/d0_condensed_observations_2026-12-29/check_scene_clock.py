#!/usr/bin/env python3
"""Exact tests of the scene clock and terminal receipts, PRICE_OF_ORDER_RU §§6к–6н."""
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


if __name__ == "__main__":
    windows()
    settlement()
    equality()
    origin_receipts()
    stopped()
    first_branch()
