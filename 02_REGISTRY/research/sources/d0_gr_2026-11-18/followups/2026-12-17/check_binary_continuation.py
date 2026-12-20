"""Repeated binary readouts of the billed projector, starting at the old root.
No test input on an unused wire. All clock calculations use Q[a], a^4+a^2=1.
"""
from fractions import Fraction as F
from math import lcm

from check_tag_selection import (
    A, D, H, I, ID, P, ROOT, Z, ZERO, add, adjoint, apply, check, combine, complement,
    cut_data, inner, linear, mul, paid_clock, product, proj, scale, trace,
)
from check_tag_journal import apply as move
from check_tag_journal import bracket, density_step, merge, total
from check_archive_tick import rank_mod, sub
from check_schur_receipt import hidden, decimals, neg, check_loss


def reduce_columns(cols):
    def red(x):
        u = F(x)
        return (u.numerator * pow(u.denominator, -1, 101)) % 101
    return [{i: tuple(red(c) for c in z) for i, z in col.items()} for col in cols]


def vec(rho):
    return [{i: x for (i, k), x in rho.items() if k == j} for j in range(D)]


def split_f(x):
    # A genuine reading of f on b=0 before the next paid aperture.
    # The completed half b=1 remains coherent.
    def name(i):
        return 2 if i & 1 else (i >> 1) & 1
    return {(i, j): a for (i, j), a in x.items() if name(i) == name(j)}


def chain(steps, cuts, old, read_f, horizon, lost=None):
    ops = [density_step(u) for u in steps]
    yes = [density_step(p) for p in cuts]
    no = [density_step(complement(p)) for p in cuts]
    archive = [density_step(complement(p)) for p in old]
    rho = {(0, 0): I}
    result, mass = [], []
    reached = [[] for _ in steps]
    for k in range(1, horizon+1):
        s = k % 11
        r = move(ops[(k-1) % 11], rho)
        if s == 4 and read_f:
            r = split_f(r)
        if lost is not None and s == lost[0]:
            # Actual repeated loss. The deficit is not renormalized.
            r = move(lost[1], r)
        a, b = move(yes[s], r), move(no[s], r)
        result.append(total(a))
        rho = merge(a, b)
        check(total(rho) == total(r), "the complete unconditioned partition")
        mass.append(total(rho))
        if k <= 90:
            reached[s].extend(vec(move(archive[s], r)))
    return result, mass, reached


def shifted_pair(steps, start, count):
    cols = start
    for k in range(3, 3+count):
        cols = [apply(steps[k % 11], y) for y in cols]
    return cols


def coverage(steps, sign):
    # Bare propagation with a single old root for 176 steps.
    v = ROOT
    orbit = [[] for _ in range(11)]
    for k in range(176):
        orbit[k % 11].append(v)
        v = apply(steps[k % 11], v)
    for columns in orbit:
        check(rank_mod(columns) == 16, "cyclic root")
        for i, a in enumerate(columns):
            for j, b in enumerate(columns):
                check(inner(a, b) ==
                      (I if i == j else scale(sign, H) if abs(i-j) == 8 else Z),
                      "all entries of the 176-column Gram matrix")
    # The actual first b readout spans both columns at place 3.
    # After it 88 successive inputs cover the width by orthogonal pairs.
    blocks = [[] for _ in range(11)]
    pair = ID[:2]
    for k in range(3, 91):
        blocks[k % 11].extend(pair)
        pair = [apply(steps[k % 11], y) for y in pair]
    for cols in blocks:
        check(product(cols, adjoint(cols)) == ID, "orthogonal 88-step sweep")


def copies(steps, old, places):
    new = old.copy()
    for k in places:
        new[k] = proj(ID[15])
        v = ID[15]
        for step in steps[k:]:
            v = apply(step, v)
        check(proj(v) == old[0], "the same root question pulled back")
    return new


def hidden_histories(steps, live, old):
    # Compare a full instrument, including the root outcome, on
    # every matrix unit. The record at each extra contact is hidden.
    # Data arriving just after place 4 can be entangled with a reference.
    first, both = [copies(steps, old, indices) for indices in ((6,), (6, 8))]
    for k, cuts in enumerate((old, first, both)):
        check_loss(steps, live, cuts, k)
    # In a frame ending at the root all after-4 readings become
    # identity channels or pinches by the root projector.
    yes, no = (density_step(c) for c in (old[0], complement(old[0])))
    for i in range(D):
        for j in range(D):
            x = {(i, j): I}
            ref = (move(yes, x), move(no, x))
            for _ in range(2):
                x = merge(move(yes, x), move(no, x))
                check((move(yes, x), move(no, x)) == ref, "both final maps")
    # Do not assume that the hidden outcome has probability zero.
    for read_f in (False, True):
        data = [chain(steps, p, old, read_f, 91)[0] for p in (old, first, both)]
        check(all(data[0][i] == data[1][i] == data[2][i] for i in range(91)
                  if (i+1) % 11 not in (6, 8)), "all exposed admissions")
        sig = [next(i+1 for i, (a, b) in enumerate(zip(left, right)) if a != b)
               for left, right in zip(data, data[1:])]
        check(sig == ([39, 41] if read_f else [83, 85]), "first privately different tick")
        print("hidden copies, f", int(read_f), "first private differences", sig)
    return [old, first, both]


def uniform_change(steps, cuts, read_f):
    # Two neighbouring reported admissions, both orientations.
    # Input before the first is the unnormalized identity.
    up, down = Z, Z
    for s, (u, p) in enumerate(zip(steps, cuts)):
        j = (s+1) % 11
        for current, nxt in ((p, complement(cuts[j])), (complement(p), cuts[j])):
            x = {(i, k): t for k, col in enumerate(current) for i, t in col.items()}
            y = move(density_step(u), x)
            if read_f and j == 4:
                y = split_f(y)
            val = total(move(density_step(nxt), y))
            if current == p:
                down = add(down, val)
            else:
                up = add(up, val)
    check(up == down, "balance in a stationary input")
    return down


def extra_reading(steps, live, old):
    # Move a component of the hidden input via f. A noncommuting
    # resolution really changes the amount seen by the comparison.
    pre = hidden(old, 3, ID[4])
    post = hidden(pre, 4, steps[3][4])
    check_loss(steps, live, post, 1)
    raw = uniform_change(steps, post, False)
    read = uniform_change(steps, post, True)
    check(raw == add(scale(2, I), mul(P, P)), "single hidden exit")
    check(add(read, neg(raw)) == scale(2, H), "noncommuting correction")


def free_average(steps):
    # Three harmonics per orthogonal level. This alternative is
    # available only if all readings before the queried pair can wait.
    left = add(scale(F(3, 16), I), scale(F(1, 8), P))
    middle = add(I, scale(-2, left))
    rho = [ZERO]*11
    u = ROOT
    for i in range(264):
        j = i % 11
        rho[j] = linear((I, rho[j]), ((left, middle, left)[i//88], proj(u)))
        u = apply(steps[j], u)
    check(all(x == linear((scale(F(1, 2), I), ID)) for x in rho),
          "exact 264-point identity")


def double(a, b):
    return [dict(v) for v in a]+[{i+D: value for i, value in v.items()} for v in b]


def tagged_coverage(layers, read):
    # At the third read the unbroken input and its outcome-1 part
    # generate two different tag directions in the unfolded data frame.
    start = read[3]
    gap = start-read[0]
    check(gap == 19 and gap+16*len(layers) == 963, "transmission horizon")
    x = ROOT
    for k in range(read[0], start):
        x = apply(layers[k][0], x)
    y = {i: a for i, a in x.items() if i >= D}
    check(y == {D+1: scale(-2, mul(A, mul(P, P)))}, "outcome 1 at place three")
    reached = [[], []]
    for j in range(16):
        for k in range(len(layers)):
            op = layers[(start+k) % len(layers)][0]
            x, y = apply(op, x), apply(op, y)
            if k == 1:
                # G then the sign at place three. Strip off one
                # nonzero component of each known tag direction.
                for t, (z, m, n) in enumerate(((x, A, P), (y, neg(P), neg(A)))):
                    check(all(mul(n, z.get(i, Z)) == mul(m, z.get(i+D, Z))
                              for i in range(D)), "transported tag axis")
                    reached[t].append({i: a for i, a in z.items() if i < D})
    check(sub({0: mul(A, A)}, {0: mul(P, P)}) == {0: H}, "independent tag axes")
    check([rank_mod(c) for c in reached] == [16, 16], "full coverage from one tag")
    # The squared-norm calibration also pins every positive degree.
    size = len(layers)*2*D
    neighbours = [set() for _ in range(size)]
    for s, (op, _, _) in enumerate(layers):
        for i, col in enumerate(op):
            for j in col:
                x, y = 2*D*s+i, (2*D*(s+1)+j) % size
                neighbours[x].add(y)
                neighbours[y].add(x)
    stack, colors, odd = [0], {0: 0}, False
    while stack:
        i = stack.pop()
        for j in neighbours[i]:
            if j in colors:
                odd |= colors[i] == colors[j]
            else:
                colors[j] = 1-colors[i]
                stack.append(j)
    check(len(colors) == size and odd, "connected nonbipartite tagged graph")


def tagged_clock(steps, cuts, rank):
    """Verify the entire 59-layer clock on the actual 32 wires."""
    full = double(ID, ID)
    g = [{i: A, i+D: P} for i in range(D)]+[{i: neg(P), i+D: A} for i in range(D)]
    controls = []
    for s, p in enumerate(cuts):
        v = steps[0] if s == 1 else ID
        diagonal = product(adjoint(v), product(p, v))
        for i, col in enumerate(diagonal):
            check(col in ({}, {i: I}), "literal address cut")
        z = linear((scale(2, I), diagonal), (neg(I), ID))
        change = [double(ID, z)]
        if s == 1:
            change = [double(adjoint(v), adjoint(v))]+change+[double(v, v)]
        controls.append(change)
    layers, read = [], []
    initial = double(cuts[0], cuts[0])
    monodromy, ordinary = full, ID
    for s, u in enumerate(steps):
        # Incoming sign, inverse tag rotation, readout, next rotation,
        # outgoing sign, data. The first sign belongs to the preceding
        # data transfer. No averaging over a fictitious blank tag.
        p = double(cuts[s], cuts[s])
        local = full
        read.append(len(layers)+len(controls[s])+1)
        for v in controls[s]+[adjoint(g), g]+controls[s]:
            layers.append((v, p, False))
            local = product(v, local)
            p = product(v, product(p, adjoint(v)))
            check(product(p, p) == p, "every intermediate aperture is transported")
        check(local == full and p == double(cuts[s], cuts[s]), "cancellation of holds")
        data = double(u, u)
        layers.append((data, p, True))
        ordinary = product(u, ordinary)
    count = flips = 0
    paid, reference = Z, Z
    check(len(layers) == 59 and layers[0][1] == initial, "actual schedule")
    for s, (u, p, data) in enumerate(layers):
        q = layers[(s+1) % len(layers)][1]
        check(product(adjoint(u), u) == full, "all physical wires")
        is_pair = len(u[0]) == 2
        check(all(len(col) == 1+int(is_pair) for col in u), "one layer type")
        for i, col in enumerate(u):
            for j, w in col.items():
                k = 1+int(i != j) if is_pair else 0
                check(w in ((I, A, P)[k], neg((I, A, P)[k])), "per-arrow amplitude")
                x = 2+((bin(i).count("1")+flips) % 2)
                y = 2+((bin(j).count("1")+flips+int(is_pair)) % 2)
                check((x+y+k) % 2 == 0 and x+y+k >= 4, "both frames")
                count += 1
        flips += is_pair
        monodromy = product(u, monodromy)
        reached = product(u, p)
        received = product(q, reached)
        spent = [sub(a, b) for a, b in zip(reached, received)]
        if not data:
            check(not any(spent) and product(q, u) == reached, "no change either way")
        paid = add(paid, *(inner(v, v) for v in spent))
    for i, u in enumerate(steps):
        leak = product(complement(cuts[(i+1) % 11]), product(u, cuts[i]))
        reference = add(reference, *(inner(v, v) for v in leak))
    check(flips == 36 and count == 3040, "full arrow and parity count")
    check(monodromy == double(ordinary, ordinary), "two copies at the seam")
    check(paid == scale(2, reference) == scale(2, add(mul(P, P), scale(1+rank, I))),
          "doubled paid feedback")
    check(425*59*32*4 == 3209600, "all heat modes")
    tagged_coverage(layers, read)


def tag_experiment(steps, cuts):
    # Each of the four blocks of the physical controlled tag
    # must transform to +/- the indicated Kraus amplitude.
    g = [{i: A, i+D: P} for i in range(D)]+[{i: neg(P), i+D: A} for i in range(D)]
    z = [linear((scale(2, I), p), (neg(I), ID)) for p in cuts]
    actual = Z
    for s, u in enumerate(steps):
        j = (s+1) % 11
        block = product(adjoint(g), product(double(ID, z[j]), product(
            double(u, u), product(double(ID, z[s]), g))))
        square = product(double(ID, z[j]), product(block, double(ID, z[s])))
        k = linear((P, u), (mul(P, P), product(z[j], product(u, z[s]))))
        v = mul(A, P)
        b = linear((v, product(z[j], u)), (neg(v), product(u, z[s])))
        for i in range(2):
            for l in range(2):
                part = [{key-i*D: a for key, a in col.items() if key//D == i}
                        for col in square[l*D:(l+1)*D]]
                check(part == (k if i == l else b if i == 0 else linear((neg(I), b))),
                      "physical tag with previous value reused")
        positive = product(adjoint(b), b)
        up = product(cuts[j], product(u, complement(cuts[s])))
        down = product(complement(cuts[j]), product(u, cuts[s]))
        check(positive == linear((scale(4, H), product(adjoint(up), up)),
                                 (scale(4, H), product(adjoint(down), down))),
              "exact change effect on all inputs")
        actual = add(actual, trace(positive))
    check(actual == mul(scale(8, H), uniform_change(steps, cuts, False)),
          "trace of unreset tag")


def comparison():
    for sign in (1, -1):
        steps, _ = paid_clock(sign)
        coverage(steps, sign)
        _, live, old, _ = cut_data(steps, 0)
        for rank, cuts in enumerate(hidden_histories(steps, live, old)):
            tagged_clock(steps, cuts, rank)
            tag_experiment(steps, cuts)
            for read_f in (False, True):
                check(uniform_change(steps, cuts, read_f)
                      == add(scale(1+rank, I), mul(P, P)), "charge from one comparison")
        extra_reading(steps, live, old)
        free_average(steps)
        # Direction invisible to the old coherent return.
        quiet = hidden(old, 2, sub(ID[4], ID[8]))
        # At an empty place before the seam the new direction
        # sees the last level if f has not been read.
        late = shifted_pair(steps, ID[:2], 83)
        last = hidden(old, 9, late[0])
        cases = [
            ("4-4", cut_data(steps, 4)[3], 1),
            ("4-8", cut_data(steps, 8)[3], 2),
            ("dormant", cut_data(steps, 0, True)[3], 1),
            ("coherent", quiet, 1), ("late", last, 1),
        ]
        for label, p, n in cases:
            check_loss(steps, live, p, n)
        for read_f in (False, True):
            target, mass, reached = chain(steps, old, old, read_f, 91)
            check(mass == [I]*91, "no discarded attempts")
            ranks = [rank_mod(reduce_columns(c)) for c in reached]
            check(ranks == [15]*4+[16]*7, "full archive at each place from actual inputs")
            print("seam", sign, "f", int(read_f), "row ranks", ranks)
            table_pair = [target]
            for label, p, n in cases:
                table, mass, _ = chain(steps, p, old, read_f, 91)
                check(mass == [I]*91, "all names in the same program")
                first = next(i for i in range(91) if target[i] != table[i])
                delta = add(table[first], neg(target[first]))
                d = lcm(*(F(x).denominator for x in delta))
                check(bracket(tuple(int(d*x) for x in delta))[0] > 0,
                      "first discrepancy can only be upward")
                check(first+1 <= 90, "marginal horizon")
                print(label, first+1, decimals([Z, Z, delta])[0])
                if label == "coherent":
                    check((first+1, delta) == ((13, mul(H, mul(P, P))) if read_f else (24, H)),
                          "formerly invisible axis")
                if label in ("4-4", "4-8"):
                    table_pair.append(table)
            i = 11 if read_f else 22
            a = scale(2, mul(H, mul(P, P))) if read_f else scale(2, H)
            check([m[i:i+2] for m in table_pair] == [[Z, Z], [a, a], [a, Z]],
                  "all three prices separated by two ordinary marginals")
            check(table_pair[1][:i+1] == table_pair[2][:i+1], "last unresolved equality")
            # P need not include old questions to falsify identification
            # by rank alone. Move the whole old projection to other axes.
            wrong = [proj(ID[6]) if i < 4 else ZERO for i in range(11)]
            check(add(*(trace(p) for p in wrong)) == scale(4, I), "same rank")
            alt, _, _ = chain(steps, wrong, old, read_f, 5)
            check(alt[0] != target[0], "old name omitted")


def witness(steps):
    """Poisson equation in the actual frames of the paid clock."""
    normed = lambda q: scale(F(q), I)
    opp = scale(-1, I)
    n = 88
    sigma = mul(A, P)
    pair = ID[:2]
    w = [ZERO]*11
    shift = scale(F(1, 8), sigma)
    for j in range(n):
        m = F(n-1-2*j, 4*n)
        u, v = pair
        off = [combine((u.get(i, Z), v), (v.get(i, Z), u)) for i in range(D)]
        s = j % 11
        w[s] = linear((I, w[s]), (normed(m+F(1, 4)), proj(u)),
                      (normed(m-F(1, 4)), proj(v)), (shift, off))
        pair = [apply(steps[s], y) for y in pair]
    for j, step in enumerate(steps):
        alert = linear((I, w[(j+1) % 11]), (opp, product(step, product(w[j], adjoint(step)))))
        expected = linear((normed(-F(1, 176)), ID), (I if j == 10 else Z, proj(ROOT)))
        check(alert == expected and adjoint(w[j]) == w[j], "all 11 Poisson blocks")
    check(add(*(trace(t) for t in w)) == Z, "trace-free potential")
    hs = add(*(trace(product(t, t)) for t in w))
    # 1/(sin(2 theta)^2) = 1/(4*p^3) = (3+2*p)/4.
    exact = add(normed(F(n*n-1, 24*n)+F(3*n, 32)), scale(F(n, 16), P))
    check(hs == exact and decimals([Z, Z, hs])[0] < 16, "exact HS norm")
    check(F(n*n-1, 24*n)+F(3*n, 32)+F(n, 16)*F(5, 8) < 16, "rational upper bound")
    print("Exact root identity with HS norm squared", decimals([Z, Z, hs])[0])


def thresholds():
    from math import isqrt

    for r in (1, 4):
        for layers in (1, 2):
            n = r**2*layers*2**24
            d, e = r*176, r*4
            upper = 2+isqrt(1+n*layers)
            c = F(16*d**2*upper**2, r*n*n)
            check((e+1)*c < F(39, 100)**2, "gap for all observed ranks")
            channels = 1 if layers == 1 else 3
            rate = 2*r*F(1382, 1000)+F(2, channels)
            check(c*rate < F(1, channels**2), "switch gap with intervening f")
            sn = r*r*channels*2**24
            s_upper = 2+isqrt(1+sn*channels)
            sc = F(16*d**2*s_upper**2, r*sn*sn)
            check(sc*rate < F(1, channels**2), "unreset golden-tag gap")
            q = 2*(16*r)**2-1
            print("copies", r, "readings", layers, "sufficient N", n,
                  "rank gap >.11, exact equality of", q, "period totals suffices")


def warmup_control():
    # A noncyclic root misses a whole copy. The answer is still exact.
    ok = proj(ROOT)
    wrong = proj(ROOT, ID[1])
    check(apply(ok, ROOT) == apply(wrong, ROOT) and trace(ok) != trace(wrong),
          "the extra summand is not sampled without a cyclic input")
    # A cyclic input can also have unequal spectral weights. An
    # orthogonal two-dimensional step has eigenvalues 1 and -1.
    # Project onto either eigenspace. Measuring does not change the
    # initial weights, and neither weight is one half.
    h, k = {0: A, 1: P}, {0: neg(P), 1: A}
    r = proj(h)
    u = linear((I, r), (neg(I), proj(k)))
    check(product(u, u) == ID[:2]+[{}]*(D-2), "two-axis reflection")
    check(rank_mod([ROOT, apply(u, ROOT)]) == 2, "cyclic but biased")
    check(inner(ROOT, apply(r, ROOT)) == P and scale(2, P) != I, "biased limit")


def reusable(rng, unitary, mm, near, projector):
    """No reset and no feed-forward. Keep both actual conditional tag states."""
    import numpy as np

    p = (np.sqrt(5)-1)/2
    a = np.sqrt(p)
    total_cases = 0
    for n in (4, 8, 11):
        eye = np.eye(n, dtype=complex)
        for trial in range(24):
            # A cyclic trace-vector input with unknown left and right frames.
            base = unitary(n)
            root = projector(base[:, :1])
            k = 1+trial % (n-1)
            p0 = projector(base[:, :k])
            z = 2*p0-eye
            h = a*eye+1j*p*z
            u = mm(base, np.roll(eye, 1, axis=0), base.conj().T)
            w = mm(base, np.diag([(n-1-2*i)/(2*n) for i in range(n)]), base.conj().T)
            s = np.diag(1-rng.uniform(.05, .28, size=n)) if trial % 4 == 1 else eye
            t = mm(s, u, s)
            if trial % 3:
                f = projector(unitary(n)[:, :n//2])
                b = [f, eye-f]
            else:
                b = [eye]
            operators = [mm(c, t) for c in b]
            amp = []
            mixed = []
            trace_up = trace_down = 0.
            for v in operators:
                zz = mm(z, v, z)
                same = p*v+p*p*zz
                cross = a*p*(zz-v)
                alt = p*p*v+p*zz
                amp.append(((same, cross), (cross, alt)))
                diff = a*p*(mm(z, v)-mm(v, z))
                near(mm(h, v, h.conj().T), same+1j*diff, "positive rotation")
                near(mm(h.conj().T, v, h), same-1j*diff, "negative rotation")
                mixed.extend([(same+1j*diff)/np.sqrt(2), (same-1j*diff)/np.sqrt(2)])
                trace_up += np.linalg.norm(mm(p0, v, eye-p0))**2
                trace_down += np.linalg.norm(mm(eye-p0, v, p0))**2
            state = [root, 0*root]
            y = root
            signal = 0.
            horizon = 18
            for _ in range(horizon):
                after = [0*root, 0*root]
                alt = sum((mm(b, y, b.conj().T) for b in mixed), 0*root)
                flip = 0.
                for block in amp:
                    for c in range(2):
                        for d in range(2):
                            r = block[c][d]
                            effect = mm(r, state[d], r.conj().T)
                            after[c] += effect
                            if c != d:
                                flip += np.trace(effect).real
                expected = sum(np.trace(mm(v, y, v.conj().T)).real for x in operators
                               for v in (mm(p0, x, eye-p0), mm(eye-p0, x, p0)))
                check(abs(flip-4*p**3*expected) < 1.e-10, "one actual tag comparison")
                near(after[0]+mm(z, after[1], z), alt, "unreset change of frame")
                signal += flip/(4*p**3)
                state, y = after, alt
            if trial % 4 == 1:
                check(np.trace(y).real < .99, "transmission losses remain in the statistic")
            else:
                check(abs(trace_up-trace_down) < 1.e-10, "balanced directions")
                width = 1 if len(b) == 1 else 3
                value = 2*trace_down
                limit = (1+np.sqrt(1+horizon*width))*np.linalg.norm(w)*np.sqrt(value)
                check(abs(signal-horizon*value/n) <= limit+1.e-9, "unreset tag estimate")
            total_cases += 1
    print(total_cases, "unreset tag instruments, 18 steps including lossy controls")


def numeric():
    import numpy as np
    from check_unread_cut import mm, near, projector

    rng = np.random.default_rng(29334)

    def unitary(d):
        return np.linalg.qr(rng.normal(size=(d, d))+1j*rng.normal(size=(d, d)))[0]

    def act(t, y):
        return mm(t, y, t.conj().T)

    def pinch(p, x):
        return act(p, x)+act(np.eye(len(p))-p, x)

    def hs(x, y):
        return np.vdot(x, y).real

    # A single fixed program is used at every step. Extra dephasings
    # are noncommuting projective measurements of the same data.
    cases = 0
    for d in (4, 6, 12):
        eye = np.eye(d, dtype=complex)
        for layers in (1, 2, 3):
            for j in range(12):
                a = unitary(d)
                u = mm(a, np.roll(eye, 1, axis=0), a.conj().T)
                root = projector(a[:, :1])
                w = mm(a, np.diag([(d-1-2*i)/(2*d) for i in range(d)]), a.conj().T)
                near(w-act(u, w), root-eye/d, "tracial witness")
                cuts = [projector(unitary(d)[:, :(j+i) % (d-1)+1]) for i in range(layers)]
                rho = root.copy()
                p = cuts[-1]
                k = np.trace(p).real
                result = p.copy()
                score = 0.
                err = 0.
                n = (3, 11, 50)[j % 3]
                for _ in range(n):
                    score += hs(p, rho)-k/d
                    rho = act(u, rho)
                    for c in cuts:
                        rho = pinch(c, rho)
                    prior = result
                    y = prior
                    for c in reversed(cuts):
                        y = pinch(c, y)
                    result = act(u.conj().T, y)
                    residual = hs(prior, root-eye/d)-hs(prior, w)+hs(result, w)
                    check(residual**2 <= layers*hs(w, w)*(hs(prior, prior)-hs(result, result))
                          +1.e-10, "one loss in the adjoint")
                    err += residual
                check(abs(score-hs(p, w)+hs(result, w)-err) < 1.e-9, "adjoint telescoping")
                check((score-hs(p, w))**2 <= (1+n*layers)*hs(w, w)*k+1.e-9,
                      "finite answer and rank")
                cases += 1

    # The two diagonal answers do not determine a two-column effect.
    # The sign of the actual projection detects both missing entries.
    p = (np.sqrt(5)-1)/2
    mix = np.array([[1., 1.], [1., -1.]])/np.sqrt(2)
    x = np.eye(4)[:, :2]
    for delta in (.04, .19, .3):
        diag = np.array([p+delta, p-delta])
        v = np.vstack([mix*np.sqrt(diag), mix*np.sqrt(1-diag)])
        r = projector(v)
        near(mm(r, r), r, "actual orthoprojector")
        comp = mm(x.T, r, x)
        near(np.diag(comp), np.array([p, p]), "identical intensities")
        q = mm(projector(x), 2*r-np.eye(4), x)-(2*p-1)*x
        near(np.sum(q*q, axis=0), np.array([4*delta**2]*2), "physical sign")
        check((1-(1-p)/2**20)**2-np.prod(1-(1-diag)/2**20) > 0,
              "unequal price at equal diagonal")
    print(cases, "unitary programs with independent cuts, 3 bad compressions")
    reusable(rng, unitary, mm, near, projector)

if __name__ == "__main__":
    comparison()
    for sign in (1, -1):
        witness(paid_clock(sign)[0])
    thresholds()
    warmup_control()
    numeric()
