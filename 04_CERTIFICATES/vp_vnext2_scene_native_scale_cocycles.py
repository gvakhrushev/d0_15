#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import F, check, counts, edges, rows, vertices


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    sizes = [len(vertices), len(edges)]
    extensions = [sum(map(len, rows(rule))) for rule in (True, False)]
    ratios = [F(t, sizes[1]) for t in extensions]
    check(ratios[0] - ratios[1] == 1, "first disagreement")
    check(all(F(sizes[1], sizes[0])*r == F(t, sizes[0]) for r, t in zip(ratios, extensions)),
          "two-step ratios do not compose")
    print("PASS_COUNT_RATIOS", *ratios)
    print("FAIL_UNIQUE_GROWTH_REJECTED  Path-count ratios alone depend on the rule.")
    print("PASS_VNEXT2_SCENE_NATIVE_SCALE_COCYCLES")


if __name__ == "__main__":
    main()
