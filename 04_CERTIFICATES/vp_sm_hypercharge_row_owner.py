#!/usr/bin/env python3
"""D0-SM-HYPERCHARGE-ROW-OWNER-001. Solve before comparing to a reference."""
from sympy import Matrix, expand, ilcm, linsolve, solve, symbols

from vp_hypercharge_anomaly_variety import BL, LINEAR, MULT, Y, check, free

FIELDS = ("Q", "u", "d", "L", "e")


def Yof(a, t):
    return dict(zip(FIELDS, (a, -a + t, -a - t, -3*a, 6*a)))


def lin(row):
    q, u, d, lepton, e = (row[k] for k in FIELDS)
    return 2*q + u + d, 3*q + lepton, 6*q + 3*u + 3*d + 2*lepton + e


def cubic(row):
    return sum(m * row[k]**3 for m, k in zip(MULT, FIELDS))


def solve_five():
    # Fix q=a and u=t-a. The u,d order is still free at this stage.
    a, t = symbols("a t")
    q, u, d, lepton, e = unknowns = symbols("q u d l e")
    linear = LINEAR[:, :5]
    check(linear.rank() == 3, "linear kernel dimension")
    constraints = [*(linear * Matrix(unknowns)), q-a, u+a-t]
    family, = linsolve(constraints, unknowns)
    row = dict(zip(FIELDS, family))
    check(row == Yof(a, t) and all(expand(x) == 0 for x in lin(row)), "linear solve")
    poly = cubic(row)
    check(expand(poly + 18*a*(t-3*a)*(t+3*a)) == 0, "three rays")
    degenerate = Yof(0, t)
    check(cubic(degenerate) == 0 and degenerate["e"] == 0, "zero doublet branch")

    # Unit positron charge already excludes the degenerate ray.
    scale, = solve(row["e"]-1, a)
    roots = solve(poly.subs(a, scale), t)
    rows = [Yof(scale, root) for root in roots]
    check(len(rows) == 2 and rows[0]["u"] == rows[1]["d"] and rows[0]["u"] != rows[1]["u"],
          "normalization alone must leave both singlet orders")
    chosen, = (x for x in rows if x["u"] < x["d"])
    return Matrix([chosen[k] for k in FIELDS])


def main():
    solved = solve_five()
    check(solved == Y[:5, :], "reference mismatch")
    check(ilcm(*(y.q for y in solved)) == 6, "least common denominator")
    restricted = dict(zip(FIELDS, BL))
    check(free(BL) and lin(restricted)[-1] == cubic(restricted) == -1, "missing sixth field")
    check(cubic(dict(zip(FIELDS, solved), e=0)) != 0, "neutralized positron")
    print("PASS_SM_HYPERCHARGE_ROW_OWNER three rays, two normalized rows, one ordered row")


if __name__ == "__main__":
    main()
