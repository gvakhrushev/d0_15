"""Independent finite replay of cubic_minimum in D0.Synthesis.ZoneCountCompleteness."""
from fractions import Fraction

from comparison_statistics import constrained_partitions, moment, require


def cube_sum(parts):
    return moment(parts, 3)


def main():
    parts = sorted(constrained_partitions(33, 371), key=cube_sum)
    require(len(parts) == 17 and parts[:2] == [(9, 11, 13), (1, 8, 9, 15)], "leading partitions")
    require(list(map(cube_sum, parts[:2])) == [4257, 4617], "cube sums")
    require(Fraction(cube_sum(parts[0]), 33**3) == Fraction(43, 363), "third moment")
    require(33**2 - 371 == 718 and 6 * 9 * 11 * 13 == 7722, "graph traces")
    archives = [p for p in parts if p[0] >= 2]
    require(set(archives) == {
        (9, 11, 13), (3, 4, 11, 15), (3, 5, 9, 16),
        (2, 2, 5, 7, 17), (2, 3, 3, 3, 4, 18),
    }, "no singletons")
    require(cube_sum(archives[1]) == 4797, "runner-up without singletons")
    require([p for p in archives if len(set(p)) == len(p)] == [
        (9, 11, 13), (3, 4, 11, 15), (3, 5, 9, 16),
    ], "distinct sizes")

    # The original polynomial check had a finite range. Lean proves the
    # inequality for every m >= 9. The same shortcut fails at m = 8, t = 1.
    for m in range(9, 31):
        for t in range(1, m-2):
            f = t * (2*t - 2*m - 1)**2
            chord = (m-3-t) * (2*m-1)**2 + (t-1) * 49*(m-3)
            gap = (m-4)*(t-1)*(m-3-t)*(4*(m-t)+12)
            require((m-4)*f == chord + gap and f > 35*m-32, (m, t))
    require((2*8-1)**2 <= 35*8-32, "small m control")
    for m in range(3, 13):
        candidates = constrained_partitions(3*m, 3*m*m + 8)
        bound = 3*m**3 + 24*m
        winners = [p for p in candidates if cube_sum(p) <= bound]
        require(winners == [(m-2, m, m+2)] and cube_sum(winners[0]) == bound, m)
    print("PASS unique cubic minimum (9,11,13), 17 candidates, runner-up gap 360")
    print("PASS direct enumeration m=3..12 and polynomial check m=9..30")


if __name__ == "__main__":
    main()
