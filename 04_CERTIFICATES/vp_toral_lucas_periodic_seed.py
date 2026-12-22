#!/usr/bin/env python3
"""The three nonzero points of order two in Book 01, §01.14."""

from itertools import product

from sympy import Matrix, eye

from vp_toral_integral_conjugacy import T, require


def numfix(n):
    return (T**n - eye(2)).det()


def act(x):
    # Numerators with denominator two, reduced modulo one.
    return tuple(int(v % 2) for v in T * Matrix(x))


def seed():
    return frozenset(x for x in product(range(2), repeat=2)
                     if act(x) != x and act(act(act(x))) == x)


def main():
    signed = [numfix(n) for n in range(1, 6)]
    require(signed == [1, -1, 4, -5, 11], "signed determinants")
    # T^3-I = -2T^2 with T unimodular. These are all the fixed points.
    require(T**3 - eye(2) == -2*T**2 and abs(T.det()) == 1, "two-torsion")
    points = seed()
    require(len(points) == abs(signed[2])-abs(signed[0]) == 3, "period three")
    for x in points:
        require({x, act(x), act(act(x))} == points, "orbit from each point")
    require((0, 0) not in points and act((0, 0)) == (0, 0), "fixed point leaked")
    print(f"PASS_TORAL_LUCAS_PERIODIC_SEED  numerators={sorted(points)}  denominator=2")


if __name__ == "__main__":
    main()
