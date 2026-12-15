"""Condition certificate for the seven-slot exchange tests on one SITE.

Each slot is one opaque bit, independent of the other slots given the
setting. Reader effects on arbitrary DATA are fixed across tests. A copied
law means a new independent preparation, never a copy of an unknown state.
The calculation assumes access to the controls, including complements and
private mixtures. It does not certify their compilation, prices or admission.
"""
from itertools import product
from math import isqrt

import numpy as np


# Exact pairs denote a + b*p with p^2 = 1-p.
zero, one, p = (0, 0), (1, 0), (0, 1)
bits = (zero, one)


def need(condition, label):
    if not condition:
        raise ArithmeticError(label)


def sub(x, y):
    return x[0]-y[0], x[1]-y[1]


def mul(x, y):
    a, b = x
    c, d = y
    return a*c+b*d, a*d+b*c-b*d


def pairs(r, s):
    # Equal differences. In the third test use a fresh private choice for
    # each bit, so the joint law is the product of the two mixed laws.
    other = sub(one, s), sub(one, r)
    mixed = tuple(sub(y, mul(p, sub(y, x))) for x, y in zip((r, s), other))
    return (r, s), other, mixed


def controls():
    # Order a,b,c,x+,x-,y+,y-. The tests use only nulls and exchanges.
    equal = (*bits, p)
    for a, b, c in product(bits, repeat=3):
        for x, y in product(equal, repeat=2):
            yield a, b, c, x, x, y, y
    for d, z in product(equal, repeat=2):
        for h, i, j in product(bits, repeat=3):
            yield d, h, d, z, z, i, j
            yield h, d, d, i, j, z, z
    for a, b in product(bits, repeat=2):
        for c in (p, sub(one, p)):
            for x, y in product(pairs(a, c), pairs(c, b)):
                yield a, b, c, *x, *y
                yield a, b, c, *x[::-1], *y[::-1]


# A fixed set of row indices chosen by pivoting, then increasing the volume
# of the selected minor. Only the resulting exact certificate matters.
MINOR = (
    0, 1, 2, 3, 7, 8, 16, 45, 56, 57, 58, 61, 69, 71, 74, 146, 159, 162,
    163, 164, 165, 166, 167, 168, 169, 170, 174, 178, 182, 198, 202, 215,
    227, 231, 240, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 259,
    263, 362, 366, 369, 437, 438, 448, 488, 489, 490, 493, 497, 512, 539,
    551, 558, 567, 568, 572, 573, 575, 582, 584, 587, 621, 623, 624, 626,
    628, 629, 630, 693, 713, 719, 774, 810, 811, 812, 813, 814, 815, 816,
    817, 818, 820, 827, 828, 846, 848, 850, 863, 881, 882, 891, 892, 893,
    894, 895, 896, 897, 898, 899, 900, 905, 915, 927, 938, 956, 999, 1000,
    1004, 1005, 1007, 1008, 1014, 1019, 1037, 1052, 1054, 1059, 1062,
)


def agreement():
    """Use the same attenuation t, with independent draws in each slot.

    Copy a law with probability t, otherwise use a fresh background law.
    Both comparisons predict the same nonzero difference ratio 1/t.
    Neither preparation nor row selection divides by an observed span.
    """
    p2 = mul(p, p)
    p4 = mul(p2, p2)
    p6 = mul(p2, p4)
    levels = (zero, p4, p2, p, sub(one, p4), one)
    for i, j, k in product(range(len(levels)), repeat=3):
        if not (i > k > j or i < k < j):
            continue
        a, b, c = levels[i], levels[j], levels[k]
        for t, s, r in product((p6, p, sub(one, p6)), (zero, p, one), (zero, p, one)):
            def channel(x, background):
                return sub(background, mul(t, sub(background, x)))

            xp, xm = channel(a, s), channel(c, s)
            yp, ym = channel(c, r), channel(b, r)
            need(xp != xm and yp != ym, "nonzero reference spans")
            need(sub(xp, xm) == mul(t, sub(a, c)) and sub(yp, ym) == mul(t, sub(c, b)),
                 "same attenuation on the two signed differences")
            yield a, b, c, xp, xm, yp, ym


def law(setting):
    row = [one]
    for q in setting:
        row = [mul(w, x) for w in row for x in (sub(one, q), q)]
    return row


def xi(a, b, c, xp, xm, yp, ym):
    return (a-c)*(yp-ym)+(b-c)*(xp-xm)


def certificate(tests, anchor, bound):
    # Use the unscaled seven-bit polynomial as a null-vector check, never
    # as a condition for generating a neutral row.
    n = len(tests)
    tests = [*tests, anchor]
    # Object matrices use Python integers, so exact products cannot overflow.
    A, B = np.array([law(test) for test in tests], dtype=object).transpose(2, 0, 1)
    need((A.sum(axis=1) == 1).all() and (B.sum(axis=1) == 0).all(), "unit masses")
    kernel = np.array([xi(*s) for s in product((0, 1), repeat=7)], dtype=object)
    need((A @ kernel).tolist() == [0]*n+[1] and not (B @ kernel).any(),
         "Xi vanishes on every neutral test and has positive unit anchor")

    # Floating point proposes a dyadic left inverse only. All acceptance
    # checks below use exact bounds, including both parts of each residual.
    scale = 2**22
    unit = 2**128
    lo = (isqrt(5*unit**2)-unit)//2
    need(lo**2+lo*unit < unit**2 < (lo+1)**2+(lo+1)*unit, "golden enclosure")
    # Reduce cancellation in conjugate coefficients before conversion.
    approx = (unit*A+lo*B).astype(float)/float(unit)
    candidate = np.linalg.lstsq(approx.T, np.eye(128), rcond=None)[0].T
    witness = np.rint(scale*candidate).astype(np.int64).tolist()
    W = np.array(witness, dtype=object)
    size = max(abs(W).sum(axis=1))
    if bound == 170:
        need(2*size < 339*scale, "left inverse norm below 169.5")
    U = W @ A-scale*np.eye(128, dtype=int).astype(object)
    V = W @ B
    upper = max((abs(unit*U+lo*V)+abs(V)).sum(axis=1))
    need(1000*upper < unit*scale, "left inverse defect below 0.001")
    # For discrepancies E of the 128 effects, with any common operator
    # norm, (1-defect) max ||E|| <= ||W/scale|| max ||test discrepancy||.
    # Thus the augmented table has rank 128 and the neutral one rank 127.
    # Every further product input is a convex combination of its corners.
    need(size*unit < bound*(unit*scale-upper), "uniform effect bound")
    print(f"{n} neutral rows, rank 127. Unit anchor gives rank 128. "
          f"W norm {size/scale:.7f}, defect < 0.001, uniform error <= {bound} eta.")


def certify():
    tests = list(controls())
    need(len(tests) == 72+144+144, "three neutral families")
    certificate(tests, (one, zero, zero, zero, zero, one, zero), 170)
    tests = list(agreement())
    need(len(tests) == 1080 and len(set(MINOR)) == 127, "agreement test sizes")
    anchor = (one, zero, zero, one, zero, one, zero)
    certificate([tests[i] for i in MINOR], anchor, 3750)
    certificate(tests, anchor, 2750)
    print("Conditional seven-slot DATA effects. GR_closed=false")


if __name__ == "__main__":
    certify()
