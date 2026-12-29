#!/usr/bin/env python3
"""Exact checks for the settlement and commitment arguments. No sampling."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations_with_replacement, product

from check_observations import interval
from check_precision_cost import G, ONE, P, ZERO, length, prefix, require, scale, total, words
from check_scale_memory import fib


def seats(t):
    return fib(t+1) if t >= 0 else 0


def threshold():
    trials = 0
    for b, c, gross in product(range(8), range(8), range(14)):
        for credit in range(-10, 11):
            quoted = b+gross-credit
            t = gross+c+2
            ok = seats(t-1-quoted) < 2 <= seats(t-quoted)
            require(ok == (credit == b-c), "missing or spurious credit")
            trials += 1
    for b, mid, c in product(range(8), repeat=3):
        require((b-mid)+(mid-c) == b-c, "a change of cut")
    # Fixed deadline for a fresh bit. Two occupied ticks move across it.
    require(seats(2) == 2 and seats(0) == 1, "late savings cannot be borrowed")
    # A -> ABA. The new critical clock differs for three old tasks.
    i, k = "A", "ABA"
    gross = 2*length(k)-length(i)
    for h, price in ((1, 6), (2, 4), (4, 3)):
        b = length(prefix(k, h))
        require(seats(gross+1-gross) < 2 <= seats(gross+2-gross), "bit after both lines")
        require(gross+2-(b+2) == price, "measured difference")
    return trials


def recovery(limit=11):
    trials = 0
    delta = G(F(1, 6))
    require(scale(4) < delta < scale(3) < delta+delta < scale(2), "closed cubes")
    for j in range(limit+1):
        for actions in product((0, 1), repeat=j):
            active = sum(actions)
            loss = j-active
            for spare in range(j+2):
                # Worst distinguishable separation at the crucial digit.
                gap = scale(2+loss-spare)
                require((gap > delta+delta) == (spare >= loss), "admitted gain")
                if spare >= loss:
                    held = 0
                    for n in range(j+1):
                        require(n <= held+spare, "viable at every earlier prefix")
                        if n < j:
                            held += actions[n]
                    require(active+loss == j, "recover exactly the lost gain")
                    if not spare:
                        require(all(actions), "one completed test forces every hold")
                trials += 1
    return trials


def slots(t):
    """t is the total budget after the two copies of the content."""
    return sum(seats(t-4-2*j) for j in range((t-2)//2))


def clocks(limit=100):
    for r in range(1, limit+1):
        size = seats(r)
        require(slots(r+3) == size-int(r % 2 == 0), "endpoint deficit")
        require(slots(r+2) < size <= slots(r+4), "minimum budget")
        require(seats(r+4-4) == size, "one extra tick allows immediate opening")
        if r >= 3 and r % 2:
            opened, waited = seats(r-1), slots(r+1)
            require(opened > waited == seats(r-2), "strict split")
            require(max(opened, waited) < size, "no early input")
            # All deterministic commands based only on the first letter.
            legal = set()
            for a, b in product((0, 1), repeat=2):
                to_open = a*seats(r-1)+b*seats(r-2)
                if to_open <= opened and size-to_open <= waited:
                    legal.add((a, b))
            require(legal == {(1, 0)}, "action forced by an independent later comparison")
    return limit


def release(y):
    """One early letter per choice. The last empty input opens."""
    j = 0
    while j < len(y) and y[j] == "B":
        j += 1
    return j, y[j+1:]


def recover(j, w, m):
    return "B"*j + ("" if j == m else "A"+w)


def exercise(limit=17):
    trials = 0
    for r in range(1, limit+1, 2):
        m = (r-1)//2
        labels = words(r-1)
        require(len(labels) == seats(r), "capacity of the second task")
        used = defaultdict(set)
        full, actual, nominal = ZERO, ZERO, ZERO
        for y in labels:
            j, w = release(y)
            require(recover(j, w, m) == y, "late recovery of the early input")
            require(j <= m and w not in used[j], "one observable address")
            used[j].add(w)
            d = 2*j+1+length(w)
            require(d <= r, "joint clock")
            require(d-length(y) == int(j == m), "price at the boundary")
            cost = 2*j+4+length(w)
            full += scale(length(y))
            actual += scale(length(y))*G(cost-length(y))
            nominal += scale(d)
            for vlen in (6, 7):
                gross = 2*(j+2+vlen)
                b, c = vlen+length(y), length(w)
                require(gross+c <= 2*vlen+r+3, "two readers and suffix")
                require(gross+c-b == vlen+3+int(j == m), "exact combined bill")
                require(gross-vlen == 2*j+4+vlen, "content only")
            trials += 1
        require(full == ONE and nominal == ONE-scale(r+1), "Kraft boundary")
        require(actual == G(3)+scale(r-1), "mean over the complete old code")
        require(set(used) == set(range(m+1)), "all opening times needed")
        for j, suffixes in used.items():
            q = r-1-2*j
            require(suffixes == words(q-1), "attained conditional suffix set")
            require(len(suffixes) == seats(q), "forced split at each time")
            require(total(scale(length(w)) for w in suffixes) == ONE, "suffix code")
        if m:
            u, v = next(y for y in labels if y[0] == "A"), next(y for y in labels if y[0] == "B")
            exchange = {u: v, v: u}
            moved = {y: release(exchange.get(y, y)) for y in labels}
            require(len(set(moved.values())) == len(labels), "permutation with look-ahead")
            require(moved[u][0] != release(u)[0], "first command differs")
    return trials


def census():
    trials = 0
    for h in (6, 7):
        for n in (h+1, h+4, h+6):
            original = Counter(prefix(a, h) for a in words(n-1))
            require(set(original) == words(h), "complete test of the old profile")
            for v, count in original.items():
                require(count == seats(n-length(v)), "old profile multiplicity")
            for r in (1, 3, 7, 11):
                jobs = words(r-1)
                counts = Counter((v, release(y)[0]) for v, num in original.items()
                                 for _ in range(num) for y in jobs)
                require(sum(counts.values()) == seats(n)*seats(r), "one sweep")
                for (v, j), count in counts.items():
                    require(count == seats(n-length(v))*seats(r-1-2*j), "joint law")
                    trials += 1
                if r >= 3:
                    # No additional distinct answer is attained by duplication.
                    a = sum(count for (v, j), count in counts.items() if j == 0)
                    t = sum(counts.values())
                    require((a+t)*t > a*(2*t), "duplicates bias actual frequency")
    # Exact convergence controls. The normalized Fibonacci difference
    # f(k-1)-p f(k) alternates and decreases geometrically.
    for k in range(1, 97):
        require(G(fib(k-1))-P*G(fib(k)) == G((-1)**k)*scale(k), "finite ratio")
    return trials


@lru_cache(maxsize=None)
def linear_stage(n, minimum=2):
    """Certified separation after n-1 shifts, with error 1/6 on each port."""
    require(n >= 1, "a nonempty cut")
    u = G(F(1, n))
    for steps in (2, 4, 8, 16, 32, 64, 128):
        if steps < minimum:
            continue
        partial = total(G(F(1, n+2*j))*scale(2*j) for j in range(1, steps+1))
        rest = G(F(1, n+2*steps+2))*scale(2*steps+1)
        lo, hi = u-partial-rest, u-partial
        a = 0
        while scale(a) >= G(3)*hi:
            a += 1
        if scale(a) < G(3)*lo:
            require(lo <= hi <= u and scale(a) < G(3)*lo, "both ports separate")
            if a:
                require(G(3)*hi <= scale(a-1), "previous gain still ambiguous")
            return a, lo, hi
    raise ArithmeticError(("gap enclosure undecided", n))


def linear_clock():
    """One fresh linear reader on the actual suffix, for every admission decision."""
    jumps, previous = [], 0
    for n in range(1, 376):
        a, lo, hi = linear_stage(n)
        require(0 <= a-previous <= 1, "gain ladder")
        if a > previous:
            jumps.append(n)
        previous = a
        # When n is the penultimate test, prepay the terminal level.
        for target in {a, linear_stage(n+1)[0]}:
            unit = G(F(1, n))
            zero_ceiling = scale(-target)*(unit-lo)+G(F(1, 6))
            one_floor = scale(-target)*unit-G(F(1, 6))
            require(zero_ceiling < one_floor, "open interval for the comparator")
            require(scale(-target)*unit < G(3), "bounded leading coefficient")
    require(jumps == [3, 4, 5, 8, 11, 17, 25, 38, 59, 92, 146, 234, 375], "jump positions")
    # Uniform bound for a >= 12. Check endpoints preceding the analytic tail.
    phi = ONE+P
    require(G(3)*scale(10) < G(F(1, 40)), "Lucas remainder")
    require(G(F(523, 100)) < G(2)*phi*phi < G(F(21, 4)), "first moment")
    require(G(4)*(ONE+P+P)*phi*phi < G(24), "second moment")
    require(F(523, 100)*(1-F(6, 374))-F(24, 374) > 5+F(1, 40), "strict lower end")
    lucas = [2, 1]
    for k in range(2, 52):
        lucas.append(sum(lucas[-2:]))
        require(G(lucas[k]) == scale(-k)+G((-1)**k)*scale(k), "Lucas rounding")
        if k >= 10:
            first = 3*lucas[k]+6
            require(linear_stage(first-1)[0] == k+2 and linear_stage(first)[0] == k+3,
                    "integer crossing")
    return jumps


def linear_recovery():
    cases = 0
    for h in (8, 9, 11, 17, 24, 25, 37, 38, 374, 375):
        budget = linear_stage(h)[0]
        for end in (0, 1):
            m = h-end
            a, lo, hi = linear_stage(m)
            for misses in range(6):
                for free in range(3):
                    saved = budget-a
                    extra = budget+free-misses
                    if misses <= saved+free:
                        require(scale(extra) < G(3)*lo, "last comparison possible")
                    else:
                        require(G(3)*hi <= scale(extra), "same two reports possible")
                    cases += 1
    return cases


def linear_row(r, h, y, v, w, j, cost):
    """Compare both complete bills and tell the verdict from its provenance."""
    over = length(y)-r
    a = linear_stage(h)[0]
    scan = linear_stage(h-over)[0]
    jump = a-linear_stage(h-1)[0]
    stock = 2*(h+1)+r+3+a+2
    old = length(y+v)+scan
    gross = 2*(j+2+length(v))+scan
    credit = old-length(w)
    due = cost+scan
    last = int(2*j > r)
    long_row = length(y+v)-r-h
    require(gross-credit == due-old == length(v)+3+last, "one cancelled scan")
    reserve = stock-due
    require(reserve == 4+over*(1+jump)-2*long_row-last, "what remains")
    require(seats(reserve) >= 2, "verdict guaranteed")
    more = over and jump and not last
    require((seats(reserve) >= 4) == (not long_row or bool(more)), "source of verdict")
    if last:
        require(seats(reserve-jump) >= 2, "possible late paid recovery")
        if long_row:
            require(reserve == 2+jump, "one missed hold exactly at a crossing")
    if y == "B"*((r-1)//2)+"A":
        require(reserve == 4-2*long_row and due+1 == 4+2*length(v)+r+scan,
                "same two anchor rows")
        require(seats(stock-(old+h+4)) < 4, "cannot retain line after equalization")


def full_profile(r, h):
    """All old addresses, including unaligned holder changes."""
    require(h >= 2 and r > 0 and r % 2, "scope")
    d = (r-1)//2
    limit = r+3+2*(h+1)
    early = {y for y in words(r) if length(y) == r}
    require(len(early) == seats(r), "tight old rows")
    counts = Counter(release(y)[0] for y in early)
    require([counts[j] for j in range(d+1)] == [seats(r-1-2*j) for j in range(d+1)],
            "forced long split")
    charges, times, latest = set(), defaultdict(lambda: ZERO), 0
    mean, swapped, slack = ZERO, 0, 0
    old_short, tilted_short, tilted_total = ZERO, ZERO, ZERO
    outputs = set()
    old = words(r+h)
    for x in old:
        y = prefix(x, r)
        v = x[len(y):]
        j, w = release(y)
        q = max(0, r-2*j-1)
        require(w in words(q), "the cold reader can stop before the content")
        restored = "B"*j+("A"+w if 2*j < r else "")
        require(restored == y, "old prefix recovered without a flag")
        require(v in words(r+h-length(restored)), "content budget")
        require(restored+v == x, "all old commands")
        actual = "A"*j+"B"+w+v
        require(actual not in outputs, "different cold receipts")
        outputs.add(actual)
        cost = length(actual) + j+2+length(v)
        require(cost <= limit, "one common clock")
        linear_row(r, h, y, v, w, j, cost)
        direct = 4+2*length(v)+length(y)
        require(cost+1 == direct+int(j == d+1), "one tick pays for the final answer")
        # A second input of the same cost with the other first letter.
        last = "B" if length(x) == r+h+1 else ""
        first = "B" if x[0] == "A" else "A"
        other = first+"A"*(length(x)-length(first)-length(last))+last
        require(other in old and other != x and length(other) == length(x), "other old input")
        for partner in (x, other):
            reply = "B" if x != partner else "A"
            require(cost+length(reply) <= limit+2, "both verdicts fit")
            if direct == limit+1:
                require((direct+length(reply) <= limit+2) == (x == partner), "clock observed")
        surcharge = cost-length(x)-length(v)
        require(surcharge == 3+int(j == d+1), "surcharge on a common old cut")
        charges.add((length(y)-r, length(v)-h, surcharge))
        times[j] += scale(length(x))
        mean += G(cost-length(x))*scale(length(x))
        # Conditional old report weights cancel only when kept in both
        # experiments. Test the common normalizer on the entire old cut.
        short = length(x) == r+h
        room = limit+2-cost
        require((seats(room) >= 4) == short, "recover line and verdict")
        k = h+4
        neutral = length(x)+k
        require(cost <= neutral <= limit, "uniform extra price fits")
        require(2 <= seats(limit+2-neutral) < 4, "line identity lost")
        require(G(2)*scale(k+1) > scale(k), "no duplicate on a calibrated row")
        if short:
            old_short += scale(length(x))
            tilted_short += scale(cost)
        tilted_total += scale(cost)
        # A single final-time code B^j A on the cold line, or
        # a spare tick while keeping both temporal decision checks.
        swapped = max(swapped, 3+length(y)+2*length(v))
        slack = max(slack, 4+length(y)+2*length(v))
        latest = max(latest, cost)
    require(not any(w[:k] in outputs for w in outputs for k in range(len(w))),
            "self-delimiting second line")
    require(latest == limit, "clock attained")
    require(old_short*tilted_total < tilted_short, "old event tilted by future inspection")
    # Same early y, different end of the late cut.
    anchor = "B"*d+"A"
    long_word = anchor+"A"*(h-1)+"B"
    short_word = anchor+"A"*h
    require({long_word, short_word} <= old, "two old comparison rows")
    require(scale(h+3) > scale(h+4), "strict gain in short/long odds")
    require(swapped == limit and slack == limit+1, "two immediate-opening controls")
    require(total(G(j)*wt for j, wt in times.items()) == P*(ONE-scale(r+1)), "mean holds")
    alpha = G(fib(r))*scale(r+1)

    def expected(k):
        return G(k)+G(fib(k))*scale(k+1)

    require(mean == G(3)+(ONE-alpha)*expected(h)+alpha*expected(h-1)+scale(r+1),
            "mean full price")
    require(times[d+1] == scale(r+1), "B-only atom")
    require([times[j] for j in range(d+1)] == [scale(2*j+1) for j in range(d+1)],
            "finite timing law")
    require(total(times.values()) == ONE, "no missing old answers")
    require({(0, 1, 3), (0, 0, 3), (1, 0, 4), (1, -1, 4)} <= charges, "extreme rows")
    if r > 1:
        require((1, 0, 3) in charges and (1, -1, 3) in charges, "overshoot with a prior A")
    return len(old)


def common_clock():
    delta = G(F(1, 6))
    require(scale(5)*scale(-1) <= delta, "masking allowance for any old tail")
    # Every W5 prefix can be kept while the instrument is extended
    # to a word of cost m+1, for m >= 7.
    masks = 0
    for m in range(7, 16):
        for u in words(5):
            alt = u+"A"*(m-1-length(u))+"B"
            require(length(alt) == m+1 and alt in words(m), "long masked input")
            require(scale(length(u)-1) < delta, "same clean transcript")
            masks += 1
    runs = sum(full_profile(r, h) for r in (1, 3, 5, 7, 9) for h in (8, 9))
    return masks, runs


def public_verdict():
    # Exhaust prefix codes for the two possible replies up to cost six.
    addresses = {u for k in range(7) for u in words(k) if length(u) == k}
    possible = [(s, t) for s, t in product(addresses, repeat=2)
                if not s.startswith(t) and not t.startswith(s)]
    require(min(max(length(s), length(t)) for s, t in possible) == 2, "two replies")
    require(seats(3) == 3 and seats(4) == 5, "four-value frontier")
    # The two return alphabets have the same total weight at completion.
    for result in (("A", "B"), ("AA", "AB", "BA", "BB")):
        require(total(scale(length(w)) for w in result) == ONE, "full return tree")
    stocks = 0
    for best, tail, over, change in product(range(1, 15), range(1, 5), range(5), range(-4, 8)):
        limit = best+tail+change
        hit = best+over+tail <= limit and limit < best+1+tail
        require(hit == (over == change == 0), "joint reserve test")
        stocks += 1
    # A weak ordering can tie an adjacent price on one trial. Two
    # copies separate all distinct integers, and a longer block every
    # tested fraction. No sign restriction on true or asserted charges.
    tested = 0
    for d, num, den in product(range(-4, 6), range(-6, 7), range(1, 8)):
        price = F(num, den)
        n = den+1
        require((n*d-1 <= n*price <= n*d+1) == (price == d), "ordinal calibration")
        tested += 1
    return len(possible), stocks, tested


def hidden_totals():
    # Exact integer multiplicities. k = h+5-S ranges over the
    # admissible nonnegative exponents after multiplication by phi.
    phi = ONE+P
    trials = 0
    for n in range(1, 6):
        for indices in combinations_with_replacement(range(9), n):
            value = total(scale(-k) for k in indices)
            const = sum(fib(k-1) if k else 1 for k in indices)
            coef = sum(fib(k) for k in indices)
            require(value == G(const)+G(coef)*phi, "positive constant part")
            for m in range(1, 8):
                diff = value-G(m)*phi
                if n == m and all(k == 1 for k in indices):
                    require(diff == ZERO, "equal hidden completions")
                else:
                    # Nonzero integer norm in Q(phi), tested without rounding.
                    conjugate = G(diff.a-diff.b, -diff.b)
                    norm = diff*conjugate
                    require(norm.b == 0 and abs(norm.a) >= 1, "hidden obstruction")
                    require(max(diff, -diff)*(G(n)+G(m)*P) >= ONE, "separation")
                trials += 1
    require(scale(1)+scale(2) == ONE, "one extra available tick removes rigidity")
    for k in range(1, 40):
        require(G(fib(k))*phi-G(fib(k+1)) == G((-1)**(k+1))*scale(k),
                "nonuniform gap for growing multiplicities")
    return trials


def tight_recovery():
    """Tight extensions for each reached B, including the straddling B."""
    trials = 0
    delta = G(F(1, 6))
    for r in range(1, 16, 2):
        d = (r-1)//2
        for t in range(1, d+2):
            at_end = t == d+1
            y = "B"*(d+1) if at_end else "B"*d+"A"
            j, w = release(y)
            require(y.startswith("B"*t) and y in words(r) and not w, "same visible prefix")
            for h in (8, 9, 10):
                m = h-int(at_end)
                for u in words(5):
                    common = u+"A"*(m-1-length(u))
                    high, low = common+"B", common+"A"
                    require({high, low} <= words(m), "straddling and aligned lengths")
                    require({y+high, y+low} <= words(r+h), "one original cut")
                    require(scale(length(u)-1) < delta, "common waiting observations")
                    cost = 2*(j+2+length(high))
                    require(cost == r+3+2*(h+1), "paid recovery would break the deadline")
                    # Choose the infinite low continuation 001010..., not
                    # the zero extension of the finite short word.
                    gap = scale(m-1)*(ONE-P)
                    require(gap == scale(m+1), "late separation")
                    for missed in range(t+1):
                        for free in range(3):
                            final = gap*scale(missed-free-(m-1))
                            require((final > delta+delta) == (missed <= free), "free recovery")
                            trials += 1
    # Private knowledge of the whole word permits a targeted idle step.
    y = "BAAB"
    j, w = release(y)
    require(j == 1 and y in words(5) and length(y) == 6, "private alternative")
    for price in (7, 8):
        require(2*(j+2+price)+length(w)+1 <= 2*9+5+3, "one paid correction fits")
    return trials


def stored_prices(n, twice_error, gamma):
    """A persistent error at each idle, against an arbitrary release time."""
    k = n-1
    gap = scale(k)*gamma
    radius2, drift2, prices = ZERO, ZERO, []
    require(P*gamma <= G(F(1, 3)), "zero paid gains fail after one idle")
    for d in range(90):
        p = scale(d)
        gap_now = p*gap
        old = drift2
        drift2 = min(gap_now, radius2)
        if d:
            require(ZERO <= drift2-P*old <= twice_error, "opposite allowed displacements")
        require(gap_now-drift2 == max(ZERO, gap_now-radius2), "exact residual distance")
        require(radius2 == twice_error*(ONE-p)*scale(-2), "cumulative drift")
        if radius2 >= gap_now:
            require(p*(gap+twice_error*scale(-2)) <= twice_error*scale(-2),
                    "permanent loss at the boundary")
            return prices
        a = 0
        while radius2+G(F(1, 3))*scale(k+a) >= gap_now:
            a += 1
            require(a < 150, "undecided later resolution")
        if prices:
            require(a >= prices[-1]+1, "lost scale repaid")
        prices.append(a)
        for j in range(k+1):
            # gamma is the last (smallest) relative separation.
            require(radius2+G(F(1, 3))*scale(j+a) < p*scale(j)*gamma,
                    "all earlier decisions also correct")
        radius2 = P*radius2+twice_error
    raise ArithmeticError("no irreversible loss within the test range")


def retention():
    trials, shown = 0, []
    for n in range(7, 16):
        for exponent in range(9, 25):
            noise = scale(exponent)
            levels = stored_prices(n, noise, scale(2))
            # Both enclosures of the unknown infinite linear series must
            # give *exactly* the same prices to certify a particular row.
            _, lo, hi = linear_stage(n)
            near = stored_prices(n, noise, lo)
            far = stored_prices(n, noise, hi)
            if near != far:
                _, lo, hi = linear_stage(n, 24)
                near, far = stored_prices(n, noise, lo), stored_prices(n, noise, hi)
            require(near == far, "tight interval for the linear meter")
            if exponent == 13 and n in (8, 9, 10, 11):
                shown.append((n, levels, near))
            for plan in (levels, near):
                for rate in (0, 1):
                    for d, gain in enumerate(plan):
                        for left in (0, 1, 2, 5, 15):
                            control = left+n+1+gain
                            candidates = [(left-i)+rate*i+n+1+plan[d+i]
                                          for i in range(min(left, len(plan)-1-d)+1)]
                            require(min(candidates) == control, "attained remaining cost")
                            for i, bill in enumerate(candidates):
                                gross = left-i+rate*i
                                credit = control-(n+1+plan[d+i])
                                require(gross-credit == bill-control, "one actual old assignment")
                                require(credit == left+gain-plan[d+i], "only one credit")
                                quoted = control+gross-credit
                                require(seats(bill+2-quoted) >= 2 > seats(bill+1-quoted),
                                        "late verdict")
                                for s in (0, 1, 3):
                                    ready = plan[d+i] <= gain+(1-rate)*i+s
                                    require(ready == (bill <= control+s), "available stock")
                                trials += 1
    require([row[1] for row in shown] == [[0, 2, 4], [0, 2], [0, 3], [0]], "fixed preparation")
    require(shown[0][2] == [4], "first idle fatal for the linear meter")
    return shown, trials


def archive_moves():
    """Alter the future after nonzero actual archive coordinates, preserving all reductions."""
    def modes(n):
        return (n+2)**4

    stage = [2]
    for _ in range(13):
        stage.append((stage[-1]+2)**2+2)

    def lift(start, first, w):
        pos = start
        for j, a in enumerate(w, first):
            low, high = stage[j], stage[j+1]-1
            require(pos < modes(low) and low < high, "old position below every intervening modulus")
            require(modes(low)+modes(high) <= modes(high+1), "room above selected stage")
            moved = pos + (modes(high) if a == "B" else 0)
            require(moved < modes(high+1), "lift fits")
            require(moved % modes(high) == pos, "adjacent projection")
            require((moved < modes(high)) == (a == "A"), "same raw detector")
            pos = moved
        return pos

    def old_prefix(j, value):
        start = value
        seen = []
        for t in reversed(range(stage[j])):
            if t+1 in stage[1:j+1]:
                seen.append("A" if value < modes(t) else "B")
            value %= modes(t)
        return "".join(reversed(seen)), (start, value)

    trials = 0
    for j in range(3):
        first = [lift(x, 0, w) for x in (0, 1, 15) for w in product("AB", repeat=j)]
        first.append(modes(stage[j])-1)
        for z in first:
            y, pre = old_prefix(j, z)
            require(len(y) == j and pre[0] == z, "fixed real stage")
            for h in range(1, 10):
                rows = {lift(z, j, v): y+v for v in words(h)}
                require(len(rows) == fib(h+2), "distinct completions")
                require(all(prefix(w, length(y)+h) == w for w in rows.values()), "one cut")
                require(seats(h) < len(rows) == seats(h+1), "one terminal word slot per old answer")
                trials += len(rows)
    return trials


def passive_errors():
    """Sharp two-error mixture and finite controls. No statistical estimates."""
    trials = 0
    for a in range(6):
        for b in range(6-a):
            false_diff, false_same = F(a, 8), F(b, 8)
            q = false_diff+false_same
            for horizon in range(1, 15):
                # One setup choice. The two passive arms always give
                # opposite constant replies, the active arm is exact.
                for unequal in (0, 1):
                    says_diff = false_diff+(1-q)*unequal
                    wrong = 1-says_diff if unequal else says_diff
                    require(wrong == (false_same if unequal else false_diff), "global error")
                target = horizon*(1-q)
                for delay in range(horizon):
                    for removed in (0, q/2, q):
                        work = removed*delay+(1-removed)*horizon
                        require(work >= target, "whole interval, no repeated risk")
                        require((work == target) == (removed == q and (q == 0 or delay == 0)),
                                "sharp passive mixture")
                        trials += 1
            for eta in (F(1, 80), F(1, 40)):
                high = q+3*eta
                # On the competing tape as second input the same
                # approximant must cross both sides if these rows meet.
                lower, upper = high-false_same, false_diff
                require(lower-eta > upper+eta, "two profiles cannot share this approximant")
            # A random finite retained prefix. The bias is positive at
            # every depth, without a strictly positive uniform margin.
            for depth in range(1, 20):
                old = F(1, 2**depth)
                success = old+(1-old)/2
                require(F(1, 2) < success == F(1, 2)+F(1, 2**(depth+1)), "nonuniform alternative")
    return trials


@lru_cache(maxsize=None)
def comparison(u, v):
    """Return None for a strict refutation, else the sharp tolerance."""
    a, b = interval(u)
    c, d = interval(v)
    if b < c or d < a:
        return None
    return max(b-c, d-a)


def exact_price(limit=9):
    """Cheapest witnesses on actual equal-value pairs, both spellings."""
    cases = 0

    def best(x, y, h):
        # Extend each concrete tape beyond any improving solution.
        cap = 2*h+3
        require(length(x) >= cap and length(y) >= cap, "complete search window")
        left = [x[:k] for k in range(len(x)+1) if length(x[:k]) <= cap]
        right = [y[:k] for k in range(len(y)+1) if length(y[:k]) <= cap]
        answer = cap+1
        for u, v in product(left, right):
            work = length(u)+length(v)
            if work >= answer:
                continue
            gap = comparison(u, v)
            require(gap is not None, "equal endpoints may not be rejected")
            if gap <= scale(h):
                require(work >= 2*h, "width product")
                answer = work
        return answer

    for h in range(1, limit+1):
        for w in words(h):
            for letter in "AB":
                s = w+letter*(2*h+3)
                require(best(s, s, h) == 2*length(w), "matching reads")
                cases += 1
        for b in range(h+2):
            for w in words(b):
                if length(w) != b:
                    continue
                x = w+"A"+"B"*(2*h+3)
                y = w+"B"+"A"*(2*h+3)
                price = (2*length(prefix(w, h)) if h <= b
                         else 2*h+1 if h == b+1 else 2*h+3)
                require(best(x, y, h) == price, "two different spellings")
                cases += 1
    require(comparison("AB", "") == P and comparison("B", "") > P, "orientation")
    require(comparison("AB", "B") is not None and comparison("AA", "B") is None,
            "closed endpoint vs strict test")
    return cases


def feasible(deadlines, start_u="", start_v=""):
    """All causal sequential choices. Stop if either certificate suffices.
    A failed child suffices to refute a proposed next measurement.
    """
    paid = length(start_u)+length(start_v)

    @lru_cache(maxsize=None)
    def win(u, v):
        gap = comparison(u, v)
        if gap is None:
            return True
        for h, stock in deadlines:
            if gap > scale(h):
                break
        else:
            return True
        if length(u)+length(v)-paid+2 > stock:  # next letter may be B
            return False
        return ((win(u+"B", v) and win(u+"A", v)) or
                (win(u, v+"B") and win(u, v+"A")))

    return win(start_u, start_v)


def uniform_price(limit=9):
    checks = 0
    for h in range(1, limit+1):
        require(not feasible(((h, 2*h+2),)), "one stage too cheaply")
        require(feasible(((h, 2*h+3),)), "single sharp threshold")
        checks += 2
        if h > 1:
            require(not feasible(((h-1, 2*h+2), (h, 2*h+3))), "last surprise B")
            require(feasible(((h-1, 2*h+3), (h, 2*h+3))), "one joint late threshold")
            deadlines = tuple((j, 2*j+(3 if j == 1 else 4)) for j in range(1, h+1))
            require(feasible(deadlines), "one continuing protocol")
            checks += 3
    return checks


def residual_window(limit=5):
    """Use only the old comparison, starting at arbitrary paid prefixes."""
    cells = sorted(set().union(*(words(h) for h in range(limit+1))))
    hits = credits = gains = 0
    for u, v in product(cells, repeat=2):
        if comparison(u, v) is None:
            continue
        old = length(u)+length(v)
        # Include both endpoint parities. Check a common window before
        # and after each paid move. No information-specific rule in win().
        for h in (max(length(u), length(v))+4, max(length(u), length(v))+6):
            target = 2*h+4-old
            require(window(u, v, h, target) and not window(u, v, h, target-1),
                    "exact residual stock")
            hits += 1
            for a in "AB":
                for x, y in ((u+a, v), (u, v+a)):
                    if comparison(x, y) is None:
                        continue
                    if max(length(x), length(y))+4 <= h:
                        after = target-length(a)
                        require(window(x, y, h, after) and not window(x, y, h, after-1),
                                "reduction on the same three deadlines")
                        credits += 1
            # Dropping an old symbol enlarges the preparation again.
            if u:
                cost = target+length(u[-1])
                require(window(u[:-1], v, h, cost) and not window(u[:-1], v, h, cost-1),
                        "cost of losing a reading")
                gains += 1
    # Two adjacent levels can give the wrong debit for the same old state.
    u, v, h = "A", "B", 7
    b = 2*h+3-length(u)-length(v)
    require(feasible(((h-1, b-2), (h, b)), u, v) and not window(u, v, h, b),
            "third level needed on a touching pair")
    return hits, credits, gains


def window(u, v, h, stock):
    return feasible(tuple((h-i, stock-2*i) for i in (2, 1, 0)), u, v)


def continuation_law():
    """All read choices at every reachable state, both adversarial replies."""
    def can_follow(x, y, side):
        old = length(x)+length(y)
        gap = comparison(x, y)
        h = max(length(x), length(y))+6
        for a in "AB":
            i, j = (x+a, y) if side == 0 else (x, y+a)
            after = old+length(a)
            budget = tuple((k, 2*k+4-after) for k in range(1, h+1) if gap > scale(k))
            if budget[0][1] < 0 or not feasible(budget, i, j):
                return False
        return True

    def test(x, y, expect):
        for side in (0, 1):
            require(can_follow(x, y, side) == expect[side], ("next permitted line", x, y, side))
        m = max(length(x), length(y))
        require(not window(x, y, m+4, 2*(m+4)+3-length(x)-length(y)), "single wasted tick")

    leads = {"", "A", "B", "AA", "AB", "BA", "BB", "AAA", "AAB"}
    seen = {""}
    # Short or long, with literal histories. Also check closure after
    # every enabled move and the adversarial letter of either cost.
    todo = [""]
    while todo:
        w = todo.pop()
        test("", w, (True, length(w) <= 2))
        for a in "AB":
            pairs = [("", w+a)] if length(w) <= 2 else []
            if w:
                pairs.append((a, w))
            for u, v in pairs:
                if v.startswith(u):
                    tail = v[len(u):]
                    if tail not in seen:
                        seen.add(tail)
                        todo.append(tail)
                elif comparison(u, v) is not None:
                    l, r = sorted((u, v))
                    require(interval(l)[1] == interval(r)[0], "first touch")
                    require(abs(length(l)-length(r)) <= 2, "admitted touch")
    require(seen == leads, "all and only the reachable unmatched strings")
    for g in range(-2, 3):
        u, v = "ABB", "B"+"A"*(3-g)
        require(length(u)-length(v) == g, "signed gap")
        test(u, v, (g <= 0, g >= -1))
    cycles = []
    for path in product("LR", repeat=3):
        g = cost = 0
        for a in path:
            g += 2 if a == "L" else -1
            cost += 2 if a == "L" else 1
            if abs(g) > 2:
                break
        else:
            require(g == 0 and cost == 4, "restored balance")
            cycles.append("".join(path))
    require(cycles == ["LRR", "RLR", "RRL"], "all legal orders")
    return len(seen), 5, cycles


def current_depth(x, y):
    gap = comparison(x, y)
    if gap is None:
        return None
    j = 0
    while gap <= scale(j+1):
        j += 1
    return j


def joint_price(limit=8):
    """Compare time to each precision against the largest interim bill.
    No chosen probabilities. The long-first policy can miss early targets.
    """
    cells = set().union(*(words(h) for h in range(limit+1)))
    minimum = {}
    samples = 0
    for x, y in product(cells, repeat=2):
        j = current_depth(x, y)
        if j is None:
            continue
        cost = length(x)+length(y)
        minimum[j] = min(minimum.get(j, cost), cost)
        if j:
            if min(length(x), length(y)) < j:
                u, v = prefix(x, j+1), prefix(y, j+1)
            else:
                u, v = prefix(x, j), prefix(y, j)
            require(2*j <= length(u)+length(v) and max(length(u), length(v)) <= j+2,
                    "truncate overlong evidence before a common future window")
        samples += 1
    require(all(minimum[h] == 2*h for h in range(limit+1)), "maximal public credit")
    tests = 0
    for n in range(1, limit+1):
        for mode in ("balanced", "left first", "delay", "pause on contact"):
            times = [0]*(n+1)
            peak = 0

            def visit(x, y, elapsed):
                nonlocal peak
                h = current_depth(x, y)
                if h is None or h >= n:
                    return
                a, b = length(x), length(y)
                if mode == "delay":
                    elapsed += 1
                if mode == "pause on contact" and not (x.startswith(y) or y.startswith(x)):
                    elapsed += 2
                peak = max(peak, elapsed-2*h)
                left = a < n+2 if mode == "left first" else a <= b
                for letter in "AB":
                    u, v = (x+letter, y) if left else (x, y+letter)
                    done = elapsed+length(letter)
                    new = current_depth(u, v)
                    for k in range(h+1, min(n, n if new is None else new)+1):
                        times[k] = max(times[k], done)
                    visit(u, v, done)

            visit("", "", 0)
            require(all(times[j] >= 2*j+3 for j in range(1, n+1)), "single accuracies")
            require(peak == max(times[j]-2*j for j in range(1, n+1)), "peak Cost-Info")
            if mode == "balanced":
                require(peak == (3 if n == 1 else 4), "attains the peak")
            tests += 1
    require(current_depth("AB", "BA") == 1 and current_depth("AB", "BAA") == 2,
            "one tick can settle two, by using earlier work")
    require(all(current_depth("A"*j, "") == 0 for j in range(1, 16)),
            "one-sided purchases do not verify equality")
    return samples, tests


def worked_example():
    rows = []
    for v in ("A"*7+"B", "A"*8):
        x = "BA"+v
        require(x in words(11), "worked archive")
        y = prefix(x, 3)
        j, w = release(y)
        require(j == 1 and not w, "BA timing")
        old = length(x)
        gross = 2*(j+2+length(v))
        direct = 2*(2+length(v))+length(y)
        rows.append((old, direct, gross, old-length(w), gross+length(w)-old,
                     26-gross-length(w)))
    require(rows == [(12, 25, 24, 12, 12, 2), (11, 23, 22, 11, 11, 4)], "26-tick table")
    require(seats(26-25) < 2 <= seats(26-24), "one verdict")
    require(seats(26-23) < 4 <= seats(26-22), "including identity")
    return rows


def main():
    print("old, immediate, issued, credit, difference, reserve", worked_example())
    print("settlement tests", threshold())
    print("prefix and recovery tests", recovery())
    print("deadlines", clocks())
    print("independent old inputs", exercise())
    print("joint census cells", census())
    print("masked prefixes and old archive rows", common_clock())
    print("verdict codes, stocks and ordinal trials", public_verdict())
    print("positive integer completion tables", hidden_totals())
    print("tight continuations and recovery", tight_recovery())
    print("linear gain jumps through position 375", linear_clock())
    print("linear late recovery", linear_recovery())
    print("persistent errors and future work", retention())
    print("future words in real stage fibres", archive_moves())
    print("whole-interval risk controls", passive_errors())
    print("equal value certificates", exact_price())
    print("causal budget tests", uniform_price())
    print("stocks, saved reads, dropped reads", residual_window())
    print("nested, abutting, orders", continuation_law())
    print("coarse credits and full trees", joint_price())
    print("PASS: serial settlement, one pending delivery, two paid time addresses")


if __name__ == "__main__":
    main()
