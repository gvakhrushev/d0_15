"""One detector for transport along both arms, exact Z[a] arithmetic.

Use the original paid two-name return, with a cyclic closing word. The
first charge is kept, including terminal rejection. Read c and a three
valued final name on the first traversal only. No external reset is used.
"""
from check_tag_return import payload, projector, times, reverse, OLD, EQUAL
from check_archive_tick import power, rank_mod
from check_tag_selection import (
    I, ID, ZERO, Z, P, A, H, H2, D, check, proj, linear, product, adjoint,
    scale, add, mul, inner, combine, apply, complement, trace, closing_layers,
    parity, cut_data, paid_clock, hs2,
)


def diff(u, v):
    return linear((I, u), (scale(-1, I), v))


def sign(p):
    return linear((scale(2, I), p), (scale(-1, I), ID))


def transition(u, x, y):
    delta = diff(product(y, u), product(u, x))
    w = product(sign(y), product(u, sign(x)))
    keep = linear((P, u), (mul(P, P), w))
    ab = mul(A, P)
    fail = linear((scale(-1, ab), u), (ab, w))
    check(fail == linear((scale(-2, ab), product(sign(y), delta))),
          "two signed questions")
    check(product(adjoint(fail), fail) ==
          linear((scale(4, H), product(adjoint(delta), delta))), "failure effect")
    check(linear((I, product(adjoint(keep), keep)), (I, product(adjoint(fail), fail))) == ID,
          "both outcomes")
    check(linear((I, product(adjoint(keep), fail)), (I, product(adjoint(fail),
          linear((mul(P, P), u), (P, w))))) == ZERO, "orthogonal pair columns")
    return keep, fail, delta


def literal(u, x, y, vec):
    # G, two physical signs enclosing the OLD step, G^{-1}. Only the
    # tag arm acquiring both signs is addressed. The other ports cancel.
    w = apply(u, combine((A, vec)))
    t = apply(sign(y), apply(u, apply(sign(x), combine((P, vec)))))
    return combine((A, w), (P, t)), combine((scale(-1, P), w), (A, t))


def body(variant):
    v, steps = payload(False, 4 if variant == "extra" else 8 if variant == "change" else 0)
    u = [step[0] for step in steps[1:]]+[ID]+closing_layers(1)
    p = [projector(before, names) for _, before, names in steps]+[ZERO]*3
    if variant == "missing":
        p[3] = projector(v[:3], (2,))
    if variant == "flip":
        p[9] = complement(p[9])
    if variant == "tilt":
        p[2] = proj(ID[2], v[0][0])
    if variant in ("blind", "half"):
        p[4] = ID
    if variant == "blind":
        p[6] = ID
    check(len(u) == len(p) == 14 and times(u) == times(closing_layers(1)), "14 positions")
    checked = set(range(4)) | set(range(6, 10))
    return u, p, checked, v


def old_record(word, c, t):
    # Orthogonal labels on the first traversal, no operation on later
    # traversals. 0,1 encode the two names; 2 covers their complement.
    if t == 5:
        test = (complement(c), c)
    elif t == 10:
        test = (proj(ID[0]), proj(ID[2]), complement(c))
    else:
        return word
    out = {}
    for name, y in word.items():
        for j, z in enumerate(test):
            value = apply(z, y)
            if value:
                out[name+(j,)] = value
    return out


def example(variant):
    u, p, checked, v = body(variant)
    old_h, err, all_charge, states = [], [], [], []
    simple = []
    full = Z
    for t, e in enumerate(u):
        xn = p[(t+1) % len(p)]
        lost = product(complement(xn), product(e, p[t]))
        all_charge.append(product(adjoint(lost), lost))
        if t in checked:
            a, b, delta = transition(e, p[t], xn)
            full = add(full, hs2(delta))
            simple.append((a, b))
            for x in ID:
                check(literal(e, p[t], xn, x) == (apply(a, x), apply(b, x)), "every old word")
        else:
            simple.append((e, ZERO))
    if variant == "ok":
        powers = all_charge
        for j in range(1, D+1):
            mass = add(*(trace(k) for k in powers))
            check(mass == add(scale(len(EQUAL), I),
                              scale(2, add(power(P, j), power(P, 2*j)))), "price on all axes")
            powers = [product(a, b) for a, b in zip(powers, all_charge)]
    for root in OLD:
        state = {(): ID[root]}
        first_bad = None
        err0, loss = Z, Z
        x = ID[root]
        frame = []
        for j in range(16*len(u)):
            t = j % len(u)
            if t == 0:
                frame.append(x)
            x = apply(u[t], x)
            a, b = simple[t]
            stay = {}
            for key, vec in state.items():
                k, f = apply(a, vec), apply(b, vec)
                loss = add(loss, inner(f, f))
                if f and first_bad is None:
                    first_bad = j
                if k:
                    stay[key] = k
            state = old_record(stay, p[t+1], t+1) if j < 10 else stay
            if j == 9:
                old_h.append({k: inner(y, y) for k, y in state.items()})
            if j == 13:
                err0 = loss
        if not root:
            check(rank_mod(frame) == D, "cyclic full old frame")
        check(add(loss, *(inner(y, y) for y in state.values())) == I,
              "failure records and live word")
        states.append(first_bad)
        err.append(loss)
        if variant in ("extra", "change"):
            check(err0 == Z, "one traversal misses hidden changes")
    check((add(*err) == Z) == (full == Z) == (variant == "ok"), "arbitrary ranks")
    if variant == "ok":
        for t, name in enumerate(OLD):
            expected = P if not name else mul(P, P)
            check(old_h[t][(1, t)] == mul(expected, expected), "same name and centre")
    if variant in ("blind", "half"):
        nonconstant = add(*(trace(diff(f, product(f, f))) for f in all_charge))
        check(nonconstant == (Z if variant == "blind" else scale(2, H)), "hidden slope")
    return states


def tag_counterexample():
    u, _ = paid_clock()
    for x in (0, 4, 8):
        _, _, _, p = cut_data(u, x)
        first = []
        pairs = [transition(u[t], p[t], p[t+1])[:2] for t in range(2)]
        v = ID[0]
        for k in range(176):
            t = k % len(u)
            if t < 2:
                a, b = pairs[t]
                fail = apply(b, v)
                if fail:
                    first.append(k)
                v = apply(a, v)
            else:
                v = apply(u[t], v)
        check((not first if x == 0 else first[0] == 22), "original two nulls")


def head_layout():
    # 128 comparisons, 256 addresses. b=0 is the only active address
    # on the prepared input. The entire odd class circulates after each test.
    m = 256
    odds = [j for j in range(m) if parity(j)]
    check(len(odds) == 128, "first-break capacity")
    perm = {j: k for j, k in zip(odds, odds[1:]+odds[:1])}
    check(odds[0] == 1 and len({perm.get(i, i) for i in range(m)}) == m, "permutation")
    check(all(parity(perm.get(i, i)) == parity(i) for i in range(m)), "parity")
    reached = set()
    for _ in range(128):
        check(1 not in reached, "no return before deadline")
        reached = {perm[j] for j in reached | {1}}
    check(reached == set(odds) and 1 in reached, "129 would be unsafe")
    # One central bit, two name bits, one parity companion. All outcomes
    # on all these wires take part in the tensor factor in the price.
    width = m*16
    for i in range(16):
        for b in (0, 1, 2, 4, 6):
            check(parity(i ^ b ^ (parity(b) << 3)) == parity(i), "old records")
    check(width*(2+4*D//2+16*len(EQUAL)) == 663552, "constant charge")


if __name__ == "__main__":
    head_layout()
    tag_counterexample()
    for variant in ("ok", "extra", "change", "missing", "flip", "tilt", "blind", "half"):
        print(variant, example(variant))
    print("PASS exact first break, old records, 14 stages, 16 traversals, 128 comparisons")
