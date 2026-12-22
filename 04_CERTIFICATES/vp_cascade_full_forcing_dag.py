#!/usr/bin/env python3
"""Book 01 §01.6.1c. Compute the support, memory and capacity examples."""
from itertools import product
from math import isqrt

from sympy import sqrt

from vp_independent_detection_repair_grammar import orbit, supports


def support(test):
    """Vary one history bit at fixed membership, value and other history."""
    records = list(product((False, True), repeat=3))
    used = set()
    for x, y in product(records, repeat=2):
        if test(x, y) != test((*x[:2], not x[2]), y):
            used.add(0)
        if test(x, y) != test(x, (*y[:2], not y[2])):
            used.add(1)
    return frozenset(used)


def check_supports():
    tests = (lambda x, y: x[0] == y[0], lambda x, y: x[2],
             lambda x, y: y[2], lambda x, y: x[2] == y[2])
    observed = [support(test) for test in tests]
    if observed != supports(2) or list(map(len, observed)) != [0, 1, 1, 2]:
        raise AssertionError("unexpected dependence of a comparison on its arguments")
    for a, b in product(observed, repeat=2):
        if (a in orbit(b, 2)) != (len(a) == len(b)):
            raise AssertionError("labels and arity")
    same, different = (support(lambda x, y: tests[1](x, y) == other(x, y)) for other in tests[1:3])
    if (len(same), len(different)) != (0, 2):
        raise AssertionError("lost the relative alignment of two rank-one tests")


def record(word):
    value, count = 0, 0
    for op in word:
        value += op == "W"
        count += 1
    return value, count


def check_memory():
    scale = (1 + sqrt(5))/2
    if scale.is_irrational is not True:
        raise AssertionError("expected a nonrational scale")
    a, b = record("R"), record("RR")
    if (scale, a[0]) != (scale, b[0]) or a == b:
        raise AssertionError("expected a lost read count even with the scale")
    if record("RW") != record("WR"):
        raise AssertionError("the counters cannot encode the order")


def check_filling():
    def boundary(coefficients):
        return (sum(coefficients),)*3
    cycle = (1, 1, 1)
    if (boundary(()) != (0, 0, 0) or boundary((0,)) == cycle
            or boundary((1,)) != cycle or boundary((-1,)) == cycle):
        raise AssertionError("incorrect three-edge boundary")


def sizes(edge_defect, triangle_defect):
    """For a positive edge defect the equations fix d² and then m. No search cutoff."""
    if edge_defect <= 0:
        raise ValueError("the reduction uses nonzero positive spread")
    d = isqrt(edge_defect)
    m, remainder = divmod(triangle_defect, edge_defect)
    if d*d != edge_defect or remainder or m <= d:
        return None
    a, b, c = m-d, m, m+d
    if (3*m*m - a*b - a*c - b*c, m**3 - a*b*c) != (edge_defect, triangle_defect):
        raise AssertionError("the proposed sizes fail the original equations")
    return a, b, c


def main():
    check_supports()
    check_memory()
    check_filling()
    # The roles, capacity and dyad size are inputs to this calculation.
    roles, capacity, dyad = 4, 44, 2
    predicted = tuple(capacity//roles + (r-1)*dyad for r in range(3))
    if sizes(roles, capacity) != predicted or predicted != (9, 11, 13):
        raise AssertionError("inconsistent capacity rule")
    if sizes(5, capacity) is not None or sizes(roles, 43) is not None:
        raise AssertionError("accepted nonsquare or nonintegral data")
    if sizes(1, 11) != (10, 11, 12):
        raise AssertionError("ignored changed capacity inputs")
    print("Four labelled supports, three individual orbits, joint alignment needed.")
    print("PASS_CASCADE_FULL_FORCING_DAG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
