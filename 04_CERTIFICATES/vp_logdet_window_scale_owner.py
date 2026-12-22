#!/usr/bin/env python3
"""Book 08 §08.12. The active plane of the degree-normalized graph Laplacian."""
from math import isqrt, prod

from sympy import Matrix, Rational as R, Symbol, diag, eye, ones, sqrt

from vp_connectivity_threshold_owner import ZONES, adjacency

LOWER, UPPER = R(3, 2)-sqrt(10)/40, R(3, 2)+sqrt(10)/40


def main():
    a = Matrix(adjacency().tolist())
    n = a.rows
    c = Matrix([[int(i == j) for j in range(3)] for i, size in enumerate(ZONES) for _ in range(size)])
    r = diag(*ZONES).inv() * c.T
    d = diag(*(a*ones(n, 1)))
    full = eye(n) - d.inv()*a
    quotient = r*a*c
    degrees = [n-size for size in ZONES]
    m = diag(*degrees).inv()*quotient
    lap = eye(3)-m
    active = Matrix([[R(3, 2), R(1, 16)], [R(1, 10), R(3, 2)]])
    x = Matrix([[-132, 55], [-24, -120], [132, 66]])
    y = Matrix([[-R(31, 7898), R(1, 4308), R(175, 47388)], [R(13, 3949), -R(2, 359), R(9, 3949)]])
    pi = Matrix([[size*degree for size, degree in zip(ZONES, degrees)]])
    stationary = ones(3, 1)*pi/718
    if not (r*c == eye(3) and full*c == c*lap and pi*m == pi and lap*x == x*active
            and y*x == eye(2) and x*y == eye(3)-stationary
            and stationary == (160*m**2+160*m+39*eye(3))/359
            and full == eye(n)-c*r+c*x*active*y*r):
        raise AssertionError("Wrong lift, stationary projection or similarity")
    t = Symbol("t")
    p = 160*t**2-480*t+359
    q = t**3-359*t-2574
    if (160*active.charpoly(t).as_expr() != p or quotient.charpoly(t).as_expr() != q
            or 160*lap.charpoly(t).as_expr() != (t*p).expand()
            or R(prod(degrees), 2*n) != 160 or sum(a) != 2*359):
        raise AssertionError("Wrong polynomials, edge count or normalization")
    bezout = ((-9017440*t**2+66066720*t+3455694001)*p+(1442790400*t-14899046400)*q)
    if bezout.expand() != 39590739579959 or any(p.subs(t, root).expand() for root in (LOWER, UPPER)):
        raise AssertionError("Wrong Bezout constant or window roots")
    # sqrt(10)=a+b sqrt(5) would give 2ab=0, hence a^2=10 or b^2=2.
    # A rational square root of an integer must be an integer.
    if any(isqrt(k)**2 == k for k in (10, 2)) or isqrt(9)**2 != 9:
        raise AssertionError("Square or nonsquare control failed")
    print("PASS_NORMALIZED_ACTIVE_SCENE", LOWER, UPPER)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
