"""An exact golden word and its full registered return.  Python standard library.
Work columns in Z[sqrt(p)], p+p*p=1. Scratch records are not postselected.
The unused record addresses contribute through an exact tensor identity.
"""
from itertools import product as combinations

from check_tag_reactions import gram
from check_tag_selection import (
    D, H, I, ID, P, Z, add, adjoint, apply, check, closing_layers,
    complement, golden, inner, mul, parity, product, proj, scale, trace,
)
from check_tag_weights import sq


OLD = (0, 2)
EQUAL = tuple(range(0, D, 2))
R, B = len(OLD), len(EQUAL)
BASE = D-R+B
ANSWER = (P, sq(P))


def times(ops):
    w = ID
    for u in ops:
        w = product(u, w)
    return w


def reverse(ops):
    return [adjoint(u) for u in reversed(ops)]


def projector(prefix, names):
    w = times(prefix)
    return proj(*(w[i] for i in names))


def payload(mix, extra):
    # Two reports with the same two diagonal probabilities p,p^2.
    # One command changes which wire carries the last rotation.
    switch = ID[:]
    switch[2], switch[7] = switch[7], switch[2]
    switch[3], switch[12] = switch[12], switch[3]
    g = golden(1)
    v = [g, adjoint(g), golden(2 if mix else 1), switch]
    left, right = [], []
    for k in range(len(v)+1):
        extra_names = (4,) if extra and k == 1 else ()
        if k == 2 and extra:
            extra_names = (extra,)
        left.append((v[k-1] if k else ID, v[:k], OLD+extra_names))
        right.append((adjoint(v[k]) if k < len(v) else ID, v[:k], OLD))
    return v, left+[(ID, [], EQUAL)]+right[::-1]


def wires(steps):
    # Test all old columns, including both signs.  A record slot toggles
    # its own bit and one common parity bit.  The shift is a permutation
    # for every initial content of these wires, even outside the old input.
    q = ID
    cuts, loss, primary = [ID], [], []
    for gate, before, names in steps:
        p = projector(before, names)
        cuts.append(p)
        lost = product(complement(p), product(gate, q))
        loss.append(product(adjoint(lost), lost))
        primary.append(gate)
        # Resolve p by returning to a literal coordinate question,
        # writing a flag, and replaying the same physical commands.
        base = projector([], names)
        for j in range(len(before), 0, -1):
            u = adjoint(before[j-1])
            nxt = projector(before[:j-1], names)
            check(product(nxt, u) == product(u, p), "backward transport")
            primary.append(u)
            p = nxt
        check(p == base, "the actual coordinate test")
        primary.append(ID)  # replaced below by a controlled record permutation
        for j, u in enumerate(before):
            nxt = projector(before[:j+1], names)
            check(product(nxt, u) == product(u, p), "forward transport")
            primary.append(u)
            p = nxt
        q = p
    loss.append(q)  # after the final address, the whole locus is archived
    primary.append(ID)
    # On the zero slice an optional presentation to the first and
    # second readers is a parity-preserving XOR permutation. It is
    # evaluated by release on the stored symbols and work address.
    primary.append(ID)
    check(times(primary) == ID, "underlying work before recording")
    # Check the work powers in every type of primary coordinate.  A shift
    # flips exactly two bits or none, hence costs the same k=0 as this ID.
    word = primary + reverse(primary) + closing_layers(1)
    offset = edges = 0
    for u in word:
        check(product(adjoint(u), u) == ID, "unitary layer")
        turns = int(len(u[0]) == 2)
        for i, col in enumerate(u):
            for j, w in col.items():
                k = 1+int(i != j) if turns else 0
                check(sq(w) == (I, P, sq(P))[k], "integer weight")
                for old_parity in range(2):
                    d1 = parity(i) ^ old_parity ^ offset
                    d2 = parity(j) ^ old_parity ^ offset ^ turns
                    check((k+4+d1+d2) % 2 == 0, "ZC7")
                edges += 1
        offset ^= turns
    check(not offset, "one parity at the seam")
    check(times(word) == times(closing_layers(1)), "fixed work monodromy")
    return cuts[1:], loss, len(word), edges


def direct(steps, cuts, x):
    state = {(): x}
    for (u, _, _), p in zip(steps, cuts):
        out = {}
        for key, vec in state.items():
            y = apply(u, vec)
            for flag, test in enumerate((complement(p), p)):
                value = apply(test, y)
                if value:
                    out[key+(flag,)] = value
        state = out
    return state


def literal(steps, x):
    # The initialized record can start at ANY known string, by translation.
    state = {(0, 0): x}
    for k, (u, before, names) in enumerate(steps):
        out = {}
        for (code, par), vec in state.items():
            y = apply(times([u]+reverse(before)), vec)
            for flag in (0, 1):
                part = {i: t for i, t in y.items() if int(i in names) == flag}
                if part:
                    out[code ^ (flag << k), par ^ flag] = apply(times(before), part)
        state = out
    result = {}
    for (code, par), vec in state.items():
        check(par == parity(code), "parity copy")
        result[tuple((code >> k) & 1 for k in range(len(steps)))] = vec
    return result


def moments(losses, count, mix):
    expected = list(ANSWER)
    x, y = (I, Z) if mix else expected
    power, a, b = losses, x, y
    for n in range(1, D+1):
        # Every fractional eigenvalue is accounted for on each directed
        # leg. Check power traces through the full dimension of each edge.
        m = add(*(trace(f) for f in power))
        check(m == add(scale(BASE+count, I), scale(2, add(a, b))), "power trace")
        if n < D:
            a, b = mul(a, x), mul(b, y)
            power = [product(f, g) for f, g in zip(power, losses)]


def comparisons(story):
    switched = False
    for bit in story:
        switched |= bit != story[0]
        yield 2*story[0]+bit, int(switched)


def release(key, j, work, old):
    # Four private query bits select a side and a prefix, with repetition
    # of the empty prefix. Four delivered bits are in separate locations.
    # The last bit is the parity compensator, shared with the history.
    centre = len(key)//2
    side = key[centre:] if j & 8 else key[:centre+1]
    idx = j & 7
    if idx > centre:
        idx = 0
    a, b = side[0], side[idx]
    persistent = int(any(v != a for v in side[1:idx+1]))
    k = work//2 if key[0] and key[centre] and key[-1] else 0
    mask = (a << 1)+b+4*persistent+8*k
    return old ^ mask ^ (parity(mask) << 4)


def presentation(key, state):
    wanted = list(comparisons(key[:6]))+list(comparisons(key[5:]))
    for i in state:
        results = set()
        for q in range(16):
            word = release(key, q, i, 0)
            check(release(key, q, i, word) == 0 and not parity(word), "release is reversible")
            pair = word & 3
            flag = (word >> 2) & 1
            results.add((pair, flag))
            if key[0] and key[5] and key[-1]:
                check((word >> 3) & 1 == OLD.index(i), "available returned mark")
        check(results == set(wanted), "every prefix without sharing the chosen address")


def blindness():
    # The hidden prefix includes the empty one. Test every possible
    # deterministic rule on the two delivered bits for each fixed word.
    n = 0
    for length in range(1, 11):
        for x in combinations((0, 1), repeat=length+1):
            pairs = list(comparisons(x))
            costs = []
            for rule in combinations((0, 1), repeat=4):
                costs.append(sum((length if not j else 1)*(rule[k] != y)
                                 for j, (k, y) in enumerate(pairs)))
            k = sum(a != b for a, b in zip(x, x[1:]))
            down = sum(a*(1-b) for a, b in zip(x, x[1:]))
            check(down-x[0]*(1-x[-1]) == k//2 <= min(costs), "blind cost")
            check((min(costs) == 0) == (k <= 1), "blind threshold")
            n += 1
    print(n, "binary strings, all 16 decoders")


def run(mix, extra):
    v, steps = payload(mix, extra)
    c = len(v)+1
    cuts, loss, length, edges = wires(steps)
    y = product(projector([], EQUAL), times(v))
    s = gram([y[i] for i in OLD])
    old = [s[i].get(i, Z) for i in range(R)]
    check(tuple(old) == ANSWER, "old diagonal data")
    counts = wrong = violations = Z
    from_i = {i: Z for i in OLD}
    to_i, same_i = from_i.copy(), from_i.copy()
    possible = {i: set() for i in range(4)}
    origin = {k: set() for k in OLD}
    off = add(*(sq(col.get(1-i, Z)) for i, col in enumerate(s)))
    check(off == (scale(2, H) if mix else Z), "bare tag leakage")
    for i in range(D):
        histories = direct(steps, cuts, ID[i])
        check(literal(steps, ID[i]) == histories, "paid physical pointer, every word")
        check(add(*(inner(w, w) for w in histories.values())) == I, "both histories")
        for key, vec in histories.items():
            presentation(key, vec)
            start, yes, end = key[0], key[c], key[-1]
            prob = inner(vec, vec)
            down = sum(x*(1-y) for x, y in zip(key[:c], key[1:c+1]))
            up = sum((1-x)*y for x, y in zip(key[c:], key[c+1:]))
            bad = down-start*(1-yes)+up-end*(1-yes)
            check(bad >= 0, "trajectory lower bound")
            for part in (key[:c+1], key[c:]):
                for pair, answer in comparisons(part):
                    possible[pair].add(answer)
            violations = add(violations, scale(bad, prob))
            full = (1,)+key+(0,)
            counts = add(counts, scale(sum(x*(1-y) for x, y in zip(full, full[1:])), prob))
            if not yes:
                continue
            if start:
                from_i[i] = add(from_i[i], prob)
            if end:
                for k, amp in vec.items():
                    to_i[k] = add(to_i[k], sq(amp))
                    if start:
                        origin[k].add(i)
                    if start and i != k:
                        wrong = add(wrong, sq(amp))
                    elif start:
                        same_i[i] = add(same_i[i], sq(amp))
    check(tuple(from_i.values()) == tuple(to_i.values()) == ANSWER, "both arms in one run")
    check(tuple(same_i.values()) == tuple(map(sq, ANSWER)), "returned same old question")
    check(counts == add(*map(trace, loss)), "first two raw answers on one traversal")
    excess = {0: 0, 4: 1, 8: 2}[extra]
    check(violations == scale(excess, I) == add(counts, scale(-(BASE+2), I)),
          "unobserved excess")
    check(all(len(a) <= 1 for a in possible.values()) == (violations == Z),
          "one blind bit on both legs")
    check(all(len(a) <= 1 for a in origin.values()) == (wrong == Z),
          "one blind name")
    check(wrong == off, "resolved foreign address")
    tag = scale(8, mul(H, off))
    check(tag == (scale(16, sq(H)) if mix else Z), "absolute tag units")
    moments(loss, excess, mix)
    multiplicity = 2**(len(steps)+1+4+4)
    print("mix", int(mix), "extra", extra, "delta", excess, "foreign", wrong,
          "steps", length, "work arrows", edges, "record factor", multiplicity)
    return length, edges, multiplicity


if __name__ == "__main__":
    blindness()
    cases = {run(mix, extra) for mix in (False, True) for extra in (0, 4, 8)}
    check(len(cases) == 1, "same heat data for all variants")
    print("PASS exact two-ended return, both defects independent")
