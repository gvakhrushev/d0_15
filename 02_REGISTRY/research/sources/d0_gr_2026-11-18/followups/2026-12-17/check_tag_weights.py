"""Exact scalar and physical controls for arbitrary integer arrow prices.

The analytic result for unbounded exponents is in D0TagWeights.lean.
All decisions here are over Z[a], using a^4+a^2=1 and rational enclosures.
"""
from itertools import product as cartesian

from check_tag_journal import higher, neg
from check_tag_selection import (
    A, D, H, I, ID, P, ROOT, Z, add, adjoint, apply, check, complement, cut_data,
    inner, join, mul, orbit, paid_clock, parity, product, scale,
)


def power(x, k):
    v = I
    for _ in range(k):
        v = mul(v, x)
    return v


def sq(x):
    return mul(x, x)


def gap(x, d, y, z):
    det = add(mul(x, d), mul(y, z))
    return add(I, sq(det), *(neg(sq(q)) for q in (x, d, y, z)))


def algebra():
    t = [power(A, k) for k in range(21)]
    a, p, r, b = t[1:5]
    check(a == A and p == P and t[6] == H, "golden coefficients")
    # The three multilinear boxes and the two remaining one-parameter faces.
    for corner in ((p, p, p, p), (a, a, b, b), (a, p, r, b)):
        for point in cartesian(*[(Z, x) for x in corner]):
            det = gap(*point)
            check(det == Z or higher(det, Z), "nonnegative at every vertex")
        check(higher(gap(*corner), Z), "strict at the upper vertex")
    check(higher(gap(a, a, r, t[6]), Z) and higher(Z, gap(a, a, r, t[7])),
          "opposite sides at exponents 6 and 7")
    check(higher(gap(a, p, r, r), Z) and higher(gap(a, t[9], r, r), Z)
          and higher(Z, gap(a, t[10], r, r)), "second threshold at exponents 9 and 10")
    # A full row leaves a single freely attenuated perpendicular direction.
    for k in (0, 1, 2, 9, 17):
        check(gap(a, t[1+k], p, t[2+k]) == Z, "full-row boundary")
        check(gap(p, t[2+k], a, t[1+k]) == Z, "inverted full-row boundary")
    # Removing the relative sign allows a positive, nonisometric block
    # [[p, p^2], [p^2, p]] with eigenvalues 1 and p^3 and no full row.
    check(add(p, b) == I and add(p, neg(b)) == H and higher(I, add(sq(p), sq(b))),
          "the all-positive block defeats the oriented statement")
    print("Three boxes, strict crossing intervals (6,7) and (9,10), oriented and positive blocks.")


def rotate(u, v):
    x, y = u
    z, t = v
    return add(mul(x, z), neg(mul(y, t))), add(mul(x, t), mul(y, z))


def rot_power(u, k):
    if k < 0:
        u = u[0], neg(u[1])
    v = (I, Z)
    for _ in range(abs(k)):
        v = rotate(v, u)
    return v


def angle_controls():
    g, gs = (A, P), (P, A)
    step = rotate(gs, rot_power(g, -1))
    m = D//2
    for s in range(1-m, m+2):
        r = rotate(rotate(g, g), rot_power(step, s))
        check(add(sq(r[0]), sq(r[1])) == I and r[1] != Z, "nonreal monodromy")
        check((r[0] == H) == (s == 0), "strict heat selection by signed count")
        check((sq(r[0]) == sq(H)) == (s in (0, 2)), "two indistinguishable masses")
        check((sq(rotate(r, rot_power(g, -1))[0]) == P) == (s == 0),
              "branch measured before the return")
    print("All signed imbalances of the eight-pair closure. One ordinary branch selects s=0.")


def seam(steps, exchange):
    # Only two entries in the pairing schedule change their assignment of
    # magnitudes. The signs and wiring are left exactly as they were.
    steps = [u.copy() for u in steps]
    start = len(steps)-3
    if exchange:
        for t in (start, start+1):
            steps[t][:2] = [{0: P, 1: A}, {0: neg(A), 1: P}]

    def credit(t, i):
        if exchange and t == start+1 and i < 2:
            return 2 + parity(i)
        return 2 + (parity(i) ^ (t % 2))

    totals = []
    signs = []
    for t, u in enumerate(steps):
        check(product(adjoint(u), u) == ID, "full isometry")
        work = 0
        for i, col in enumerate(u):
            for j, x in col.items():
                k = (I, P, sq(P)).index(sq(x))
                signs.append((t, i, j, x == (I, A, P)[k]))
                rhs = k + credit(t, i) + credit((t+1) % len(steps), j)
                check(rhs > 0 and rhs % 2 == 0, "positive integer work")
                work += rhs//2
        totals.append(work)
    return steps, signs, totals


def marked_history(steps):
    _, _, _, cuts = cut_data(steps, 0)
    length = len(steps)
    n = length * (D//2)
    state = ROOT
    for k in range(1, n+1):
        state = apply(steps[(k-1) % length], state)
        p = cuts[k % length]
        if 3 < k < n:
            check(apply(p, state) == {}, "no intervening admissions in this branch")
            p = complement(p)
        state = apply(p, state)
        if k == 3:
            check(inner(state, state) == P, "normalized first success rate")
    return inner(state, state)


def compare():
    base, _ = paid_clock()
    u, signs, totals = seam(base, False)
    w, others, work = seam(base, True)
    check(signs == others and work == totals, "same signs, cells and gross cost by layer")
    check(u[:-3] == w[:-3], "all working commands identical")
    n = len(u)*(D//2)
    ur, wr = (orbit(join(seq), 4*n, ROOT) for seq in (u, w))
    for k, (x, y) in enumerate(zip(ur, wr)):
        a, b = x.get(0, Z), y.get(0, Z)
        check(a == scale((-1)**(k//n), b), "conjugate real return moments")
        if k % n:
            check(a == Z, "no other root time")
    check(ur[n].get(0) == H and wr[n].get(0) == neg(H), "opposite first amplitudes")
    a, b = marked_history(u), marked_history(w)
    check(a == sq(P) and b == mul(a, sq(add(scale(4, P), scale(-3, I)))),
          "joint probabilities before and after the swap")
    check(higher(a, b), "strict difference of ordinary observations")
    print("Same signs and gross work at each layer. C_n=+/-p^3 with common C_n^2.")
    print("At n=88 the joint masses are p^2 and p^2*(4*p-3)^2.")


if __name__ == "__main__":
    algebra()
    angle_controls()
    compare()
