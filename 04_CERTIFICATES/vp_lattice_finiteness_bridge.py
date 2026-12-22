#!/usr/bin/env python3
"""D0-LATTICE-FINITENESS-BRIDGE-001. Relative lengths versus an absolute scale."""

from sympy import Matrix, Rational, simplify, symbols

from vp_quasicrystal_carrier_forcing import PHI, RULE, counts, inflate


def length(word, scale):
    return (scale * Matrix([PHI, 1])).dot(counts(word))


def main():
    a = symbols("a", positive=True)
    for letter in RULE:
        if simplify(length(inflate(letter), a) - PHI*length(letter, a)) != 0:
            raise ArithmeticError("substitution must scale both tiles by phi")
    word = "A"
    sizes = [len(word)]
    for _ in range(20):
        word = inflate(word)
        sizes.append(len(word))
    if sizes[:2] != [1, 2] or any(x+y != z for x, y, z in zip(sizes, sizes[1:], sizes[2:])):
        raise ArithmeticError("tile counts")
    n_a, n_b = counts(word)
    for ratio in (Rational(sizes[-1], sizes[-2]), n_a/n_b):
        if abs(ratio - PHI) >= Rational(1, 10**6):
            raise ArithmeticError("finite count ratio after 20 inflations")
    if simplify(length(word, 2*a) - 2*length(word, a)) != 0 or length(word, 1) == length(word, 2):
        raise ArithmeticError("two scales must give distinct physical lengths")
    if simplify(length(inflate(word), a) - PHI*length(word, a)) != 0:
        raise ArithmeticError("finite inflation law")
    # A periodic word also leaves the cell length free when only letters are supplied.
    period = "AB"
    if length(period*5, 2*a) != 2*length(period*5, a):
        raise ArithmeticError("periodic rescaling")
    print("PASS_LATTICE_FINITENESS_BRIDGE exact inflation allows arbitrary positive scale")


if __name__ == "__main__":
    main()
