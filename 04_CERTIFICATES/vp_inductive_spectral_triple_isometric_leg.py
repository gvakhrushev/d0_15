#!/usr/bin/env python3
"""Replay Book 02 §02.15.2 on finite word spaces. The physical tower stays open."""
from fractions import Fraction
from itertools import combinations


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def levels(steps):
    """Order words by last digit, with each descendant retaining its prefix order."""
    zero, one = ["0"], ["1"]
    for _ in range(steps + 1):
        yield zero, one
        zero, one = [w + "0" for w in zero + one], [w + "1" for w in zero]


def grade(word):
    # Both one-letter words have grade zero. Record the last appended 1.
    return max(0, word.rfind("1"))


def matrix(n, m, entry):
    return [[entry(i, j) for j in range(m)] for i in range(n)]


def eye(n):
    return matrix(n, n, lambda i, j: int(i == j))


def diag(v):
    return matrix(len(v), len(v), lambda i, j: v[i] if i == j else 0)


def adj(j):
    return [list(c) for c in zip(*j)]  # all entries in these tests are rational


def mul(a, b):
    check(len(a[0]) == len(b), "noncomposable matrices")
    return [[sum(x * y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def isometry(j):
    return mul(adj(j), j) == eye(len(j[0]))


def compatible(d, e, j):
    return (len(j) == len(e) and len(j[0]) == len(d) and isometry(j)
            and mul(mul(adj(j), diag(e)), j) == diag(d))


def word_inclusion(words, longer):
    return [[int(v == w + "0") for w in words] for v in longer]


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Allowed words, last new 1, inclusion by appending 0.")
    pairs = list(levels(4))
    dims = [len(x + y) for x, y in pairs]
    check(dims == [2, 3, 5, 8, 13], "path dimensions")
    print("PASS_TOWER_DIMS", dims)
    for n, ((x, y), (u, v)) in enumerate(zip(pairs, pairs[1:])):
        words, longer = x + y, u + v
        d, e = list(map(grade, words)), list(map(grade, longer))
        j = word_inclusion(words, longer)
        check(e == d + [n + 1] * len(x), "increment multiplicity")
        check(compatible(d, e, j), "isometry or Dirac compression")
        check(mul(diag(e), j) == mul(j, diag(d)), "Dirac intertwining")
        print(f"PASS_LEVEL_{n}  {len(words)} -> {len(longer)}")
    print("PASS_ISOMETRIC_DIRAC_COMPATIBLE_JN")

    # A Rayleigh quotient of a compression must lie between the endpoint eigenvalues.
    d, e = [0, 0, 5], [1, 2, 3, 4]
    check(min(d) < min(e) and max(d) > max(e), "lost extremal obstruction")
    for cols in combinations(range(len(e)), len(d)):
        selection = matrix(len(e), len(d), lambda i, j: int(i == cols[j]))
        check(not compatible(d, e, selection), "impossible compression accepted")
    print("PASS_CONTROL_NONNESTING  Both extremal bounds fail for the planted pair.")

    # Absence of an eigenvalue alone does not rule out compression.
    j = [[Fraction(3, 5)], [Fraction(4, 5)]]
    check(compatible([16], [0, 25], j), "non-nested compression rejected")
    check(mul(diag([0, 25]), j) != mul(j, diag([16])), "compression conflated with intertwining")
    print("PASS_COMPRESSION_WITHOUT_NESTING")
    print("PASS_INDUCTIVE_SPECTRAL_TRIPLE_ISOMETRIC_LEG")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
