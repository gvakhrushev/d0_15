#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import F, check, counts, memory, one_step


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    one_step()
    for v, expected in [(0, F(23, 480)), (9, F(9, 24*22) + F(13, 20*22)),
                        (20, F(9, 24*20) + F(11, 22*20))]:
        check(memory(True, v) == (expected, expected, 0), "unrestricted defect")
        check(memory(False, v) == (0, expected, -expected), "non-backtracking defect")
    print("PASS_LEADING_MEMORY_COEFFICIENT  C U (I-JC) U J differs on all three vertex classes.")
    print("FAIL_ONE_STEP_SUFFICIENCY_REJECTED  Equal C U J does not fix the second step.")
    print("MISSING_ARTIFACT  Physical transfer and the full reduced resolvent.")
    print("PASS_VNEXT2_SCENE_NATIVE_FESHBACH_LIFT")


if __name__ == "__main__":
    main()
