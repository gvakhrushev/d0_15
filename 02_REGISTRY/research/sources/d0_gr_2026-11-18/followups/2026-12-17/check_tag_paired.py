"""A single actual two-line contact with one shared golden setting.

Everything before display uses exact arithmetic. A simultaneous read
of the old message and both physical admissions is counted once.
"""
from check_tag_compare import tensor
from check_tag_journal import bracket, higher, neg
from check_tag_reactions import axis, diff, gates, gram, identity, mm
from check_tag_selection import (
    A, H, I, ID, P, Z, add, adjoint, check, combine, cut_data, inner,
    mul, paid_clock, product, scale, trace,
)
from check_tag_weights import power, sq


def amp(q, k, n, trigger, minus):
    """Coherent preparation, with unchanged Schmidt partner s and flag u.
    The label of the observed line is j, not the untouched reference.
    """
    x, y = {}, {}
    for s, col in enumerate(q):
        b = bin(s).count("1")
        v = mul(power(A, n-b), power(P, b))
        for u in range(4):
            f = bin(u).count("1")
            w = mul(power(A, 2-f), power(P, f))
            flip = ((s >= k) != minus) and (u == 3 if trigger == 2 else bool(u & 1))
            for j, z in col.items():
                value = mul(mul(v, w), z)
                x[j, s, u] = value
                y[j, s, u] = neg(value) if flip else value
    return x, y


def exposed(q, k, trigger, minus=False):
    d = len(q)
    n = d.bit_length()-1
    check(2**n == d and adjoint(q) == q and mm(q, q) == q, "projector")
    x, y = amp(q, k, n, trigger, minus)
    weights = [power(P, n+bin(i).count("1")) for i in range(d)]
    check(add(*weights) == I, "real Schmidt weights")
    paid = [mul(w, col.get(i, Z)) for i, (w, col) in enumerate(zip(weights, q))]
    theta = power(P, 2*trigger)
    a, b = add(*paid), add(Z, *(paid[:k] if minus else paid[k:]))
    c = add(a, neg(scale(2, mul(theta, b))))
    check(inner(x, x) == inner(y, y) == a, "both lines have the same admitted mass")
    check(inner(x, y) == c, "matrix element before conditioning")
    # Apply controlled sign and both ports, then read against v and v_perp.
    two = tensor(y, x), tensor(x, y)
    ab = mul(A, P)
    bad = combine((ab, two[0]), (neg(ab), two[1]))
    u0 = combine((P, two[0]), (sq(P), two[1]))
    u1 = combine((sq(P), two[0]), (P, two[1]))
    e = inner(bad, bad)
    signal = scale(8, mul(H, mul(theta, mul(b, add(a, neg(mul(theta, b)))))))
    check(e == signal == scale(2, mul(H, add(sq(a), neg(sq(c))))), "golden flag identity")
    keep = add(sq(a), neg(e))
    check(inner(u0, u0) == inner(u1, u1) == keep, "transmitted correct verdict")
    # Old messages are disjoint in the comparison only. Leakage on a
    # single arrival is the Gram matrix on the two previous columns.
    before = [{(0, j): v for j, v in u0.items()}, {(1, j): v for j, v in u1.items()}]
    prior = diff(identity(2), gram(before))
    jarg = add(I, neg(keep))
    check(prior == [{i: jarg} if jarg != Z else {} for i in (0, 1)], "full first determinant")
    check(not higher(jarg, I) and not higher(Z, jarg), "positive feedback")
    R = trace(q)
    check(R == scale(R[0], I), "integer rank")
    # All off-root release directions reach the archive.
    width = 4*d
    terminal = 2*(width*R[0])**2
    check(2*(width*d)**2 >= terminal, "terminal width")
    L = add(Z, *(x.get(i, Z) for i, x in enumerate(q) if (i >= k) != minus))
    low = scale(8, mul(H, mul(theta, mul(add(I, neg(theta)), mul(sq(weights[-1]), L)))))
    check(not higher(low, e), "signal reserve")
    return e, jarg, terminal


def test(q, k):
    e, j, end = exposed(q, k, 1)
    f, h, end2 = exposed(q, k, 2)
    check(end == end2, "shared terminal length")
    n = len(q)
    E = [axis(i) if i < k else {} for i in range(n)]
    if trace(q)[0] >= k:
        check((j == h) == (e == Z) == (q == E), "strict price switch and exact selector")
    if e != Z:
        check(higher(e, f) and higher(j, h), "both paid comparisons strictly ordered")
    return e


def both(q, k):
    d = len(q)
    I0 = identity(d)
    n = trace(q)[0]
    E = [axis(i) if i < k else {} for i in range(d)]
    fail = diff(I0, q)
    y, j, r = exposed(q, k, 1)
    x, h, s = exposed(fail, k, 1, True)
    check(r+s == 2*(4*d)**2*(n*n+(d-n)**2), "both actual release ranks")
    j0, h0 = exposed(q, k, 2)[1], exposed(fail, k, 2, True)[1]
    yy = trace(mm(q, diff(I0, E)))
    xx = trace(mm(fail, E))
    gap = trace(mm(diff(q, E), diff(q, E)))
    check(add(yy, xx) == gap, "exact distance with no rank inequality")
    check((add(x, y) == Z) == (q == E) == (j == j0 and h == h0), "both physical replies")
    check(not higher(j0, j) and not higher(h0, h), "whole second fee ordered")
    return add(x, y)


def selection():
    layers, _ = paid_clock()
    for extra, late in ((0, False), (4, False), (8, False), (0, True)):
        frames, _, _, cuts = cut_data(layers, extra, late)
        err = Z
        for i, q in enumerate(cuts):
            W = frames[i] if i < len(frames) else ID
            q0 = product(adjoint(W), product(q, W))
            err = add(err, test(q0, int(i < len(frames))))
        check((err == Z) == (not extra and not late), "at least one actual challenge")
        print("11 ports", extra, "late", late, "sum of signals", f"{float(bracket(err)[1]):.12g}")
    # Same rank, tilted projector. Also the full and empty stages.
    for d in (2, 4):
        for k in range(d+1):
            Q = [axis(i) if i < k else {} for i in range(d)]
            test(Q, k)
            for c in range(d+1):
                both(Q, c)
            if 0 < k < d:
                U = gates([(k-1, k, 1)], d)
                tilted = mm(U, mm(Q, adjoint(U)))
                check(higher(test(tilted, k), Z), "same rank, wrong support")
                check(higher(both(tilted, k), Z), "both exposed at a tilt")
        check(test([{} for _ in range(d)], 1) == Z, "missing old dimension gives false zero")
        check(higher(both([{} for _ in range(d)], 1), Z), "second reply rejects missing direction")
    print("both replies: no rank condition, full and empty ports included")


def grad_control():
    # The pair is G and the same G between reflected ports.
    # Each can be paid with 1,2 and both orientations have the
    # same centered exit. Their raw normal derivatives are opposite.
    U = gates([(0, 1, 1)], 2)
    S = [{0: I}, {1: neg(I)}]
    W = mm(S, mm(U, S))
    check(W == adjoint(U), "reflected representative")
    def slope(M):
        y, dy = M[0], M[1]
        loss = sq(y[1])
        normal = scale(-2, mul(y[0], y[1]))
        return loss, normal, scale(2, mul(y[1], dy[1]))
    a, g, _ = slope(U)
    b, h, _ = slope(W)
    # Reference angle changes in the second copy with opposite
    # orientation. Differentiate S*(U + dU)*S, not an extra actuator.
    f0 = scale(2, mul(U[0][1], U[1][1]))
    f1 = scale(-2, mul(W[0][1], W[1][1]))
    check(a == b == sq(P) and add(g, h) == Z and h != Z, "normal cancellation")
    check(f0 == f1 != Z, "field response doubles")
    check(add(g, g) != Z and add(f0, neg(f1)) == Z, "untied and sign controls")
    print("same medium: zero sum of normals, doubled nonzero working derivative")


if __name__ == "__main__":
    selection()
    grad_control()
