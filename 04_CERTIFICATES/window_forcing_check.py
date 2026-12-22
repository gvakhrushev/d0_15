#!/usr/bin/env python3
"""Two conditional constructions in Book 01. See D0.VNext2.SceneTripleUnique."""
from collections import Counter
from itertools import combinations, product


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def lucas(n):
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def admissible_levels(lower, upper):
    """The recurrence is strictly increasing from L1 onward."""
    n = 0
    while n < 2 or lucas(n) <= upper:
        if lower <= lucas(n) <= upper:
            yield n
        n += 1


def selected_addresses(m, *, shift=1, relabel=True):
    """An invariant singleton must be fixed by the rotation and each adjacent swap."""
    indices = range(8 + m)
    generators = [tuple((x + shift) % 8 if x < 8 else x for x in indices)]
    if relabel:
        for i in range(8, 8 + m - 1):
            swap = list(indices)
            swap[i], swap[i + 1] = swap[i + 1], swap[i]
            generators.append(swap)
    return [x for x in indices if all(g[x] == x for g in generators)]


def primitive_profiles():
    """Count all current-data tables on two observations with two bits each.

    Both histories may be varied independently, so the table has four rows
    and four columns. The Lean capability extractor changes the left input
    only. Bit k of each row encodes the output for right input k.
    """
    counts = Counter()
    for rows in product(range(16), repeat=4):
        profile = tuple(i for i in range(2)
                        if any(rows[x] != rows[x ^ (1 << i)] for x in range(4)))
        counts[profile] += 1
    return counts


def extensions(base, cap):
    return {(base, base + 2**r, base + 2**s)
            for r, s in combinations(range(1, cap + 1), 2)}


def main():
    bases = {8 + m for m in range(5) if selected_addresses(m)}
    check(bases == {9}, ("stationary address", bases))
    counts = primitive_profiles()
    check(counts == {(): 16, (0,): 240, (1,): 240, (0, 1): 65040}, counts)
    cap = sum(len(profile) == 1 for profile in counts)
    triples = {t for base in bases for t in extensions(base, cap)}
    check(triples == {(9, 11, 13)}, ("record model", triples))
    base, middle, last = next(iter(triples))
    check(base == 4 + 5, "counts alone allow a different partition")
    check(list(admissible_levels(base, last)) == [5] and middle == lucas(5), "Lucas window")
    check(next(n for n in range(8) if lucas(n) > 8) == 5, "first return above eight")
    check(list(admissible_levels(9, 29)) == [5, 6, 7], "wider window")
    check((9, 11, 13) not in extensions(10 + 1, cap), "changed octet")
    check(not extensions(base, cap - 1), "two distinct positive ranks required")
    check((9, 11, 17) in extensions(base, cap + 1), "history allowed as third axis")

    candidates = [(9, 11, 13), (8, 10, 12), (9, 11, 15), (9, 13, 17), (9, 12, 15),
                  (11, 13, 15), (7, 9, 11), (9, 11, 13, 15), (9, 29, 49)]
    ladders = {(lucas(n) - 2, lucas(n), lucas(n) + 2) for n in admissible_levels(9, 13)}
    check(triples == ladders == set(candidates) & triples, "criteria disagree")
    check(all(t not in triples and all(a < b and (b - a) % 2 == 0
                                        for a, b in zip(t, t[1:]))
              for t in [(9, 11, 15), (9, 13, 17)]), "parity is insufficient")
    print(f"PASS conditional window {triples}, current tables {sum(counts.values())}, "
          f"primitive profiles {cap}. Physical address and alphabet rules remain inputs.")


if __name__ == "__main__":
    main()
