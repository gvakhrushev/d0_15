"""First physical opening after a genuine b=1 receipt.

The finite real examples, including both reversible counters, use
Z[a] with a^4+a^2=1. Only the nonzero rank witnesses use a field image.
"""
from math import sqrt

from check_archive_tick import power, minus, rank_mod
from check_tag_journal import bracket, higher
from check_tag_return import times
from check_tag_selection import (
    A, P, I, Z, D, ID, ROOT, ZERO, adjoint, add, apply, certificate,
    check, combine, complement, cut_data, inner, linear, mul, paid_clock,
    parity, product, proj, scale, trace,
)

K = D-2
LOAD = {0: P, 1: A}
CONTINUE = {0: A, 1: scale(-1, P)}
W = proj(ROOT, ID[1])
N = complement(W)


def val(c):
    return float(bracket(c)[0])


def matrix_sub(x, y):
    return linear((I, x), (scale(-1, I), y))


def pair(i, j):
    u = ID[:]
    u[i] = {i: A, j: P}
    u[j] = {j: A, i: scale(-1, P)}
    return u


def swap(i, j):
    u = ID[:]
    u[i], u[j] = u[j], u[i]
    return u


def archive():
    # Seven Givens/port-permutation layers at the seam, in chronological order.
    pairs = [tuple(sorted((i, i+1), key=lambda x: 1-parity(x))) for i in range(2, D, 2)]
    shift = ID[:]
    for x, y in zip(pairs, pairs[1:]+pairs[:1]):
        for i, j in zip(x, y):
            shift[i] = ID[j]
    u = [pair(0, 1), swap(0, 1), pair(0, 2), swap(0, 2),
         pair(2, 3), pair(2, 3), shift]
    steps = paid_clock()[0][:8]+u
    colors = [parity(i) for i in range(D)]
    edges = 0
    for g in steps:
        check(product(adjoint(g), g) == ID, "complete layer orthogonality")
        nxt = [None]*D
        for i, x in enumerate(g):
            for j, amp in x.items():
                length = 0 if len(x) == 1 else 1+int(i != j)
                check(amp in ((I, A, P)[length], scale(-1, (I, A, P)[length])),
                      "oriented signed entry")
                c = (colors[i]+length) % 2
                check(nxt[j] in (None, c), "one color per incoming address")
                nxt[j] = c
                twice = length+4+colors[i]+c
                check(twice % 2 == 0 and twice >= 4, "integer arrow work")
                edges += 1
        colors = nxt
    check(colors == [parity(i) for i in range(D)], "cyclic parity labels")
    m = times(steps)
    r = times(u[4:])
    check(apply(m, LOAD) == combine((P, ROOT), (A, r[2])), "single launch")
    check(apply(m, CONTINUE) == ID[1], "remaining lane stays at work")
    check(m[2] == combine((A, ROOT), (scale(-1, P), r[2])), "return door")
    x, span = ROOT, []
    for _ in range(D):
        span.append(x)
        x = apply(m, x)
    check(rank_mod(span) == D, "old root cyclic")
    print("Paid clock", len(steps), "steps", edges, "arrows, root rank", D)
    return steps, m, r


def controllability(m, r):
    b = product(N, product(m, N))
    v = apply(N, apply(m, LOAD))
    check(matrix_sub(N, product(b, adjoint(b))) == proj(v), "one archive entrance")
    cols = []
    for _ in range(K):
        cols.append(v)
        v = apply(b, v)
    check(rank_mod(cols) == K, "entire complement reached from one receipt")
    gram = proj(*cols)
    rem = times([b]*K)
    check(gram == matrix_sub(N, product(rem, adjoint(rem))), "finite telescope")
    # The first seven pairs have disjoint support; two columns per pair.
    sine2 = scale(4, power(P, 3))
    lower = scale(2, power(P, 4))
    for j in range(K//2):
        x, y = cols[j], cols[j+K//2]
        check(x == combine((A, apply(times([r]*(j+1)), ID[2]))), "first circuit")
        for i in range(K//2):
            if i != j:
                for z in (cols[i], cols[i+K//2]):
                    check(inner(x, z) == Z and inner(y, z) == Z, "independent pairs")
        xx, yy, xy = inner(x, x), inner(y, y), inner(x, y)
        det = minus(mul(xx, yy), mul(xy, xy))
        tr = add(xx, yy)
        check(det == mul(power(P, 2), sine2), "two visits per pair")
        check(higher(scale(2, P), tr) and higher(det, mul(lower, tr)), "frame bound")
    check(higher(lower, Z), "positive exact bound")
    print("Lower bound", f"{val(lower):.12f}", "trace through 14", f"{val(trace(gram)):.9f}")
    return lower


def first(steps, cuts, n, initial=LOAD):
    # At the first completed receipt there are no more queries in that
    # period. The following periods have the actual cuts at every slot.
    u = times(steps)
    x = apply(u, initial)
    good, bad, quiet = [], [], []
    for _ in range(n):
        total = inner(x, x)
        stop = []
        for gate, q in zip(steps, cuts):
            y = apply(q, x)
            stop.append(inner(y, y))
            x = apply(gate, apply(complement(q), x))
        good.append(stop[0])
        bad.append(add(*stop[1:]))
        quiet.append(inner(x, x))
        check(add(good[-1], bad[-1], quiet[-1]) == total, "first visit law")
    return good, bad, quiet


def pointer(steps, cuts, n):
    # The blank is fixed. At the end of each waiting lap age all marks.
    # The warm-up lap makes the original delivery before the first query.
    l = len(steps)
    size = 2 << (n*l).bit_length()
    slots = [i for i in range(size) if not parity(i)]
    blank = slots[0]
    marks = [slots[1+j*l:1+(j+1)*l] for j in range(n)]
    check(len(marks[-1]) == l, "all first marks are present")
    roll = list(range(size))
    for age, row in enumerate(marks):
        for t, x in enumerate(row):
            roll[x] = marks[(age+1) % n][t]
    flips = []
    for t in range(l):
        g = list(range(size))
        y = marks[0][t]
        g[blank], g[y] = y, blank
        flips.append(g)
    for g in flips+[roll]:
        check(sorted(g) == list(range(size)), "all old pointer entries included")
        check(all(parity(i) == parity(j) for i, j in enumerate(g)), "register parity")

    # Retain the actual b=1 receipt and its complement after the first run.
    m = times(steps)
    reached = apply(m, ROOT)
    z = apply(m, LOAD)
    start = combine((inner(z, reached), z))
    check(start == combine((P, z)), "actual subnormalized b=1 branch")
    check(inner(start, start) == power(P, 2), "real branch mass")
    comp = combine((I, reached), (scale(-1, I), start))
    check(inner(comp, comp) == P, "other branch remains in the word")
    data = {blank: start}
    for j in range(n):
        for g, gate, cut in zip(flips, steps, cuts):
            incoming = {}
            for i, v in data.items():
                for target, x in [(i, apply(complement(cut), v)), (g[i], apply(cut, v))]:
                    if not x:
                        continue
                    incoming[target] = combine((I, incoming.get(target, {})), (I, x))
            data = {i: apply(gate, v) for i, v in incoming.items() if v}
        data = {roll[i]: v for i, v in data.items()}
        check(add(*(inner(v, v) for v in data.values())) == power(P, 2), "no discard")
    hist = {i: inner(v, v) for i, v in data.items()}
    expected = first(steps, cuts, n)
    for j in range(n):
        row = marks[(-j) % n]
        check(hist.get(row[0], Z) == mul(power(P, 2), expected[0][j]), "root receipt")
        check(add(*(hist.get(c, Z) for c in row[1:])) ==
              mul(power(P, 2), expected[1][j]), "wrong first opening")
    check(hist.get(blank, Z) == mul(power(P, 2), expected[2][-1]), "still waiting")
    return size


def examples(steps, lower):
    n = len(steps)
    c = sqrt(max(n-1, val(P)/val(power(P, 2))))
    threshold = val(lower)/(1+c*sqrt(K*(K-1)/2))**2
    print("Guaranteed conditional mass per first rank", f"{threshold:.12g}")
    for extra, off, price in [(0, False, 0), (4, False, 1), (8, False, 2), (0, True, 1)]:
        check(certificate(steps, extra, off)[-1] == price, "old two zeros and price")
        cuts = cut_data(steps, extra, off)[-1]
        yes, no, tail = first(steps, cuts, K)
        signal = add(*no)
        check((signal == Z) == (not price), "prices separated")
        if price:
            check(val(signal) > threshold, "gap reached")
        else:
            check(yes[0] == power(P, 2), "immediate receipt")
        size = pointer(steps, cuts, K)
        first_bad = next((i+1 for i, mass in enumerate(no) if mass != Z), "none")
        print("K", price, "late", off, "earliest", first_bad, "mass",
              f"{val(signal):.10f}", "unconditioned", f"{val(mul(power(P, 2), signal)):.10f}",
              "remaining", f"{val(tail[-1]):.10f}")
    check(size == 512, "9-bit pointer for this application")
    print("Pointer", size, "labels used", K*n+1)


def update(data, gate, cut, send):
    out = {}
    for i, v in data.items():
        for target, x in [(i, apply(complement(cut), v)), (send[i], apply(cut, v))]:
            if x:
                out[target] = combine((I, out.get(target, {})), (I, x))
    return {i: apply(gate, v) for i, v in out.items() if v}


def inc_permutation(bits, count):
    memory = 1 << bits
    even = [i for i in range(memory) if parity(i) == 0]
    check(len(even) > count, "counter cannot wrap on this horizon")
    send = list(range(memory))
    for i, j in zip(even, even[1:]+even[:1]):
        send[i] = j
    check(sorted(send) == list(range(memory)), "unitary extension")
    check(all(parity(i) == parity(j) for i, j in enumerate(send)), "counter color")
    return send


def count_flag(steps, cuts, inputs, bits, coin):
    # The coin is never read. Compute its two orthogonal sectors on
    # the SAME initial terminal ensemble, including all rejected runs.
    inc = inc_permutation(bits, 7*len(steps))
    stay = list(range(len(inc)))
    n = len(steps)
    check(inc[inc[0]] != 0, "two hits are retained")
    # Hostile control. A single reused transposition can erase a hit.
    toggle = stay[:]
    toggle[0], toggle[3] = 3, 0
    z = {0: ROOT}
    for _ in range(2):
        z = update(z, ID, proj(ROOT), toggle)
    check(z == {0: ROOT}, "negative control on reused toggle")
    weighted = Z
    for x in inputs:
        initial = inner(x, x)
        state = {0: x}
        for j in range(6):
            for gate, cut in zip(steps, cuts):
                state = update(state, gate, cut, inc)
        for weight, send in [(minus(I, coin), stay), (coin, inc)]:
            tail = state
            for gate, cut in zip(steps, cuts):
                tail = update(tail, gate, cut, send)
            check(add(*(inner(v, v) for v in tail.values())) == initial, "all sectors paid")
            fail = add(Z, *(inner(v, v) for i, v in tail.items() if i))
            weighted = add(weighted, mul(weight, fail))
    check(n == 11, "original 11-slot clock")
    return weighted


def original():
    steps, raw = paid_clock()
    check(len(raw) == 336, "unchanged clock, all edges")
    m = times(steps)
    states = adjoint(times(steps[:4]))
    basis = [LOAD, states[0], states[2]]
    amp = [P, P, mul(A, P)]
    inputs = []
    for i, (x, v) in enumerate(zip(basis, amp)):
        check(inner(x, ROOT) == v, "retained terminal mass")
        check(all(inner(x, y) == (I if i == j else Z) for j, y in enumerate(basis)),
              "terminal basis")
        inputs.append(combine((v, apply(m, x))))
    check(combine(*zip(amp, basis)) == ROOT, "no external preparation")
    # W and its first seven translates partition the full port.
    y = apply(m, LOAD)
    check(proj(*basis) == linear((I, W), (I, proj(y))), "last terminal direction")
    z = ID
    blocks = []
    for _ in range(8):
        blocks.append(proj(z[0], z[1]))
        z = product(m, z)
    check(linear(*[(I, b) for b in blocks]) == ID, "eight orthogonal pairs")
    coin = power(times([pair(0, 1)]*5)[0][1], 2)
    check(higher(coin, Z) and higher(I, scale(28, coin)), "early weight at least 27")
    check(higher(I, scale(10, power(P, 5))), "target below 1/5")
    check(higher(scale(1000, power(P, 3)), scale(236, I)), "receipt probability")
    check(higher(scale(100, power(P, 2)), scale(38, I)), "one extra loss L")
    check(higher(scale(162, P), scale(100, I)), "C < 1.62")
    # 69/50 - (9/10)(23/30)^2 = 851/1000
    check(236*851 > 200000 and 12*162*9 < 10*(2700-6*138), "uniform separation")
    print("Original. Late deadline probability", f"{val(coin):.12f}", "threshold",
          f"{val(coin)/5:.12f}")
    for extra, off, price in [(0, False, 0), (4, False, 1), (8, False, 2), (0, True, 1)]:
        check(certificate(steps, extra, off)[-1] == price, "same original paid witness")
        cuts = cut_data(steps, extra, off)[-1]
        results = [first(steps, cuts, 7, x) for x in basis]
        def cumulative(j):
            return [add(*g[:j], *b[:j]) for g, b, _ in results]
        def total(j):
            return add(*(mul(mul(a, a), v) for a, v in zip(amp, cumulative(j))))
        early, all7 = total(6), total(7)
        prob = count_flag(steps, cuts, inputs, 8, coin)
        check(prob == add(early, mul(coin, minus(all7, early))), "coherent counter law")
        if not price:
            check(early == Z and all7 == scale(2, power(P, 5)), "actual masses")
            check(cumulative(7) == [Z, power(P, 3), power(P, 2)], "genuine receipts")
        check(higher(coin, scale(5, prob)) == (not price), "one-bit test")
        print("K", price, "late", off, "early / through seven / flag",
              *(f"{val(v):.12f}" for v in (early, all7, prob)))
    # Repeating the word while freely changing the actual cuts is insufficient.
    # The first run has two unobserved exits and identical terminal receipts.
    early_only = cut_data(steps, 8)[-1]
    target = cut_data(steps, 0)[-1]
    for i in range(4):
        reached = times(steps[:i])[0]
        check(apply(early_only[i], reached) == apply(target[i], reached),
              "same launch on both cuts")
    check(early_only[4:] == target[4:], "identical terminal measurements")
    check(certificate(steps, 8)[-1] == 2 and certificate(steps, 0)[-1] == 0,
          "switching at the seam costs two unobserved exits")
    copies = 2**(8+2+1+1+1)
    check(copies*(8+3*D//2) == 262144 and copies*8 == 65536, "full trace counts")


def clipped():
    steps, m, r = archive()
    lower = controllability(m, r)
    examples(steps, lower)
    for extra, off, price in [(0, False, 0), (4, False, 1), (8, False, 2), (0, True, 1)]:
        cuts = cut_data(steps, extra, off)[-1]
        good, bad, tail = first(steps, cuts, 56)
        err = add(*bad)
        mu = add(*tail)
        check(add(*good, err, tail[-1]) == I, "normalized first opening")
        if not price:
            for j in (14, 28, 41, 42, 56):
                t = times([product(N, product(m, N))]*j)
                check(add(*tail[:j]) == minus(scale(K, I), trace(product(t, adjoint(t)))),
                      "clipped telescope")
            check(higher(scale(13, I), add(*tail[:41])) and
                  higher(add(*tail[:42]), scale(13, I)), "first decisive horizon")
        # Choose alpha=1/4 in the linear version of the rank test.
        score = minus(mu, scale(1+55*(1+13*4), mul(add(I, P), err)))
        check(higher(scale(4, score), scale(53, I)) == (not price), "mean test")
        print("F=56", price, off, *(f"{val(v):.10f}" for v in (err, mu)))


def schedule():
    # Multiplicities per complete wire, not just per occupied state.
    layers = paid_clock()[0]
    def multiplicity(u):
        sizes = {len(x) for x in u}
        check(len(sizes) == 1, "uniform support in this example")
        return sizes.pop()
    work = [multiplicity(u) for u in layers]
    charge = 5*[2]+[1]+work+work[:3:-1]+[1]+work[4:]
    for _ in range(7):
        charge.append(1)   # seam -> actual old question
        for j, n in enumerate(work):
            b = 2 if j == 1 else 1
            charge.extend([b, 1, b, n])
    charge.extend([1]+6*[1])
    check(len(charge) == 354 and charge.count(2) == 111, "forward template")
    full = charge+charge[::-1]+[2, 2, 1]
    size = D*8192
    check(len(full)*size == 93192192 and sum(full)*size == 122552320,
          "full clock and support")
    # Real old (b,f) writes on all inputs. b=1 does not copy an unused f.
    old = []
    for i in range(D):
        b, f = i & 1, (i >> 1) & 1
        data = b | (((1-b)*f) << 1)
        row = [x ^ data ^ (parity(data) << 2) for x in range(8)]
        check(sorted(row) == list(range(8)) and
              all(parity(x) == parity(y) for x, y in enumerate(row)), "old retained issue")
        old.append(row[0] & 3)
    check(old[:4] == [0, 1, 2, 1], "three receipts")
    compare = [i ^ (3 if i >> 2 else 0) for i in range(1024)]
    check(sorted(compare) == list(range(1024)) and
          all(parity(i) == parity(j) for i, j in enumerate(compare)), "paid answer")
    print("Explicit forward", len(charge), "full", len(full), "edges", sum(full)*size,
          "heat modes", 425*len(full)*size)

def last_possible():
    # The first six deadlines give identical answers. One unused line adds j(1).
    steps = paid_clock()[0]
    m = times(steps)
    states = adjoint(times(steps[:4]))
    basis = [LOAD, states[0], states[2]]
    lost = apply(times([m]*7), CONTINUE)
    check(all(inner(lost, x) == Z for x in basis), "old records retained")
    cuts = cut_data(steps, 0)[-1]
    cuts[4] = proj(apply(times(steps[:4]), lost))
    check(product(cuts[4], product(steps[3], cuts[3])) == ZERO, "no incoming cross")
    check(cuts[5] == ZERO and trace(cuts[4]) == I, "one whole exit")
    hits = [first(steps, cuts, 7, x) for x in basis]
    check(all(add(*g[:6], *b[:6]) == Z for g, b, _ in hits), "short test fails")
    rates = [add(g[6], b[6]) for g, b, _ in hits]
    g = add(*(mul(power(P, j), v) for j, v in zip((2, 2, 3), rates)))
    check(g == add(power(P, 3), scale(3, power(P, 5))), "late signal")
    check(higher(g, scale(2, power(P, 5))), "last trial is needed")
    print("One new exit only on last trial", f"{val(g):.12f}")


def extra_entrance():
    # Use the four-dimensional invariant restriction (0,1,2,3), colors 0,1,0,1.
    gate = times([pair(0, 1), swap(0, 1), swap(0, 2), swap(1, 3)])
    check([apply(gate, x) for x in (LOAD, CONTINUE, ID[2], ID[3])] ==
          [ID[2], ID[3], ROOT, ID[1]], "two different entrances")
    check(rank_mod([times([gate]*i)[0] for i in range(4)]) == 4, "cyclic root")
    base = [proj(ROOT), proj(ROOT), proj(CONTINUE), ZERO]
    fake = [base[0], proj(ROOT, ID[3]), *base[2:]]
    check(product(fake[1], base[0]) == base[0] and
          not apply(base[2], ID[3]), "one extra exit at zero defect")
    steps = [ID]*3+[gate]
    laws = [first(steps, cuts, 4) for cuts in (base, fake)]
    check(laws[0] == laws[1] == ([Z, I, Z, Z], [Z]*4, [I, Z, Z, Z]),
          "zero errors for all horizons with mean k-1")
    check(first(steps, base, 1, CONTINUE) != first(steps, fake, 1, CONTINUE),
          "the untested entrance separates them")
    print("Sharp k-1: cyclic clock of size four, second entrance, different prices.")


def general():
    import numpy as np
    from check_unread_cut import dagger, mm, near, projector, rotation
    rng = np.random.default_rng(35919)
    def norm2(x):
        return float(np.vdot(x, x).real)

    trials = accepted = changes = 0
    for r, f in [(1, 7), (2, 3), (4, 4)]:
        n = 2*r
        d = n*(f+1)
        eye = np.eye(d, dtype=complex)
        h, u = eye[:, :r], eye[:, r:n]
        w = eye[:, :n]
        y = eye[:, n:n+r]
        rest = eye[:, n+r:]
        # Cyclic level shift, with the extra f columns returning into W minus H.
        ideal = np.roll(eye, n, axis=0)
        ideal[:, -n:] = np.column_stack((u, h))
        for iteration in range(60):
            q = rng.uniform(.16, .82, (r+1)//2)
            if r > 1:
                q = np.stack((q, 1-q), axis=1).reshape(-1)
            b = rng.uniform(.39, .61, r)
            l = h*np.sqrt(1-q)+u*np.sqrt(q)
            t = h*np.sqrt(q)-u*np.sqrt(1-q)
            z0, z1 = l*np.sqrt(1-b)+y*np.sqrt(b), l*np.sqrt(b)-y*np.sqrt(1-b)
            basis = np.column_stack((t, z0, z1))
            near(projector(basis), projector(w)+projector(y), "all receipts")
            j = projector(h[:, :max(r//2, 1)])
            gates = [j, projector(h), projector(l), 0*eye, 0*eye]
            most = 0
            if iteration % 3:
                cols = rng.choice([1, 2, 3, 4], size=iteration % 4+1, replace=False)
                for s in cols:
                    rank = int(rng.integers(1, d-3*r+1))
                    gates[s] = gates[s]+projector(mm(rest, rotation(d-3*r, rng)[:, :rank]))
                    most = max(most, rank)
            if iteration % 5 == 1:
                # Only the last period can see this axis. It costs a full exit.
                gates = [j, projector(h), projector(l), projector(eye[:, -1:]), 0*eye]
                most = 1
            eps = [0, 0, 1e-7, 5e-4, .4][iteration % 5]
            u0 = np.linalg.qr(ideal + eps*rotation(d, rng))[0]
            # Correct arbitrary QR phases when comparing signed schedules.
            ph = np.diag(mm(dagger(u0), ideal))
            m = mm(u0, np.diag(ph/np.abs(ph)))
            if iteration % 10 == 9:
                m = rotation(d, rng)
            near(mm(dagger(m), m), eye, "monodromy")
            tau = eye
            for c in gates:
                tau = mm(eye-c, tau)
            loss = eye-mm(dagger(tau), tau)
            check(np.trace(loss).real >= r+sum(q)+most-1e-9, "one-lap trace bound")
            a = max((1-q)/q)
            a = max(a, max(q/(1-q)))
            powers = [eye]
            R = mm(tau, m)
            for _ in range(f):
                powers.append(mm(R, powers[-1]))
            hits = []
            for i in range(1, f+1):
                x = mm(m, powers[i-1], basis)
                hits.append(mm(dagger(x), loss, x))
            delta = max(0., np.trace(sum(hits[:-1])).real)
            total = np.trace(sum(hits)).real
            v = np.column_stack([mm(m, powers[i], w if i < f-1 else basis)
                                 for i in range(f)])
            gram = mm(dagger(v), v)
            defect = np.linalg.norm(gram-np.eye(d-r), 2)
            cap = (f-1)*delta+sqrt(2*(f-1)*a*delta)
            check(defect <= cap+1e-7, "off-diagonal and triangular terms")
            check(total+1e-7 >= (1-cap)*(sum(q)+most), "operator trace surplus")
            check(total+1e-9 >= np.trace(mm(dagger(v), loss, v)).real, "actual mass")
            size = r+most
            floor = (1-cap)/(1+a)-delta
            if floor > 1e-7:
                check(size <= 3*r and np.linalg.eigvalsh(hits[-1])[-size] >= floor-1e-8,
                      "last activation, all singular values")
            if eps == 0:
                if iteration % 5 == 0 and most == 0:
                    near(np.array([delta, total]), np.array([0., sum(q)]), "ideal field word")
                elif iteration % 5 == 1:
                    near(np.array([delta, total]), np.array([0., sum(q)+1]),
                         "one extra loss at saturation")
            # The receipt t_0 alone on exactly the same apparatus.
            x = mm(m, t[:, :1])
            e = mu = 0.
            for _ in range(2*f):
                e += norm2(x)-norm2(mm(j, x))-norm2(mm(tau, x))
                x = mm(R, x)
                mu += norm2(x)
            e = max(0., e)
            check(mu <= a*e+(sqrt(d-n-most)+sqrt((2*f-1)*a*e))**2+1e-8, "clipped bound")
            if r > 1:
                bound = r/2 + 1
                weight = (f-1)*(bound+2*bound*bound*a)+1
                if total+weight*delta < r/2+.5:
                    check(most == 0, "one flag with the old answers")
                    accepted += 1
                if eps > 0 and most:
                    changes += 1
            trials += 1
    check(trials == 180 and accepted > 0 and changes > 0, "field and general slots")
    print("Complex schedules", trials, "field accepted", accepted, "mixed tests", changes)

if __name__ == "__main__":
    original()
    schedule()
    last_possible()
    extra_entrance()
    clipped()
    general()
