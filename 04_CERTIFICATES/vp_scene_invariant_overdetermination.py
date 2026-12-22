#!/usr/bin/env python3
"""Book 01 §01.8. All positive ordered triples from one of V, E, T."""
from itertools import combinations, count


def triples(index, target):
    # At fixed a,b each count is offset + slope*c. The minimum c is b.
    # For a <= b <= c the lower bound at b increases in both arguments.
    def line(a, b):
        return ((a + b, 1), (a * b, a + b), (0, a * b))[index]

    out = set()
    for a in count(1):
        for b in count(a):
            offset, slope = line(a, b)
            c, remainder = divmod(target - offset, slope)
            if c < b:
                if a == b:
                    return out
                break
            if remainder == 0:
                out.add((a, b, c))


def main():
    v, e, t = [triples(i, n) for i, n in enumerate((33, 359, 1287))]
    if list(map(len, (v, e, t))) != [91, 19, 10]:
        raise AssertionError("incorrect single-invariant counts")
    for x, y in combinations((v, e, t), 2):
        if x & y != {(9, 11, 13)}:
            raise AssertionError(x & y)
    # Pairwise uniqueness is specific to the target values.
    if v & triples(1, 360) != {(9, 12, 12), (10, 10, 13)}:
        raise AssertionError("incorrect neighbouring edge count")
    print("PASS single counts 91,19,10, unique pairs at (33,359,1287), two triples at (33,360)")


if __name__ == "__main__":
    main()
