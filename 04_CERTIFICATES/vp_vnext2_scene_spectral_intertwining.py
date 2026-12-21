#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import average, check, counts, edges, indicator, lift, one_step, step, subtract, vertex_step


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    one_step()
    g = indicator(0)
    expected = lift(vertex_step(g))
    check(step(lift(g), True) == expected, "all-walks intertwining")
    f = step(lift(g), False)
    check(f != expected and average(f) == vertex_step(g), "lost defect")
    hidden = subtract(f, expected)
    check(not any(average(hidden)) and any(average(step(hidden, False))), "kernel invariance")
    ones = [1] * len(edges)
    check(step(ones, False) == step(ones, True) == ones, "shared constant eigenvector")
    print("PASS_ONE_STEP_COMPRESSION")
    print("FAIL_SHARED_EIGENVALUE_REJECTED  C U J = P can hold when U J differs from J P.")
    print("MISSING_ARTIFACT  A justified operator and comparison for the required dynamics.")
    print("PASS_VNEXT2_SCENE_SPECTRAL_INTERTWINING")


if __name__ == "__main__":
    main()
