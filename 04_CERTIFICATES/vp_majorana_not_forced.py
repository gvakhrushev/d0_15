#!/usr/bin/env python3
"""Book 04 §04.11. Test the proposed implications on their actual carriers."""

from sympy import Matrix, eye, ones, symbols, zeros

from vp_hypercharge_anomaly_variety import BL, Y, check, free
from vp_kernel_zone_split import A, N, SUMS
from vp_omega8_center_collapse import NEG, Q8, qmul


def terminal_sectors():
    # In the group basis each column is the image of a point mass.
    left = {g: Matrix(8, 8, lambda i, j: int(Q8[i] == qmul(g, Q8[j]))) for g in Q8}
    right = {g: Matrix(8, 8, lambda i, j: int(Q8[i] == qmul(Q8[j], g))) for g in Q8}
    p0 = ones(8)/8
    p4 = (eye(8) - left[NEG])/2
    p3 = eye(8) - p0 - p4
    mean = sum((u*u for u in left.values()), zeros(8))/8
    for p, rank, trace in [(p0, 1, 1), (p4, 4, -2), (p3, 3, 3)]:
        check(p*p == p and p.rank() == rank, "wrong terminal projection")
        check(all(u*p == p*u for u in left.values()), "sector mixes under translation")
        check((p*mean).trace() == trace, "wrong square average")
    # The two-dimensional character occurs twice in the rank-four sector.
    check((p4*mean).trace()/2 == -1, "wrong indicator per copy")
    l = Matrix.hstack(*(x.vec() for x in left.values()))
    r = Matrix.hstack(*(x.vec() for x in right.values()))
    check(l.rank() == r.rank() == 8, "regular actions")
    check(l.rank() + r.rank() - l.row_join(r).rank() == 5, "intersection dimension")
    for g in Q8:
        central = all(qmul(g, h) == qmul(h, g) for h in Q8)
        check((l.row_join(right[g].vec()).rank() == 8) == central, "left algebra membership")
    check(right[Q8[2]]*right[Q8[4]] != right[Q8[4]]*right[Q8[2]], "right axis is central")


def main():
    terminal_sectors()
    check(A.rank() == SUMS.rank() == A.col_join(SUMS).rank() == 3, "zone kernel")
    check(N - A.rank() == 30 and sum(A) == 2*359, "wrong scene")
    # These charge constraints act on a different space. No map from the
    # scene kernel to the sixth field is supplied by counting edges.
    a, b, mass, extra = symbols("a b mass extra")
    x = a*Y + b*BL
    check(free(x) and x[5] == b, "charge plane")
    check(Matrix([2*x[5]]).jacobian([a, b]).rank() == 1, "bilinear neutrality")
    term = mass*(2*x[5] + extra)
    check(term.subs(extra, -2*b) == 0, "scalar can compensate the charge")
    check(term.subs({extra: 0, b: 1, mass: 1}) != 0, "charged control")
    for m in (0, 1):
        check(term.subs({extra: 0, b: 0, mass: m}) == 0, "neutrality leaves the mass free")
    print("PASS_MAJORANA_NOT_FORCED")


if __name__ == "__main__":
    main()
