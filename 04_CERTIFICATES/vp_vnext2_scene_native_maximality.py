#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import F, average, check, counts, degree, edges, memory, one_step, zone


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    multiplicities = [1, 2] + [zone.count(i) - 1 for i in range(3)]
    check(sorted(multiplicities) == [1, 2, 8, 10, 12], "part sizes")
    one_step()
    check(memory(True)[2] == 0 and memory(False)[2] == -F(23,480), "memory term")
    test = [int(degree[u] == 22) for u,v in edges]
    check(average(test) != average(test, [F(1, degree[u]) for u,v in edges]), "weight sensitivity")
    print("PASS_SCENE_TARGET_INTACT")
    print("FAIL_BRANCH_FORCED_REJECTED  Equality of the compressed first step leaves different returns.")
    print("PASS_VNEXT2_SCENE_NATIVE_MAXIMALITY")


if __name__ == "__main__":
    main()
