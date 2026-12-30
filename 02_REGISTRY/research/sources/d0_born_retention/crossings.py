"""Direct oracle over paired answers and two-sided agreement on finite supports."""
import argparse
from collections import Counter
from itertools import product


def check(ok, *why):
    if not ok:
        raise ValueError(why)


def describe(mask, n):
    pairs = [(i, n + j) for i, j in product(range(n), repeat=2) if mask >> (n*i+j) & 1]
    active = {x for edge in pairs for x in edge}
    reach = {pairs[0][0]}
    for _ in range(2*n):
        for left, right in pairs:
            if left in reach or right in reach:
                reach.update((left, right))
    # Bit d, the d-th complete pair of binary displays. Include the unused
    # labels. Do not require the displays to be constant given a hidden bit.
    agree = zero = one = 0
    for d in range(1 << (2*n)):
        if all((d >> u ^ d >> v) & 1 == 0 for u, v in pairs):
            agree |= 1 << d
            if all(d >> u & 1 for u, _ in pairs):
                one |= 1 << d
            if all(d >> u & 1 == 0 for u, _ in pairs):
                zero |= 1 << d
    return active, reach == active, agree, zero, one


def oracle(n):
    supports = [describe(m, n) for m in range(1, 1 << (n*n))]
    histogram = Counter()
    sample = {}
    total = 0
    for a, (vertices, connected, ok, zero, one) in enumerate(supports, 1):
        for b, (vertices2, connected2, ok2, zero2, one2) in enumerate(supports, 1):
            nonconstant = (ok & ok2) & ~((zero & zero2) | (one & one2))
            informative = (one & zero2) | (zero & one2)
            goal = bool(nonconstant) and nonconstant == informative
            pure = vertices.isdisjoint(vertices2)
            linked = connected and connected2
            check(bool(informative) == pure and goal == (pure and linked), n, a, b)
            histogram[goal, pure, linked] += 1
            sample.setdefault((goal, pure, linked), (a, b))
            total += 1
    check(total == ((1 << (n*n))-1)**2, "missing pair")
    return histogram, sample


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--criteria", action="store_true")
    args = p.parse_args()
    hist, samples = oracle(3)
    if args.criteria:
        print("case,goal,pure,connected")
        for key, (a, b) in sorted(samples.items()):
            print(f"supports_{a}_{b}", *(int(x) for x in key), sep=",")
        return
    print("Pairs of nonempty 3x3 supports:", sum(hist.values()))
    print("Some binary agreement identifies the answer:", sum(c for (_, u, _), c in hist.items() if u))
    print("Nonconstant agreement possible and always informative:", hist[True, True, True])
    for (goal, pure, connected), n in sorted(hist.items()):
        print("Goal", int(goal), "pure", int(pure), "connected", int(connected), "pairs", n)


if __name__ == "__main__":
    main()
