#!/usr/bin/env python3
"""The three-state presentation has a removable state. Book 06, §06.30a.1."""

from sympy import Matrix, eye, symbols, zeros

from vp_toral_integral_conjugacy import M, require


def main():
    swap = Matrix([[0, 1], [1, 0]])
    n = Matrix([[0, 1], [1, 1]])
    a = Matrix([[1, 1, 0], [1, 0, 0], [0, 1, 0]])
    r, s = a[:, :2], eye(3)[:2, :]
    require(n != M and swap*M*swap == n, "symbol exchange")
    require(min(r) >= 0 and min(s) >= 0 and r*s == a and s*r == M, "elementary step")
    require(M**2 == M + eye(2) and a**3 == a**2 + a, "polynomial identities")
    require(a[:, 2] == zeros(3, 1), "third state accessible")
    z = symbols("z")
    require((eye(3)-z*a).det() == (eye(2)-z*M).det() == 1-z-z**2, "zeta denominator")
    bad = a.copy()
    bad[2, 2] = 1
    require((eye(3)-z*bad).det() != 1-z-z**2, "new periodic state undetected")
    print("PASS_TORAL_SEED_MARKOV_MAXIMALITY_NOGO  same zeta, different labels")


if __name__ == "__main__":
    main()
