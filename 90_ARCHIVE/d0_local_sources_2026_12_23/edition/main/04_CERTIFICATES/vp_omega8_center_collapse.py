#!/usr/bin/env python3
"""D0-OMEGA8-CENTER-001. Centre and commutators for the specified signed units."""


def qmul(x, y):
    a1, b1, c1, d1 = x
    a2, b2, c2, d2 = y
    return (
        a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2,
        a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
        a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2,
        a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2,
    )


def qinv(x):                      # unit quaternion inverse = conjugate
    a, b, c, d = x
    return (a, -b, -c, -d)


Q8 = [(1, 0, 0, 0), (-1, 0, 0, 0),
      (0, 1, 0, 0), (0, -1, 0, 0),
      (0, 0, 1, 0), (0, 0, -1, 0),
      (0, 0, 0, 1), (0, 0, 0, -1)]
ONE, NEG = (1, 0, 0, 0), (-1, 0, 0, 0)


def check_center():
    if len(set(Q8)) != 8 or any(qmul(a, b) not in Q8 for a in Q8 for b in Q8):
        raise AssertionError("Invalid signed units")
    center = {q for q in Q8 if all(qmul(q, r) == qmul(r, q) for r in Q8)}
    commutators = {qmul(qmul(a, b), qmul(qinv(a), qinv(b))) for a in Q8 for b in Q8}
    if center != {ONE, NEG} or commutators != center:
        raise AssertionError("Incorrect centre or commutator set")
    i, j = Q8[2], Q8[4]
    if qmul(i, j) != Q8[6] or qmul(j, i) != Q8[7] or i in center:
        raise AssertionError("Imaginary-unit control failed")
    cosets = {frozenset(qmul(z, a) for z in center) for a in Q8}
    if len(cosets) != 4 or any(qmul(q, q) not in center for q in Q8):
        raise AssertionError("The central quotient must be elementary abelian of order four")
    return center


if __name__ == "__main__":
    check_center()
    print("PASS_OMEGA8_CENTER_COLLAPSE")
