"""Finite detection in the signed trials of D8 / REPEAT_ORIGIN §8.

No access to population probabilities in the readers. The exact-law helpers
below exercise the readers, they are not inputs. --field adds the §7 engine.
Python >= 3.9. All comparisons which decide a test use integers or Fractions.
"""
from argparse import ArgumentParser
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product
from math import isqrt
from pathlib import Path
import sys


def require(condition, problem):
    if not condition:
        raise ValueError(problem)


def contrast(first, second):
    """Twice H, represented by the four signed cells, even on a tie."""
    (a, b), (c, d) = first, second
    return ((a, b, 1), (c, d, 1), (a, d, -1), (c, b, -1))


def score4(four):
    """Four times the uncalibrated score on one retained place."""
    a, b, c, d = four
    return sum(i*j for x, y, i in contrast(a, b) for u, v, j in contrast(c, d)
               if x == u and y == v)


def widths(n, volume):
    """volume counts the interior nodes N_D. Both signs, all 74 coordinates."""
    root = isqrt(n)
    require(n >= 4 and root*root == n and n & (n-1) == 0 and volume > 0, "grid")
    length = 16 * n**12 * root
    threshold = F(73728 * volume, n**4 * root)
    weight = F(2*volume, n**4) * (26 + F(48, n))
    exposure_scale = 2*(length-1)*threshold*weight
    return length, threshold, weight, exposure_scale


def directed_rank(length, g, floor_price, factor, error=0):
    """Pick an interior (mark, place) from widths, coordinate and error only.

    The estimated absolute *scaled* response is compared to max(factor *
    floor_price, error). None means that no attainable response can exceed it.
    """
    require(all(type(v) is int and v > 0 for v in (length, g)) and length >= 2,
            "mark count or multiplicity")
    require(all(isinstance(v, (int, F)) for v in (floor_price, factor, error))
            and min(floor_price, factor) > 0 and error >= 0, "rational error bound")
    unit = factor * floor_price
    k = max(unit, error)*g // unit
    return None if k >= length*g else divmod(length*g-1-k, g)


def question_number(m):
    """Number of the triple to use at the m-th available test, starting at 1."""
    require(type(m) is int and m > 0, "test number")
    return (m & -m).bit_length()-1


def box_question(m):
    """Rational target point in the open unit box, row and side. 1-based m."""
    require(type(m) is int and m > 0, "test number")
    q, r = divmod(m-1, 148)
    d = max(1, (q.bit_length()+3)//4)
    coords = []
    for nu in range(4):
        prefix = 0
        for a in range(d):
            prefix = 2*prefix + ((q >> (4*a+nu)) & 1)
        coords.append(F(2*prefix+1, 2**(d+1)))
    return tuple(coords), r//2, 2*(r % 2)-1


def risk_boundary(energy, risk_bits):
    require(type(risk_bits) is int and risk_bits >= 1, "risk bits")
    if energy < 1:
        return None
    m = int(energy).bit_length()-1
    return (1 << (m+1+risk_bits)) * (m+1) * (m+2)


class Directed:
    """One reference label and one test label obtained on two different levels."""
    def __init__(self):
        self.energy = 0
        self.total = defaultdict(int)

    def add(self, reference, test):
        self.energy += 2
        self.total[test] += 1
        self.total[reference] -= 1

    def alarm(self, risk_bits):
        boundary = risk_boundary(self.energy, risk_bits)
        return boundary is not None and sum(v*v for v in self.total.values()) > boundary


def slot_limits(level, budget, size):
    """Fixed caps for an optional iid draw from size tickets. size >= 2."""
    require(all(type(v) is int and v > 0 for v in (level, budget, size))
            and size > 1, "lottery sizes")
    bits = (size-1).bit_length()
    trials = level + (4*budget-1).bit_length()
    per_bit = 2*(level + (4*budget*trials*bits-1).bit_length())
    return bits, trials, per_bit


def ticket(size, limits, next_pair):
    """External preparation only. Fail closed (None) on depleted reserves."""
    bits, trials, per_bit = limits
    require(bits == (size-1).bit_length() and size > 1, "ticket width")
    for _ in range(trials):
        k = 0
        for _ in range(bits):
            for _ in range(per_bit):
                word = next_pair()
                require(word in ("AA", "AB", "BA", "BB"), "donor pair")
                if word in ("AB", "BA"):
                    k = 2*k + int(word == "BA")
                    break
            else:
                return None
        if k < size:
            return k
    return None


class Archive:
    """Choose old preparations from availability alone, never from the answers.

    Repeated identical access sets can be advanced as a single exact run for
    tests. Use repeat=1 to decide a request at a time. Only powers 12 and 24
    are used for the two calendars.
    """
    def __init__(self, start, power):
        require(type(start) is int and start >= 1 and power in (12, 24), "calendar")
        self.start = self.phase = start
        self.power = power
        self.mass = F(0)
        self.last = 0

    def assign(self, when, available, repeat=1):
        require(type(when) is int and self.last < when and type(repeat) is int and repeat > 0,
                "chronological requests")
        choices = sorted(set(available))
        require(all(type(j) is int and self.start <= j <= when for j in choices),
                "only available old levels")
        self.last = when+repeat-1
        # Return successive (tested level, run length); None marks an unused time.
        result = []
        for j in choices:
            if j < self.phase:
                continue
            den = 4**(self.power*j)
            while repeat and j >= self.phase:
                left = -((self.mass-1)*den // 1)
                take = min(left, repeat)
                require(take > 0, "strictly advancing phase")
                result.append((j, take))
                repeat -= take
                self.mass += F(take, den)
                if self.mass >= 1:
                    self.phase += 1
                    self.mass = F(0)
            if not repeat:
                break
        if repeat:
            result.append((None, repeat))
        return result


def archive_chunk(ordinal, risk_bits):
    """Position among assigned *pairs* at one tested level, counted from 0.

    Return the index, 4-pair block budget, risk exponent and offset in pairs.
    """
    require(type(ordinal) is int and ordinal >= 0 and type(risk_bits) is int
            and risk_bits >= 1, "chunk input")
    a = (ordinal//4+1).bit_length()-1
    width = 1 << a
    shift = ((a+1)*(a+2)-1).bit_length()
    return a, width, risk_bits+shift, ordinal-4*(width-1)


class Pooled:
    """Four fresh pairs per block. A record is (first label, second label)."""
    def __init__(self):
        self.energy = F(0)
        self.total = defaultdict(F)

    def add_archive_pair(self, scale1, first, scale2, second):
        """Consecutive anonymous pairs. Their tested levels may differ."""
        require(all(isinstance(v, (int, F)) and v > 0 for v in (scale1, scale2)),
                "positive rational scales")
        scale = min(scale1, scale2)
        self.energy += F(1, scale**2)
        for x, y, sign in contrast(first, second):
            self.total[x, y] += F(sign, 2*scale)

    def add(self, scale, four):
        require(isinstance(scale, (int, F)) and scale > 0, "positive rational scale")
        a, b, c, d = four
        self.energy += F(1, scale**2)
        for first, second in ((a, b), (c, d)):
            for x, y, s in contrast(first, second):
                self.total[x, y] += F(s, 4*scale)

    def alarm(self, risk_bits):
        """Anytime upper bound 2**(-risk_bits) under a clean null from start."""
        boundary = risk_boundary(self.energy, risk_bits)
        return boundary is not None and sum(v*v for v in self.total.values()) > boundary


def survives(score_sum4, k):
    """sum Z > k**(3/4)/2, no rounding, strict at every prefix."""
    return score_sum4 > 0 and score_sum4**4 > 16*k**3


def horizon(level, budget, risk_bits):
    require(all(isinstance(t, int) and t >= 1 for t in (level, budget, risk_bits)),
            "positive level, budget, risk bits")
    size = (level+1)*(level+2)*budget
    return (8*(risk_bits + (size-1).bit_length()))**2


def retained(level, budget, risk_bits, open_slot):
    """open_slot() draws a fresh random place, returns a fresh-pair callback
    for that place. Do not condition on a sensor label or supply a verdict.
    Returns (alarm, blocks used, slots opened). Each block costs four pairs.
    """
    if type(budget) is int and budget == 0:
        return False, 0, 0
    cap = horizon(level, budget, risk_bits)
    used = slots = 0
    while used + cap <= budget:
        draw = open_slot()
        slots += 1
        total = 0
        for k in range(1, cap+1):
            total += score4(draw() for _ in range(4))
            used += 1
            if not survives(total, k):
                break
        else:
            return True, used, slots
    return False, used, slots


# Exact independent checks. The tests below have access to the generating laws.
def law(U, V, pi, old, fraction):
    """With probability fraction, send c. Otherwise use the old bit law."""
    require(0 <= fraction <= 1 and min(pi) > 0 and sum(pi) == 1, "mixture")
    require(len(old) == 2 and min(old) >= 0 and sum(old) == 1, "old law")
    for channel in (U, V):
        require(len(channel) == 2 and len(channel[0]) == len(channel[1]), "channel shape")
        require(all(sum(row) == 1 and min(row) >= 0 for row in channel), "channel")
    result = defaultdict(F)
    for c, a in product(range(2), repeat=2):
        for x, u in enumerate(U[c]):
            for y, v in enumerate(V[c]):
                result[x, y] += pi[c]*old[a]*u*(fraction*v + (1-fraction)*V[a][y])
    return {xy: p for xy, p in result.items() if p}


def covariance(table):
    x, y = defaultdict(F), defaultdict(F)
    for (i, j), prob in table.items():
        x[i] += prob
        y[j] += prob
    return {(i, j): table.get((i, j), F(0))-x[i]*y[j] for i in x for j in y}


def block_law(table):
    result = defaultdict(F)
    for four in product(table, repeat=4):
        prob = F(1)
        for pair in four:
            prob *= table[pair]
        value = score4(four)
        require(-4 <= value <= 4, "score range")
        result[value] += prob
    require(sum(result.values()) == 1, "four pairs")
    return dict(result)


def survive_law(scores, limit):
    """Exact killed random walk with common integer denominators."""
    from math import lcm
    den = lcm(*(w.denominator for w in scores.values()))
    counts = {s: int(w*den) for s, w in scores.items()}
    states = {0: 1}
    result = []
    for k in range(1, limit+1):
        following = defaultdict(int)
        for s, ways in states.items():
            for z, count in counts.items():
                if survives(s+z, k):
                    following[s+z] += ways*count
        states = following
        result.append(F(sum(states.values()), den**k))
    return result


def test_sensors():
    U = ((F(1, 4), F(3, 4)), (F(2, 3), F(1, 3)))
    V = ((F(1, 2), F(1, 5), F(3, 10)), (F(1, 5), F(1, 5), F(3, 5)))
    pi = (F(3, 5), F(2, 5))
    same = law(U, V, pi, pi, F(1))
    ref = covariance(same)
    gap = sum(t*t for t in ref.values())
    require(gap > 0, "nondegenerate joint exposure")
    cases = 0
    for w in (F(0), F(1, 3), F(1)):
        old = (w, 1-w)
        null = law(U, V, pi, old, F(0))
        for gamma in (F(0), F(1, 100), F(1, 3), F(1, 2), F(1)):
            table = law(U, V, pi, old, gamma)
            cov = covariance(table)
            require(all(v == gamma*ref[cell] for cell, v in cov.items()), "direction")
            estimate = defaultdict(F)
            for p, q in product(table, repeat=2):
                for x, y, s in contrast(p, q):
                    estimate[x, y] += s*table[p]*table[q]/2
            require(dict(estimate) == cov, "unbiased tensor")
            dist = block_law(table)
            require(sum(s*p for s, p in dist.items()) == 4*gamma**2*gap, "quadratic score")
            chi = sum((table[t]-null[t])**2/null[t] for t in null)
            require(chi == gamma**2 * sum((same[t]-null[t])**2/null[t] for t in null),
                    "second moment of likelihood")
            cases += 1
    blind = (U[0], U[0])
    require(law(blind, V, pi, pi, 1) == law(blind, V, pi, pi, 0), "blind control")
    # No substitution: the second letter is fixed. A shared noise bit
    # fools the independence check even when each reader includes the true bit.
    shared = {((c, noise), (0, noise)): F(1, 4) for c, noise in product((0, 1), repeat=2)}
    require(any(covariance(shared).values()), "shared noise spoofs the null")
    require(all(score4((pair,)*4) == 0 for pair in same), "reusing the receipt is blind")
    print("pair laws, tensor and inner product:", cases, "contrast squared", gap)

    # Two label permutations cannot affect an inner product. If the convention
    # changes between releases, two equal positive signals can cancel in a pool.
    pure = ((F(1), F(0)), (F(0), F(1)))
    half = (F(1, 2), F(1, 2))
    fixed = law(pure, pure, half, half, 1)
    flip = law(pure, pure[::-1], half, half, 1)
    require(block_law(fixed) == block_law(flip), "permutation")
    require(all(covariance(fixed)[t] + covariance(flip)[t] == 0 for t in covariance(fixed)),
            "opposite sensor orientations")
    # Under the same pure sensors, fresh labels on a single null place
    # have a constant second coordinate and give zero score. In a pool of
    # places with two different old letters the full-support null can fluctuate.
    no = law(pure, pure, half, (1, 0), F(0))
    require(block_law(no) == {0: F(1)}, "no leak with one perfect constant reading")
    require(survive_law(block_law(fixed), 1) == [F(1, 4)], "first block")
    noisy = ((F(7, 8), F(1, 8)), (F(1, 8), F(7, 8)))
    paths = [survive_law(block_law(law(noisy, noisy, half, (1, 0), v)), 64) for v in (0, 1)]
    require(paths[0][0] > 0 and 0 < paths[0][-1] < paths[1][-1], "false alarms retained")
    require(all(0 <= b <= a <= 1 for path in paths for a, b in zip(path, path[1:])),
            "survival is decreasing")
    print("exact path sums, survival at 64 (rounded):", *(format(float(p[-1]), ".8g") for p in paths))


def test_addresses():
    # Construct both permuted tables and read only the selected first return.
    # Do not use the price or the proposed inequality in forming those returns.
    checks = 0
    for length, g in ((2, 1), (3, 3), (4, 2), (5, 4)):
        limit = length*g
        tariff = F(5, 7)
        for a, b in product(range(limit+1), repeat=2):
            prefix = (1,)*min(a, b) + (0,)*(limit-max(a, b))
            left = prefix + (int(a > b),)*abs(a-b)
            right = prefix + (int(b > a),)*abs(a-b)
            require(sum(left) == a and sum(right) == b, "both original counts")
            for factor in (F(1), F(1, 16)):
                unit = factor*tariff
                for w in range(2*limit+2):
                    bound = F(w, 2*g)*unit
                    address = directed_rank(length, g, tariff, factor, bound)
                    change = False
                    if address is not None:
                        u, r = address
                        require(0 <= u < length-1 and 0 <= r < g, "interior slot")
                        rank = u*g+r
                        change = left[rank] != right[rank]
                    require(change == (unit*abs(a-b) > g*max(unit, bound)), "threshold")
                    checks += 1
    # A reversal of two interior slots can protect the selected one with
    # the same number of mismatches and the same assignment rule for b.
    slots = [0]*5 + [1]*3
    u, r = directed_rank(4, 2, 1, 1)
    require((u, r) == (2, 1) and slots[2*u+r], "positive witness")
    slots[0], slots[2*u+r] = slots[2*u+r], slots[0]
    require(not slots[2*u+r] and sum(slots) > 2, "rank blind after swap")
    frequency = defaultdict(int)
    for m in range(1, 4097):
        frequency[question_number(m)] += 1
    require(all(frequency[v] == 2**(11-v) for v in range(12)), "positive frequency")
    box = set()
    for m in range(1, 149):
        coords, row, side = box_question(m)
        require(all(0 < t < 1 for t in coords), "interior point")
        box.add((row, side))
    require(box == set(product(range(74), (-1, 1))), "every signed row")
    for level in range(4):
        size = 16**level
        for base in (1, 17):
            box = set()
            for q in range(base*size, (base+1)*size):
                coords, row, side = box_question(148*q+148)
                require((row, side) == (73, 1), "same sign in every cube")
                indices = [t*(2**level) for t in coords]
                require(all(0 < v < 2**level and v.denominator > 1 for v in indices),
                        "strictly inside dyadic cube")
                box.add(tuple(int(v) for v in indices))
            require(len(box) == size, "exact cube coverage")
    print("box schedule: 148 signed rows, 1, 16, 256 and 4096 cubes per row")
    x, y = Directed(), Directed()
    for m in range(1, 1 << 14):
        x.add("a", "b" if question_number(m) == 1 else "a")
        y.add("a", "b" if m == 1 else "a")
    require(x.alarm(1) and not y.alarm(1), "persistent vs finite prefix")
    print("rank comparisons, strict cut, swapped address and noisy reader:", checks)

    # Non-power of two, repeated rejection, bias in the donor frequencies,
    # and hard exhaustion. Sum the full law of two capped two-bit attempts.
    weights = {"AA": F(4, 9), "AB": F(2, 9), "BA": F(2, 9), "BB": F(1, 9)}
    hist = defaultdict(F)
    for words in product(weights, repeat=4):
        p = F(1)
        for word in words:
            p *= weights[word]
        hist[ticket(3, (2, 2, 1), iter(words).__next__)] += p
    require(sum(hist.values()) == 1 and 0 < hist[0] == hist[1] == hist[2]
            and hist[None] > 0, "uniform tickets with retained refusal")
    for size in (2, 3, 16, 17, 1 << 157, (1 << 157) + 1):
        j, b = 5, 200
        bits, attempts, per_bit = slot_limits(j, b, size)
        require(2**(bits-1) < size <= 2**bits and 4*b*2**j <= 2**attempts
                and 4*b*bits*attempts*2**j <= 2**(per_bit//2), "summable caps")
    print("three equiprobable ticket masses and refusal:", *(hist[v] for v in (0, 1, 2, None)))


def test_streams():
    unit = ((0, 0), (1, 1), (0, 0), (1, 1))
    zero = ((0, 0),)*4
    require(score4(unit) == 4 and score4(zero) == 0, "reader signs")
    require(not survives(16, 16) and survives(17, 16), "strict boundary")
    p, q, r = Pooled(), Pooled(), Pooled()
    for k in range(4096):
        p.add(F(1), unit)
        q.add(F(1), zero)
        r.add(F(1), unit if k % 2 else tuple((x, 1-y) for x, y in unit))
    require(p.alarm(1) and not q.alarm(1) and not r.alarm(1), "pooled controls")
    large = 1 << 18
    cap = horizon(1, large, 1)
    require(cap < large-1, "test can start")
    def stream(events):
        def begin():
            data = next(events)
            return lambda: next(data)
        return begin
    def repeat(block):
        return iter(block*cap)
    events = iter((repeat(zero), repeat(unit)))
    require(retained(1, large, 1, stream(events)) == (True, cap+1, 2), "eliminate and detect")
    require(retained(1, 1, 1, stream(iter(()))) == (False, 0, 0), "hard budget")
    count = 1 << 15
    cap = horizon(1, count, 1)
    require(1 < cap <= count, "nontrivial cap")
    cost = count-cap+1
    require(retained(1, count, 1, stream(iter(iter(zero) for _ in range(cost)))) ==
            (False, cost, cost), "no partial column")
    print("retained-slot hard cap, blocks on an all-null stream:", cap, cost)


def test_archive():
    for power in (12, 24):
        a = Archive(3, power)
        hits = 4**(3*power)
        more = 4**(4*power)
        require(a.assign(3, [], 2) == [(None, 2)], "no hidden service")
        require(a.assign(5, {3, 4}, hits-1) == [(3, hits-1)] and a.phase == 3,
                "do not round up")
        require(a.assign(a.last+1, {3, 4}, more+2) == [(3, 1), (4, more), (None, 1)]
                and a.phase == 5, "two phase boundaries at the physical scales")
        require(a.assign(a.last+1, {3}, 10**40) == [(None, 10**40)], "stale archive")
        # The only stale level is ignored. The rest of the exposure is at
        # the newest levels, bounded by a strict geometric sum.
        b = Archive(3, power)
        b.assign(3, {3}, hits)
        for t in range(40):
            now = b.last+1
            # Use moderate levels above the phase for this exact check.
            require(b.assign(now, {3, 4+t}) == [(4+t, 1)], "past the common prefix")
        require(b.phase == 4 and 0 < b.mass < F(2, more), "summable tail")
        # Assignment with sparse availability, compared to a literal update.
        c = Archive(1, power)
        d = Archive(1, power)
        c.assign(2, {1}, 4**power-3)
        d.assign(2, {1}, 4**power-3)
        batch = c.assign(c.last+1, {1, 2, 3}, 12)
        direct = [d.assign(d.last+1, {1, 2, 3})[0][0] for _ in range(12)]
        require(direct == [x for x, count in batch for _ in range(count)] and
                (c.mass, c.phase, c.last) == (d.mass, d.phase, d.last), "calendar compression")
    for idx in range(16):
        size = 2**idx
        for offset in (0, 1, 4*size-1):
            a, budget, bits, slot = archive_chunk(4*(size-1)+offset, 3)
            require((a, budget, slot) == (idx, size, offset), "interleaved chunks")
            require(2**(bits-3) >= (a+1)*(a+2), "summable false alarm shares")
        for blocks in (2*size-1, 4*size-2):
            require(4*size > blocks and 2*size-1 <= blocks < 4*size-1, "last whole chunk")

    # Different old-letter mixtures and exposures, common control marginal.
    U = ((F(1, 4), F(3, 4)), (F(2, 3), F(1, 3)))
    V = ((F(7, 8), F(1, 8)), (F(1, 8), F(7, 8)))
    pi = (F(3, 5), F(2, 5))
    target = covariance(law(U, V, pi, pi, F(1)))
    for u, v in product((F(0), F(1, 17), F(1)), repeat=2):
        first = law(U, V, pi, (1, 0), u)
        second = law(U, V, pi, (0, 1), v)
        avg = defaultdict(F)
        for p, q in product(first, second):
            reader = Pooled()
            reader.add_archive_pair(F(10, 3), p, F(3, 2), q)
            require(reader.energy == F(4, 9), "mixed exposure energy")
            for pos, value in reader.total.items():
                avg[pos] += first[p]*second[q]*value
        require(all(avg[pos] == (u+v)*t/3 for pos, t in target.items()),
                "two different levels in one contrast")
    print("archive: both exponents, stale level, 16 chunk sizes, 9 mixed-level laws")


def test_counts():
    # Exhaust all settings on a small signed table. Realize two versions,
    # paired signs and one last mark (the same list is duplicated over m).
    N = 4
    tables = list(product((0, 1), repeat=N))
    best = {}
    cut_errors = set()
    for first, second in product(tables, repeat=2):
        key = (sum(first), sum(second))
        inside = sum(x-y for x, y in zip(first[:-1], second[:-1]))
        err = inside - (key[0]-key[1])
        require(abs(err) <= 1, "unseen mark changes the sum by at most its size")
        cut_errors.add(err)
        for early in product((0, 1), repeat=N-1):
            bad = sum(early[k] != row[k] for k in range(N-1) for row in (first, second))
            best[key] = min(bad, best.get(key, 2*N))
            require(abs(key[0]-key[1]) <= 1+bad, "one bad signed delivery")
    for key, val in best.items():
        require(val == max(abs(key[0]-key[1])-1, 0), "sharp row matching")
    require(cut_errors == {-1, 0, 1}, "both extremal truncation errors occur")
    require(len(best) == 25, "every pair of totals")
    # Preserve the actual row-66 density and labels from §7.7ж.5.
    for j in range(3, 25):
        n = 4**j
        length, threshold, weight, scale = widths(n, (n//16)**4)
        require(threshold == F(9, 8*isqrt(n)) and weight == F(52*n+96, 16**4*n),
                "all signs and all copies")
        require(F(1, 40) < scale/n**12 < F(1, 30), "gain scaling")
        leak = (F(3, 16)-threshold)/(2*(length-1)*threshold)
        require(0 < F(1, 192) - n**12*leak < F(1, 32*isqrt(n)), "row 66")
    print("25 paired minima; scales and the affine limit 1/192 on levels 3..24")


def lapse_plateau(n, i, j, height):
    """Read PR #461 at a node in the quadratic part of a compact lapse.
    Q_ij = Q_ji = height. H = Q - tr(Q)I/2. Locations are in half steps.
    """
    m = n**6
    H = [[height*(int((a, b) in ((i, j), (j, i))) - F(i == j and a == b, 2))
          for b in range(3)] for a in range(3)]

    @lru_cache(None)
    def read(point):
        x = [F(v, 2*n) for v in point[1:]]
        grad = [sum(a*b for a, b in zip(row, x)) for row in H]
        lapse = 1 + sum(a*b for a, b in zip(grad, x))/2
        values = [0]*74
        for k in (5, 10, 15, 64, 65):
            values[k] = m
        values[0] = m*lapse
        for offset in (16, 40):
            values[offset:offset+3] = [m*b/n for b in grad]
        require(all(v.denominator == 1 for v in values), "dyadic representation")
        return tuple(int(v) for v in values)

    return read


def field():
    path = Path(__file__).resolve().parents[4]/"d0_gr_2026-11-18"/"followups"/"2026-12-18"
    sys.path.insert(0, str(path))
    import check_gr_execution as owner

    require(Path(owner.__file__).resolve() == path/"check_gr_execution.py", "wrong source")
    markers = owner.late_marker_table()
    cases = [(0, 0, F(0))] + [(i, j, F(1, 8)) for i, j in combinations_with_replacement(range(3), 2)]
    for n in (64, 256, 1024, 4096):
        vol = (n//16)**4
        length, threshold, weight, scale = widths(n, vol)
        width = n**12 * isqrt(n)
        # The common q D2 cancels between the count and the gain.
        denominator = 32*(2*width)**4 // n**8
        last = 576*length**3*vol
        require(F(16*last, denominator) == threshold, "physical gain")
        peak_node = peak_link = F(0)
        misses = 0
        for i, j, height in cases:
            read = lapse_plateau(n, i, j, height)
            raw = owner.issued_differences(n, read, markers, widths=(n**6, width))
            wanted = {4*(1+i)+1+j, 4*(1+j)+1+i} if height else set()
            require(len(raw) == 74 and all(len(p) == 2 for p in raw), "74 x 2")
            actual = set()
            total = signal = lost = F(0)
            for k, pair in enumerate(raw):
                node = not (16 <= k < 64)
                factor = F(1) if node else F(1, n)
                target = height if k in wanted else 0
                for sign, z in zip((-1, 1), pair):
                    require(z % 16 == 0, "multiplicity")
                    # Engine records the signed change of the action, before
                    # reversing sign to read the full paid bill.
                    response = F(-sign*z, denominator)
                    err = abs(response-target)
                    if node:
                        peak_node = max(peak_node, err)
                    else:
                        peak_link = max(peak_link, err)
                    # Reinsert D2 and work on one polarity, per common copy q.
                    g = 3432*last//2
                    suffix, rem = divmod(3432*abs(z), 32)
                    require(rem == 0 and suffix <= length*g, "real suffix")
                    for bound in (0, F(1, n), F(1, 32), F(1, 8)):
                        place = directed_rank(length, g, threshold, factor, bound)
                        require(place is not None, "available signed slot")
                        mark, rank = place
                        bit = mark*g+rank >= length*g-suffix
                        require(bit == (factor*abs(response) > max(bound, factor*threshold)),
                                "one first receipt on the physical counts")
                        if bound == F(1, n):
                            require(factor*err <= bound and (not bit or target > 0),
                                    "pointwise bound on these quadratic controls")
                        if suffix < length*g:
                            require(mark*g+rank > 0, "slot can be exchanged with the first")
                    excess = max(0, abs(z)//16-last)
                    if excess:
                        actual.add((k, sign))
                    gamma = F(excess, 2*(length-1)*last)
                    require(0 <= gamma <= F(1, 2), "unavoidable mass")
                    total += factor*abs(response)
                    signal += factor*gamma
                    lost += factor*min(threshold, abs(response))
            # Local contribution. This is not a quadrature over the whole box.
            require(total-lost == scale*signal/weight, "calibrated exposure, both signs")
            require(actual == (set(product(wanted, (-1, 1))) if threshold < height else set()),
                    "six independent spatial directions")
            misses += len(actual)
        require(peak_node < F(1, n*n) and peak_link < F(1, n), "normalization or sign")
        print("lapse n, signed rows, excesses, max node/link errors:", n, 148*len(cases),
              misses, format(float(peak_node), ".6g"), format(float(peak_link), ".6g"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--field", action="store_true", help="use original 74-coordinate owner")
    args = parser.parse_args()
    test_sensors()
    test_addresses()
    test_streams()
    test_archive()
    test_counts()
    if args.field:
        field()
