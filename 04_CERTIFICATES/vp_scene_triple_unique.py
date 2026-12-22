#!/usr/bin/env python3
"""D0-SCENE-TRIPLE-UNIQUE-001. Check the hypotheses of the Lucas argument."""
from window_forcing_check import admissible_levels, check, lucas


def main():
    check([lucas(i) for i in range(7)] == [2, 1, 3, 4, 7, 11, 18], "Lucas indexing")
    levels = list(admissible_levels(9, 13))
    check(levels == [5], levels)
    centre = lucas(levels[0])
    check((centre - 2, centre, centre + 2) == (9, 11, 13), "step-two ladder")
    check(not list(admissible_levels(10, 10)), "non-Lucas centre 10")
    check(list(admissible_levels(9, 29)) == [5, 6, 7], "wide window")
    steps = {d for d in range(1, 12) if (9 + d) % 2 == 9 % 2}
    check(4 in steps and 1 not in steps, "parity alone")
    check({d for d in steps if not 9 < centre < 9 + d} == {2}, "no skipping")
    print("PASS_SCENE_TRIPLE_UNIQUE for a step-two ladder with a Lucas centre in [9,13]")


if __name__ == "__main__":
    main()
