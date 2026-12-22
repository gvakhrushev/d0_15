#!/usr/bin/env python3
"""D0-PHI-CYLINDER-TRACE-UNIQUE-001. Exact normalized Perron weights.

The stationary refinement equation is pi M = phi pi. A shift-invariant
measure on the space forbidding bb need not be the Fibonacci measure.
Even the correct one-letter frequencies leave higher cylinders open.
"""
from fractions import Fraction as F

from golden_arithmetic import mul, positive, powphi

ZERO = (F(0), F(0))
ONE, PHI, P, P2 = (powphi(n) for n in (0, 1, -1, -2))
M = ((1, 1), (1, 0))


def add(*xs):
    return sum(x[0] for x in xs), sum(x[1] for x in xs)


def scale(c, x):
    return c * x[0], c * x[1]


def require(ok, msg):
    if not ok:
        raise AssertionError(msg)


def refine(pi):
    return tuple(add(*(scale(M[i][j], pi[i]) for i in range(2))) for j in range(2))


def perron(pi):
    return add(*pi) == ONE and refine(pi) == tuple(mul(PHI, x) for x in pi)


def periodic_frequency(period, word):
    repeats = period * (1 + (len(word) + len(period) - 1) // len(period))
    return F(sum(repeats.startswith(word, i) for i in range(len(period))), len(period))


def main():
    print("D0-PHI-CYLINDER-TRACE-UNIQUE-001. Two-letter refinement and invariant-measure controls")
    square = [[sum(M[i][k] * M[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    require(all(x > 0 for row in square for x in row), "Primitivity")
    pi = (P, P2)
    require(all(positive(x) for x in pi) and perron(pi), "Normalized positive Perron equation")
    # x+y=1 and (x,y)M=phi(x,y) force 1=phi*x, hence x=p, y=1-p.
    require(M[0][0] == M[1][0] == 1 and mul(P, PHI) == ONE, "First coordinate")
    require(tuple(mul(P, x) for x in refine(pi)) == pi, "Refinement compatibility")
    # On diagonal observables the trace weights are pi.
    def expectation(a, b):
        return add(*(mul(w, mul(x, y)) for w, x, y in zip(pi, a, b)))
    require(expectation(pi, pi[::-1]) == expectation(pi[::-1], pi), "Diagonal trace")
    require(not perron((scale(F(1, 2), ONE),) * 2), "Uniform weights fail the eigen-equation")
    require(not perron((P, scale(2, P2))), "Reweighting changes normalization")
    print("PASS_NORMALIZED_PERRON  pi=(phi^-1,phi^-2), pi M=phi pi, M^2>0")

    # Mix the uniform orbit measures of ...aaa... and ...abab... .
    alt = scale(2, P2)
    const = add(ONE, scale(-1, alt))
    require(positive(alt) and positive(const), "Both weights must be positive")

    def measure(w):
        return add(scale(periodic_frequency("a", w), const),
                   scale(periodic_frequency("ab", w), alt))

    require((measure("a"), measure("b")) == pi, "One-letter frequencies")
    require(measure("bb") == ZERO and positive(measure("aaa")), "Cylinder separation")
    for word in ("a", "b", "aa", "ab", "ba", "bb", "aaa", "aba"):
        require(measure(word) == add(*(measure(c + word) for c in "ab"))
                == add(*(measure(word + c) for c in "ab")), "Stationary cylinder marginals")
    print("PASS_SHIFT_CONTROL  same letters, bb absent, positive aaa mass outside the Fibonacci hull")
    print("PASS_PHI_CYLINDER_TRACE_UNIQUE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
