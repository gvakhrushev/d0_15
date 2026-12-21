#!/usr/bin/env python3
"""D0-TORAL-SEED-MARKOV-MAXIMALITY-NOGO-001. Labelled presentations only."""
from sympy import Matrix, eye, symbols, zeros


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    m = Matrix([[1, 1], [1, 0]])
    n = Matrix([[0, 1], [1, 1]])
    a = Matrix([[1, 1, 0], [1, 0, 0], [0, 1, 0]])
    swap = Matrix([[0, 1], [1, 0]])
    x = symbols("x")
    assert m**2 == m + eye(2)
    assert n != m and swap*m*swap == n
    assert n.trace() == m.trace() == 1 and n.det() == m.det() == -1
    assert a**3 == a**2 + a
    assert a.charpoly(x).as_expr() == x**3 - x**2 - x
    # An all-zero column makes this state inaccessible on bi-infinite paths.
    assert a.det() == 0 and a[:, 2] == zeros(3, 1) and a[:2, :2] == m
    for k in range(1, 10):
        assert (a**k).trace() == (m**k).trace() == (n**k).trace()
    print("PASS_RELABEL_NONUNIQUE  two labelled matrices, one permutation class")
    print("PASS_TRANSIENT_CONTROL  removing the third symbol restores the original matrix")
    print("PASS_TORAL_SEED_MARKOV_MAXIMALITY_NOGO")


if __name__ == "__main__":
    main()
