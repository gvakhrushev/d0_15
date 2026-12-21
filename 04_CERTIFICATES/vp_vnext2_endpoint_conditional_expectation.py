#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import F, average, check, counts, degree, edges, lift


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    uniform_origins = [F(1, degree[u]) for u, v in edges]
    observable = [int(degree[u] == 22) for u, v in edges]
    for weights in (None, uniform_origins):
        check(average(lift(degree), weights) == degree, "endpoint recovery")
        expected = average(observable, weights)
        check(average(lift(expected), weights) == expected, "projection")
    a, b = average(observable)[0], average(observable, uniform_origins)[0]
    check((a, b) == (F(11, 24), F(10, 23)), "measure dependence")
    print("PASS_ENDPOINT_RECOVERY  C J = I on endpoint data.")
    print("FAIL_MEASURE_INDEPENDENCE_REJECTED", a, b)
    print("MISSING_ARTIFACT  Derive the physical history law.")
    print("PASS_VNEXT2_ENDPOINT_CONDITIONAL_EXPECTATION")


if __name__ == "__main__":
    main()
