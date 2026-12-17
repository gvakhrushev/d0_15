"""Exact adjacent and old-tag tests with an arbitrary intermediate cut.
Neither sums over stopped histories nor off-diagonal verdicts are conditioned.
"""
from check_tag_journal import apply as transfer, bracket, density_step, higher, merge, neg, total
from check_tag_reactions import axis, diff, gates, gram, identity, mm
from check_tag_selection import (
    D, H, I, ID, P, Z, add, adjoint, check, complement, cut_data, hs2, linear, mul,
    paid_clock, product, proj, scale, tag, trace,
)
from check_tag_weights import sq


def observed():
    W, _ = paid_clock()
    N = len(W)
    # Delivery at t=3, required empty position at t=5.
    # The final recorded cycle is a redundant boundary control.
    for extra, late, hidden in ((0, False, 0), (4, False, 1), (8, False, 2), (0, True, 1)):
        cuts = cut_data(W, extra, late)[-1]
        transitions = []
        all_hits = []
        for t, u in enumerate(W):
            R = cuts[(t+1) % N]
            transitions.append([density_step(product(m, u)) for m in (R, complement(R))])
            all_hits.append(hs2(product(complement(R), product(u, cuts[t]))))
        full = add(*all_hits)
        check(add(full, neg(I), neg(sq(P))) == scale(hidden, I), "trace excess")
        yes, no = {(0, 0): I}, {}
        bad = [Z]*4
        d0 = hits = alive = b = Z
        arrived = None
        for j in range((D+1)*N):
            t = j % N
            y, n = transitions[t]
            state = merge(yes, no)
            alive = add(alive, total(state))
            up = total(transfer(y, no))
            down = total(transfer(n, yes))
            hits = add(hits, down)
            if t == 3:
                b = add(b, total(yes))
            if j < 3:
                bad[0] = add(bad[0], up)
            elif t < 3:
                bad[1] = add(bad[1], down)
            elif t < 5:
                bad[2] = add(bad[2], up)
            else:
                bad[3] = add(bad[3], down)
            yes, no = transfer(y, state), transfer(n, state)
            if j == 2:
                d0 = total(no)
                check(d0 == sq(P), "same final monitored answer")
            if t == N-1:
                yes = {}
                check(add(hits, neg(b), neg(d0)) == add(*bad), "stopped count identity")
                rem = add(scale(N*D, I), neg(alive))
                gap = add(scale(hidden, I), neg(add(*bad)))
                check(not higher(Z, gap) and not higher(gap, rem), "no renewal after stopping")
            if arrived is None and add(*bad) != Z:
                arrived = j+1
        check((arrived is None) == (hidden == 0), "finite law determines zero")
        print("hidden", hidden, "late", late, "first violation", arrived,
              "bad by class", *(f"{float(bracket(v)[1]):.8g}" for v in bad))


def two(a):
    return add(mul(a[0].get(0, Z), a[1].get(1, Z)),
               neg(mul(a[0].get(1, Z), a[1].get(0, Z))))


def two_columns():
    # Same diagonal readings p^2,p at a pair of old addresses. The first
    # installation loses the addresses at different times. The second
    # installation loses one superposition exactly on the second step.
    E = proj(ID[0], ID[1])
    a = gates([(0, 2, 1)], D)
    # Swap output rows, keeping the old second active input on the same side.
    b = gates([(1, 3, 1)], D)
    swap = ID[:]
    swap[1], swap[3] = swap[3], swap[1]
    b = product(swap, b)
    un = gates([(0, 1, 1)], D)
    mark = linear((scale(2, I), E), (neg(I), ID))
    products = []
    for t, steps in enumerate(((a, b), (un, swap))):
        K, W = ID[:2], ID
        total_hits = Z
        for u in steps:
            before = gram(K)
            K = mm(E, mm(u, K))
            W = product(u, W)
            loss = gram(product(complement(E), product(u, E))[:2])
            check(trace(diff(before, gram(K))) == trace(loss), "no hidden overlap")
            total_hits = add(total_hits, trace(loss))
        X = diff(identity(2), gram(K))
        check(total_hits == trace(X) == I, "cost of the first moment is saturated")
        check([col.get(i, Z) for i, col in enumerate(X)] == [sq(P), P],
              "the same two marginal answers")
        Y = product(E, W)[:2]
        check(Y == K, "coherent and retained successes agree")
        phase = product(adjoint(W), product(mark, W))
        mass = add(*(tag(axis(i), phase, E)[0] for i in range(2)))
        check(mass == scale(16, mul(H, sq(X[1].get(0, Z)))), "old sign measures the variance")
        check((mass == Z) == (t == 0), "the two tests have independent content")
        products.append(two(X))
    check(products == [H, Z], "different feedback polynomials despite identical trace")
    print("two old inputs: Tr E=1, determinants p^3 and 0, old tag required")


if __name__ == "__main__":
    observed()
    two_columns()
