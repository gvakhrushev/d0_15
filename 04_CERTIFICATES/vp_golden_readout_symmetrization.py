"""D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001. Books 00 §00.3b, 01 §01.25 and 03 §§03.27–28.

Count every deterministic event at each tested word length by its exact mass.
Check the nearest events to a fair bit, all adjacent mass gaps, and the
relative separation used for comparing two pooled readings. Also minimize work for any exact
list of labels with or without a fixed deadline. The books give the proofs.
"""

from functools import cache, cmp_to_key
from math import comb

from golden_arithmetic import add, mul, positive, powphi, scale

ONE = (1, 0)
ZERO = (0, 0)


def sub(x, y):
    return add(x, scale(-1, y))


def compare(x, y):
    if x == y:
        return 0
    return 1 if positive(sub(x, y)) else -1


def event_counts(n):
    """Each word may be absent or present. Merge equal masses, retaining multiplicity."""
    counts = {ZERO: 1}
    for k in range(n + 1):
        weight = powphi(-n - k)  # k letters B
        for _ in range(comb(n, k)):
            updated = counts.copy()
            for mass, count in counts.items():
                key = add(mass, weight)
                updated[key] = updated.get(key, 0) + count
            counts = updated
    return counts


def check_events(n):
    counts = event_counts(n)
    if sum(counts.values()) != 1 << (1 << n):
        raise AssertionError("a Boolean function was lost")
    masses = sorted(counts, key=cmp_to_key(compare))
    if masses[0] != ZERO or masses[-1] != ONE or len(masses) % 2:
        raise AssertionError("unexpected endpoints or exact half")
    i = len(masses) // 2
    low, high = masses[i - 1:i + 1]
    delta = powphi(-3 * n)
    if sub(high, low) != delta or add(high, low) != ONE:
        raise AssertionError("incorrect optimum bias")
    odd_a = ZERO
    for k in range(n + 1):
        if (n - k) % 2:
            odd_a = add(odd_a, scale(comb(n, k), powphi(-n - k)))
    if odd_a not in (low, high) or counts[low] != 1 or counts[high] != 1:
        raise AssertionError("the two parities must be the only minimizers")

    # For each positive denominator the largest smaller numerator is adjacent.
    relative = powphi(1 - 3 * n)
    for u, v in zip(masses, masses[1:]):
        gap = sub(v, u)
        # The basis used by golden_arithmetic is (1, phi).
        a, b = gap
        norm = a * a + a * b - b * b
        if norm.denominator != 1 or not norm:
            raise AssertionError("a nonzero gap must have nonzero integer norm")
        if compare(gap, delta) < 0 or compare(gap, mul(v, relative)) < 0:
            raise AssertionError("absolute or relative separation failed")
        if gap == delta:
            if (u, v) != (low, high):
                raise AssertionError("a second pair attained the minimum gap")
        elif compare(gap, relative) < 0:
            raise AssertionError("gap between the first and second possible values")
    print(f"N={n} functions={sum(counts.values())} masses={len(masses)} parity and gaps exact")


def check_relative_witness():
    """Start with B. On four disjoint blocks accept (1 and 2) or (3 and 4).

    In addition to probability, propagate mass signed by (-1)^(number of A).
    For any product weight of total t, inclusion-exclusion gives 2 s² t² - s⁴.
    """
    mass = signed = powphi(-2)
    total = sub(mass, powphi(-1))
    for level in range(6):
        n = 4**level
        gap = powphi(1 - 3 * n)
        if signed not in (gap, scale(-1, gap)) or compare(mass, gap) < 0:
            raise AssertionError("wrong parity difference inside the selected event")
        square = mul(mass, mass)
        next_mass = sub(scale(2, square), mul(square, square))
        if not positive(next_mass) or not positive(sub(mass, next_mass)):
            raise AssertionError("the exceptional event must shrink")
        print(f"N={n} two pooled events with difference p^{3*n - 1}")
        mass = next_mass
        total_sq, signed_sq = mul(total, total), mul(signed, signed)
        signed = sub(scale(2, mul(signed_sq, total_sq)), mul(signed_sq, signed_sq))
        total = mul(total_sq, total_sq)


def fibonacci(n):
    seq = [0, 1]
    while len(seq) <= n:
        seq.append(sum(seq[-2:]))
    return seq


def check_deadline(n):
    """Stop after reaching cost n. A last B can take the cost to n+1."""
    f = fibonacci(n + 1)
    x, y = powphi(-n), powphi(-n - 1)
    masses = [add(scale(i, x), scale(j, y))
              for i in range(f[n + 1] + 1) for j in range(f[n] + 1)]
    masses.sort(key=cmp_to_key(compare))
    if masses[0] != ZERO or masses[-1] != ONE:
        raise AssertionError("the cut is incomplete")
    if n == 1:
        delta, largest = powphi(-3), x
    else:
        delta = powphi(-2 * n)
        excluded = min(scale(f[n - 1], x), scale(f[n], y), key=cmp_to_key(compare))
        largest = sub(ONE, excluded)
    attained = False
    for u, v in zip(masses, masses[1:]):
        gap = sub(v, u)
        if compare(gap, delta) < 0 or compare(mul(gap, largest), mul(v, delta)) < 0:
            raise AssertionError("paid deadline bound")
        if gap != delta and compare(gap, mul(powphi(1), delta)) < 0:
            raise AssertionError("second gap")
        attained |= gap == delta and v == largest
    if not attained:
        raise AssertionError("the extremal pair is missing")
    print(f"D={n + 1} masses={len(masses)} both deadline bounds attained")


def normalized_counts(d):
    """All multisets of powers summing to one. Spend the two Fibonacci
    coordinates separately. The last two counts are then determined.
    """
    if d < 2:
        yield (1,) + (0,) * d
        return
    f = fibonacci(d)

    def allocate(k, a, b):
        if k == d - 1:
            yield (a, b)
            return
        u, v = f[d - k], f[d - k - 1]
        for j in range(min(a // u, b // v) + 1):
            for rest in allocate(k + 1, a - j * u, b - j * v):
                yield (j,) + rest

    yield from allocate(0, f[d], f[d - 1])


def schedule(counts):
    """Signed internal counts before any repair."""
    previous, available = 0, 1
    for wanted in counts:
        current = available - wanted
        yield current
        previous, available = current, previous + current


def reading_plan(exponents):
    """Construct a minimum-work tree for the requested masses p^k.

    Labels are the input positions. A label with several words is sampled
    by their union. The empty word gives a certain answer at zero cost.
    """
    if not exponents or any(type(k) is not int or k < 0 for k in exponents):
        raise ValueError("expected a nonempty list of nonnegative integer exponents")
    deadline = max(exponents)
    # In a normalized list of L powers the largest exponent is at most
    # 2(L-1) by the adjacent-pair reduction in Book 03. Check this before
    # allocating any lists indexed by an input exponent.
    if deadline > 2 * (len(exponents) - 1):
        raise ValueError("the requested masses do not sum to one")
    requests = [[] for _ in range(deadline + 1)]
    for label, k in enumerate(exponents):
        requests[k].append(label)
    nodes = list(schedule(map(len, requests)))
    if any(nodes[-2:]):
        raise ValueError("the requested masses do not sum to one")

    labels, price = allocate(requests, nodes, len(exponents))
    return {"exponents": list(exponents), "deadline": deadline, "words": labels,
            "signed_nodes": nodes, "mean_in_1_p": price}


def allocate(requests, nodes, size):
    """Assign actual words to requests, splitting shortages when necessary."""
    pool = [[] for _ in requests]
    pool[0].append("")
    labels = [[] for _ in range(size)]
    for k, (names, wanted, b) in enumerate(zip(pool, requests, nodes)):
        names.sort()
        if len(names) - len(wanted) != b:
            raise AssertionError("repair affected another cost")
        if b < 0:
            # The last -b requests keep their label on both new branches.
            requests[k + 1].extend(wanted[b:])
            requests[k + 2].extend(wanted[b:])
        for word, label in zip(names, wanted):
            labels[label].append(word)
        for word in names[len(wanted):]:
            pool[k + 1].append(word + "A")
            pool[k + 2].append(word + "B")
    return labels, mean_work(nodes)


def mean_work(nodes):
    """Sum max(0, I_k) p^k by Horner, then charge 2-p per new letter."""
    a, b = 0, 0
    for n in reversed(nodes):
        a, b = max(0, n) + b, a-b
    return [2*a-b, 3*b-a]


def deadline_counts(masses):
    """The first cut at which every label has two nonnegative counts."""
    if not masses or any(len(x) != 2 or any(type(n) is not int for n in x) for x in masses):
        raise ValueError("supply integer pairs (a,b) for masses a+b*p")
    if any(positive((b-a, -b)) for a, b in masses) or tuple(map(sum, zip(*masses))) != ONE:
        raise ValueError("masses must be nonnegative and sum to one")
    if ONE in masses:
        return 0, tuple(masses)
    d, counts = 1, tuple(masses)
    while any(min(x) < 0 for x in counts):
        d += 1
        counts = tuple((a+b, a) for a, b in counts)
    return d, counts


def priority(rest, j, columns):
    """Priority to receive one unit of cost j+1 on top of rest at level j.
    The first test that differs dominates every later one. A successful
    subtraction reverses the subsequent comparison (Book 03 §03.28).
    """
    a, b = rest
    h = len(columns) - 1
    score, sign = 0, 1
    while j + 2 <= h:
        u, v = columns[j + 2]
        if a >= u and b >= v:
            a, b = a-u, b-v
            score += sign * (1 << (h-j))
            sign = -sign
            j += 1
        else:
            j += 2
    return score


def minimum_counts(counts, cap):
    """Optimal leaf counts by cost and label, without enumerating trees."""
    f = fibonacci(cap)
    columns = [(f[m], f[m-1]) for m in range(cap, 1, -1)] + [(1, 0), (0, 1)]
    rows = []
    slots, carry = 1, 0
    for k, (u, v) in enumerate(columns[:-2]):
        row = [min(a//u, b//v) for a, b in counts]
        excess = sum(row) - slots
        if excess > 0:
            # A split at k-1 made a slot at k+1. Every request at k is
            # for one word. Decide which excess requests to defer.
            if not carry or max(row) != 1:
                raise AssertionError("invalid conflict at a Fibonacci cut")
            candidates = [i for i, n in enumerate(row) if n]

            def key(i):
                a, b = counts[i]
                return priority((a-u, b-v), k+1, columns)

            for i in sorted(candidates, key=key, reverse=True)[:excess]:
                row[i] = 0
        rows.append(tuple(row))
        split = slots - sum(row)
        slots, carry = carry + split, split
        counts = [(a-n*u, b-n*v) for (a, b), n in zip(counts, row)]
    last = tuple(zip(*counts))
    if tuple(map(sum, last)) != (slots, carry):
        raise AssertionError("unbalanced cut")
    rows.extend(last)
    return rows


def mass_plan(masses, by=None, *, compact=False):
    """Minimum expected work for every finite attainable law. Use compact
    to keep counts when the list of actual words would be exponentially long.
    """
    masses = tuple(map(tuple, masses))
    d, counts = deadline_counts(masses)
    if by is not None and (type(by) is not int or by < d):
        raise ValueError(f"the earliest possible deadline is {d}")
    if d == 0:
        rows = [tuple(a for a, _ in counts)]
    else:
        cap = 2*d-2 if by is None else min(2*d-2, by)
        for _ in range(cap-d):
            counts = tuple((a+b, a) for a, b in counts)
        rows = minimum_counts(counts, cap)
    while not any(rows[-1]):
        rows.pop()
    nodes = list(schedule(map(sum, rows)))
    if min(nodes) < 0 or any(nodes[-2:]):
        raise AssertionError("infeasible joint allocation")
    result = {"masses_in_1_p": list(masses), "earliest_deadline": d, "deadline": len(rows)-1}
    if compact:
        result.update(counts_by_cost=rows, mean_in_1_p=mean_work(nodes))
    else:
        requests = [[i for i, n in enumerate(row) for _ in range(n)] for row in rows]
        words, price = allocate(requests, nodes, len(masses))
        result.update(words=words, mean_in_1_p=price)
    return result


def validate_plan(counts, best):
    exponents = [k for k, count in enumerate(counts) for _ in range(count)]
    plan = reading_plan(exponents)
    audit_words(plan, [powphi(-k) for k in exponents], len(counts)-1, internal=best)


def audit_words(plan, masses, cap, expected=None, internal=None):
    """Recompute label masses, work and internal counts from the words alone."""
    used, work = set(), ZERO
    prices = [(int(a), int(b)) for a, b in (powphi(-k) for k in range(cap+1))]
    for wanted, words in zip(masses, plan["words"], strict=True):
        mass = ZERO
        for word in words:
            if word in used or set(word) - {"A", "B"}:
                raise AssertionError("duplicate or malformed word")
            used.add(word)
            cost = len(word) + word.count("B")
            mass = add(mass, prices[cost])
            work = add(work, scale(cost, prices[cost]))
        if mass != wanted:
            raise AssertionError("wrong mass for a label")
    prefixes = {w[:i] for w in used for i in range(len(w))}
    if used & prefixes or len(prefixes) + 1 != len(used):
        raise AssertionError("incomplete prefix tree")
    if max(len(w)+w.count("B") for w in used) != plan["deadline"]:
        raise AssertionError("wrong last leaf")
    counts = [0] * (cap+1)
    for word in prefixes:
        counts[len(word) + word.count("B")] += 1
    a, b = plan["mean_in_1_p"]
    if (internal is not None and tuple(counts) != internal) or (a-b, b) != work:
        raise AssertionError("wrong internal counts or mean work")
    if expected is not None and work != expected:
        raise AssertionError("suboptimal price for a pooled law")


def check_pooling(d=8):
    """Enumerate complete trees from the root. Independently expand the
    requested labels into arbitrary bundles, including bundles which do
    not form trees on their own. Compare all joint cost profiles.
    """
    laws = [list(normalized_counts(k)) for k in range(d + 1)]

    @cache
    def trees(k):
        profiles = {(1,) + (0,) * k}
        if k >= 2:
            for x in trees(k - 1):
                for y in trees(k - 2):
                    profiles.add((0, x[0]) + tuple(a + b for a, b in zip(x[1:], y)))
        return profiles

    @cache
    def bundles(counts):
        if not any(counts):
            return {(0,) * (d + 1)}
        k = next(j for j, count in enumerate(counts) if count)
        rest = counts[:k] + (counts[k] - 1,) + counts[k + 1:]
        return {tuple(a + b for a, b in zip(x, (0,) * k + y))
                for x in bundles(rest) for y in laws[d - k]}

    pairs = 0
    profiles = trees(d)
    for counts in laws[d]:
        original = tuple(schedule(counts))
        if (counts in profiles) != (min(original) >= 0):
            raise AssertionError("literal word criterion")
        best = tuple(max(0, k) for k in original)
        validate_plan(counts, best)
        options = bundles(counts) & profiles
        pairs += len(options)
        found = False
        for words in options:
            costs = tuple(schedule(words))
            found |= costs == best
            excess = 0
            for actual, minimum in zip(costs, best):
                excess += actual - minimum
                if excess < 0:
                    raise AssertionError("a cheaper prefix")
        if not found:
            raise AssertionError("no tree achieves the proposed minimum")
    print(f"D={d} laws={len(laws[d])} tree profiles={len(profiles)} feasible pairs={pairs}")
    bundles.cache_clear()
    trees.cache_clear()


def check_masses():
    """Independent reference. Build a tree from two smaller trees, identifying
    any partial matching of their labels. Keep each law's cheapest tree.
    """
    p, q, letter = (-1, 1), (2, -1), (3, -1)  # basis 1,phi throughout

    @cache
    def join(left, right):
        if not right:
            return {left}
        x, rest = right[0], right[1:]
        results = {tuple(sorted(row+(x,))) for row in join(left, rest)}
        for i, y in enumerate(left):
            if i and left[i-1] == y:
                continue
            for row in join(left[:i]+left[i+1:], rest):
                results.add(tuple(sorted(row+(add(x, y),))))
        return results

    first = {(ONE,): 0}
    older = recent = {(ONE,): ZERO}
    for d in range(2, 7):
        current = {(ONE,): ZERO}
        for la, ca in recent.items():
            for lb, cb in older.items():
                cost = add(letter, add(mul(p, ca), mul(q, cb)))
                for law in join(tuple(mul(p, z) for z in la), tuple(mul(q, z) for z in lb)):
                    if law not in current or positive(sub(current[law], cost)):
                        current[law] = cost
        for law, cost in current.items():
            request = [(a+b, b) for a, b in law]
            plan = mass_plan(request, d)
            if plan["earliest_deadline"] != first.setdefault(law, d) or plan["deadline"] > d:
                raise AssertionError("wrong deadline for a pooled law")
            audit_words(plan, law, d, cost)
        if len(current) != (2, 4, 16, 97, 1576)[d-2]:
            raise AssertionError("incomplete list of pooled laws")
        print(f"D={d} exact prices for {len(current)} laws by two constructions")
        older, recent = recent, current
        join.cache_clear()

    # The three comparisons in the exchange proof. These cases distinguish
    # both-coordinate coverage, reversal after success and the two-level skip.
    cases = [
        (8, [(-4, 7)]*2 + [(9, -14)], (21, -28)),
        (9, [(5, -8)]*5 + [(-9, 15), (-15, 25)], (-19, 37)),
        (9, [(-3, 5)]*3 + [(10, -16)]*2 + [(2, -3), (-12, 20)], (38, -54)),
        (9, [(-3, 5)]*3 + [(-12, 20), (22, -35)], (42, -61)),
        (11, [(-8, 13)] + [(-3, 5)]*5 + [(-6, 10), (30, -48)], (56, -83)),
    ]
    for h, law, (a, b) in cases:
        for request in (law, law[::-1]):
            plan = mass_plan(request, h)
            audit_words(plan, [(x-y, y) for x, y in request], h, (a-b, b))
            summary = mass_plan(request, h, compact=True)
            rows = [[0]*len(law) for _ in range(plan["deadline"]+1)]
            for i, words in enumerate(plan["words"]):
                for w in words:
                    rows[len(w)+w.count("B")][i] += 1
            if (summary["counts_by_cost"] != list(map(tuple, rows))
                    or summary["mean_in_1_p"] != [a, b]):
                raise AssertionError("counts disagree with explicit words")

    # A gives alternate answers, with B continuing until the last trial.
    u, v, work = p, q, letter
    for d in range(2, 65):
        plan = mass_plan([(a+b, b) for a, b in (u, v)])
        if (plan["earliest_deadline"], plan["deadline"]) != (d, 2*d-2):
            raise AssertionError("the sharp deadline is not attained")
        audit_words(plan, (u, v), 2*d-2, work)
        u, v, work = add(p, mul(q, v)), mul(q, u), add(letter, mul(q, work))

    # The whole deadline versus work curve. At j=0 the final two levels
    # are forced. A stops early, while B continues with the previous curve.
    u, v, earlier = p, q, []
    for d in range(2, 11):
        costs = [add((d-1, 0), v)] + [add(letter, mul(q, t)) for t in earlier]
        for j, expected in enumerate(costs):
            pairs = [(a+b, b) for a, b in (u, v)]
            plan = mass_plan(pairs, d+j)
            if plan["deadline"] != d+j:
                raise AssertionError("a deadline point is missing")
            audit_words(plan, (u, v), d+j, expected)
        u, v, earlier = add(p, mul(q, v)), mul(q, u), costs


def main():
    for n in range(1, 7):
        check_events(n)
    check_relative_witness()
    for n in range(1, 12):
        check_deadline(n)
    check_pooling()
    check_masses()
    print("PASS: golden readout symmetrization certificate verified.")


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--costs", type=int, nargs="+", metavar="K",
                        help="a minimum-work reading plan for masses p^K")
    choice.add_argument("--masses", type=int, nargs="+", metavar="N",
                        help="pairs a b for masses a+b*p")
    parser.add_argument("--by", type=int, metavar="D", help="deadline for --masses")
    parser.add_argument("--counts", action="store_true", help="return counts per cost and label for --masses")
    args = parser.parse_args()
    if args.counts and args.masses is None:
        parser.error("--counts requires --masses")
    if args.by is not None and args.masses is None:
        parser.error("--by requires --masses")
    if args.costs is None and args.masses is None:
        main()
    else:
        try:
            if args.costs is not None:
                result = reading_plan(args.costs)
            else:
                if len(args.masses) % 2:
                    parser.error("each mass requires two coefficients")
                result = mass_plan(list(zip(args.masses[::2], args.masses[1::2])), args.by, compact=args.counts)
            print(json.dumps(result))
        except ValueError as exc:
            parser.error(str(exc))
