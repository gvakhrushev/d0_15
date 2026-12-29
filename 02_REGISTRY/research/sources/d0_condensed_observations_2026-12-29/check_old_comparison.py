#!/usr/bin/env python3
"""Exact controls for the comparison of old plans and its two physical bills."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from check_comparison_memory import machine
from check_observations import interval
from check_precision_cost import G, ONE, P, ZERO, length, require, scale, total, words

T = machine("LRR", "LRR")
S = "start"
TWO = G(2)
FOUR = G(4)


def reply(plan, request):
    """Finite execution. No value, interval, p, clock or entropy in this test."""
    stem, tail = plan
    for i, b in enumerate(stem):
        a = request[i] if i < len(request) else "AB"[(i-len(request)) % 2]
        if a != b:
            return a == "A"
    return tail == "B"


def programs(depth=6):
    commands = ["".join(x) for n in range(depth+1) for x in product("AB", repeat=n)]
    plans = list(product(commands, "AB"))
    seen = {}
    for w, a in plans:
        profile = tuple(reply((w, a), u) for u in commands)
        value = interval(w)[a == "B"]
        require(seen.setdefault(profile, value) == value, "profiles merge distinct endpoints")
        require(reply((w, a), w) == (a == "B"), "can separate both ends")
    require(len(seen) == len(set(seen.values())) == 2**depth+1, "same value, different profiles")
    for x in commands:
        require(reply(("A", "B"), x) == reply(("B", "A"), x), "one endpoint")
    return len(plans), len(seen)


def survival(ticks, a=P, table=T):
    """Direct tick recursion on the original machine. No asymptotic formula."""
    k = [{state: ONE for state in table}]
    for t in range(1, ticks+1):
        row = {}
        for state, (_, jumps) in table.items():
            value = ZERO
            for letter, prob in (("A", a), ("B", ONE-a)):
                d = length(letter)
                if d > t:
                    value += prob  # even a missing transition is not yet a rejection!
                elif letter in jumps:
                    value += prob*k[t-d][jumps[letter]]
            row[state] = value
        k.append(row)
    return k


def clocks(limit=72):
    data = survival(2*limit+1)
    wait = [r[S] for r in data]
    contact = [r[0, 0] for r in data]
    require(contact[:5] == [ONE]+[scale(2)]*3+[scale(3)], "indivisible terminal B")
    require(wait[:4] == [ONE]*4, "no early rejection")
    for t in range(4, len(data)):
        require(wait[t] == scale(2)*wait[t-2]+scale(4)*wait[t-4]+TWO*scale(3)*contact[t-3],
                ("first mismatch", t))
        if t >= 5:
            require(contact[t] == scale(4)*contact[t-4], "contact period")
    for n in range(1, limit+1):
        x = wait[2*n]*scale(-n)
        y = x + scale(3-n)*wait[2*n-2]
        require(y == FOUR-(FOUR*scale(n) if n % 2 == 0 else TWO*scale(n-1)),
                ("two successive clock readings", n))
        err = (ONE+scale(2))*x-FOUR
        require(max(err, -err) <= FOUR*(TWO+P)*scale(n)*(ONE+scale(2)),
                "explicit limit error")
    # A common arbitrary bias at the first letter, then the reference source.
    # Split off both diagonal blocks from the contact contribution.
    a = G(F(3, 5))
    b = ONE-a
    m = a*a*scale(-1)+b*b*scale(-2)
    require(m == ONE+(a-P)*(a-P)*scale(-3) and m > ONE, "defect at first cut")
    for n in range(3, limit+1):
        exact = a*a*wait[2*n-2]+b*b*wait[2*n-4]+TWO*a*b*contact[2*n-3]
        err = (ONE+scale(2))*scale(-n)*exact-FOUR*m
        require(max(err, -err) <= G(200)*scale(n), "first-letter perturbation")
    return limit


def leaves(law, horizon, u="", v="", state=S, elapsed=0, weight=ONE):
    """All terminal AND live leaves after crossing a time, in completed letters."""
    if state is None or elapsed >= horizon:
        yield u, v, elapsed, state is None, weight
        return
    line, dest = T[state]
    a = law((u, v)[line])
    for letter, prob in (("A", a), ("B", ONE-a)):
        first, second = (u+letter, v) if line == 0 else (u, v+letter)
        yield from leaves(law, horizon, first, second, dest.get(letter),
                          elapsed+length(letter), weight*prob)


def atoms(law, prefix):
    table = defaultdict(lambda: ZERO)
    for _, _, t, hit, mass in leaves(lambda w: law(prefix+w), 6):
        if hit:
            table[t] += mass
    return table


def short_checks():
    def q(w):
        return G(F(1+(len(w)+2*w.count("A")+3*w.count("AB")) % 4, 5))
    # q and 1-q can depend on the entire retained prefix.
    n = 0
    for law in (q, lambda _: P, lambda _: ONE, lambda _: ZERO):
        for level in range(6):
            for w in words(level):
                first = atoms(law, w)
                later = atoms(law, w+"A")
                a = law(w)
                require(first[4] == TWO*a*(ONE-a)*law(w+"A"), "4-tick atom")
                require(first[6] == a*a*later[4], "6-tick atom")
                if later[4] > ZERO:
                    require((first[6] == scale(2)*later[4]) == (a == P), "short calibration")
                n += 1
    return n


def coupled():
    # At complete depth three, test a symmetric, positively supported correlated
    # preparation with EXACT reference marginals, and the same old clock law.
    seq = ["".join(w) for w in product("AB", repeat=3)]
    def base(w):
        return scale(length(w))
    def bias(w, prefix):
        if w.startswith(prefix):
            return (ONE if w[len(prefix)] == "A" else ZERO) - P
        return ZERO
    def density(x, y):
        return ONE + bias(x, "AA")*bias(y, "AA")-bias(x, "B")*bias(y, "B")
    def mass(x, y):
        return base(x)*base(y)*density(x, y)
    for x in seq:
        require(total(mass(x, y) for y in seq) == base(x), "first marginal")
        for y in seq:
            require(mass(x, y) == mass(y, x) > ZERO, "exchangeability and full support")
    require(mass("AAA", "AAA") != base("AAA")*base("AAA"), "actual observable changed")

    # For a given comparison trace, the bias is known as soon as both next
    # letters have been read, and has zero mean before then.
    k = survival(18)
    for t in range(1, 19):
        data = list(leaves(lambda _: P, t))
        def pending(tick, stop):
            return tick > t or not stop
        def corr(x, y, d, stop, prob):
            delta = ZERO
            for w, sign in (("AA", ONE), ("B", -ONE)):
                if min(len(x), len(y)) > len(w):
                    delta += sign*bias(x, w)*bias(y, w)
            return prob * (ONE+delta) if pending(d, stop) else ZERO
        require(total(corr(*row) for row in data) == k[t][S], "same clock under coupling")
    return len(seq)**2


def follow(x, y, flip=False):
    """Local reader, oblivious to the other reader's data or verdict."""
    i = [0, 0]
    state = S
    while state is not None:
        line, jumps = T[state]
        line ^= flip
        if i[line] == len((x, y)[line]):
            return
        a = (x, y)[line][i[line]]
        yield (line, i[line]), a
        i[line] += 1
        state = jumps.get(a)


def bill(u, v, done, mass):
    orders = [list(follow(u, v, flag)) for flag in (False, True)]
    require(len(orders[0]) == len(u)+len(v), "complete first pass")
    if done:
        require(dict(orders[0]) == dict(orders[1]), "orientation changes the final set")
    else:
        orders[1] = orders[0][:]
    # Each strategy visits every intermediate asynchronous prefix of its path.
    d = len(orders[0])
    for schedule in ([0]*d+[1]*d, [0,1]*d, [1,0]*d):
        visited = {}
        debt = set()
        i = [0, 0]
        gross = credit = outstanding = exponent = 0
        for who in schedule:
            key, a = orders[who][i[who]]
            i[who] += 1
            price = length(a)
            fresh = key not in visited
            if fresh:
                visited[key] = a
                debt.add(key)
            else:
                require(key in debt and visited[key] == a, "inconsistent repetition")
                debt.remove(key)
            gross += price
            credit += price if fresh else 0
            exponent += price if fresh else 0
            old = outstanding
            outstanding = sum(length(visited[k]) for k in debt)
            info = price - (price if fresh else 0) - old + outstanding
            require(info == (price if fresh else 0), "Bellman increment")
            require(gross-credit+outstanding == exponent, "asynchronous cut")
        require(not debt and credit == length(u)+length(v) and gross == 2*credit,
                "synchronized cost")
        require(scale(gross-credit) == mass, "raw leaf weight")


def settlement(horizon=18):
    data = survival(horizon+1)
    count = 0
    for t in range(1, horizon+1):
        records = list(leaves(lambda _: P, t))
        require(total(w for *_, w in records) == ONE, "complete sample")
        require(total(w for _, _, d, stop, w in records if not stop or d>t) == data[t][S],
                "independent clock recursion")
        for u, v, d, done, w in records:
            (a, b), (c, e) = interval(u), interval(v)
            require(done == (b < c or e < a), ("verdict", u, v))
            require(d == length(u)+length(v), "one-line time")
            bill(u, v, done, w)
            count += 1
    # Same letters with two or one old liability, or with an extra tick on B.
    for n in range(1, 10):
        cut = words(n)
        require(total(scale(length(w)) for w in cut) == ONE, "matched original")
        require(total(scale(2*length(w)) for w in cut) < ONE, "third reader")
        require(total(scale(0) for _ in cut) > ONE, "extra refund")
        require(total(scale(length(w)+int(w.startswith("B"))) for w in cut) < ONE,
                "extra nonconstant work")
    return count


def copying():
    count = 0
    for h in range(1, 12):
        credit = value = weight = ZERO
        per_word = ZERO
        for w in words(h):
            events = list(follow(w, w))
            require(len(events) == 2*len(w), "matching tapes")
            d = sum(length(a) for _, a in events)
            prob = scale(length(w))
            weight += prob
            credit += G(d)*prob
            value += G(length(w))*prob
            per_word += prob*prob
            count += 1
        require(weight == ONE and credit == TWO*value, "sharp factor two")
        require(per_word <= scale(h), "small probability under the independent law")
    return count


def trace_count(limit=80):
    """Count all completed-letter vertices by ticks using only the table."""
    live = [defaultdict(int) for _ in range(limit+3)]
    stop = [0]*(limit+3)
    live[0][S] = 1
    for n in range(limit+1):
        for s, count in live[n].items():
            for a in "AB":
                dest = T[s][1].get(a)
                if dest is None:
                    stop[n+length(a)] += count
                else:
                    live[n+length(a)][dest] += count
    prefix = [sum(v.values()) for v in live]

    def denominator(b, n):
        # (1-x²-x⁴)(1-x⁴)
        return sum(y*b[n-i] for i, y in ((0, 1), (2, -1), (4, -2), (6, 1), (8, 1)) if n >= i)

    for n in range(limit+1):
        num_stop = 2*int(n in (4, 7, 8))
        num_live = int(0 <= n <= 2)-int(4 <= n <= 6)+2*int(n in (3, 5, 6))
        require(denominator(stop, n) == num_stop, ("terminal histories", n))
        require(denominator(prefix, n) == num_live, ("pending histories", n))
    for x in (G(F(1, 2)), G(F(2, 3)), P):
        a, b = x*x, x*x*x*x
        cross = (ONE-a-b)*G(F(1, 2))
        require(cross > ZERO and ((a*b == cross*cross) == (x == P)), "first two letters")
        factor = (ONE-a-b)*(ONE-b)
        znum = TWO*x*x*x*(x+b+b*x)
        require((factor == znum) == (x == P), "complete partition")
    return limit


def storage(depth=5):
    """Same two fixed old preparations for every choice of test word.
    Deliberately do not condition the sample on equality or success.
    """
    def xor(a, b):
        return "A" if a == b else "B"
    def seq(k):
        return ["".join(w) for w in product("AB", repeat=k)]
    def raw_failure(x, y):
        return next((j for j, (a, b) in enumerate(zip(x, y)) if a != b), None)
    tested = false = 0
    for x, y in product(seq(depth), repeat=2):
        stop = raw_failure(x, y)
        size = depth if stop is None else stop+1
        outputs = set()
        law = ZERO
        for w in seq(size):
            journal = "B"
            hits = []
            cost = 0
            for i, a in enumerate(w):
                left, right = xor(a, x[i]), xor(a, y[i])
                require(xor(left, x[i]) == a, "recover old witness")
                hits.append(left != right)
                new = a+journal
                require(new[1:] == journal and new[0] == a, "same store")
                journal = new
                cost += 2*length(a)
            require(not any(hits[:-1]) and hits[-1] == (stop is not None), "old test")
            require(journal not in outputs, "one distinct leaf per witness")
            outputs.add(journal)
            info = length(journal[:-1])
            require(cost == 2*info and cost-info == length(w), "two independent runs")
            law += scale(cost-info)
            tested += 1
            false += int(stop is not None)
        require(law == ONE, "full weights on one fixed preparation")
    for old in "AB":
        # Billing the literal reply instead of the command can swap the prices.
        cheap = total(scale(length(a)) for a in "AB" if xor(a, old) == "A")
        require((cheap == P) == (old == "A"), "prior answer changes the code")
    # If the interface drops the initial budget, both endpoint names are
    # distinguishable immediately, even though their coordinates coincide.
    require(interval("A")[1] == interval("B")[0] and
            raw_failure("ABBB", "BAAA") == 0, "two different comparisons")
    return tested, false


def remaining(limit=10):
    # A and B are complete queries, no target height is supplied to the device.
    required = [0]
    for h in range(1, limit+1):
        required.append(max(length(a)+required[max(0, h-length(a))] for a in "AB"))
        require(required[h] == h+1, "one unavoidable reading stream")
        require(max(map(length, words(h))) == required[h], "one hard continuation")
        for used in range(h):
            for d in (1,2):
                if used+d < h:
                    require(required[h-used]-required[h-used-d] == d, "price of a query")
    return limit


def clock_forecast(limit=10):
    from math import comb
    bins = 0
    for k in range(1, limit+1):
        clock = defaultdict(lambda: ZERO)
        for seq in product("AB", repeat=k):
            ticks = 0
            prob = ONE
            for a in seq:
                # Two separate issuances. The second has no fresh random input.
                ticks += length(a)
                prob *= P if a == "A" else ONE-P
                ticks += length(a)
            clock[ticks] += prob
        require(total(clock.values()) == ONE, "all clock outcomes retained")
        for j in range(k+1):
            require(clock[2*(k+j)] == G(comb(k, j))*scale(k+j), "trial duration law")
            bins += 1
    return bins


def issue_time(limit=7):
    pairs = 0
    for h in range(1, limit+1):
        pending = ZERO
        cells = words(h)
        for u, v in product(cells, repeat=2):
            # Times only, never use an unissued tail. On the diagonal the
            # whole paid horizon has been reached with no difference yet.
            t = 0
            for a, b in zip(u, v):
                t += length(a)+length(b)
                if a != b:
                    break
            else:
                t = None  # no difference when both observations end
            pending_at_cut = t is None or t > 2*h+1
            require(pending_at_cut == (u == v), "old applied-command clock")
            if pending_at_cut:
                pending += scale(length(u)+length(v))
            pairs += 1
        require(pending == total(scale(2*length(w)) for w in cells), "clock/cut identity")
    return pairs


def one_old_error(limit=7):
    # In the two names of an endpoint a *tail* would have to change too.
    tests = 0
    for n in range(1, limit+1):
        for letters in product("AB", repeat=n):
            w = "".join(letters)
            for i, a in enumerate(w):
                changed = w[:i]+("B" if a == "A" else "A")+w[i+1:]
                low = length(w[:i])
                for z, t in zip(interval(w), interval(changed)):
                    diff = max(z-t, t-z)
                    require(scale(low+2) <= diff <= scale(low+1), "single old error")
                    tests += 1
    return tests


def stored_answers(limit=12):
    # Identically distributed commands, or one biased first choice.
    # If a previous register already contains the first letter, condition on it.
    from check_scale_memory import fib
    tilted = G(F(2, 3))
    for h in range(1, limit+1):
        cut = words(h)
        base = {w: scale(length(w)) for w in cut}
        def biased(w):
            start = tilted if w[0] == "A" else ONE-tilted
            return start*scale(length(w[1:]))
        require(total(map(biased, cut)) == ONE, "initial tilt")
        require(max(base.values()) == scale(h), "best fixed reply")
        require(max(map(biased, cut)) == tilted*scale(h-1) > scale(h),
                "unchanged exponent, different first letter")
        exact = [w for w in cut if length(w) == h]
        require(len(exact) == fib(h+1), "capacity of one duration")
        collision = total(x*x for x in base.values())
        conditional_sum = ZERO
        blind_with_old = ZERO
        for a in "AB":
            prior = scale(length(a))
            conditional = [scale(length(w[1:])) for w in cut if w[0] == a]
            require(total(conditional) == ONE, "conditional command law")
            blind_with_old += prior*max(conditional)
            conditional_sum += prior*prior*total(x*x for x in conditional)
        require(conditional_sum == collision, "equal commands imply equal registered first bit")
        require(blind_with_old > scale(h), "old register detected")
        if h >= 2:
            require(blind_with_old == TWO*scale(h), "two revealed first branches")
    # No estimated logarithms. Show that old one-letter schedules can beat
    # the number of seats after independent repetitions of the biased run.
    q = ONE
    first = None
    for n in range(1, 61):
        q *= tilted
        require(G(fib(n+1))*scale(n) < ONE, "reference rate")
        if first is None and G(fib(n+1))*q > ONE:
            first = n
    require(first == 5, "first violation of the capacity bound")
    return limit, first


def finite_measurements():
    from io import StringIO
    from math import comb
    from measure_comparison import UNIT, bounds, measure
    risk = F(1, 20)
    header = "same_old,same_word,ticks\n"

    def read(body, height=1, states=1):
        return measure(StringIO(header+body), height, states, risk)

    require(read("1,1,1\n"*10000)[1][-1], "constant challenge violates zero defect")
    require(read("1,0,1\n"*10000)[1] is None, "impossible low record")
    require(not read("1,1,2\n1,0,1\n0,1,2\n", states=2)[1][-1], "small sample")
    for bad in ("", "1,2,1\n", "0,0,1\n", "1,1,0\n", "1,1,3\n", "1,1\n"):
        try:
            read(bad)
        except ValueError:
            continue
        raise ArithmeticError("invalid row accepted")
    # Full finite multinomial law of two old registers, not a data sample.
    # A) Y constant. B) Y reveals the first command. h=1 in both cases.
    count = 0
    cap = scale(-2)
    n = 12
    for reveal in (False, True):
        other = ONE if reveal else ZERO
        target = TWO*scale(3)*other
        missed = mass = ZERO
        for i in range(n+1):
            for j in range(n-i+1):
                rest = n-i-j
                prob = G(comb(n, i)*comb(n-i, j)*2**rest)*scale(2*i+4*j+3*rest)
                mean_v = (G(i)*scale(-1)+G(j)*cap+G(rest)*other)*G(F(1, n))
                result = bounds(n, mean_v, cap, risk, 1+int(reveal), 1)
                dif = mean_v-(ONE+target)
                expected = G(n*risk)*dif*dif <= (ONE+target)*(cap-ONE-target)
                if expected:
                    require(result is not None, "nonempty exact confidence region")
                    lo, hi, _, _, rejected = result
                    require(G(F(lo, UNIT)) <= target <= G(F(hi, UNIT)), "outward rounding")
                    require(reveal or not rejected, "exact null included")
                else:
                    missed += prob
                mass += prob
                count += 1
        require(mass == ONE and missed <= G(risk), "finite coverage")
    return count


def blind_price():
    """Independent tree DP. A prefix-free set may omit either child or both.
    For lambda = h+8/3, multiply the dual payoff by three. A chosen reference
    leaf pays one unit less, so the DP tests the sharp stability inequality.
    """
    from functools import lru_cache
    from check_scale_memory import fib

    def shortest_sum(n):
        # Sum of the n-1 smallest internal prices plus 3 per internal split.
        left = max(n-1, 0)
        weight = ans = 0
        while left:
            add = min(fib(weight+1), left)
            ans += add*(weight+3)
            left -= add
            weight += 1
        return ans

    @lru_cache(maxsize=None)
    def by_children(n):
        if n <= 1:
            return 0
        return min(by_children(k) + k + by_children(n-k) + 2*(n-k)
                   for k in range(1, n))

    for n in range(1, 100):
        require(shortest_sum(n) == by_children(n), "minimum price by the two child sizes")
    trials = 0
    for h in range(1, 13):
        target = words(h)
        size = len(target)
        opt = sum(map(length, target))
        require(size == fib(h+2) and opt == h*size+fib(h) == shortest_sum(size),
                "exact Fibonacci price")
        # Below h+3, even a zero reward may be discarded. At greater
        # lengths every reward is negative, so pruning is lossless.
        def best(w):
            t = length(w)
            if t >= h+3:
                return 0
            accept = 3*(h-t)+8-int(w in target)
            return max(0, accept, best(w+"A")+best(w+"B"))

        require(best("") == (3*h+7)*size-3*opt, "dual bound with omitted leaves")
        if h >= 2:
            u, v = "A"*(h-1), "A"*(h-2)+"B"
            alt = (target-{u+"A", u+"B", v}) | {u, v+"A", v+"B"}
            require(len(alt) == size and len(target-alt) == 3, "move exactly three leaves")
            require(sum(map(length, alt)) == opt+1, "one tick of total slack")
            require(not any(w[:j] in alt for w in alt for j in range(len(w))),
                    "prefix-free extremizer")
            trials += 1
    # Nonintegral reciprocal risk. At b=2/5, draw the two-leaf and
    # three-leaf frontiers with respective mixture weights 2/5 and 3/5.
    dist = {"A": F(1, 5), "B": F(2, 5), "AA": F(1, 5), "AB": F(1, 5)}
    require(sum(dist.values()) == 1, "random stop normalization")
    risk = max(sum(q for w, q in dist.items() if tape.startswith(w))
               for tape in ("AA", "AB", "BA", "BB"))
    avg = sum(q*length(w) for w, q in dist.items())
    require(risk == F(2, 5) and avg == F(2) == risk*(by_children(2)+by_children(3))/2,
            "random stopping interpolation")
    return trials


def causal_stops(limit=12):
    """The same unaltered product source at every price. Independent exact
    expectations and risk, including a mixture of the two adjacent cuts.
    """
    from check_scale_memory import fib

    d = TWO-P
    ref = [G(h)+G(fib(h))*scale(h+1) for h in range(limit+1)]

    def interp(t):
        if t >= ONE:
            return ZERO
        for j in range(limit):
            if scale(j+1) <= t <= scale(j):
                return ref[j]+(scale(j)-t)*d*G(fib(j+1))*scale(-2)
        raise ArithmeticError("uncovered interval")

    cases = 0
    for h in range(limit):
        low = words(h)
        high = words(h+1)
        require(total(G(length(w))*scale(length(w)) for w in low) == ref[h],
                "direct stopped expectation")
        require(ref[h+1]-ref[h] == d*G(fib(h+1))*scale(h), "slope of risk frontier")
        require(interp(scale(h)) == ref[h], "endpoint")
        if h >= 1:
            require(ref[h] == d+P*ref[h-1]+scale(2)*ref[max(0, h-2)],
                    "two conditional budgets")
        for part in (G(F(1, 3)), G(F(1, 2)), G(F(3, 4))):
            t = part*scale(h)+(ONE-part)*scale(h+1)
            avg = part*ref[h]+(ONE-part)*ref[h+1]
            require(interp(t) == avg, "interpolated mean")
            def pass_risk(w):
                predecessor = w if w in low else w[:-1]
                require(predecessor in low, "adjacent complete cuts")
                return part*scale(length(predecessor))+(ONE-part)*scale(length(w))
            require(max(map(pass_risk, high)) == t == pass_risk("A"*(h+1)),
                    "one fixed prerecorded line maximizes both risks")
            children = d+P*interp(t*scale(-1))+scale(2)*interp(t*scale(-2))
            require(avg <= children and (avg == children) == (t <= P),
                    "continue or stop at the root")
            require(interp(part+(ONE-part)*t) <= (ONE-part)*avg,
                    "an earlier unannounced stop cannot improve the frontier")
            cases += 1
    return cases


def phase_frontier():
    """Finite optimality, fixed source before any request to stop. Use a
    supporting affine bound for every subtree, including the option of
    quitting at that node. The chosen stopping rule attains the bound.
    """
    from check_scale_memory import fib

    def golden_support(weight, budget):
        # Conditional budget is budget/weight. Keep the whole calculation
        # homogeneous so that no field division or numerical log is needed.
        h = 0
        while weight*scale(h+1) > budget:
            h += 1
            require(h < 100, "unexpected budget")
        require(weight*scale(h+1) <= budget <= weight*scale(h), "strip")
        price = G(h)+G(fib(h))*scale(h+1)
        slope = (TWO-P)*G(fib(h+1))*scale(-2)
        intercept = price+slope*scale(h)
        # At any conditional allowance r, g(r) >= intercept - slope*r.
        require(intercept <= slope, "admit stopping now")
        return weight*intercept, slope

    def exact_cost(law, budget):
        def support(prefix, weight):
            # Return weight times the intercept and the unscaled slope.
            if prefix in law:
                return golden_support(weight, budget)
            z, s = ZERO, ZERO
            for letter in "AB":
                u = prefix+letter
                child = total(v for w, v in law.items() if w.startswith(u))
                require(child > budget, "all prefix budgets are internal")
                a, b = support(u, child)
                z += child*G(length(letter))+a
                s += b
            # If stopping now (risk 1) also lies above the line, all
            # randomized mixtures do. Continuing to the leaves attains it.
            require(z <= weight*s, "unannounced stopping cannot help")
            return z, s

        a, b = support("", ONE)
        optimal = a-budget*b
        direct = ZERO
        for w, mass in law.items():
            z, s = golden_support(mass, budget)
            direct += mass*G(length(w))+z-budget*s
        require(direct == optimal, "upper and lower costs agree")
        return optimal

    def penalty(law, shift):
        # shift is p**a. The two inequalities on neighboring slopes
        # certify a global maximum for each convex perspective in (236).
        result = ZERO
        for w, mass in law.items():
            ref = scale(length(w))
            j = next(i for i in range(-20, 21)
                     if shift*scale(-i)*ref <= mass <= shift*scale(-i-1)*ref)
            def line(i):
                return (G(i)+scale(-2)*shift)*mass-scale(-i-2)*shift*ref
            require(line(j) == max(map(line, (j-1, j, j+1))), "support point")
            result += line(j)
        require(result >= ZERO, "no advantage by changing the source")
        return result

    laws = ({"A": P, "B": scale(2)},
            {"A": G(F(2, 3)), "B": G(F(1, 3))},
            {"A": G(F(1, 2)), "B": G(F(1, 2))},
            {"AA": G(F(1, 10)), "AB": G(F(2, 10)),
             "BA": G(F(4, 10)), "BB": G(F(3, 10))})
    hidden, count = 0, 0
    for law in laws:
        require(total(law.values()) == ONE, "prefix law")
        variation = total(max(ZERO, mass-scale(length(w))) for w, mass in law.items())
        require(penalty(law, ONE) >= variation, "unit coefficient on variation")
        require(penalty(law, P) == penalty(law, ONE), "one full turn")
        for shift in (ONE, G(F(4, 5)), G(F(7, 10)), P):
            limit = penalty(law, shift)
            if variation > ZERO and limit == ZERO:
                hidden += 1
            for h in (12, 16, 20, 24, 32):
                budget = scale(h)*shift
                val = exact_cost(law, budget)
                a, b = golden_support(ONE, budget)
                gap = val-(a-b*budget)
                # Binet error for a golden endpoint is p**(2*h+1)/sqrt(5).
                # The smallest mass is 1/10 > p**5. Both adjacent cut
                # indices in the conditional subproblem are at least h-5.
                require(-TWO*scale(2*h-9) < gap-limit < TWO*scale(2*h-9),
                        "accumulated endpoint error")
                count += 1
    require(penalty(laws[1], ONE) == G(F(2, 3))-P, "single initial defect")
    require(penalty(laws[1], G(F(4, 5))) == ZERO and hidden > 0,
            "one nonintegral threshold can miss the initial defect")
    return count, hidden


def physical_deadlines(limit=9):
    """Two independent runs. Compare only completed pairs by the actual
    deadline. Include a permanent stop, one hidden delay, a refund and
    several nonuniform starts. No appeal to a golden law for the outputs.
    """
    from check_scale_memory import fib

    def completed(w, h, mode):
        prefix = ""
        for j, a in enumerate(w, 1):
            if mode == "off" and j == 3:
                return prefix
            cost = 2*length(prefix+a)
            if mode == "late" and w[0] == "B":
                cost += 1
            if mode == "refund" and j == 1:
                cost += 1
            if cost > 2*(h+1):
                break
            prefix += a
        return prefix

    def direct(h, mode):
        table = defaultdict(lambda: ZERO)
        prob_a = G(F(2, 3)) if mode == "biased" else P
        for w in words(h+2):
            mass = (prob_a if w[0] == "A" else ONE-prob_a)*scale(length(w[1:]))
            table[completed(w, h, mode)] += mass
        require(total(table.values()) == ONE, "clock sample space")
        # A prefix-compatible pair has no difference yet. Count both orders.
        same = pairs = ZERO
        for w, weight in table.items():
            same += weight*weight
            for i in range(len(w)):
                if w[:i] in table:
                    pairs += TWO*weight*table[w[:i]]
        return same+pairs, len(table)**2

    cases = 0
    for h in range(1, limit+1):
        ref = G(fib(h+1))*scale(2*h)+G(fib(h))*scale(2*h+2)
        for mode in ("ideal", "late", "refund", "off", "biased"):
            val, pairs = direct(h, mode)
            cases += pairs
            if mode == "refund" and h == 1:
                require(val == ONE and ref < ONE, "initial delay before its refund")
            elif mode in ("ideal", "refund"):
                require(val == ref, "ordinary clocks or a hidden early refund")
            elif mode == "off":
                require(val >= (scale(2)+scale(4))*(scale(2)+scale(4)), "finite terminal atom")
            elif mode == "biased":
                q = G(F(2, 3))
                require(val == total((q if w[0] == "A" else ONE-q)
                                     * (q if w[0] == "A" else ONE-q)
                                     * scale(2*length(w[1:])) for w in words(h)),
                        "biased first command, golden continuation")
            elif mode == "late" and h >= 4:
                # R=1 if and only if the first command is B. Both runs
                # then lose their differences with common price h-1.
                extra = TWO*G(fib(h-2))*scale(2*h+1)
                require(val-ref == extra and extra > ZERO, "late B versus A in both orders")
    return cases


def missing_reports():
    """Enumerate incomplete records and all multinomial counts. Test
    coverage without assuming that a later answer will ever arrive.
    """
    from io import StringIO
    from math import factorial
    from measure_comparison import UNIT, bounds, data, measure
    header = "same_old,late_count,same_word,ticks\n"
    risk = F(1, 20)

    def read(body, states=1):
        return measure(StringIO(header+body), 1, states, risk, deadlines=True)

    raw = "1,0,1,1\n1,0,1,2\n1,0,0,2\n1,1,,\n1,2,,\n0,2,,\n"
    require(data(StringIO(header+raw), 1, 2, True) == (6, 4, 1, 1), "no postselection")
    require(read("1,2,,\n"*10000)[1][-1], "all stopped early")
    for bad in ("", "0,1,,\n", "1,3,,\n", "1,2,0,1\n", "1,1,,2\n", "1,0,,\n", "1,0,1,3\n"):
        try:
            read(bad)
        except ValueError:
            continue
        raise ArithmeticError("invalid late record accepted")

    # On time with A, late with B. Two A's contribute phi, one late
    # contributes 1, both late contribute 2. Compare against (242).
    cap = scale(-2)
    delta = scale(2)
    require(scale(2)*scale(-1)+TWO*scale(3)+TWO*scale(4) == ONE+delta,
            "late records contribute their actual mass")
    n, count = 12, 0
    mass = missed = ZERO
    for i in range(n+1):
        for j in range(n-i+1):
            k = n-i-j
            ways = factorial(n)//(factorial(i)*factorial(j)*factorial(k))
            prob = G(ways*2**j)*scale(2*i+3*j+4*k)
            avg = (G(i)*scale(-1)+G(j+2*k))*G(F(1, n))
            interval_v = bounds(n, avg, cap, risk, 1, 1, True)
            dif = avg-ONE-delta
            if G(n*risk)*dif*dif <= (ONE+delta)*(cap-ONE-delta):
                require(interval_v is not None, "true subprobability in interval")
                lo, hi, tv, gap, _ = interval_v
                require(G(F(lo, UNIT)) <= delta <= G(F(hi, UNIT)), "late interval")
                require(G(F(tv, UNIT)) >= delta, "probability of missing the deadline")
                require(gap == 2*UNIT or G(gap)*(cap-ONE) >= TWO*G(tv)*cap,
                        "round eventual entropy bound up")
            else:
                missed += prob
            mass += prob
            count += 1
    require(mass == ONE and missed <= G(risk), "late coverage")
    return count


def batch_measurements():
    """Compare (246) to direct ordered pairs on dependent data."""
    from io import StringIO
    from itertools import combinations_with_replacement
    from measure_comparison import UNIT, batch

    def encode(z):
        y, w = z
        return f"{y},{w},{2*length(w) if w else ''}\n"

    def read(s):
        return batch(StringIO("old,word,ticks\n"+s), 2)

    def pair(a, b):
        y, u = a
        z, v = b
        if y != z:
            return ONE
        if not u or not v:
            return G(int(not u)+int(not v))
        return scale(-length(u)) if u == v else ZERO

    require(read("x,AA,5\n") == read("x,,\n"), "a late recording is never discarded")
    for bad in ("", ",AA,4\n", "q,A,2\n", "q,BA,6\n", "q,AA,3\n",
                "q,AB,4\n", "q,B,4.0\n", "q,,4\n", "q,AC,4\n"):
        try:
            read(bad)
        except ValueError:
            continue
        raise ArithmeticError("invalid batch row accepted")
    count = 0
    profiles = tuple(product(("x", "y"), ("", "AA", "B", "AB")))
    for b in combinations_with_replacement(profiles, 4):
        value = total(pair(u, v) for u in b for v in b)*G(F(1, 16))-ONE
        n, k, late, lo, hi, tv = read("".join(map(encode, b)))
        require(n == 4 and k == len(set(y for y, _ in b)), "series size")
        require(late == sum(not w for _, w in b), "every omission is counted")
        require(ZERO <= G(F(lo, UNIT)) <= value <= G(F(hi, UNIT)) and hi-lo <= 1,
                "ordered pairs including the diagonal")
        require(G(F(tv, UNIT)) >= G(F(late, n)), "missing mass bound")
        count += 1
    return count


def mean():
    # Verify both first-step equations including the final wrong letter.
    for a, expected in ((P, G(6, 4)), (G(F(2, 3)), G(F(194, 23)))):
        b = ONE-a
        m = TWO-a
        # The comparison phase takes m/(ab); the remaining mean is j.
        jden = ONE-b*a*a
        require(expected*a*b*jden == m*jden+m*(ONE+b+a*b)*a*b, "mean completion time")
    require(G(F(194, 23)) < G(6, 4), "the reference law does not minimize the mean")


if __name__ == "__main__":
    print("plans / profiles", programs())
    print("clock levels", clocks())
    print("short trials", short_checks())
    print("coupled cells", coupled())
    print("bills", settlement())
    print("copied transcripts", copying())
    print("count coefficients through", trace_count())
    print("deposited histories / refutations", storage())
    print("storage reserves", remaining())
    print("witness-clock pairs", issue_time())
    print("forecast bins", clock_forecast())
    print("single errors", one_old_error())
    print("blind checks / first capacity violation", stored_answers())
    print("finite measurement cells", finite_measurements())
    print("sharp stability witnesses", blind_price())
    print("causal stop interpolations", causal_stops())
    print("finite price optima / hidden shifts", phase_frontier())
    print("paired clock cells", physical_deadlines())
    print("late measurement cells", missing_reports())
    print("dependent batches", batch_measurements())
    mean()
    print("OK mean counterexample")
