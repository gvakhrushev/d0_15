#!/usr/bin/env python3
"""D0-QUASICRYSTAL-CARRIER-FORCING-001. Check the Fibonacci example."""

from sympy import Matrix, Rational, cos, pi, simplify, sqrt, symbols

PHI = (1 + sqrt(5))/2
RULE = {"A": "AB", "B": "A"}


def inflate(word):
    return "".join(RULE[c] for c in word)


def counts(word):
    return Matrix([word.count(c) for c in RULE])


def main():
    x = symbols("x")
    m = Matrix.hstack(*(counts(image) for image in RULE.values()))
    if m.charpoly(x).as_expr() != x**2 - x - 1 or simplify(PHI**2 - PHI - 1) != 0:
        raise ArithmeticError("substitution polynomial")
    if simplify(2*cos(pi/5) - PHI) != 0:
        raise ArithmeticError("angle identity")
    word = "A"
    for n in range(1, 21):
        word = inflate(word)
        if counts(word) != m**n * Matrix([1, 0]):
            raise ArithmeticError("word and substitution matrix disagree")
    a, b = counts(word)
    if abs(a/b - PHI) >= Rational(1, 10**6):
        raise ArithmeticError("letter ratio after 20 inflations")
    # Another primitive substitution has the same count matrix.
    reversed_word = "A"
    for _ in range(20):
        reversed_word = "".join(RULE[c][::-1] for c in reversed_word)
    if word == reversed_word or counts(word) != counts(reversed_word):
        raise ArithmeticError("counts do not specify the labelled word")
    print("PASS_QUASICRYSTAL_CARRIER_FORCING Fibonacci substitution counts and angle only")


if __name__ == "__main__":
    main()
