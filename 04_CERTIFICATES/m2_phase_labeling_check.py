#!/usr/bin/env python3
"""Pointed shell of §05.8.V. All tables and compressed matrices use exact arithmetic.

Indices 0..7 are adjacent signed pairs (+1,-1,+i,-i,+j,-j,+k,-k).
Index 8 is the added point. This is a detector convention. Landing on
the graph slots is an additional map.
"""

from itertools import permutations
from math import factorial

from sympy import Matrix, Rational, cyclotomic_poly, diag, eye, ones, rem, symbols, zeros

from vp_omega8_center_collapse import Q8, qinv, qmul


def require(test, reason):
    if not test:
        raise AssertionError(reason)


def perm_matrix(p):
    require(sorted(p) == list(range(len(p))), "expected a permutation")
    return eye(len(p))[:, list(p)]


def labels():
    idx = range(8)
    mul = [[Q8.index(qmul(x, y)) for y in Q8] for x in Q8]

    def respects(p):
        return all(p[mul[x][y]] == mul[p[x]][p[y]] for x in idx for y in idx)

    squares = [mul[x][x] for x in idx]
    require(set(squares) == {0, 1} and all(squares[x] == 0 for x in squares), "exponent")
    require(squares[1] == 0 and squares[2:] == [1]*6, "unique involution")
    # Book B,C,D are i,j,k. The typed cocycle orders D,C,B as i,j,k.
    require(not respects([0,1,6,7,4,5,2,3]) and respects([0,1,6,7,4,5,3,2]), "axis sign")

    weak, aut = set(), set()
    for p in permutations(idx):
        if p[:2] == (0,1) and all(p[i]//2 == i//2 for i in idx):
            weak.add(p)
        if respects(p):
            aut.add(p)
    inner = {tuple(Q8.index(qmul(qmul(g,x),qinv(g))) for x in Q8) for g in Q8}
    middle = weak & aut
    strong = {p for p in middle if p[2::2] == (2,4,6)}
    require(len(aut) == 24 and middle == inner, "pair stabilizer")
    require({p for p in weak if mul[mul[p[2]][p[4]]][p[6]] == 1} == middle, "triple sign")
    for group, size in ((weak, 8), (middle, 4), (strong, 1)):
        require(len(group) == size, "residual order")
        for p in group:
            require({tuple(p[i] for i in q) for q in group} == group, "transitivity")
            require(all(i//2 == p[i]//2 for i in idx), "typed coarse readout")
            require(sum(i != p[i] for i in idx) % 2 == 0, "single unpaired move")
        print(f"Residual order {size}, classes of anchored cyclic lists {factorial(8)//size}")
    return weak


def blocks(changes):
    point = eye(9)[:, 8]
    unit = ones(9, 1) - point
    z = perm_matrix([i ^ 1 for i in range(8)] + [8])
    w, e0, e4 = point*point.T, unit*unit.T/8, (eye(9)-z)/2
    e3 = eye(9) - w - e0 - e4
    avg = ones(9)/9
    vector = 8*point - unit
    contrast = vector * vector.T / 72
    for sectors in ((w,e0,e3,e4), (avg,contrast,e3,e4)):
        require(sum(sectors, zeros(9)) == eye(9), "resolution")
        require([p.rank() for p in sectors] == [1,1,3,4], "ranks")
        for i,p in enumerate(sectors):
            require(p == p.T and all(p*q == (p if i == j else zeros(9))
                                     for j,q in enumerate(sectors)), "orthogonal projectors")
    chars = [Matrix([1 if i//2 in (0,r) else -1 for i in range(8)] + [0])
             for r in (1,2,3)]
    require(sum((x*x.T/8 for x in chars), zeros(9)) == e3, "characters")
    for p in changes:
        m = perm_matrix(p+(8,))
        require(all(m*x == x for x in chars), "even characters")
        require(all(m*b == b*m for b in (w, e0, e3, e4, avg, contrast)), "sign change")
    require(avg*z*(eye(9)-avg) == zeros(9), "central flip leaks")
    return chars


def response(d):
    """Solve on the actual one-dimensional channel reached from the mean."""
    u = diag(*d)
    e = ones(9,1)/3
    p = e*e.T
    q = eye(9) - p
    v = q*u*e
    ratio = -(e.T*u*e)[0]
    energy = (v.T*v)[0]
    require(v != zeros(9,1) and q*u*q*v == ratio*v, "compressed transfer")
    require((p*u*q).norm()**2 == energy and abs(ratio) < 1, "coupling")
    return energy, ratio, energy/(1-ratio)


def tick(chars):
    positive = (Rational(80,81), Rational(-1,9), Rational(8,9))
    negative = (Rational(80,81), Rational(1,9), Rational(10,9))
    for x in chars + [Matrix([1,-1]*4 + [0])]:
        for sign, want in ((1, positive), (-1, negative)):
            d = list(x[:8]) + [sign]
            require(response(d) == want, "point extension sign")
            require(response(d[::-1]) == want, "slot reversal")
    require(response([1]*6+[-1]*3)[0] == Rational(72,81), "split control")
    # The rest of the 33 slots carry identity, leaving eigenvalue 1 on
    # the untouched zero-mean directions though the reached channel contracts.
    u = diag(*list(chars[0][:8]), -1, eye(24))
    p = diag(*(ones(n)/n for n in (9,11,13)))
    q = eye(33)-p
    v = eye(33)[:,9] - eye(33)[:,10]
    require(q*u*q*v == v and p*u*q*v == zeros(33,1), "untouched direction")
    require((p*u*q).norm()**2 == negative[0], "padding")
    print(f"Point +1 and -1 give {positive} and {negative}")


def cyclic_comparators():
    # In the Fourier basis the phase diagonal shifts frequency by one.
    # Deleting mode zero cuts the cycle. This requires a chosen cyclic order.
    shifts = []
    masks = []
    for n in (9,11,13):
        shift = perm_matrix(list(range(1,n))+[0])
        require(sum((shift**k for k in range(n)), zeros(n)) == ones(n), "orbit mean")
        shifts.append(shift)
        masks.append(diag(0, *([1]*(n-1))))
    u, q = diag(*shifts), diag(*masks)
    require((q*u*q)**12 == zeros(33) and (q*u*q)**11 != zeros(33), "nilpotency index")
    require(((eye(33)-q)*u*q).norm()**2 == 3, "three channels")
    require(((eye(9)-masks[0])*shifts[0]*masks[0]).norm()**2 == 1, "9-cycle")
    x = symbols("x")
    # Repeating 1 instead of a primitive ninth root x changes the compressed
    # trace by 8(1-x)/9. This is nonzero, so the new operator is not nilpotent.
    require(rem(8*(1-x), cyclotomic_poly(9,x), x) != 0, "repeated phase")
    step = shifts[0]
    centered = eye(9)-ones(9)/9
    twice = centered*(step+step.T)*centered
    require(twice.charpoly(x).as_expr() == (x*(x+1)**2*(x**3-3*x+1)**2).expand(),
            "symmetric cycle spectrum")


if __name__ == "__main__":
    tick(blocks(labels()))
    cyclic_comparators()
    print("PASS_M2_PHASE_LABELING")
