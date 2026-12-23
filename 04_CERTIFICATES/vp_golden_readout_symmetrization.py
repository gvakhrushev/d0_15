"""D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001. Books 00 §00.3b and 03 §03.27.

Count every deterministic event at each tested word length by its exact mass.
Check the nearest events to a fair bit, all adjacent mass gaps, and the
relative separation used for comparing two pooled readings. The books give
the proof for arbitrary lengths.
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

    pool = [[] for _ in requests]
    pool[0].append("")
    labels = [[] for _ in exponents]
    work = ZERO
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
        if b > 0:
            work = add(work, scale(b, powphi(-k)))

    # Return the mean in the book's (1,p) coordinates. Internally we use (1,phi).
    a, b = mul(work, add(powphi(-1), scale(2, powphi(-2))))
    if int(a) != a or int(b) != b:
        raise AssertionError("nonintegral work coefficients")
    return {"exponents": list(exponents), "deadline": deadline, "words": labels,
            "signed_nodes": nodes, "mean_in_1_p": [int(a + b), int(b)]}


def validate_plan(counts, best):
    """Recompute masses, price and all prefixes from the actual words."""
    exponents = [k for k, count in enumerate(counts) for _ in range(count)]
    plan = reading_plan(exponents)
    used, work = set(), ZERO
    prices = [powphi(-k) for k in range(len(counts))]
    for k, words in zip(exponents, plan["words"], strict=True):
        mass = ZERO
        for word in words:
            if word in used or set(word) - {"A", "B"}:
                raise AssertionError("duplicate or malformed word")
            used.add(word)
            cost = len(word) + word.count("B")
            mass = add(mass, prices[cost])
            work = add(work, scale(cost, prices[cost]))
        if mass != prices[k]:
            raise AssertionError("wrong mass for a label")
    prefixes = {w[:i] for w in used for i in range(len(w))}
    if used & prefixes or len(prefixes) + 1 != len(used):
        raise AssertionError("incomplete prefix tree")
    internal = [0] * len(counts)
    for word in prefixes:
        internal[len(word) + word.count("B")] += 1
    a, b = plan["mean_in_1_p"]
    if tuple(internal) != best or (a - b, b) != work:
        raise AssertionError("wrong internal counts or mean work")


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


def main():
    for n in range(1, 7):
        check_events(n)
    check_relative_witness()
    for n in range(1, 12):
        check_deadline(n)
    check_pooling()
    print("PASS: golden readout symmetrization certificate verified.")


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--costs", type=int, nargs="+", metavar="K",
                        help="return a minimum-work reading plan for masses p^K as JSON")
    args = parser.parse_args()
    if args.costs is None:
        main()
    else:
        try:
            print(json.dumps(reading_plan(args.costs)))
        except ValueError as exc:
            parser.error(str(exc))
