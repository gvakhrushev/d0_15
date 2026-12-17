"""Exact finite test of the deadline in D0_GR_RETURN_BIT_RU, (1)-(3).

Pulled-back frames, ZC12c and spectator Spin I_4. No independent V or
reserve input is supplied. A common clock has two consecutive output
slots. The immediate cut closes the live branch in the first, the delayed
cut in the second. Only the projector changes. The underlying comparison
and the access to its two marks are hypotheses. This is not a compiler
for the physical word or a derivation of allowed tests from memory alone.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import product


def check(ok, message):
    if not ok:
        raise ArithmeticError(message)


# Z[s] with s=sqrt(p), s^4+s^2=1. Fractions enter only at the determinant.
O, I, S, P = [tuple(int(k == j) for k in range(4)) for j in (-1, 0, 1, 2)]


def add(*xs):
    return tuple(map(sum, zip(*xs)))


def scale(a, x):
    return tuple(a*t for t in x)


@lru_cache(None)
def mul(x, y):
    c = [0]*7
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            c[i+j] += a*b
    for j in (6, 5, 4):
        c[j-4] += c[j]
        c[j-2] -= c[j]
    return tuple(c[:4])


def combine(*terms):
    out = {}
    for a, x in terms:
        for i, u in x.items():
            out[i] = add(out.get(i, O), mul(a, u))
    return {i: u for i, u in out.items() if u != O}


def inner(x, y):
    return add(O, *(mul(t, y[i]) for i, t in x.items() if i in y))


def basis(i):
    return {i: I}


def gram(cols):
    return [[inner(v, w) for w in cols] for v in cols]


def branch(frame, x, yes=1):
    y = combine(*((inner(v, x), v) for v in frame))
    return y if yes else combine((I, x), (scale(-1, I), y))


def axis(v, axes):
    hits = [name for name, w in axes.items() if inner(v, w) != O]
    check(len(hits) == 1 and branch([axes[hits[0]]], v) == v, "expected a pure output ray")
    return hits[0]


W, V, X = map(basis, range(3))
H = [W]
c, t = mul(P, mul(P, P)), scale(2, mul(S, P))


def monodromy(d):
    # Ordered pairs in parity coordinates. Two golden layers, then a shift.
    def rotate(x, sign):
        a, b = x
        return (add(mul(S, a), scale(-sign, mul(P, b))),
                add(scale(sign, mul(P, a)), mul(S, b)))

    cols = []
    for j, bit in product(range(d), range(2)):
        v = rotate((O, I) if bit else (I, O), 1)
        v = rotate(v, -1 if j else 1)
        cols.append({2*((j+1) % d)+i: u for i, u in enumerate(v) if u != O})
    check(gram(cols) == gram(list(map(basis, range(2*d)))), "orthogonal M")

    def step(x):
        return combine(*((a, cols[i]) for i, a in x.items()))

    states = [W]
    for _ in range(2*d-1):
        states.append(step(states[-1]))
    for i, j in product(range(2*d), repeat=2):
        expected = I if i == j else c if abs(i-j) == d else O
        check(inner(states[i], states[j]) == expected, "ZC12c Gram")
    check(states[d] == {0: c, 1: t}, "one positive delay gives both root marks")
    last = {i: col[0] for i, col in enumerate(cols) if 0 in col}
    check(inner(last, W) == O, "last edge R=M*HM misses W")
    return states, step, [last]


# For each marked history keep actual arrival times before any normalization.
def supports(states, left, right, axes, start=0):
    out = {(b, a): {} for b, a in product(range(2), repeat=2)}
    for k, v in enumerate(states):
        if k < start:
            continue
        for (b, a), hits in out.items():
            y = branch(right, branch(left, branch(H, v, b), a))
            if y:
                hits.setdefault(axis(y, axes), []).append(k)
    return out


def collision(groups, rule):
    sides = [set(), set()]
    for (b, a), hits in groups.items():
        sides[rule(b, a)].update(hits)
    return sides[0] & sides[1]


def bit(b, a):
    return a*(1-b)


def old(b, a):
    return b


def feedback(path):
    # Complete leakage Gram on each active input, per Spin component.
    # Distinct ticks have orthogonal output stages. No trace is dropped.
    det, spectrum = I, []
    for left, right in zip(path, path[1:]):
        check(gram(left) == gram(list(map(basis, range(len(left))))), "cut basis")
        leak = gram([branch(right, x, 0) for x in left])
        for i, row in enumerate(leak):
            check(all(u == O for j, u in enumerate(row) if j != i), "diagonal leakage")
            spectrum.append(row[i])
            det = mul(det, add(I, scale(Fraction(-1, 2**20), row[i])))
    det = mul(det, det)
    return mul(det, det), [u for u in spectrum if u != O]


def monitored_cycle(d, step, path, live, alpha, beta, wait):
    """One actual word visiting a basis of the entire active space.

    Slots 0,...,5 have the listed pulled-back projectors. The seventh
    entry M*HM represents slot 0 after crossing the boundary, not a
    seventh tick. The steps before that boundary are identity in these
    coordinates. The only propagation across it is the actual M.
    """
    slots = path[:-1]
    check(len(slots) == 6 and slots[2] == [live, X], "active launch")
    # Start on the delivered L at stage 2. Each item is a prescribed
    # first-return length, destination slot, ray and amplitude multiplier.
    # The second hit of the immediate word is X at that very same stage.
    transfer = add(mul(c, alpha), mul(t, beta))
    word = ([(1, 3, live, I)] if wait else []) + [
        (5-int(wait), 1, X, transfer), (1, 2, X, I),
        (1, 3, X, I), (1, 4, X, I),
        (6*(d-1)-4, 0, W, I), (1, 1, W, I), (1, 2, live, alpha)]
    check(sum(n for n, *_ in word) == 6*d, "cycle length")
    check(6*d < 6*2*d, "shorter than the per-Spin dimension")
    # Begin once on L and once on X. Rotate only the *list of hits*.
    # No coherent summing, normalization between hits, or additional
    # preparation is used to complete either orbit.
    split = 2 + int(wait)
    for first, start in ((live, 0), (X, split)):
        position, y, weight = 2, first, I
        seen = {(position, slots[position].index(first))}
        for n, target, ray, factor in word[start:] + word[:start]:
            check(n > 0 and branch(slots[position], y) == y, "K input")
            for j in range(1, n+1):
                position = (position + 1) % len(slots)
                if position == 0:
                    y = step(y)
                y = branch(slots[position], y, j == n)
                check(y, "empty monitored history")
            weight = mul(weight, factor)
            check(position == target and y == combine((weight, ray)), "individual K_n hit")
            seen.add((position, slots[position].index(ray)))
        check(position == 2 and weight != O, "nonzero cycle")
        check(seen == {(j, i) for j, frame in enumerate(slots) for i in range(len(frame))},
              "both monitored closures exhaust the active basis")
    return tuple(n for n, *_ in word)


def trial(d, alpha, beta, show):
    states, step, end = monodromy(d)
    live = combine((alpha, W), (scale(-1, beta), V))
    done = combine((beta, W), (alpha, V))
    check(gram([live, done]) == gram([W, V]), "L,T plane")
    q = mul(beta, beta)
    p, r, stop = [W, X], [live, X], [X]
    copy = [W, V, X]
    axes = dict(L=live, X=X)
    paths = {"now": [H, p, r, stop, stop, [], end],
             "wait": [H, p, r, r, stop, [], end],
             "copy": [H, copy, r, stop, stop, [], end]}
    for name in ("now", "wait"):
        hits = monitored_cycle(d, step, paths[name], live, alpha, beta, name == "wait")
        if beta == P:
            print(f"d={d} {name}, chronological K lengths {hits}, both closures full")
    edges = {"m": (p, r), "now": (r, stop), "wait": (r, r), "copy": (copy, r)}
    # Each label consists of a scalar ray tensored with the full Spin.
    # Intersections here are exact since ALL nonempty histories were
    # individually checked to be on one of the two orthogonal rays.
    for start in (0, 1):
        seen = {k: supports(states, a, b, axes, start) for k, (a, b) in edges.items()}
        for name, groups in seen.items():
            weak = collision(groups, bit)
            strong = collision(groups, old)
            check(weak == ({"L"} if name in ("wait", "copy") else set()), "active rule")
            check(strong == (set() if name == "now" else {"L"}), "full old bit")
            if show and not start:
                print(name, {str(b)+str(a): h for (b, a), h in groups.items()},
                      "intersections f,b:", sorted(weak), sorted(strong))
        check(seen["m"][0, 1].get("X") and seen["m"][1, 1].get("L"), "both f answers")
        check(d in seen["wait"][0, 1]["L"] and d in seen["wait"][1, 1]["L"],
              "one positive power forces an active collision during the wait")
    # Even allowing either response to an archived input, the same table
    # must work on all edges, including the return to the next cycle.
    for name, path in paths.items():
        trials = []
        for i, j in product(range(2), repeat=2):
            table = (i, 1, j, 0)
            rule = lambda b, a: table[2*b+a]
            allowed = True
            for left, right in zip(path, path[1:]):
                groups = supports(states, left, right, {str(i): x for i, x in enumerate(right)})
                if collision(groups, rule):
                    allowed = False
            if allowed:
                trials.append((i, j))
        check(trials == ([(0, 0), (0, 1)] if name == "now" else []), "all archive tables")

    # Preserve the homogeneous bit read on arrival at R, even when the
    # previous P or Q branch is resolved. It is a bit of THAT edge.
    # It need not agree with a newly requested bit using a'=1 at R.
    for v in states:
        for b, a in product(range(2), repeat=2):
            y = branch(r, branch(p, branch(H, v, b), a))
            if y:
                check((axis(y, axes) == "X") == bool(bit(b, a)), "arrival bit")
                check(branch(r, y) == y, "arrival bit survives wait")
    # A repeated projection during a first-return path is idempotent.
    # Both arrival and miss sectors are unchanged. In particular, no
    # missed trajectory first arrives at an exact repetition of R.
    for v in states:
        for a in (0, 1):
            y = branch(r, v, a)
            check(branch(r, y, a) == y and not branch(r, y, 1-a), "repeated slot")

    # Strict archive insertions (Book 06.8.F) differ from coherent
    # powers. Follow only Q after a real active launch. Repeated R or X
    # miss projections have no effect on these transfers. Use the actual
    # closure M between successive turns. No independent V is supplied.
    def archived(y):
        for k in range(1, d+1):
            y = step(branch(stop, branch(stop, y, 0), 0))
            if k < d:
                y = branch(H, y, 0)
                y = branch(p, y, 0)
                y = branch(r, y, 0)
        return y

    from_root = branch(r, branch(p, W))
    # If the last active launch was R, a special angle can block this path.
    check(bool(archived(from_root)) == (step(live) != X), "resonant path control")
    # Instead, start on P and miss R. The propagated T contributes to V
    # at the root after d turns, for both choices of q. Its first active
    # reentry is R. This uses the second continuation of the SAME W.
    y = archived(branch(r, branch(p, W), 0))
    check(y and not branch(H, y) and not branch(p, y), "honest archive-only miss")
    from_archive = branch(r, y)
    # Also exhibit b=1 at the SAME positive delay d with all cuts
    # resolved. Accept R, enter the reserve on turn 1 and leave its
    # last active slot, then miss all intervening cuts up to the root.
    h = step(branch(stop, from_root, 0))
    x = branch(stop, branch(r, branch(p, branch(H, h, 0))))
    check(x and branch(stop, x) == x, "reserve reached from W")
    returned = step(x)
    for _ in range(d-2):
        h = branch(r, branch(p, branch(H, returned, 0), 0), 0)
        returned = step(branch(stop, h, 0))
    check(returned and branch(H, returned) == returned, "same positive return time")
    from_return = branch(r, branch(p, returned))
    check(inner(from_archive, from_return) != O, "archive erases old b on reentry")
    check(branch(r, from_archive) == from_archive, "active collision after reentry")
    check(branch(stop, from_archive) == {}, "no collision after closing L")

    det, modes = feedback(paths["now"])
    check(modes == [q, I, I], "one mixed leakage")
    check(feedback(paths["wait"]) == (det, modes), "wait leaves the price unchanged")
    check(all(branch(copy, v) == branch([live, done, X], v) for v in states),
          "whole plane projector is independent of its basis")
    hidden, modes = feedback([H, [live, done, X], r, stop, stop, [], end])
    check(modes == [I, I, I], "whole plane cancels response")
    return det, hidden


if __name__ == "__main__":
    for d in (2, 4, 8):
        det0, copy0 = trial(d, S, P, d == 4)
        det1, copy1 = trial(d, c, t, False)
        check(det0 != det1 and copy0 == copy1, "finite response at fixed monodromy")
    print("d=2,4,8. The arrival bit persists. Re-testing active b excludes a wait.")
    print("Conditional finite check only. GR_closed=false")
