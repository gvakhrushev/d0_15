"""Positive-angle test of the same physical aperture, over Z[a].

The only reductions modulo 101 are full-rank certificates. The gate paths,
old tests, all angle margins, hidden defects, sign words and prices are
checked by exact matrix identities. Each work column carries one Spin copy.
"""
from itertools import product as tuples

from check_archive_tick import power, rank_mod
from check_tag_return import times
from check_tag_selection import (
    A, P, H, H2, I, Z, D, ID, ROOT, ZERO, paid_clock, cut_data, tag,
    scale, inner, combine, mul, add, proj, trace, linear, complement, product,
    adjoint, hs2, parity, check, apply, golden,
)

NEG = scale(-1, I)
NAMES = tuple(range(D))
L, RAW = paid_clock()
check(len(L) == 11 and len(RAW) == 336, "all original edges")


def diff(x, y):
    return linear((I, x), (NEG, y))


def conjugate(u, p):
    return product(product(u, p), adjoint(u))


def reflection(p):
    return linear((scale(2, I), p), (NEG, ID))


def angle_test(p, w):
    """Joint history yes, yes, no and one coherent read on the very same cut."""
    r = conjugate(adjoint(w), p)
    defect = product(complement(p), product(r, p))
    u = hs2(defect)
    jump = product(complement(p), product(w, p))
    f = product(adjoint(jump), jump)
    check(u == add(trace(f), scale(-1, hs2(f))), "full variance")
    check(hs2(diff(product(p, w), product(w, p))) == scale(2, trace(f)), "distance")
    s, t = reflection(p), reflection(r)
    word = times([w, s, adjoint(w), s]*2)
    st = product(s, t)
    comm = diff(product(p, r), product(r, p))
    check(diff(word, ID) == linear((scale(4, I), product(st, comm))), "four signs")
    k = linear((P, ID), (mul(P, P), word))
    b = linear((mul(A, P), diff(word, ID)))
    check(hs2(b) == scale(32, mul(H, u)), "one golden flag for both directions")
    check(linear((I, product(adjoint(k), k)), (I, product(adjoint(b), b))) == ID,
          "sum of success and failure effects")
    return u, f, k, b


def spot(y, bad):
    """Two global G pulses give G^2 only at the one reserved slot Y.
    The sign of 'bad' is a response of the running aperture.
    """
    def turn(a, b, backward):
        s = scale(-1 if backward else 1, P)
        return linear((A, a), (scale(-1, s), b)), linear((s, a), (A, b))

    sign_y = reflection(y)
    l, r = turn(ID, ZERO, False)
    l, r = turn(l, product(sign_y, r), False)
    r = product(sign_y, r)
    c = add(H, NEG)
    small = linear((I, ID), (c, y))
    sn = scale(2, mul(A, P))
    check(l == small and r == linear((sn, y)), "addressed double turn")
    r = product(linear((I, ID), (scale(-2, I), bad)), r)
    l, r = turn(l, product(sign_y, r), True)
    k, b = turn(l, product(sign_y, r), True)
    bad_y = product(bad, y)
    check(k == linear((I, ID), (scale(-8, H), product(y, bad_y))), "spot survives")
    check(b == linear((scale(-2, sn), product(small, bad_y))), "spot response")
    check((b == ZERO) == (bad_y == ZERO), "exact one-column test")
    check(linear((I, product(adjoint(k), k)), (I, product(adjoint(b), b))) == ID,
          "spot retains every outcome")
    return k, b


def installation(t, frame, p):
    if t == 0:  # known initial address, no trial used
        return [], []
    lead = (1 if t < 3 else 2) if t < 4 else 0
    m = D-1 if t < 4 else D
    block = conjugate(adjoint(frame), p)
    positive = [spot(proj(ROOT), complement(block))] if t < 4 else []
    settings_pair, _ = settings(lead, m)
    repeated = [spot(proj(ID[lead]), block)]
    for op in settings_pair:
        _, _, k, b = angle_test(block, op)
        repeated.append((k, b))

    def physical(probes):
        return [(conjugate(frame, k), conjugate(frame, b)) for k, b in probes]
    return physical(positive), physical(repeated)


def install_cuts(cuts):
    frames = [ID, L[0], ID, ID]+[times(L[4:t]) for t in range(4, len(L))]
    return [installation(t, frame, cut) for t, (frame, cut) in enumerate(zip(frames, cuts))]

def ordered(first, count, fused):
    # For two separate settings take an alternating path. To run the two
    # in one word on an odd path, leave the first port idle at layer one.
    order = [first]
    for k in range(1, count):
        want = parity(first) ^ ((k - int(fused and count % 2)) % 2)
        valid = [j for j in range(D-count, D) if j not in order and parity(j) == want]
        order.append(next((j for j in valid if j != 8), valid[0]))
    check(sorted(order) == list(range(D-count, D)), "exact complement")
    check(order[-1-int(fused and count % 2)] == 8, "old switched port at far end")
    return order


def matching(order, start, colors):
    # Work charge is (k+2+d_in+2+d_out)/2, k=0 on a paid idle port.
    op, out = ID[:], colors[:]
    used = set()
    for i in range(start, len(order)-1, 2):
        x, y = order[i:i+2]
        check(colors[x] != colors[y], "compatible ZC8 colors")
        op[x] = {x: A, y: P}
        op[y] = {x: scale(-1, P), y: A}
        out[x], out[y] = colors[y], colors[x]
        used.update((x, y))
    for i, col in enumerate(op):
        for j, amp in col.items():
            k = 0 if i not in used else 1 + int(i != j)
            c = k + 4 + colors[i] + out[j]
            check(c % 2 == 0 and c > 0, "integer frame payment")
            check(amp in ((I, A, P)[k], scale(-1, (I, A, P)[k])), "signed cell")
    check(product(adjoint(op), op) == ID, "unitary pulse")
    rest = proj(*(ID[i] for i in NAMES if i not in used))
    gap = diff(linear((I, op), (I, adjoint(op))), linear((scale(2, A), ID)))
    check(gap == linear((scale(2, add(I, scale(-1, A))), rest)), "positive layer")
    return op, out, gap


def settings(first, count):
    colors = list(map(parity, NAMES))
    order = ordered(first, count, False)
    split = [matching(order, j, colors)[0] for j in (0, 1)]
    order = ordered(first, count, True)
    x, c, gapx = matching(order, count % 2, colors)
    y, _, gapy = matching(order, 1-count % 2, c)
    v = product(y, x)
    t = linear((I, x), (I, adjoint(y)), (scale(-2, A), ID))
    check(linear((I, v), (I, adjoint(v)), (scale(-2, H), ID)) ==
          linear((I, product(adjoint(t), t)), (scale(2, A), gapx),
                 (scale(2, A), gapy)), "positive fused angle")
    path = [ID[first]]
    for _ in range(count-1):
        path.append(apply(v, path[-1]))
    check(rank_mod(path) == count, "old rejected direction is cyclic")
    return split, v


def calibration(t, frame, p):
    if t < 4:
        lead = 1 if t < 3 else 2
        z = [{i: NEG if i & lead else I} for i in NAMES]
        suffix = times(L[t:4])
        phase = conjugate(adjoint(suffix), z)
        err, coeff = tag(frame[0], phase, p)
        check((err, coeff) == (Z, H), "only the old future binary sign")
        check(apply(phase, frame[0]) ==
              combine((H, frame[0]), (scale(-2, mul(A, P)), frame[lead])),
              "actual returned column")
        return lead, D-1
    # The all-zero b,f word really occurred. Use its surviving column,
    # not an assertion of universal inactivity on the later stages.
    check(not apply(p, frame[0]), "one genuine settled refusal")
    return 0, D


def periods(extra, dormant):
    frames, _, ideal, cuts = cut_data(L, extra, dormant)
    frames += [times(L[4:t]) for t in range(4, len(L))]
    prepared, split_total, fused_total, work = [], Z, Z, 0
    for t, (p, e, frame) in enumerate(zip(cuts, ideal, frames)):
        check(product(p, e) == e, "live")
        lead, count = calibration(t, frame, p)
        split, fused = settings(lead, count)
        block = conjugate(adjoint(frame), p)
        row = []
        for i, v in enumerate([*split, fused]):
            u, f, k, b = angle_test(block, v)
            check((u == Z) == (f == ZERO), "no missed unit loss")
            check(product(v, conjugate(adjoint(frame), e)) ==
                  conjugate(adjoint(frame), e), "live work unchanged")
            if i < 2:
                split_total = add(split_total, u)
                # Here block is diagonal on the chosen true examples.
                # Each of the four charged passages sees the same spectrum.
                check(product(f, f) == linear((mul(P, P), f)), "single-layer leakage")
                check(trace(f) in (Z, mul(P, P)), "at most one hidden crossing")
                if f != ZERO:
                    work += 4
                row.append((conjugate(frame, k), conjugate(frame, b)))
            else:
                fused_total = add(fused_total, u)
                check((u == Z) == (p == e), "one fused experiment selects")
        probes = installation(t, frame, p)
        check(t == 0 or probes[1][1:] == row, "wiring of repeated pulses")
        prepared.append(probes)
    return prepared, split_total, fused_total, work


def roll(row, turns=D):
    # Computational histories 00,01,10,11 are kept on the first pass.
    # Each later error goes to a different odd address. On an older odd
    # address the subsequent four unmarked signs and transport cancel.
    survivors = [ROOT]
    hit = None
    mass = Z
    tag_count = 0
    for j in range(turns):
        for t, (u, pair) in enumerate(zip(L, row)):
            if j == 0 and t in (3, 4):
                bit = 1 if t == 3 else 2
                survivors = [{i: a for i, a in s.items() if bool(i & bit) == val}
                             for s in survivors for val in (False, True)]
                check(all(survivors), "every actual b,f address")
            positives, repeated = pair
            probes = positives+repeated if j == 0 else repeated
            for phase, (k, b) in enumerate(probes):
                fails = [apply(b, s) for s in survivors]
                survivors = [apply(k, s) for s in survivors]
                if hit is None and any(fails):
                    hit = (j, t, phase)
                mass = add(mass, *(inner(s, s) for s in fails))
                tag_count += 1
            survivors = [apply(u, s) for s in survivors]
    check(add(mass, *(inner(s, s) for s in survivors)) == I, "all terminal weight")
    check((hit is None) == (mass == Z), "no cancellation at older addresses")
    return hit, mass, tag_count


def full_frame():
    # Actual Gram lower bound for the unmonitored inputs over B=16 turns.
    for t in range(len(L)):
        work = times(L)
        x = times(L[:t])
        v = ROOT
        columns = []
        for _ in range(D):
            columns.append(apply(x, v))
            v = apply(work, v)
        check(rank_mod(columns) == D, "old root spans a full slot")
        for i in NAMES:
            for j in NAMES:
                check(inner(columns[i], columns[j]) ==
                      (I if i == j else H if abs(i-j) == D//2 else Z), "root Gram")


def nullity(ops, n, symmetric):
    # Rank over F_101 is a lower bound for the characteristic-zero rank.
    # The identity and, in even size, the signed reversal give the matching
    # characteristic-zero witnesses, except for the orientation check.
    prime = 101
    index = [(i, j) for i in range(n) for j in range(i if symmetric else 0, n)]
    lookup = {ij: k for k, ij in enumerate(index)}

    def cell(i, j):
        return lookup[(j, i) if symmetric and i > j else (i, j)]

    def coefficient(x):
        return sum(c*27**i for i, c in enumerate(x)) % prime

    pivots = {}
    for u in ops:
        t = adjoint(u)
        for i in range(n):
            for j in range(n):
                row = {}
                for k, value in u[j].items():
                    l = cell(i, k)
                    row[l] = (row.get(l, 0) + coefficient(value)) % prime
                for k, value in t[i].items():
                    l = cell(k, j)
                    row[l] = (row.get(l, 0) - coefficient(value)) % prime
                while True:
                    row = {k: v for k, v in row.items() if v}
                    if not row:
                        break
                    leading = min(row)
                    c = row[leading]
                    if leading not in pivots:
                        pivots[leading] = {k: (v*pow(c, -1, prime)) % prime
                                           for k, v in row.items()}
                        break
                    for k, v in pivots[leading].items():
                        row[k] = (row.get(k, 0)-c*v) % prime
    return len(index)-len(pivots)


def real_and_complex():
    for n in range(2, D+1):
        a, b = (matching(list(range(n)), j, [i % 2 for i in NAMES])[0]
                for j in (0, 1))
        check(nullity([a, b], n, True) == 1, "real symmetric commutant")
        check(nullity([a, b], n, False) == 1 + (n % 2 == 0), "real algebra")
        if n % 2 == 0:
            block = proj(*ID[:n])
            rev = [{n-1-i: scale((-1)**i, I)} for i in range(n)] + ZERO[n:]
            check(adjoint(rev) == linear((NEG, rev)), "skew reversal")
            check(product(rev, rev) == linear((NEG, block)), "complex structure")
            for w in (a, b):
                check(product(w, rev) == product(rev, w), "hidden complex projector")
            if n > 2:
                other = a[:]
                other[:2] = adjoint(a)[:2]
                check(nullity([a, b, other], n, False) == 1, "one reversed pair")
    print("PASS dimensions 2..16, real symmetric, skew and orientation controls.")

def controls():
    y = ID[1]
    live = proj(ROOT)
    hidden = proj(ROOT, ID[8])
    split, fused = settings(1, D-1)
    # A single matching misses one entire inactive connected component.
    order = ordered(1, D-1, False)
    u = proj(ROOT, ID[order[2]], ID[order[3]])
    check(angle_test(u, split[0])[0] == Z and angle_test(u, split[1])[0] != Z,
          "two separate settings are needed if the product cannot be used")
    check(all(angle_test(ID, v)[0] == Z for v in [*split, fused]), "missing refusal")
    z = [{i: NEG if i & 1 else I} for i in NAMES]
    phase = conjugate(adjoint(golden(1)), z)
    check(tag(ROOT, phase, ID)[0] == scale(8, H2), "old tag detects full support")
    # A mere permutation sends a hidden vector completely out of P.
    turn = ID[:]
    turn[1], turn[8] = ID[8], y
    u, f, _, _ = angle_test(hidden, turn)
    check(u == Z and trace(f) == I, "orthogonal false zero")
    # If the later aperture can follow the choice, the test has no force.
    for gate in [*split, fused]:
        new = conjugate(gate, hidden)
        check(conjugate(adjoint(gate), new) == hidden, "different cut hides the pulse")
    check(angle_test(hidden, fused)[0] != Z and angle_test(live, fused)[0] == Z,
          "same aperture")
    # Coherences need not be diagonal in the order of the test.
    for i in range(2, D-1):
        for j in range(i+1, D):
            u = proj(ROOT, {i: A, j: P})
            check(not apply(u, y) and angle_test(u, fused)[0] != Z, "oblique rank-one")
    # Every subset of unissued axes, without a rank or a connectedness prior.
    for m in (D-1, D):
        good = 0
        for bits in tuples((0, 1), repeat=m-1):
            word = (0,) + bits
            boundary = sum(a != b for a, b in zip(word, word[1:]))
            check(bool(boundary) == any(bits), "path boundary")
            good += int(boundary == 0)
        check(good == 1, "unique diagonal cut")


def tape(n):
    # Reachable pointer 0 and n odd positions. Two report bits and parity.
    bits = (2*n-1).bit_length()
    width = 2**bits
    odds = [i for i in range(width) if parity(i)]
    check(len(odds) >= n and len(odds) == width//2, "odd click positions")
    check(odds[0] == 1 and len(set(odds[:n])) == n, "no address reused")
    cells = width*8
    for j in range(cells):
        for r in (0, 1, 2):
            mask = (1 << (bits+r)) ^ (1 << (bits+2)) if r < 2 else 0
            check(parity(j ^ mask) == parity(j) and (j ^ mask) ^ mask == j,
                  "paid report plus parity")
    check(cells == 8192, "all tape cells charged")
    check(D+1+3*D//2 == 41, "fixed full exits")
    return cells


def main():
    check(power(P, 3) == H and add(scale(2, P), NEG) == H, "angle margin")
    real_and_complex()
    controls()
    full_frame()
    cases = ((0, False, 0, 0), (4, False, 4, 2), (8, False, 3, 2), (0, True, 2, 1))
    for extra, dormant, count, whole in cases:
        row, split, fused, work = periods(extra, dormant)
        check((split, fused, work) == (scale(count, H), scale(whole, H), 4*count),
              "defect and actual number of extra contact terms")
        check(roll(row, 1)[1] == Z, "one sweep misses unused addresses")
        hit, mass, n = roll(row)
        check(n == 483 and (mass == Z) == (not count), "complete paid comparison")
        print("extension", extra, dormant, "split/p^3", count, "fused/p^3", whole,
              "first click (turn, stage, pulse)", hit)
    _, _, old, _ = cut_data(L, 0)
    for t in (1, 2, 3):
        cuts = old[:]
        cuts[t] = ZERO  # u and the negative spot both vanish
        event, mass, _ = roll(install_cuts(cuts))
        check(event == (0, t, 0) and mass != Z, "detect loss of mandatory column")
    for t in (1, 3, 4, 8):
        cuts = old[:]
        cuts[t] = ID   # all hidden rotations now commute
        event, mass, _ = roll(install_cuts(cuts))
        check(event is not None and event[1] == t and mass != Z,
              "one actual affirmative on a forbidden direction")
    cells = tape(n)
    print("PASS one root, two issued bits, all", cells,
          "tape cells. B-H per Spin =", cells, "* [41 j(1) + 16 j(p^2)]")


if __name__ == "__main__":
    main()
