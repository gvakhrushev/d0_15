"""Finite checks for §§29–98, including the old-port tests and auxiliary registers."""
from collections import Counter
from itertools import product

BITS = range(4)
ZONES = (9, 9, 11, 13)
SIZES = (1, 8, 11, 13)
SCALE = 3432


def cycles(op, states):
    todo = set(states)
    assert set(map(op, todo)) == todo
    lengths = Counter()
    while todo:
        start = x = min(todo)
        n = 0
        while x in todo:
            todo.remove(x)
            n += 1
            x = op(x)
        assert x == start
        lengths[n] += 1
    return lengths


def program(f, ready, split):
    # At the input of this illustrative transfer the two-bit f is available.
    commands = ([2, 1, 0] if split else [3, 0]) * 2
    T = len(commands)
    states = set(product(range(T), BITS, BITS))

    def W(x):
        j, r, s = x
        mask = commands[j]
        if mask:
            r ^= f & mask
        elif ready:
            r, s = s, r
        return (j+1) % T, r, s

    def V(x):
        j, r, s = x
        if ready and commands[:j].count(0) % 2:
            return j, r, s ^ 3
        return j, r ^ 3, s

    n = 2*T if ready and f else T
    expected = Counter({n: 16*T//n})
    assert cycles(W, states) == expected
    assert cycles(lambda x: V(W(x)), states) == expected
    for x in states:
        assert x != V(x) and V(V(x)) == x and W(V(x)) == V(W(x))
        u = x
        for _ in range(n):
            assert u != V(x)
            u = W(u)
        assert u == x
    for r, s in product(BITS, repeat=2):
        a = b = (0, r, s)
        for _ in range(T):
            a, b = W(a), V(b)
        delta = f if ready else 0
        assert a == (0, r ^ delta, s ^ delta)
        assert b == (0, r, s)


def sign(r):
    return (-1)**((r >> 1) + (r & 1))


def interrupts():
    for r in BITS:
        assert sign(r ^ 2) == -sign(r)
        assert sign(r ^ 3) == sign(r)
        # A second physical state with the same parity can change the old label.
        assert r ^ 3 != r
        for f in BITS:
            # The original r can be read if the partial correction is accessible.
            assert sign(r ^ (f & 2))*sign(f & 2) == sign(r)
    # With no retained mask, the same intermediate readout supports opposite old signs.
    assert 0 ^ 2 == 2 ^ 0 and sign(0) != sign(2)


def signed_counts(f, ready, hostile):
    # The phase is applied at each D, as in the historical control (СкМ153).
    counts = Counter()
    seen = set()
    for r, s in product(BITS, repeat=2):
        if (r, s) in seen:
            continue
        u, v, total, n = r, s, 1, 0
        while (u, v) not in seen:
            seen.add((u, v))
            n += 1
            for _ in range(2):
                if hostile and not (f & 2) and u & 2:
                    total *= -1
                u ^= f
                if ready:
                    u, v = v, u
        assert (r, s) == (u, v)
        counts[n, total] += 1
    return counts


def cancellation():
    for f, ready, hostile in product(BITS, range(2), range(2)):
        counts = signed_counts(f, ready, hostile)
        N = int(bool(ready and f))
        b, c = counts[1, -1], counts[2, -1]
        assert 8*N+b == (8*ready if hostile else 8*N)
        assert c == 0
        for k in range(1, 18):
            # Moments of W^T. Other powers have zero trace by the stage clock.
            tr = sum(n*s**(k//n)*v for (n, s), v in counts.items() if k % n == 0)
            assert tr == 16 - (8*N+b)*(2-2*(k % 2 == 0)) - c*(
                4*(k % 2 == 0)-4*(k % 4 == 0))
    # Also test the general formula when the long orbits carry negative signs.
    for n in (1, 2):
        for k in range(1, 18):
            plus = n*int(k % n == 0)
            minus = plus*(-1)**(k//n)
            assert plus+minus == 2*n*int(k % (2*n) == 0)


def heat_moments(n, moving, order):
    """Exact traces of [3432 (I-Delta)]^k on TWO n-cycles, k <= order.

    Use the four equitable classes in the row-normalized frame, then restore
    all 7+10+12 zero-sum directions. Independent loop coordinates are the
    W shift at the owner and the exchange of the two orbits elsewhere.
    """
    d = [SCALE//(35-z) for z in ZONES]
    edges = [[] for _ in ZONES]
    for i, j in product(range(4), repeat=2):
        if ZONES[i] != ZONES[j]:
            edges[i].append((j, 0, 0, d[i]*SIZES[j]))
        elif i == j == 0:
            edges[i].extend([(0, 1, 0, d[i]), (0, -1, 0, d[i])])
        elif i == j:
            edges[i].append((j, 0, int(moving), 2*d[i]))
    assert all(sum(e[-1] for e in row) == SCALE for row in edges)
    rows = [Counter({(i, 0, 0): 1}) for i in range(4)]
    for k in range(order+1):
        trace = sum(row[i, 0, 0] for i, row in enumerate(rows))
        if not moving or k % 2 == 0:
            trace += sum((SIZES[j]-1)*(2*d[j])**k for j in (1, 2, 3))
        yield 2*n*trace
        new = [Counter() for _ in rows]
        for i, row in enumerate(rows):
            for (j, shift, other), weight in row.items():
                for target, step, flip, w in edges[j]:
                    new[i][target, (shift+step) % n, other ^ flip] += weight*w
        rows = new


def heat():
    for T in (4, 6):
        differences = []
        for moving in (False, True):
            a, b = (list(heat_moments(n, moving, 24)) for n in (T, 2*T))
            assert a[0] == 2*T*33 and b[0] == 4*T*33
            gap = [2*x-y for x, y in zip(a, b)]
            assert all(x >= 0 for x in gap) and not any(gap[:T])
            assert gap[T] == 8*T*(SCALE//26)**T
            differences.append(gap)
        old, moving = differences
        assert all(x <= y for x, y in zip(moving, old))
        assert moving[T+3] < old[T+3]
        print("T =", T, "paired heat moment gap at T =", moving[T],
              "after scaling by 3432^T")



def old_pair():
    # At a common cut, reuse only the suffix of the returning word.
    from pathlib import Path
    import sys
    root = Path(__file__).resolve().parents[2]
    q8 = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-17"
    sys.path.insert(0, str(q8))
    try:
        from check_q8_exchange import I, NAMES, comp, matrix
    finally:
        sys.path.pop(0)
    for profile in ("XXX", "ZZZ"):
        letters = matrix(profile)
        words = {I: ()}
        frontier = [I]
        for u in frontier:
            for key, a in letters.items():
                v = comp(a, u)
                if v not in words:
                    words[v] = words[u] + (key,)
                    frontier.append(v)
        assert len(words) == 32 and len(NAMES) == 16
        for g, path in words.items():
            suffix = I
            for i, s in reversed(path):
                suffix = comp(letters[i, -s], suffix)
            assert comp(suffix, g) == I
            for old in I:
                other = letters[0, 1][old]
                candidates = [comp(suffix, h) for h in words]
                # One mark has a nontrivial stabilizer. Both marks separate actions.
                assert sum(x[old] == old for x in candidates) == 2
                assert [x for x in candidates if (x[old], x[other]) == (old, other)] == [I]
    print("Old pair distinguishes both Q8 actions on every start")


def visible_return():
    # Same 32 boundary names and same two permitted calls, with/without the
    # public receiver bit changing. The old writer label is never overwritten.
    states = set(product(BITS, BITS, range(2)))
    for f, toggle in product(BITS, range(2)):
        def step(x):
            r, s, b = x
            return r ^ f, s ^ f, b ^ toggle

        old, full, error = 0, 0, 0
        for x in states:
            y = step(x)
            assert step(y) == x
            assert (y[:2] == x[:2]) == (f == 0)
            old += (y[:2] == x[:2])
            full += y == x
            error += (y if f == 0 else step(y)) != x
        assert old - full == error == 32*toggle*(f == 0)
        assert cycles(step, states) == ({1: 32} if not (f or toggle) else {2: 16})
    print("Public bit control: 32 or 0 visible returns, 0 full returns in both cases")


def coherent_return():
    # Six columns in three old classes. Keep class A, exchange B and C.
    # Within them use arbitrary rational orthogonal maps (integer numerators / 5).
    unit = ((5, 0), (0, 5))
    neg = ((-5, 0), (0, -5))
    turn = ((3, -4), (4, 3))
    back = ((3, 4), (-4, 3))

    def transfer(v, blocks):
        out = [0]*6
        for j, block in enumerate(blocks):
            target = (0, 2, 1)[j]
            for i in range(2):
                out[2*target+i] = sum(block[i][k]*v[2*j+k] for k in range(2))
        return out

    for a, b, c in product((unit, neg, turn, back), repeat=3):
        blocks = a, b, c
        basis = [[int(i == j) for i in range(6)] for j in range(6)]
        power = basis
        defects = []
        for k in range(1, 13):
            power = [transfer(v, blocks) for v in power]
            scale = 5**k
            ideal = 2 if k % 2 else 6
            tr = sum(v[i] for i, v in enumerate(power))
            defect = ideal*scale - tr
            diff = sum((v[j]-scale*int(i == j))**2
                       for i, v in enumerate(power) if i < ideal for j in range(6))
            assert defect >= 0 and 2*scale*defect == diff
            defects.append(defect)
        exact = a == unit and c == tuple(zip(*b))
        assert (defects[0] == defects[1] == 0) == exact == (not any(defects))
    print("Coherent return: 64 orthogonal transfers, exact trace deficits through power 12")



def closed_paths():
    """Full 33-site heat moments. A swap in zone 11 can close a missing return.

    Track the parity of crossings of the last stage on the old registers.
    A nonzero translation of their 16 names has no fixed points. Exactly
    the closed paths of odd parity contribute to the trace difference.
    """
    zones = [9]*9 + [11]*11 + [13]*13
    d = [SCALE//(35-i) for i in zones]

    def transitions(state, T, latch):
        x, j, b, parity = state
        for y in range(33):
            if zones[x] != zones[y]:
                yield (y, j, b, parity), d[x]
        if x == 0:
            for move in (-1, 1):
                crossing = int(not 0 <= j+move < T)
                yield (x, (j+move) % T, b ^ crossing, parity ^ crossing), d[x]
        else:
            flip = int(latch and j == 0 and zones[x] == 11)
            yield (x, j, b ^ flip, parity), 2*d[x]

    def gaps(T, latch):
        edges = {x: list(transitions(x, T, latch)) for x in
                 product(range(33), range(T), range(2), range(2))}
        assert all(sum(w for y, w in row) == SCALE for row in edges.values())
        if not latch:
            # The public bit itself supplies a coloring of the entire graph.
            for x, row in edges.items():
                assert all(x[2] ^ y[2] == x[3] ^ y[3] for y, w in row)
        out = [0]*(T+4)
        # All vertices within a class are equivalent. Keep the actual
        # 33 vertices in the walks, including every return to the start.
        for x, size in zip((0, 1, 9, 20), SIZES):
            for j in range(T):
                row = {(x, j, 0, 0): 1}
                for k in range(1, T+4):
                    nxt = Counter()
                    for start, weight in row.items():
                        for end, w in edges[start]:
                            nxt[end] += w*weight
                    row = nxt
                    out[k] += 16*2*size*row[x, j, 0, 1]
        return out

    for T in (4, 6):
        assert not any(gaps(T, False))
        signal = gaps(T, True)
        assert not any(signal[:T+3])
        assert signal[T+3] == (T+3)*2*16*2*11*2*d[0]**(T+1)*d[9]**2
        print("Public bit T =", T, "first heat trace gap at", T+3,
              "scaled by 3432^(T+3) =", signal[T+3])



def golden_return():
    # Exact arithmetic for a+b*p with p^2 = 1-p. The fair-coin bound is
    # Book 00 §00.3b. Here test its connection to a missing paid return.
    def power(n):
        a, b = 1, 0
        for _ in range(n):
            a, b = b, a-b
        return a, b

    def plus(x, y):
        return x[0]+y[0], x[1]+y[1]

    def minus(x, y):
        return x[0]-y[0], x[1]-y[1]

    def times(x, y):
        a, b = x
        c, d = y
        return a*c+b*d, a*d+b*c-b*d

    for m in range(1, 10):
        masses = [(0, 0), (0, 0)]
        for w in product(range(2), repeat=m):
            parity = sum(w) % 2
            masses[parity] = plus(masses[parity], power(m+sum(w)))
        assert plus(*masses) == (1, 0)
        # Swapping the two sides changes the event probability by p^(3m).
        assert minus(*masses) == power(3*m)
        # Coherent return against the original positive two-coordinate state.
        overlap2 = times((4, 0), times(*masses))
        assert minus((1, 0), overlap2) == power(6*m)

    # A permutation of AB and BA preserves the full, unequal-weight Bernoulli
    # law. The two constant words still give odd returns. If only AB and BA
    # are kept, their conditional law is fair and this obstruction disappears.
    flip = lambda pair: pair[::-1]
    words = set(product(range(2), repeat=2))
    assert cycles(flip, words) == {1: 2, 2: 1}
    sub = {w for w in words if w[0] != w[1]}
    assert cycles(flip, sub) == {2: 1}
    assert {power(2+sum(w)) for w in sub} == {power(3)}
    print("Golden record: exact variation and return thresholds, including the AB/BA control")


def repeated_call():
    from pathlib import Path
    from runpy import run_path
    receipt = run_path(str(Path(__file__).with_name("D0-joint-transfer-check.py")))["receipt"]
    # 0,1,2,3 encode 00,01,10,11. Compare all eight old places including misses.
    patterns = ({2: 1}, {2: 1, 1: 1}, {3: 1, 1: 1})
    for a, b, old in product(range(8), repeat=3):
        fs = [receipt(x, old, a, b) for x in range(8)]
        k = sum(f & 1 for f in fs)
        assert Counter(f for f in fs if f) == patterns[k]

    def half(x, f, rule):
        r, s, b = x
        return s, r ^ f, rule(r, s, b)

    names = set(product(BITS, BITS, range(2)))
    # Readable bit. Force the worst sign in the difference at k=2.
    for target in BITS:
        counts = {}
        for f in BITS:
            def h(r, s, b):
                if not f:
                    return b ^ (r < s)
                # Flip at exactly one representative of each visible four-cycle.
                orbit = ((r, s), (s, r ^ f), (r ^ f, s ^ f), (s ^ f, r))
                return b ^ (target == f and (r, s) == min(orbit))

            def twice(x):
                return half(half(x, f, h), f, h)

            count = cycles(twice, names)
            for r, s, b in names:
                assert twice((r, s, b))[:2] == (r ^ f, s ^ f)
            if f == 0:
                assert count == {1: 8, 2: 12}
            else:
                assert count == ({4: 8} if target == f else {2: 16})
            counts[f] = count
            # Unequal calls with a binary work cell, or equal calls with four states.
            keep = lambda r, s, b: b
            flip = lambda r, s, b: b ^ 1
            rotate = lambda r, s, b: (b+1) % 4
            assert cycles(lambda x: half(half(x, f, keep), f, flip), names) == {2: 16}
            assert cycles(lambda x: half(half(x, f, rotate), f, rotate),
                          product(BITS, repeat=3)) == {2: 32}
        # Exact difference X(k=0)-X(k=2) in the basis X_T, X_2T, X_4T.
        gap = [counts[0][j] + counts[2][j] - counts[1][j] - counts[3][j]
               for j in (1, 2, 4)]
        q = 8*((target in (1, 3)) - (target == 2))
        assert gap == [8, 2*q-4, -q]  # 4 d_X(T) + q d_X(2T)
    print("Repeated call: diagonal fixed, worst signed gap 4 d(T) - 8 d(2T), two cancellations")


def near_record():
    # Pull endpoint name tests back through the actual four signed commands.
    # Each old r has all four nonzero s amplitudes. Divide the four coordinates
    # by those amplitudes before taking ranks, so the calculation is integral.
    from fractions import Fraction

    def rank(rows):
        pivots = {}
        for row in rows:
            v = list(map(Fraction, row))
            for i in range(len(v)):
                if not v[i]:
                    continue
                if i not in pivots:
                    pivots[i] = [x/v[i] for x in v]
                    break
                v = [x-v[i]*b for x, b in zip(v, pivots[i])]
        return len(pivots)

    assert rank([[1, 1], [1, 0]]) == 2
    assert rank([[1, 1], [1, 1]]) == 1
    # Squared amplitudes p,p^2 on the one-letter test, computed in Z[p].
    mul = lambda a, b: (a[0]*b[0]+a[1]*b[1],
                        a[0]*b[1]+a[1]*b[0]-a[1]*b[1])
    p, q = (0, 1), (1, -1)
    assert mul(p, p) == q and mul(p, q) == (-1, 2)  # squared cross term
    assert (p[0]-q[0], p[1]-q[1]) == mul(p, q)       # sharp contrast threshold

    names = list(product(BITS, repeat=2))
    for f, ready in product(BITS, range(2)):
        records = []
        for hostile in (False, True):
            stages = [dict.fromkeys(names, 1)]
            boundary = {}
            for r, s in names:
                a, b, signum = r, s, 1
                for j in range(1, 5):
                    if j % 2:
                        if hostile and not (f & 2) and a & 2:
                            signum *= -1
                        a ^= f
                    elif ready:
                        a, b = b, a
                    if j == len(stages):
                        stages.append({})
                    assert (a, b) not in stages[j]
                    stages[j][a, b] = signum
                boundary[r, s] = a, b, signum
            assert all(set(layer) == set(names) for layer in stages)
            # E_t = M* [second output = t] M. Phases on actual paths cancel.
            rows = [[int(i == r and t == boundary[i, j][1])*boundary[i, j][2]**2
                     for i, j in names] for r, t in names]
            changes = [[int(i == r and t == (j ^ boundary[i, j][1]))
                        for i, j in names] for r, t in names]
            assert rank(rows) == 16 and rank(changes) == 4
            records.append(rows)
        assert records[0] == records[1]
    print("Old port: signed and unsigned names span 16/16, changes alone span 4/16")


def two_tapes():
    from itertools import permutations

    # (u, v) denotes u + v p in Z[p]. Pair indices 0..3 encode 00,01,10,11.
    one, zero, p = (1, 0), (0, 0), (0, 1)
    def add(*xs):
        return tuple(map(sum, zip(*xs)))

    def scale(k, x):
        return k*x[0], k*x[1]

    def mul(x, y):
        a, b = x
        c, d = y
        return a*c+b*d, a*d+b*c-b*d

    q = mul(p, p)
    p3 = mul(p, q)
    odd = (0, 1, 1, 0)
    swap = (0, 2, 1, 3)

    # After G* on both cells, two six-command classical writers.
    for z, x, y in product(range(2), repeat=3):
        z0, x0, y0 = z, x, y
        z ^= 1
        x ^= z
        z ^= 1
        z ^= 1
        y ^= z
        z ^= 1
        assert (z, x, y) == (z0, x0 ^ (1-z0), y0 ^ (1-z0))
        x, y = x0, y0
        y ^= x
        x ^= y
        z ^= 1
        x ^= z
        z ^= 1
        y ^= x
        assert (z, x, y) == (z0, y0 ^ (1-z0), x0 ^ (1-z0))

    def writer_trace(n, pi):
        # (G* x G*)_{u,x} on the diagonal of the actual shifted tape.
        # A contributing pair has even Hamming distance by the seam test.
        acc = zero
        for tape in product(BITS, repeat=n):
            for u in BITS:
                if tape != tape[1:]+(pi[u],):
                    continue
                diff = u ^ tape[0]
                assert diff in (0, 3)
                term = p if diff == 0 else scale((-1)**odd[u], q)
                acc = add(acc, term)
        return acc

    possibilities = [[], []]
    for b in range(2):
        for pi in permutations(BITS):
            if pi[0] != 3*b:
                continue
            # Two successive visits of this cell, fixed middle work path.
            # Its output colour is forced by the next pair of golden gates.
            seam = {odd[u] ^ odd[pi[u]] for u in BITS}
            if len(seam) > 1:
                continue
            assert seam == {0}
            crossed = pi[1] == (2 ^ (3*b))
            assert all(pi[u] == ((swap[u] if crossed else u) ^ (3*b)) for u in BITS)
            expected = ((scale(4, p), scale(2, p3)), (zero, scale(2, one)))[b][crossed]
            assert all(writer_trace(n, pi) == expected for n in (1, 2, 3, 4))
            # Sign on the one-dimensional antisymmetric subspace.
            det = 1 if pi[1] == 1 else -1
            assert det == (-1)**(b+crossed)
            possibilities[b].append((expected, det))
    assert list(map(len, possibilities)) == [2, 2]
    for (l0, e0), (l1, e1) in product(*possibilities):
        gain = add(mul(p, l0), mul(q, l1))
        assert gain in (scale(4, q), add(scale(4, q), scale(2, q)),
                        scale(2, mul(p3, p)), add(scale(2, mul(p3, p)), scale(2, q)))
        if (e0, e1) == (1, -1):
            assert add(scale(e0, p), scale(e1, q)) == p3
            assert gain == scale(4, q)
        if (e0, e1) == (-1, 1):
            assert add(gain, scale(2, p3)) == scale(4, q)
    print("Two tapes: old output fixed, hidden trace -w, positive gain for every integral seam")


def clock_comparison(ring):
    """Optional comparison with the original full heat coefficients in #334."""
    import math
    from pathlib import Path
    from runpy import run_path
    import numpy as np

    root = Path(__file__).resolve().parents[2]
    src = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
    t = run_path(str(src / "2026-12-18/check_gr_execution.py"))
    dot = t["product"]  # explicit contractions on Apple Accelerate
    coef, _, _ = t["thermal_coefficients"]()
    p, a, beta, theta = (t[x] for x in ("p", "a", "BETA", "ALPHA"))
    eps, L = 1.e-20, 36
    q = 0.7 + eps*1j
    w = 4*p**3*(1-(1-2*q)**2)
    source_increments(t, coef, ring)
    def parts(W):
        Z = (359+2*coef[0])*2*L*len(W)
        power = None
        for k in range(L, len(coef), L):
            power = W if power is None else dot(power, W)
            Z += 8*L*coef[k]*math.cos(k*theta)*np.trace(power)
        return np.log(Z).imag/(eps*beta)

    for n in (1, 2, 3):
        m = 2**n
        W0 = t["second_word"](q, bits=n)[0]
        v = np.ones(1)
        for _ in range(2*n):
            v = np.kron(v, [a, p])
        J = np.kron(np.eye(8), v[:, None])
        alt = np.zeros(m*m)
        for i in range(m):
            alt[i*m+(m-1-i)] = (-1)**bin(i).count("1")/math.sqrt(m)
        K = np.kron(np.eye(8), alt[:, None])
        np.testing.assert_allclose(dot(K.T, J), 0, atol=2.e-14)
        np.testing.assert_allclose(dot(W0, K), dot(K, dot(K.T, W0, K)), atol=2.e-14)
        tr_alt = np.trace(dot(K.T, W0, K))
        assert abs(tr_alt+w) < 2.e-13 and abs((tr_alt+w).imag/eps) < 2.e-12
        base = parts(W0)
        ratios = []
        for e0, e1 in product(range(2), repeat=2):
            indices = []
            mask = 1 << (1 % n)  # just-written pair after the ring rotation
            for c, r, s in product(range(8), range(m), range(m)):
                diff = ((r ^ s) & mask) if (e0, e1)[int(c < 4)] else 0
                indices.append(c*m*m + (r ^ diff)*m + (s ^ diff))
            W = W0[indices, :]
            x = y = J
            for _ in range(n+1):
                x, y = dot(W, x), dot(W0, y)
                np.testing.assert_allclose(x, y, atol=2.e-13)
            l0, l1 = (4*p, 2*p**3)[e0], 2*e1
            d = (p*l0+p*p*l1)/p**3
            pred = 4*(l0+l1)-d*w
            err = np.trace(W)-pred
            assert abs(err) < 2.e-12 and abs(err.imag/eps) < 2.e-12
            ratio = parts(W)/base
            assert abs(ratio-d*p/4) < 2.e-12 and ratio > 0
            ratios.append(round(float(ratio), 10))
        print("Book III, n =", n, "dB/dq =", base, "ratios (00,01,10,11)", ratios)


def exact_word_sign():
    # Residue ring Z[a]/4, a^4=1-a^2. No floating point tests of equality.
    from itertools import permutations
    zero, one, a, p = ((0, 0, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0))

    def add(*xs):
        return tuple(sum(v) % 4 for v in zip(*xs))

    def neg(x):
        return tuple(-v % 4 for v in x)

    def mul(x, y):
        t = [0]*7
        for i, u in enumerate(x):
            for j, v in enumerate(y):
                t[i+j] += u*v
        for i in (6, 5, 4):
            t[i-4] += t[i]
            t[i-2] -= t[i]
        return tuple(v % 4 for v in t[:4])

    c = add(p, p, neg(one))
    s = add(mul(a, p), mul(p, a))
    assert mul(c, c) == one and mul(s, s) == zero
    assert len({one, neg(one), c, neg(c)}) == 4

    # Rows of a word on three wires. A bare integer is G on a single mask.
    # (i,j) gives CX from i to j, with 0 for the unconditional X control.
    states = range(8)
    def unit(i):
        return [one if j == i else zero for j in states]

    def check(word):
        mat = list(map(unit, states))
        affine = list(states)
        for gate in word:
            if isinstance(gate, int):
                mat = [[add(mul(a, x), mul(p if i & gate else neg(p), y))
                        for x, y in zip(mat[i], mat[i ^ gate])] for i in states]
            else:
                ctrl, bit = gate
                flip = lambda j: j ^ (bit if not ctrl or j & ctrl else 0)
                mat = [mat[flip(i)] for i in states]
                affine = list(map(flip, affine))
        # Diagonal of U* Z U. Also check all coefficients of U X U*
        # in the computational basis, including off the predicted translation.
        for x in states:
            for j in (1, 2, 4):
                qx = add(*(mul(mat[i][x], neg(mat[i][x]) if i & j else mat[i][x])
                           for i in states))
                val = neg(qx) if affine[x] & j else qx
                assert val in (one, c)
        for u in states:
            shift = affine[u] ^ affine[0]
            for i, j in product(states, repeat=2):
                coef = add(*(mul(mat[i][x ^ u], mat[j][x]) for x in states))
                if i ^ j == shift:
                    assert coef in (one, c)
                else:
                    assert all(v % 2 == 0 for v in coef)

    for i, j, k in permutations((1, 2, 4)):
        check([i, (j, i), (0, k), j, (k, j), k, i, (i, k), (0, i), j])
        check([i, (j, i), i, (j, i)])  # exact columns alongside a moving plane
    # A status-dependent exchange is not an affine permutation of three bits.
    for e0, e1 in product(range(2), repeat=2):
        table = []
        for b, r, s0 in product(range(2), repeat=3):
            if (e0, e1)[b]:
                r, s0 = s0, r
            table.append(4*b + 2*(r ^ b) + (s0 ^ b))
        affine = all(table[i] ^ table[j] == table[0] ^ table[i ^ j]
                     for i, j in product(states, repeat=2))
        assert affine == (e0 == e1)
    print("Exact G, X, CX: no variable sign on exact columns, two affine writers")


def occupied_writer():
    # Z[a] in the ordered basis 1,a,a^2,a^3. Reduce only the final residue.
    z = (0, 0, 0, 0)
    one, a, p = (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)
    def add(*xs):
        return tuple(map(sum, zip(*xs)))

    def times(k, x):
        return tuple(k*v for v in x)

    def mul(x, y):
        t = [0]*7
        for i, u in enumerate(x):
            for j, v in enumerate(y):
                t[i+j] += u*v
        for i in (6, 5, 4):
            t[i-4] += t[i]
            t[i-2] -= t[i]
        return tuple(t[:4])

    def matrix(f):
        return [[f(i, j) for j in BITS] for i in BITS]

    def dot(A, B):
        return matrix(lambda i, j: add(*(mul(A[i][k], B[k][j]) for k in BITS)))

    def tr(A):
        return add(*(A[i][i] for i in BITS))

    def perm(t):
        return matrix(lambda i, j: one if i == t[j] else z)

    I, S, F = map(perm, ((0, 1, 2, 3), (0, 2, 1, 3), (3, 2, 1, 0)))
    Gt = ((a, p), (times(-1, p), a))
    B = matrix(lambda i, j: mul(Gt[i//2][j//2], Gt[i%2][j%2]))

    def turn(i):
        T = perm(BITS)
        T[i][i] = T[3][3] = add(times(2, p), times(-1, one))
        T[3][i] = times(2, mul(a, p))
        T[i][3] = times(-1, T[3][i])
        return T

    def gain(A, O):
        U = dot(A, dot(O, B))
        return add(mul(p, tr(U)), mul(mul(p, p), tr(dot(F, U))))

    # For the two possible off-diagonal edges, orthogonality selects the
    # diagonal of (O-I)/2 uniquely from 0 and p-1. Check both orientations.
    for x, y in product(range(2), repeat=2):
        O = dot(turn(1) if x else I, turn(2) if y else I)
        for i, d in enumerate((0, x, y, x+y)):
            diag = [v for v in (z, add(p, times(-1, one)))
                    if all(k % 2 == 0 for k in add(v, mul(v, v), times(d, one)))]
            assert len(diag) == 1
            assert all(k % 4 == 0 for k in add(O[i][i], times(-1, one), times(-2, diag[0])))
        for A, residue in ((I, times(4, one if x*y else add(one, p))),
                           (S, times(2, p) if x != y else times(6, one))):
            g = gain(A, O)
            assert all((u-v) % 8 == 0 for u, v in zip(g, residue))
            assert any(u % 8 for u in g)
    # Transverse rotation G^-4 on 01,11 fixes the honest 00. Its gain is negative.
    C = perm((0, 3, 2, 1))
    R = matrix(lambda i, j: Gt[i//2][j//2] if i%2 == j%2 else z)
    inv2 = dot(R, R)
    plus2 = list(zip(*inv2))
    plain = dot(plus2, dot(C, dot(C, inv2)))
    other = dot(C, dot(plus2, dot(C, inv2)))
    assert plain == I and all(other[i][0] == plain[i][0] for i in BITS)
    assert gain(I, plain) == (4, 0, -4, 0)
    assert gain(I, other) == (116, 0, -188, 0)
    # 116/188 < p and, on the stated window, the relative tail is below 1/1000.
    from fractions import Fraction as Q
    r = Q(116, 188)
    assert r*r + r < 1 and 8192000*Q(9, 22*8)**8 < Q(1, 1000)
    print("Occupied writer: all integral residues nonzero, opposite slopes at equal duration")
    literal_two_tapes(add, mul, times, z, one, a, p)
    occupied_pair_test(add, mul, times, z, one, a, p)
    return add, mul, times, z, one, a, p

def clock_writer_comparison():
    """Check both equal-length middle words against the old 33-mode heat code."""
    from pathlib import Path
    from runpy import run_path
    import math
    import numpy as np

    root = Path(__file__).resolve().parents[2]
    src = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
    t = run_path(str(src / "2026-12-18/check_gr_execution.py"))
    dot, p, a, beta, theta = (t[k] for k in ("product", "p", "a", "BETA", "ALPHA"))
    coef, _, _ = t["thermal_coefficients"]()
    eps, L = 1.e-20, 44
    q = 0.7 + eps*1j
    W0, _, N = t["second_word"](q)
    G, X = np.array([[a, -p], [p, a]]), np.eye(2)[::-1]
    C = np.eye(4)[:, (0, 3, 2, 1)]
    R = np.kron(G, np.eye(2))
    J = np.kron(np.eye(8), np.kron([a, p], [a, p])[:, None])
    initial = np.kron(G.T, G.T)
    F = np.kron(X, X)
    slopes = []
    for crossed in (False, True):
        ops = [np.kron(X, np.eye(2)), R, R, np.kron(X, np.eye(2)), C]
        ops.extend([R, R, C] if crossed else [C, R, R])
        B = dot(*reversed(ops), initial)
        wire = np.kron(np.diag([1.]*4+[0.]*4), dot(F, B))
        wire += np.kron(np.diag([0.]*4+[1.]*4), B)
        W = dot(wire, np.kron(N, np.eye(4)))
        if not crossed:
            np.testing.assert_allclose(W, W0, atol=1.e-14)
        np.testing.assert_allclose(dot(W, J), dot(W0, J), atol=1.e-14)
        g = (116-188*p) if crossed else 4*p*p
        assert abs(np.trace(W).imag/eps-16*(2*q.real-1)*g) < 2.e-13
        Z = (359+2*coef[0])*2*L*len(W)
        Z += 8*L*coef[L]*math.cos(L*theta)*np.trace(W)
        slopes.append(float(np.log(Z).imag/(eps*beta)))
    ratio = slopes[1]/slopes[0]
    assert ratio < 0 and abs(ratio-(116-188*p)/(4*p*p)) < 2.e-13
    print("Same blank and L=44, two full clock slopes through degree 72:", slopes)


def literal_two_tapes(add, mul, scale, zero, one, a, p):
    # Actual 4 working wires + the Book III medium at each tick. The medium
    # factors out of the work matrix but contributes both branches to the bill.
    from fractions import Fraction as Q
    def exact_gt(v, bound):
        x, y, t, u = v
        assert y == u == 0
        c = x - Q(bound)
        if t == 0:
            return c > 0
        cut = -c / t
        above = cut < 0 or cut*cut + cut < 1
        return above if t > 0 else not above
    prices = {3: [], 6: []}
    def run(u, mixed, reroute=False):
        ops = []
        def letters(bit, s):
            ops.extend((g, bit, 0) for g in s)
        def cx(ctrl, bit):
            ops.append(("C", bit, ctrl))

        letters(8, "GX")
        for _ in range(2):
            letters(4, "GGXX"*u+"GXGX"*(6-u))
            cx(8, 4)
        letters(8, "XXGX")
        for bit in (2, 1):
            letters(bit, "XGX")
        letters(2, "XGGX")
        if reroute:
            # Finish the cancelling rotations first. The two remaining
            # CX gates are exactly the second alternative of §43.
            letters(2, "GG")
            cx(2, 8)
            cx(2, 1)
        else:
            cx(1, 2)
            if mixed:
                letters(2, "GG")
            cx(1, 2)
            if not mixed:
                letters(2, "GG")
        for bit in (2, 1):
            letters(8, "X")
            cx(8, bit)
            letters(8, "X")

        cells = range(16)
        W = [[one if i == j else zero for j in cells] for i in cells]
        start = [bin(i).count("1") % 2 for i in range(32)]
        colour = start[:]
        costs = Counter()
        traces = []
        for gate, bit, ctrl in ops:
            traces.append({})
            after = [None]*32
            D = [[zero]*16 for _ in cells]
            for i in range(32):
                base = i ^ (bit if gate == "X" or (gate == "C" and i & ctrl) else 0)
                choices = [(base, 0, one)]
                if gate == "G":
                    choices = [(i, 1, a), (i ^ bit, 2, scale(-1 if i & bit else 1, p))]
                for j, k, factor in choices:
                    if i < 16:
                        D[j] = [add(y, mul(factor, x)) for x, y in zip(W[i], D[j])]
                    for dest, power in ((j, k+1), (j ^ 16, k+2)):
                        col = colour[i] ^ (power & 1)
                        assert after[dest] in (None, col)
                        after[dest] = col
                        gross = (power+4+colour[i]+col)//2
                        assert 2*gross - (2+colour[i]) - (2+col) == power
                        costs[gross] += 1
                        traces[-1][i, dest] = (power, gross, 2+colour[i], 2+col)
            colour, W = after, D
        prices[u].append(occupied_prices(traces, u, W, add, mul, scale, zero, one, p))
        assert colour == start and len(ops) == 76
        assert costs == {3: 2624, 4: 3776, 5: 512}
        assert sum(k*n for k, n in costs.items()) == 25536
        # Raw angles give q=sin^2(u theta). Check the compiled first trace.
        X, Y = one, zero
        for _ in range(u):
            X, Y = add(mul(a, X), scale(-1, mul(p, Y))), add(mul(p, X), mul(a, Y))
        q = mul(Y, Y)
        r = add(one, scale(-2, q))
        loss = add(one, scale(-1, mul(r, r)))
        l0 = add(scale(116, p), scale(-72, one)) if mixed else scale(4, p)
        expect = mul(l0, add(scale(2, one), scale(-4, mul(p, loss))))
        if reroute:
            g = add(scale(4, one), scale(-6, p))
            expect = add(scale(4, p), scale(-4, mul(g, loss)))
        assert add(*(W[i][i] for i in cells)) == expect
        v = [p, mul(a, p), mul(a, p), mul(p, p)]
        old = [[add(*(mul(row[4*j+i], v[i]) for i in BITS)) for j in BITS] for row in W]
        terminal_price(traces, W, exact_gt, add, mul, scale, zero, one, a, p)
        return q, old
    plain = {u: run(u, False) for u in (3, 6)}
    q3, q6 = plain[3][0], plain[6][0]
    assert exact_gt(q6, Q(51, 100)) and exact_gt(add(q3, scale(-1, q6)), 0)
    assert not exact_gt(q3, Q(9, 10))
    for u in (3, 6):
        assert plain[u] == run(u, True)
        assert plain[u] == run(u, False, reroute=True)
    compare_prepaid_prices(prices)


def occupied_pair_test(add, mul, times, zero, one, a, p):
    # The old letters are read *before* B. Even an unobserved reading
    # destroys the interference that usually resets the pair to 00.
    Gt = ((a, p), (times(-1, p), a))
    v = (a, p)
    def sq(t):
        return mul(t, t)

    def gate(b, r, s, change):
        if change:
            b ^= r
        else:
            s ^= r
        s ^= r
        return b, r ^ b, s ^ b

    names = list(product(range(2), repeat=3))
    for change in (False, True):
        outputs = [gate(*x, change) for x in names]
        assert len(set(outputs)) == 8
        assert all((sum(x)-sum(y)) % 2 == 0 for x, y in zip(names, outputs))
        for b in range(2):
            amps = dict.fromkeys(names, zero)
            err, total = zero, zero
            for i, j in product(range(2), repeat=2):
                amp = mul(v[i], v[j])
                assert sq(amp) != zero
                for r, s in product(range(2), repeat=2):
                    out = gate(b, r, s, change)
                    entry = mul(amp, mul(Gt[r][i], Gt[s][j]))
                    amps[out] = add(amps[out], entry)
                    total = add(total, sq(entry))
                    if out[0] != b:
                        err = add(err, sq(entry))
            assert total == one
            assert amps == {x: (one if x == (b, b, b) else zero) for x in names}
            assert err == (times(2, mul(p, sq(p))) if change else zero)
    print("Occupied pair: exact blank outputs, error after reading the old names 0 vs 2p^3")


def occupied_prices(traces, turns, W, *ring):
    # Each entry is an actual layer of §42. Keep the *gross* invoices and
    # both endpoint credits until the last normalization of the odds.
    assert len(traces) == 76
    assert len(traces[2]) == len(traces[3]) == 128
    assert sum(map(len, traces)) == 6912
    parents = []
    for layer in traces:
        prev = {}
        for i, j in layer:
            if (i ^ j) & 16 == 0:
                prev.setdefault(j, i)
                assert (i, j ^ 16) in layer
        assert set(prev) == set(range(32))
        parents.append(prev)

    for bump in (False, True):
        delta = [0]*76
        if bump:
            delta[2:4] = [1, -1]
        assert sum(delta) == sum(d*len(f) for d, f in zip(delta, traces)) == 0
        errors = Counter()
        for t, layer in enumerate(traces):
            for (i, j), (k, _, _, _) in layer.items():
                x = parents[t-1][i]
                y = parents[t-2][x]
                # g,h and the earlier u,v stop at the same work name,
                # with opposite port labels. The stage indices wrap.
                def power(r, b, c):
                    length, cost, left, right = traces[r][b, c]
                    cost += delta[r]
                    assert cost > 0
                    return 2*cost-left-right
                g, h = power(t-1, x, i), power(t-1, x, i ^ 16)
                u, v = power(t-2, y, x), power(t-2, y, x ^ 16)
                re = g+power(t, i, j)-h
                rg, rh = u+g-v, u+h-v
                # Compare each separate odds ratio with the gate law, not
                # just the cancellation in the final linear combination.
                kg, kh = (traces[t-1][x, m][0] for m in (i, i ^ 16))
                ku, kv = (traces[t-2][y, m][0] for m in (x, x ^ 16))
                assert kh-kg == kv-ku == 1
                assert re == k-1+2*delta[t]
                assert (rg, rh) == (kg-1+2*delta[t-1], kh-1+2*delta[t-1])
                recovered = re+rh-rg
                assert recovered-k == 2*delta[t]
                errors[recovered-k] += 1
        assert errors == ({0: 6656, 2: 128, -2: 128} if bump else {0: 6912})
    scene_input_scale(traces, *ring)
    # A single undifferentiated readout misses a swap of old-name weights.
    old = [2, 3, 3, 4]
    paid = [d + 2*dc for d, dc in zip(old, [1, 0, 0, -1])]
    assert old != paid and sorted(old) == sorted(paid)
    return prepaid_slots(traces, turns, W, *ring)

def permutation_slope():
    from fractions import Fraction as Q

    def entry(i, j):
        b, x = divmod(i, 4)
        c, y = divmod(j, 4)
        power = b+c+bin(x ^ y).count("1")
        sign = (-1)**bin(x & ~y).count("1")
        return power, sign

    def cells(power):
        return {(i, j): sign for i, j in product(range(8), repeat=2)
                for k, sign in [entry(i, j)] if k == power}
    assert cells(0) == {(i, i): 1 for i in range(4)}
    assert cells(4) == {(4, 7): 1, (5, 6): -1, (6, 5): -1, (7, 4): 1}
    # The only integral candidate for zero would have odd signed cardinality.
    assert all((n0, n4) == (1, -1)
               for n0 in range(1, 5) for n4 in range(-1, 3) if n0+n4 == 0)
    assert (1-1-1) % 2 != 8 % 2
    assert 8*56**2 == 25088 and Q(16, 50*25088) == Q(1, 78400)
    tail = 2*78400*16*16*8*16*Q(3, 22*8)**8
    assert tail < Q(1, 1000)
    print("Two exact columns: eight signs forbid zero slope for every unsigned permutation")


def two_port_return(add, mul, scale, zero, one, a, p):
    # E is an actual change of archive basis. E and V need not commute.
    I = ((one, zero), (zero, one))
    V = ((zero, one), (one, zero))
    E = ((a, scale(-1, p)), (p, a))
    ij = range(2)

    def star(x):
        return tuple(zip(*x))

    def plus(x, y):
        return tuple(tuple(add(x[i][j], y[i][j]) for j in ij) for i in ij)

    def coeff(s, x):
        return tuple(tuple(mul(s, u) for u in row) for row in x)

    def prod(x, y, *rest):
        out = tuple(tuple(add(*(mul(x[i][k], y[k][j]) for k in ij))
                          for j in ij) for i in ij)
        return prod(out, *rest) if rest else out

    Z = coeff(zero, I)
    assert prod(E, V) != prod(V, E) and prod(star(E), E) == I
    for s in (one, p):
        A = coeff(mul(s, a), V)
        C = coeff(mul(s, p), prod(E, V))
        D = prod(E, A, star(E))
        B = coeff(scale(-1, a), prod(star(E), D))
        assert prod(star(A), A) == coeff(mul(p, mul(s, s)), I)
        assert prod(star(C), C) == coeff(mul(mul(p, p), mul(s, s)), I)
        assert plus(prod(star(A), B), prod(star(C), D)) == Z
        assert prod(C, A) == prod(D, C) != Z
        assert prod(B, C) == coeff(scale(-1, p), prod(A, A))
        assert prod(B, E) == coeff(scale(-1, a), A)
        assert prod(D, E) == prod(E, A)
        # Negating the entire second column passes the echo only.
        badD, badB = coeff(scale(-1, one), D), coeff(scale(-1, one), B)
        assert plus(prod(star(A), badB), prod(star(C), badD)) == Z
        assert prod(C, A) != prod(badD, C)
        # Changing B alone keeps CA=DC but destroys the echo.
        assert plus(prod(star(A), badB), prod(star(C), D)) != Z
    ref = ((a, p), (p, scale(-1, a)))
    assert prod(ref, ref) == I
    lap = I
    for _ in range(44):
        lap = prod(E, lap)
    x, y, t, u = lap[0][0]
    assert y == u == 0
    # Exact sign via 2*cos(44 theta) = 2*x - t + t*sqrt(5).
    b = 2*x-t
    assert (b < 0 and b*b > 5*t*t) or (t < 0 and b*b < 5*t*t)
    print("Same pair: the refusal comparison and adjoint return imply BC=-p A^2")


def two_old_questions(add, mul, scale, zero, one, a, p):
    # b, plane index, two tape cells. Compute 5*N exactly in Z[a].
    names = list(product(range(2), range(2), range(4)))
    size = range(len(names))

    def mm(X, Y):
        return [[add(zero, *(mul(x, y) for x, y in zip(r, col) if x != zero and y != zero))
                 for col in zip(*Y)] for r in X]

    def tr(X):
        return add(*(X[i][i] for i in size))

    def times(k, X):
        return [[scale(k, x) for x in r] for r in X]

    def transpose(X):
        return [list(r) for r in zip(*X)]

    def norm(X):
        return mm(transpose(X), X)

    def build(f):
        return [[f(*i, *j) for j in names] for i in names]

    I = [[one if i == j else zero for j in size] for i in size]
    B = ((a, p), (scale(-1, p), a))
    v = (a, p)
    pair = [mul(v[j//2], v[j % 2]) for j in BITS]
    def write(b, h, i, c, l, j):
        if (b, h) != (c, l):
            return zero
        r, s = divmod(i ^ (3*b), 2)
        return mul(B[r][j//2], B[s][j % 2])

    R = build(write)
    assert norm(R) == I
    for row, (b, h, u) in enumerate(names):
        for c, l in product(range(2), repeat=2):
            blank = add(*(mul(R[row][names.index((c, l, j))], pair[j]) for j in BITS))
            assert blank == (one if (b, h, u) == (c, l, 3*c) else zero)
    J = build(lambda b, h, i, c, l, j: scale(2*h-1, one)
              if (b, h, i) == (c, l, j) else zero)
    assert mm(J, R) == mm(R, J)
    for x, w in ((-3, 4), (0, 5), (3, 4)):
        D = ((x, -w), (w, x))
        def step(b, h, i, c, l, j):
            if i != j:
                return zero
            static = scale(5*int((b, h) == (c, l)), one)
            return add(static, scale(D[h][l]-5*int(h == l), mul(v[b], v[c])))
        N = build(step)
        assert norm(N) == times(25, I)
        assert mm(mm(J, N), J) == transpose(N) != N
        main = mm(R, N)
        # Off-diagonal phase blocks give zero first trace for both devices.
        # Their squares have two diagonal blocks (each scaled by 25).
        g = scale(4, mul(p, p))
        second = add(tr(mm(N, main)), tr(mm(main, N)))
        assert second == add(scale(2*25, tr(R)), scale(8*(x*x-25), g))
        echo = mm(J, N)
        assert mm(echo, main) == mm(mm(transpose(N), mm(J, R)), N)
        assert mm(main, echo) == times(25, mm(R, J))
    print("Two old questions: zero first trace, moving second trace vs a constant spectrum")


def occupied_cut(add, mul, scale, zero, one, a, p):
    # Differentiate F with respect to the SAME cut at all three projectors.
    # Use a nonuniform faithful preparation and a nondiagonal transported K.
    def adj(x):
        return tuple(zip(*x))

    def prod(x, *others):
        for y in others:
            assert len(x[0]) == len(y)
            x = tuple(tuple(add(*(mul(u, v) for u, v in zip(row, col)))
                            for col in adj(y)) for row in x)
        return x

    def plus(x, y):
        assert len(x) == len(y) and len(x[0]) == len(y[0])
        return tuple(tuple(add(u, v) for u, v in zip(r, s)) for r, s in zip(x, y))

    def coeff(s, x):
        return tuple(tuple(mul(s, u) for u in row) for row in x)

    def tr(x):
        return add(*(r[i] for i, r in enumerate(x)))

    def norm(x, rho):
        return tr(prod(x, rho, adj(x)))

    def sub(x, y):
        return plus(x, coeff(scale(-1, one), y))

    I = ((one, zero), (zero, one))
    Z = ((zero, zero), (zero, zero))
    J = I + Z
    E = Z + I[::-1]
    P, Q = prod(J, adj(J)), prod(E, adj(E))
    V = ((a, scale(-1, p)), (p, a))
    rho = ((p, zero), (zero, mul(p, p)))
    K = prod(V, rho, adj(V))
    assert K[0][1] != zero and tr(K) == one
    U = prod(plus(coeff(a, J), coeff(p, E)), V)
    W = prod(sub(coeff(a, E), coeff(p, J)), V)
    outer = prod(E, K, adj(J))
    dp = plus(outer, adj(outer))
    assert prod(Q, U, rho, adj(U), P) == coeff(mul(a, p), outer)
    def check(Y):
        T = plus(prod(U, adj(J)), prod(Y, adj(E)))
        def f(l, q, r):
            return prod(l, adj(T), q, T, r)
        assert f(P, Q, P) == coeff(mul(p, p), P)
        df = sub(plus(f(dp, Q, P), f(P, Q, dp)), f(P, dp, P))
        assert tr(prod(Q, df, Q)) == zero
        no_read = norm(prod(T, T, J), rho)
        recorded = add(norm(prod(T, P, T, J), rho), norm(prod(T, Q, T, J), rho))
        error = norm(sub(Y, W), K)
        rhs = add(one, scale(-1, no_read), mul(p, add(one, scale(-1, recorded), error)))
        assert tr(df) == scale(-1, mul(a, rhs))
        return tr(df), no_read, recorded, error

    assert check(W) == (zero, one, one, zero)
    assert check(coeff(scale(-1, one), W)) == (scale(-4, mul(a, p)), one, one, scale(4, one))
    u = mul(p, p)
    p3, p4 = mul(u, p), mul(u, u)
    assert check(prod(coeff(a, E), V)) == (zero, add(one, p3, mul(p, p4)), add(one, scale(-1, p4)), u)
    assert check(prod(sub(coeff(a, E), J), V)) == (
        zero, add(one, scale(-1, mul(p3, p3))), add(one, p3), p4)
    check(prod(W, V))
    check(plus(U, prod(W, V)))
    print("One occupied cut direction: exact derivative identity and two separate budget failures")
    clock_cut_scale(add, mul, scale, zero, one, a, p, adj, prod, plus, coeff, tr, norm, sub, J, E, V, rho)
    # §51. Use one mixed input on the occupied pair, and one final flag.
    sigma = prod(U, rho, adj(U))
    dephased = plus(prod(P, sigma, P), prod(Q, sigma, Q))
    tau = plus(coeff(p, sigma), coeff(u, dephased))
    k, p5 = scale(4, p3), mul(p3, u)
    assert tr(tau) == one and add(p3, scale(-1, p5)) == p4

    def flag(Y, den=1):
        # Y is den times the second column. Both output masses are scaled by den^2.
        op = plus(prod(coeff(scale(den, one), U), adj(J)), prod(Y, adj(E)))
        mass = tr(prod(op, tau, adj(op)))
        final = prod(op, sigma, adj(op))
        f = tr(prod(Q, final))
        err = sub(Y, coeff(scale(den, one), W))
        loss = add(scale(den*den, k), scale(-1, f))
        assert loss == add(
            mul(scale(2, p), add(scale(den*den, one), scale(-1, mass))),
            mul(scale(2, p3), norm(prod(P, err), K)),
            mul(p5, norm(prod(Q, err), K)))
        return mass, f, tr(final)

    target = plus(prod(U, adj(J)), prod(W, adj(E)))
    assert prod(Q, target, U) == coeff(scale(2, mul(a, p)), prod(E, V, V))
    assert flag(W) == (one, k, one)
    assert flag(coeff(scale(-1, one), W)) == (one, zero, one)
    assert flag(prod(sub(coeff(a, E), J), V)) == (
        add(one, mul(p3, p3)), k, add(one, scale(-1, mul(p3, p3))))
    # f / r equals k, but r = 1/4. A normalized frequency would falsely pass.
    assert flag(coeff(scale(-1, add(one, p)), prod(J, V)), 2) == (add(one, k), k, one)
    flag(prod(W, V))
    flag(plus(U, prod(W, V)))

    # An old sharp question connecting the seed to both active names.
    old = ((zero, zero), (zero, one))
    question = prod(V, ((one, zero), (zero, zero)), adj(V))
    assert prod(question, question) == question and question[1][0] != zero
    link = prod(J, question, adj(J))
    assert prod(link, Q) == prod(Q, link)
    # The alternative flag is a retained name on *both* ports.
    R = plus(prod(J, old, adj(J)), prod(E, old, adj(E)))
    assert prod(R, R) == R and prod(R, link) != prod(link, R)
    assert prod(R, J, ((one,), (zero,))) == ((zero,),)*4
    initial = ((mul(p3, p3), zero), (zero, k))
    assert tr(initial) == one
    for eps in (1, -1):
        op = plus(prod(plus(coeff(a, J), coeff(p, E)), adj(J)),
                  prod(coeff(scale(eps, one), sub(coeff(a, E), coeff(p, J))), adj(E)))
        assert prod(adj(op), op) == plus(P, Q)
        assert prod(adj(E), adj(op), P, op, J) == coeff(scale(-eps, mul(a, p)), I)
        final = norm(prod(R, op, op, J), initial)
        assert final == k and norm(prod(Q, op, op, J), initial) == (k if eps == 1 else zero)
    print("One old no: exact occupied mass identity, incompatible reading and normalization controls")


def one_quiet_control(add, mul, scale, zero, one, a, p):
    # Literal §03.26.1. The paths retain a split tag only in this calculation.
    # No measurement is inserted in the interference computation.
    from pathlib import Path
    from runpy import run_path
    root = Path(__file__).resolve().parents[2]
    q8 = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-17"
    left = run_path(str(q8 / "check_q8_exchange.py"))["mul"]
    pp, ap = mul(p, p), mul(a, p)
    p3 = mul(pp, p)
    assert add(one, p3) == scale(2, p)
    p6 = mul(p3, p3)
    assert add(p6, scale(4, p3)) == one
    states = list(product(range(2), range(1, 5), range(2)))

    def transitions(command, state, local):
        b, u, r = state
        if command == "G":
            yield state, 1, a
            yield (1-b, u, r), 2, scale((-1)**b, p)
        elif command in "XY":
            h = left(3, u) if command == "Y" else left(2, u) if b or not local else u
            yield (b, abs(h), r), 0, scale(1 if h > 0 else -1, one)
        else:
            assert command in "W."
            yield (b, u, r ^ (b if command == "W" else 0)), 0, one

    def run(word, local):
        seq = "G"+word+"XXGXXW"
        assert len(seq) == 15
        # Include both old record bits and every spin axis, with no extra port.
        colour, gross, count = 0, 0, 0
        for cmd in seq+".":
            nxt = colour ^ int(cmd == "G")
            for i in states:
                for j, k, _ in transitions(cmd, i, local):
                    total = 4+(i[0] ^ colour)+(j[0] ^ nxt)+k
                    assert total % 2 == 0 and total >= 4
                    gross += total//2
                    count += 1
            colour = nxt
            if cmd == "W":
                assert (count, gross) == (272, 728)
        assert (colour, count, gross) == (0, 288, 768)
        for u, r in product(range(1, 5), range(2)):
            column = {(None, (0, u, r)): one}
            for cmd in seq:
                out = {}
                for (tag, i), v in column.items():
                    for j, _, amp in transitions(cmd, i, local):
                        key = (j[0] if tag is None else tag, j)
                        out[key] = add(out.get(key, zero), mul(amp, v))
                column = out
            assert len(column) == 4
            x, y, z, w = (column[tag, (b, u, r ^ b)] for b in range(2) for tag in range(2))
            if not local:
                phase = 1 if word == "XXXXYYYY" else -1
                assert (add(x, y), add(z, w)) == (scale(phase, p3), scale(2*phase, ap))
            elif word == "XXXXYYYY":
                assert (x, y, z, w) == (p, pp, scale(-1, ap), ap)
                assert (add(x, y), add(z, w)) == (one, zero)
            else:
                assert (x, y, z, w) == (p, scale(-1, pp), scale(-1, ap), scale(-1, ap))
                assert (add(x, y), add(z, w)) == (p3, scale(-2, ap))
                # Signs may be changed silently on the recorded histories.
                # Test the full unrecorded odds gap in all four cases.
                for sy, sw in product((-1, 1), repeat=2):
                    def sq(t):
                        return mul(t, t)
                    h, f = sq(add(x, scale(sy, y))), sq(add(z, scale(sw, w)))
                    first = sq(add(scale(sy, y), mul(p, x)))
                    second = sq(add(z, scale(-sw, w)))
                    gap = add(h, scale(-1, mul(p6, add(h, f))))
                    assert gap == add(scale(4, mul(pp, first)), mul(p6, second))
                    assert (gap == zero) == (sy == sw == 1)
    for word, local in product(("XXXXYYYY", "XYXXXYYY"), (True, False)):
        run(word, local)
    print("Q8: both old bits, quiet and order responses, 272 arrows / 728 gross per 15-step word")


def delay_response(add, mul, scale, zero, one, a, p):
    """Same two ports, with or without a read between the two calls."""
    from fractions import Fraction as F

    def dot(A, B):
        return tuple(tuple(add(mul(x, y), mul(z, w)) for y, w in zip(*B))
                     for x, z in A)

    def square(x):
        return mul(x, x)

    I = ((one, zero), (zero, one))
    G = ((a, scale(-1, p)), (p, a))
    Z = ((one, zero), (zero, scale(-1, one)))
    Gt = tuple(zip(*G))
    assert dot(dot(Z, G), Z) == Gt
    pp, p3 = square(p), mul(square(p), p)
    assert add(p, pp) == one and add(p, scale(-1, pp)) == p3
    assert add(pp, scale(2, p3), square(pp)) == one
    for eps, T in ((1, G), (-1, dot(G, Z))):
        assert dot(tuple(zip(*T)), T) == I
        assert square(mul(T[0][0], T[0][1])) == p3 != zero
        for i, j in product(range(2), repeat=2):
            assert square(T[i][j]) == (p if i == j else pp)
        assert mul(T[0][1], T[1][0]) == scale(-eps, pp)
        assert mul(T[1][1], T[1][0]) == scale(eps, mul(p, a))
        assert square(dot(T, T)[1][0]) == (scale(4, p3) if eps == 1 else zero)

    # Compare every medium word of length eight with its reduced form.
    for bits in product((0, 1), repeat=8):
        k, e, M = 0, 0, I
        for bit in bits:
            M = dot(M, dot(G, Z) if bit else G)
            k += 1-2*e
            e ^= bit
        R = Z if e else I
        for _ in range(abs(k)):
            R = dot(G if k > 0 else Gt, R)
        assert M == R
        if e:
            assert add(M[0][0], M[1][1]) == zero and dot(M, M) == I

    # Compute tr(T_b T_c) directly from the two addressed cells of one tape.
    def step(i, b, n):
        for j in (0, 1):
            w = (i & ~1) | (j ^ b)
            yield ((w << 1) % (1 << n)) + (w >> (n-1)), Gt[j][i & 1]

    for n in range(1, 7):
        for b, c in product((0, 1), repeat=2):
            trace = zero
            for i in range(1 << n):
                for j, s in step(i, c, n):
                    for k, t in step(j, b, n):
                        if i == k:
                            trace = add(trace, mul(s, t))
            if n % 2:
                target = (scale(2, p3), zero, zero, scale(2, one))
            else:
                target = (scale(4, p), zero, zero, zero)
            assert trace == target[2*b+c]

    lo, hi = F(618, 1000), F(619, 1000)
    left, right = F(51, 100), F(3, 5)
    assert lo + lo**2 < 1 < hi + hi**2
    assert left < lo**2 + lo**4 < hi**2 + hi**4 < right
    m, dx = 1-2*(2*right-1)**2, 8*(2*left-1)
    assert 64*dx*lo**4*(2*m-hi) > F(1, 10)
    assert 16*dx*(2*(lo**8+lo**4)*m-hi**3*(1+hi**6)) > F(1, 10)
    b = 8*F(1, 44*8)**8
    assert b < F(1, 2) and 102400*b*b < F(1, 1000)
    print("Archive signs: same readouts, different delay. Two tapes: t2' < -1/10, tail < 1/1000")


def second_lap_check():
    """Compare the second trace and its derivative with the actual Sk10 matrices."""
    from pathlib import Path
    from runpy import run_path
    import numpy as np

    root = Path(__file__).resolve().parents[2]
    src = root / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups"
    t = run_path(str(src / "2026-12-18/check_gr_execution.py"))
    p, dot = t["p"], t["product"]
    eps = 1.e-20
    center = p*p+p**4
    for n in (1, 2, 3):
        for q0 in (0.51, center, 0.60):
            q = q0+1j*eps
            W = t["second_word"](q, bits=n)[0]
            d = len(W)//(2*4**n)
            x = 2*(2*q-1)**2-1

            def work(w):
                return d+4*p**3*(x-1)+4*w*w*(x*x-1)

            theory = 16*p**2*work(p) if n % 2 == 0 else 4*(p**6*work(p)+work(p*p))
            meas = np.trace(dot(W, W))
            assert abs((theory-meas).imag/eps) < 1.e-11
            assert abs(theory-meas) < 1.e-11 and meas.imag/eps < -0.1
            if q0 == center:
                print("Sk10, n =", n, "second trace derivative at center:", meas.imag/eps)


def registered_answer(add, mul, scale, zero, one, a, p):
    """Keep the old event and the output port in a joint distribution."""
    pp = mul(p, p)
    p3 = mul(pp, p)
    old = (mul(p3, p3), scale(4, p3))
    assert add(*old) == one
    assert add(p, scale(-1, pp)) == p3 and old[0] != zero

    def step(port, bit, sign):
        # G or G Z_0 acts on the medium, X on the old name at each paid tick.
        if port:
            column = (scale(-sign, p), scale(sign, a))
        else:
            column = (a, p)
        for out, amp in enumerate(column):
            yield out, bit ^ 1, amp

    for sign, read in product((1, -1), (False, True)):
        joint = [[zero, zero] for _ in old]
        for bit, weight in enumerate(old):
            paths = {}
            for h, flipped, g in step(0, bit, 1):
                assert flipped != bit
                for j, restored, f in step(h, flipped, sign):
                    assert restored == bit
                    key = (h if read else None, j)
                    paths[key] = add(paths.get(key, zero), mul(f, g))
            for (_, j), amp in paths.items():
                joint[bit][j] = add(joint[bit][j], mul(weight, mul(amp, amp)))
            assert add(*joint[bit]) == weight
        q = scale(2, p3) if read else (old[1] if sign == 1 else zero)
        assert add(joint[0][1], joint[1][1]) == q
        for bit in range(2):
            assert joint[bit][1] == mul(old[bit], q)
        if sign == 1 and not read:
            assert add(joint[0][1], joint[1][0]) == scale(2, mul(*old)) != zero
            assert joint[1][0] == scale(4, mul(p3, old[0]))
        assert joint[1][0] != zero
    print("Old answer: weight 4p^3 retained. New port: 4p^3, 0 or 2p^3; joint mismatch verified")


def retained_prefix_scale(add, mul, scale, zero, one, a, p):
    """A positive registered prefix fixes the common scale at equal duration."""
    pp = mul(p, p)
    p3, p4 = mul(p, pp), mul(pp, pp)
    old = (mul(p3, p3), scale(4, p3))
    assert add(*old) == one
    good = ((a, scale(-1, p)), (p, a))
    bad = ((a, scale(-1, p)), (p, scale(-1, a)))
    fee = ((a, scale(-1, pp)), (p, mul(a, p)))

    def square(x):
        return mul(x, x)

    def two_steps(second):
        separated = {}
        coherent = {}
        for b, q in enumerate(old):
            for j in (0, 1):
                amps = [mul(good[h][0], second[j][h]) for h in (0, 1)]
                for h in (0, 1):
                    separated[b, h, j] = mul(q, square(amps[h]))
                coherent[b, j] = mul(q, square(add(*amps)))
        first = [add(*(x for (_, h, _), x in separated.items() if h == i)) for i in (0, 1)]
        total = add(*first)
        assert first[0] == p
        for b, q in enumerate(old):
            w = [add(*(separated[b, h, j] for j in (0, 1))) for h in (0, 1)]
            assert w[0] == mul(p, q)
            assert add(*w) == mul(q, total)
            if first[0] == mul(total, p):
                assert total == one and w[1] == mul(pp, q)
            else:
                assert total == add(p, p4) and w[1] == mul(p4, q)
        return total, separated, coherent

    norm, paths, combined = two_steps(good)
    less, _, _ = two_steps(fee)
    norm2, paths2, combined2 = two_steps(bad)
    assert norm == norm2 == one != less and paths == paths2
    assert add(*combined.values()) == one
    assert add(*combined2.values()) == old[0]
    for b, q in enumerate(old):
        assert combined2[b, 1] == zero
        assert combined2[b, 0] == mul(q, old[0])
    print("A retained first port fixes Z2=1; fee and unrecorded controls separate p+p^4 and p^6")


def occupied_answers(add, mul, scale, zero, one, a, p):
    """Two distinct initial ports, in contrast to an active start for both."""
    def adj(x):
        return tuple(zip(*x))

    def dot(A, *args):
        for B in args:
            assert len(A[0]) == len(B)
            A = tuple(tuple(add(*(mul(x, y) for x, y in zip(row, col)))
                            for col in adj(B)) for row in A)
        return A

    def times(c, M):
        return tuple(tuple(mul(c, x) for x in row) for row in M)

    def blocks(A, B, C, D):
        return tuple(l+r for l, r in zip(A+C, B+D))

    def mass(F, rho):
        return add(*(row[i] for i, row in enumerate(dot(F, rho, adj(F)))))

    pp = mul(p, p)
    p3 = mul(p, pp)
    q0, q1 = mul(p3, p3), scale(4, p3)
    I = ((one, zero), (zero, one))
    Z = times(zero, I)
    X, G = I[::-1], ((a, scale(-1, p)), (p, a))
    P = blocks(I, Z, Z, Z)
    Q = blocks(Z, Z, Z, I)
    rho = ((p, zero), (zero, pp))
    no, yes = times(q0, rho), times(q1, rho)
    # This extra S has unit mean squared norm on rho but is not an isometry.
    inv_a = add(a, mul(a, p))
    stretch = ((a, zero), (zero, inv_a))
    assert mul(a, inv_a) == one and dot(adj(stretch), stretch) != I
    V1, V2 = X, G
    assert dot(V1, V2) != dot(V2, V1)
    t2 = blocks(times(a, V2), times(p, V2), times(p, V2), times(scale(-1, a), V2))
    assert dot(adj(t2), t2) == blocks(I, Z, Z, I)
    for S in (V1, V2, stretch):
        left = times(a, V1)+times(p, V1)
        right = times(scale(-1, p), S)+times(a, S)
        assert dot(adj(left), right) == Z
        assert mass(left, no) == q0 and mass(right, yes) == q1
        assert dot(Q, t2, left) == Z+Z and dot(P, t2, right) == Z+Z
        assert dot(t2, left) == dot(V2, V1)+Z
        assert dot(t2, right) == Z+times(scale(-1, one), dot(V2, S))
        assert mass(dot(t2, left), no) == q0 and mass(dot(t2, right), yes) == q1
    # Full result for a single arm. A postselected counterexample loses q1 of all mass.
    sign = ((one, zero), (zero, scale(-1, one)))
    assert dot(G, sign, G) == sign
    assert mul(dot(G, G)[1][0], dot(G, G)[1][0]) == q1
    first = ((a, p), (p, a))
    last = ((a, scale(-1, p)), (p, scale(-1, a)))
    assert dot(adj(first), first)[0][1] == scale(2, mul(a, p)) != zero
    assert dot(last, first) == times(p3, sign)
    assert mass(dot(last, first), ((q0, zero), (zero, q1))) == q0
    print("Occupied old ports: exact echo preserves the old yes; normalized-only echo leaves p^6")


def read_only_on_no(add, mul, scale, zero, one, a, p):
    # Rows h=0,1 of the old "no" are distinguished, the "yes" stays coherent.
    pp = mul(p, p)
    p3, ap = mul(p, pp), mul(a, p)
    q0, q1 = mul(p3, p3), scale(4, p3)
    p7 = mul(q0, p)

    def dot(A, B):
        return tuple(tuple(add(*(mul(x, y) for x, y in zip(row, col)))
                           for col in zip(*B)) for row in A)

    def norm(c):
        return add(*(mul(x, x) for x in c))

    G = ((a, scale(-1, p)), (p, a))
    bad = ((a, scale(-1, p)), (p, scale(-1, a)))
    assert dot(bad, G) == ((p3, scale(-2, ap)), (zero, scale(-1, one)))
    assert dot(tuple(zip(*bad)), bad)[0][1] == scale(-2, ap)
    for B in (G, bad):
        columns = tuple(zip(*B))
        assert [norm(c) for c in columns] == [one, one]
        coherent = norm(tuple(zip(*dot(B, G)))[0])
        no_p = mul(p7, norm(columns[0]))
        no_q = mul(mul(q0, pp), norm(columns[1]))
        yes = mul(q1, coherent)
        assert no_p == p7 != zero and add(no_p, no_q) == q0
        assert coherent == (one if B == G else q0)
        for fee in (one, q0):
            # Different prices on the control alone can conceal an equal loss.
            h = mul(fee, no_p)
            total = add(h, mul(fee, no_q), yes)
            retained_h = (h == mul(p7, total))
            retained_yes = (yes == mul(q1, total))
            assert retained_h == retained_yes == (fee == coherent)
            if retained_h and h == p7:
                assert total == one and yes == q1
            if retained_h and B == bad:
                assert total == q0 and yes != q1 and h != p7
    print("Only no is read at the first port: p^7 detects hidden loss unless the reference is recharged")


def scene_input_scale(traces, add, mul, scale, zero, one, p):
    # Unnormalised contrasts of two vertices in each part, squared norm two.
    part = [z for z, size in enumerate((9, 11, 13)) for _ in range(size)]
    edges = [(i, j) for i in range(33) for j in range(i) if part[i] != part[j]]
    assert len(edges) == 359
    vectors, degrees = [], []
    for start in (0, 9, 20):
        v = [int(i == start) - int(i == start+1) for i in range(33)]
        y = [v[i]-v[j] for i, j in edges]
        assert all(sum(b*c for b, c in zip(y, x)) == 0 for x in vectors)
        vectors.append(y)
        degrees.append(sum(b*b for b in y)//2)
    assert degrees == [24, 22, 20]

    pp, p3 = mul(p, p), mul(p, mul(p, p))
    q0, q1 = mul(p3, p3), scale(4, p3)
    assert add(q0, q1) == one
    powers = {0: one, -1: add(one, p)}
    for k in range(1, 7):
        powers[k] = mul(powers[k-1], p)
    powers[-2] = mul(powers[-1], powers[-1])
    for fees in ((0, 0), (1, -1)):
        carried = q0
        for step, (layer, fee) in enumerate(zip(traces[2:4], fees)):
            amounts = [[zero, zero] for _ in range(16)]
            for (i, j), (_, gross, left, right) in layer.items():
                if i < 16:
                    k = 2*(gross+fee)-left-right
                    amounts[i][j//16] = add(amounts[i][j//16], powers[k])
            for active, archived in amounts:
                g = add(active, archived)
                assert g == powers[2*fee]
                assert (active, archived) == (mul(p, g), mul(pp, g))
                for d, e in product(degrees, repeat=2):
                    # Common denominator (d+2)(e+2) for the two output masses.
                    u = scale(e+2, add(scale(d+1, one), g))
                    v = scale(d+2, add(scale(e+1, one), g))
                    total = add(mul(q0, u), mul(q1, v))
                    assert (mul(q0, u) == mul(q0, total)) == (d == e or fee == 0)
                    assert add(u, scale(-1, v)) == scale(e-d, add(g, scale(-1, one)))
            carried = mul(carried, amounts[0][0] if step == 0 else add(*amounts[0]))
        assert carried == mul(q0, p)


def clock_cut_scale(add, mul, scale, zero, one, a, p, adj, prod, plus, coeff, tr, norm, sub, J, E, V, rho):
    # Same active and archive embeddings as §48. No unitarity in F or dF.
    I = prod(adj(J), J)
    P, Q = prod(J, adj(J)), prod(E, adj(E))
    minus, ap, pp = scale(-1, one), mul(a, p), mul(p, p)
    inv = add(one, p)
    stretch = ((a, zero), (zero, mul(a, inv)))
    assert mul(inv, p) == one and norm(stretch, rho) == one
    assert prod(adj(stretch), stretch) != I
    # Control with overlapping columns, scaled by 1/(a+p).
    bad = mul(add(a, scale(-1, p)), mul(inv, mul(inv, inv)))
    assert mul(bad, add(a, p)) == one and mul(bad, bad) != one

    def check(scales, twist=I, flat=False, overlap=False):
        # z=2^-20. Clear the common denominator of all resolvents before squaring.
        h = [mul(x, x) for x in scales]
        den = [add(scale(2**20, one), scale(-1, mul(pp, g))) for g in h]
        other = [mul(den[i-1], mul(den[i-2], den[i-3])) for i in BITS]
        u = [mul(g, f) for g, f in zip(h, other)]
        cuts, ticks, errors = [], [], []
        K = rho
        for t, s in enumerate(scales):
            R = V if t % 2 == 0 else adj(V)
            X = twist if t == 0 else I
            assert norm(X, K) == one
            U = prod(plus(coeff(a, J), coeff(p, E)), R)
            W = prod(plus(coeff(p if overlap else scale(-1, p), J), coeff(a, E)), R, X)
            assert norm(U, K) == norm(W, K) == one
            assert (prod(adj(U), W) == coeff(zero, I)) == (not overlap)
            ticks.append(coeff(s, plus(prod(U, adj(J)), prod(W, adj(E)))))
            H = prod(E, K, adj(J))
            cuts.append(coeff(one if flat else u[t-1], plus(H, adj(H))))
            errors.append(norm(sub(X, I), K))
            K = prod(R, K, adj(R))
        assert K == rho
        lhs, rhs = zero, zero
        for t, T in enumerate(ticks):
            def f(l, q, r):
                return prod(l, adj(T), q, T, r)
            assert f(P, Q, P) == coeff(mul(pp, h[t]), P)
            d, e = cuts[t], cuts[(t+1) % 4]
            df = sub(plus(f(d, Q, P), f(P, Q, d)), f(P, e, P))
            assert tr(prod(Q, df, Q)) == zero
            lhs = add(lhs, mul(other[t], tr(df)))
            delta = add(u[t], mul(minus, u[t-1]))
            rhs = add(rhs, mul(delta, delta), mul(mul(u[t-1], u[t]), errors[t]))
        if flat:
            assert lhs == zero and rhs != zero
        else:
            assert lhs == mul(mul(minus, ap), rhs)
        return lhs

    base = [one]*4
    fees = [one, p, inv, one]
    assert check(base) == check(fees, flat=True) == zero
    assert check(fees) != zero and check(base, coeff(minus, I)) != zero
    assert check(fees, stretch) != zero
    assert check([bad]*4, overlap=True) == zero


def one_retained_bound(add, mul, scale, zero, one, a, p):
    # Both stages have integer gross invoices and endpoint information.
    inv = add(one, p)
    weights = {-2: mul(inv, inv), -1: inv, 0: one}
    for n in range(1, 5):
        weights[n] = mul(weights[n-1], p)
    assert mul(p, inv) == one
    for offset in (0, 1, 2):
        masses, held = [], []
        for t, change in enumerate((-offset, offset)):
            def info(stage, port):
                return 2 + (port ^ ((stage*(1+offset)) % 2))
            values = []
            for j in range(2):
                k, left, right = 1+j, info(t, 0), info(t+1, j)
                bill = k+change+left+right
                assert bill > 0 and bill % 2 == 0
                assert (k+left+right) % 2 == offset % 2
                c = bill//2
                values.append(weights[2*c-left-right])
            g = add(*values)
            assert values == [mul(g, p), mul(g, weights[2])]
            # The conjugate and norm in Z[p], p' = -1-p.
            x, y, z, w = g
            assert y == w == 0 and abs(x*(x-z)-z*z) == 1
            masses.append(g)
            held.append(values[0])
        assert mul(*masses) == one
        assert held == ([p, p], [one, weights[2]], [inv, weights[3]])[offset]
    print("One retained bound: p, 1 and 1/p at exponent offsets 0, 1 and 2")


def clock_scale_derivative():
    # Complex step of G12 itself. Transpose continues the real adjoint analytically.
    import numpy as np
    p, z = (np.sqrt(5.)-1)/2, 2.**-20
    beta, eps = 2*p*p, 1.e-18
    G = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    parts = np.repeat(np.arange(3), [9, 11, 13])
    graph = (parts[:, None] != parts[None, :]).astype(float)
    assert graph.sum() == 2*359
    c = 1/(2+graph.sum(axis=1))
    spatial = np.sqrt(np.outer(c, c))*(np.diag(graph.sum(axis=1))-graph)
    P = np.diag([1., 1., 0., 0.]*2)
    I = np.eye(8)

    def slope(rate, r, s):
        h = 1j*eps
        angle = 0.7+rate*h
        work = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        T = np.zeros((8, 8), dtype=complex)
        T[4:, :4] = np.kron(G, work)*np.exp(r*h)
        T[:4, 4:] = np.kron(G, np.eye(2))*np.exp(s*h)
        lap = np.kron(spatial, I) + np.kron(np.diag(c), np.einsum("ki,kj->ij", I-T, I-T))
        lam, axes = np.linalg.eigh(lap.real)
        w = np.exp(-beta*lam)
        diagonal = np.einsum("ji,jk,ki->i", axes, lap.imag/eps, axes)
        heat = -2*sum(w*diagonal)/(359*len(T)+2*sum(w))
        leak = (1-P.diagonal())[:, None]*T*P.diagonal()
        F = np.einsum("ki,kj->ij", leak, leak)
        fb = -np.log(np.linalg.det(I-z*F))
        return np.array([heat, fb.imag/eps])

    work, drift = slope(1, 0, 0), slope(0, 1, 0)
    assert abs(work[0]) > 1.e-9 and abs(drift[0]) > 1.e-5
    assert abs(drift[1]-4*z*p*p/(1-z*p*p)) < 1.e-16
    np.testing.assert_allclose(slope(1, 1, -1), work, atol=2.e-14, rtol=1.e-10)
    np.testing.assert_allclose(slope(0, 1, -1), 0, atol=2.e-14)
    print("G12 scale derivative, 425 x 8 modes; work and unbalanced control:", work, drift)


def prepaid_slots(traces, u, work, add, mul, scale, zero, one, p):
    # A free position is unfilled. Already written digits are never reused.
    from fractions import Fraction as Q
    import sys
    L = len(traces)
    double = [len(layer) == 128 for layer in traces]
    reserve = [int(double[t-1] and double[t]) for t in range(L)]
    offsets = [reserve[(t+1) % L]-reserve[t] for t in range(L)]
    n = sum(reserve)
    assert n == 2*u+2 and sum(offsets) == 0
    assert offsets.count(1) == offsets.count(-1) == n
    gross_total = 0
    for t, layer in enumerate(traces):
        delta = offsets[t]
        assert not delta or double[t]
        tickets = [set() for _ in range(32)]
        for (i, j), (k, gross, left, right) in layer.items():
            medium = "10" if (i ^ j) & 16 else "0"
            command = ("10" if (i ^ j) & 15 else "0") if double[t] else ""
            digits = medium+command
            assert len(digits) == k
            tickets[i].add(digits)
            paid = gross+delta
            gross_total += paid
            available = left-2+2*reserve[t]
            bought = 2*(paid-left)
            free = right-2+2*reserve[(t+1) % L]
            assert paid > 0 and bought >= 0
            assert available+bought-len(digits) == free
            assert 2*paid-left-right == k+2*delta
        for row in tickets:
            assert len(row) == (4 if double[t] else 2)
            assert all(a == b or not b.startswith(a) for a, b in product(row, repeat=2))
            least = min(map(len, row))
            assert least in (1, 2)
            assert (least+2*delta == 0) == (delta < 0)
    assert gross_total == 25536
    reverse_bills(traces, reserve, offsets, add, mul, scale, zero, one, p)
    two_places(traces, offsets, add, mul, scale, zero, one, p)
    pp, invpp = mul(p, p), add(scale(2, one), p)
    shifts = [{1: pp, 0: one, -1: invpp}[m] for m in offsets]
    diag = [add(x, scale(-1, one)) for x in shifts]
    assert add(*diag) == scale(n, one)
    assert add(*(mul(x, x) for x in diag), scale(2, add(*shifts))) == scale(2*L+5*n, one)
    # p > 3/5, so beta < 4/5. exp(2*chi) <= 1/(1-2*chi).
    assert Q(3, 5)**2+Q(3, 5) < 1
    chi = Q(4, 5*22)
    assert chi/(2*(1-2*chi)) < Q(1, 50)
    gap = Q(6, L)-(2+5*Q(14, L))/50
    assert 22*gap/(425*26) > Q(4, 10**5)
    y = Q(2, 5*2**20)
    assert y/(1-3*y+y*y) < Q(4, 10**7)
    assert Q(4, 10**5)-16*6*Q(4, 10**7) == Q(16, 10**7)
    if "--clock" in sys.argv[1:]:
        return prepaid_price(work, offsets)


def prepaid_price(work, offsets):
    # Collapse the unitary parts onto the last link; keep every local scale.
    import numpy as np
    p, z = (np.sqrt(5.)-1)/2, 2.**-20
    a, beta, L = np.sqrt(p), 2*p*p, len(offsets)
    G = np.array([[a, -p], [p, a]])
    # Evaluate integer residues before rounding; the coefficients nearly cancel.
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = 64
        r = ((Decimal(5).sqrt()-1)/2).sqrt()
        W = np.array([[float(i+r*(j+r*(k+r*l))) for i, j, k, l in row] for row in work])
    U = np.eye(2)
    for _ in offsets:
        U = np.einsum("ij,jk->ik", G, U)
    phases = np.linalg.eigvals(np.kron(U, W))
    np.testing.assert_allclose(abs(phases), 1., atol=2.e-11, rtol=0)
    s = p**np.array(offsets)
    T = np.zeros((len(phases), L, L), dtype=complex)
    T[:, (np.arange(L)+1) % L, np.arange(L)] = s
    T[:, 0, -1] *= phases
    d = np.eye(L)-T
    x = np.linalg.eigvalsh(np.einsum("bki,bkj->bij", d.conj(), d)).ravel()
    b = offsets.count(1)/L
    np.testing.assert_allclose([np.mean(x-2), np.mean((x-2)**2)], [b, 2+5*b], atol=1.e-11, rtol=0)
    part = np.repeat(np.arange(3), [9, 11, 13])
    A = (part[:, None] != part[None, :]).astype(float)
    c = 1/(2+A.sum(axis=1))
    ls = np.sqrt(np.outer(c, c))*(np.diag(A.sum(axis=1))-A)
    lam = np.linalg.eigvalsh(ls+x[:, None, None]*np.diag(c))
    heat = np.log(359*len(x)+2*np.exp(-beta*lam).sum())/beta
    fb = -16*np.log1p(-z*p*p*s*s).sum()
    return heat, fb


def compare_prepaid_prices(prices):
    print("Literal words: equal prepared outputs at each q, 76 ticks, 6912 arrows, gross 25536")
    assert len(prices[3]) == len(prices[6]) == 3
    if prices[3][0] is None:
        return
    for (h3, j3), (h6, j6) in zip(prices[3], prices[6]):
        assert h3-h6 > 4.e-5 and 0 < j6-j3 < 3.84e-5
        assert h3+j3-h6-j6 > 1.6e-6
        print("Prepaid comparison, u=3 minus u=6, heat and feedback:", h3-h6, j3-j6)


def reverse_bills(traces, reserve, offsets, add, mul, scale, zero, one, p):
    compare_line_orders(traces, offsets)
    from functools import lru_cache
    a = (0, 1, 0, 0)
    assert mul(a, a) == p
    power = [one]
    for _ in range(6):
        power.append(mul(a, power[-1]))

    @lru_cache(None)
    def entry(k, l, sign):
        return scale(sign, mul(power[k], power[l]))

    missed = 0
    for t, layer in enumerate(traces):
        m, r, s = offsets[t], reserve[t], reserve[(t+1) % len(traces)]
        rows = [[] for _ in range(32)]
        for (i, j), (k, base, x, y) in layer.items():
            direct, backward = base+m, base-m
            assert direct > 0 and backward >= y
            assert direct+backward-x-y == k
            assert y-2+2*s+2*(backward-y)-(x-2+2*r) == k
            equal_bill = 2*direct-x-y
            if k <= 2 and equal_bill > 0:
                assert m >= 0
            if equal_bill == 0:
                assert k == 2 and m == -1 and backward-direct == 2
                missed += 1
            flips = (i ^ j) & (31 if len(layer) == 128 else 16)
            sign = (-1)**bin(i & flips).count("1")
            f, b = equal_bill, 2*backward-x-y
            assert 0 <= min(f, b) and max(f, b) < len(power)
            rows[j].append((i, f, b, sign))
        # Evaluate B*T and T^*T separately from the individual signed receipts.
        inverse, adjoint = {}, {}
        for row in rows:
            for (i, f, b, v), (j, g, _, w) in product(row, repeat=2):
                inverse[i, j] = add(inverse.get((i, j), zero), entry(b, g, v*w))
                adjoint[i, j] = add(adjoint.get((i, j), zero), entry(f, g, v*w))
        expected = {-1: add(scale(2, one), p), 0: one, 1: mul(p, p)}[m]
        assert {ij: x for ij, x in inverse.items() if x != zero} == {(i, i): one for i in range(32)}
        assert {ij: x for ij, x in adjoint.items() if x != zero} == {(i, i): expected for i in range(32)}
    assert missed == 32*sum(reserve)


def compare_line_orders(traces, offsets):
    # Work with exact exponents of 0 < p < 1. The factors per leg
    # include the common gain, the line gain and the actual gross invoices.
    seen = Counter()
    for layer, m in zip(traces, offsets):
        for k, c, left, right in layer.values():
            f, b = c+m, c-m
            forward = 2*f-left-right
            reverse = 2*b-left-right
            assert forward+reverse == 2*k
            for bias in ((0, 0), (2, 2), (4-4*m, 4+4*m)):
                x, y = 1, 2  # two distinct old masses p and p^2
                old = x-y
                x, y = x+forward+bias[0]+3, y+reverse+3
                first = x-y
                x, y = x+reverse+bias[1]+1, y+forward+1
                last = x-y
                test = 2*first-old-last
                assert test == 4*(f-b)+bias[0]-bias[1]
                if bias[0] == bias[1]:
                    assert (test >= 0) == (b <= f)
                else:
                    assert test == 0 and f != b
                if bias == (0, 0):
                    assert last == old and first-old == 4*m
                    seen[test] += 1
    assert sum(seen.values()) == 6912
    assert seen[-8] == seen[8] == 128*offsets.count(-1) > 0


def two_places(traces, offsets, add, mul, scale, zero, one, p):
    next_zero(traces, offsets, add, mul, scale, zero, one, p)
    compare_pairings(traces[0], add, mul, scale, zero, one, p)
    a = (0, 1, 0, 0)
    powers = [one, a, p, mul(a, p), mul(p, p)]
    assert mul(a, a) == p
    cur = [one] + [zero]*31
    for lap in range(2):
        seen, loss, both, joint = set(), set(), set(), set()
        for t, layer in enumerate(traces):
            double = len(layer) == 128
            nxt = [zero]*32
            for (i, j), (k, c, x, y) in layer.items():
                # Local remainders for the medium and the four work bits.
                b, f = (i >> 4) ^ (t % 2), (j >> 4) ^ ((t+1) % 2)
                d, g = (x-2) ^ b, (y-2) ^ f
                medium = 1 + ((i ^ j) >> 4)
                work = k-medium
                assert f == (b+medium) % 2 and g == (d+work) % 2
                assert work == (1 + int((i ^ j) % 16 != 0) if double else 0)
                h, l = b*d, f*g
                old, new = x+2*h, y+2*l
                assert (old, new) == (2+b+d, 2+f+g)
                cost = c+h+l
                assert 2*cost-old-new == k
                assert cost-old == (medium+f-b)//2 + (work+g-d)//2 >= 0
                m = offsets[t]
                assert c+m >= x and cost+m > 0
                assert 2*(cost+m)-old-new == k+2*m
                flips = (i ^ j) & (31 if double else 16)
                sign = (-1)**bin(i & flips).count("1")
                nxt[j] = add(nxt[j], mul(cur[i], scale(sign, powers[k])))
                if cur[i] == zero:
                    continue
                if b == d == 0 and medium == 2 and ((i ^ j) % 16):
                    # Both old parts actually change. Permutations buy no work pair.
                    assert f == g == 0 and old == new == x == y == 2
                    assert work == (2 if double else 0)
                    pairs = 1+int(double)
                    assert k == 2*pairs and cost == c == 2+pairs
                    assert cost+m-pairs == 2+m
                    both.add(t)
                    if m < 0:
                        assert double and cost+m == 3 and pairs == 2
                        joint.add(t)
                if cost+m < old:
                    assert m == -1 and double and b == d == 1 and f == g == 0
                    loss.add(t)
                if k == 1+int(double) and old-new == k:
                    assert cost+m-old == m
                    seen.add(t)
            cur = nxt
        assert set(range(76))-both == ({51} if lap == 0 else set())
        assert joint == {t for t, m in enumerate(offsets) if m < 0}
        assert set(range(76))-seen == ({0} if lap == 0 else set())
        assert loss == {t for t, m in enumerate(offsets) if m < 0}
    separate_charge(traces, offsets, add, mul, scale, zero, one, p)


def separate_charge(traces, offsets, *ring):
    four_bills(traces, offsets)
    def place(r, k, fee):
        s = (r+k) % 2
        n = (k+s-r)//2
        assert n >= 0 and r+2*n == k+s
        overhead = 1+r+fee
        assert overhead >= 0 and overhead+n >= 1
        assert 2*(overhead+n)-(1+r)-(1+s) == k+2*fee
        return s, n, overhead+n

    assert len(traces) == len(offsets) == 76 and sum(offsets) == 0
    total, flat, lost = 0, 0, set()
    for t, (layer, m) in enumerate(zip(traces, offsets)):
        local = {}
        for (i, j), (k, base, x, y) in layer.items():
            b = (i >> 4) ^ (t % 2)
            d = b ^ (x-2)
            ke = 1+((i ^ j) >> 4)
            kw = k-ke
            assert kw in ((1, 2) if len(layer) == 128 else (0,))
            assert m == 0 or kw > 0
            f, ne, ce = place(b, ke, 0)
            g, nw, cw = place(d, kw, m)
            assert f == (j >> 4) ^ ((t+1) % 2) and y == 2+(f ^ g)
            # At this stage the work charge is independent of the medium.
            tag = (i % 16, j % 16)
            assert local.setdefault(tag, (d, g, nw, cw)) == (d, g, nw, cw)
            assert place(d, kw, 0) == (g, nw, cw-m)
            # One full pair per G, whether shared or assigned to its place.
            assert ce >= 1 and cw >= int(kw > 0)
            assert base+m >= 1+int(kw > 0) and k <= 2*(1+int(kw > 0))
            total += ce+cw
            flat += base+b*d+f*g
            assert ce+cw == base+b*d+f*g+m
            assert 2*(ce+cw)-(2+b+d)-(2+f+g) == 2*(base+m)-x-y
            if ce+cw < 2+b+d:
                assert (b, d, f, g, ne, nw, ce, cw) == (1, 1, 0, 0, 0, 0, 2, 1)
                lost.add(t)
    assert lost == {t for t, m in enumerate(offsets) if m < 0}
    assert total == flat == 28992
    pair_refund(traces, offsets, place)
    count_interference(traces, *ring)


def count_interference(traces, add, mul, scale, zero, one, p):
    # First two actual layers, starting at 00000. A readable count is an
    # orthogonal tag. Sum signed paths ONLY within a tag, then square.
    a = (0, 1, 0, 0)
    powers = [one]
    for _ in range(16):
        powers.append(mul(a, powers[-1]))

    def pp(k):
        return powers[2*k]

    def pairs(k):
        return (k+1)//2

    def pool(e, w):
        return pairs(e+w)

    def split(e, w):
        return pairs(e)+pairs(w)

    histories = []
    for (i, j), (k, c, x, y) in traces[0].items():
        if i != 0:
            continue
        e, w = 1+(j >> 4), 1+int(bool(j & 8))
        assert 2*c-x-y == k == e+w
        for (v, z), (l, d, r, s) in traces[1].items():
            if j != v:
                continue
            assert (j ^ z) in (8, 24) and y == r
            assert 2*d-r-s == l == 1+((j ^ z) >> 4)
            sign = -1 if (j & 16 and not z & 16) else 1
            amp = scale(sign, powers[k+l])
            histories.append((z, e, w, e+l, amp))
    assert Counter(row[0] for row in histories) == {0: 2, 8: 2, 16: 2, 24: 2}
    assert {(e, w, pool(e,w), split(e,w)) for _, e, w, _, _ in histories} == {
        (1, 1, 1, 2), (1, 2, 2, 2), (2, 1, 2, 2), (2, 2, 2, 2)}

    def weights(tag):
        amps, out = {}, {}
        for z, e, w, end, amp in histories:
            key = z, tag(e, w, end)
            amps[key] = add(amps.get(key, zero), amp)
        for (z, _), amp in amps.items():
            out[z] = add(out.get(z, zero), mul(amp, amp))
        return out

    clean = weights(lambda e, w, end: ())
    assert clean == {0: pp(8), 8: pp(7), 16: scale(4, pp(5)), 24: scale(4, pp(4))}
    first = weights(lambda e, w, end: pool(e, w))
    assert first == {**clean, 8: add(pp(7), scale(2, pp(4))), 24: scale(2, pp(4))}
    assert add(*clean.values()) == add(*first.values()) == one
    assert weights(lambda e, w, end: split(e, w)) == clean
    for counter in (pool, split):
        last = weights(lambda e, w, end: counter(end, w))
        assert last == {**clean, 0: add(pp(8), scale(2, pp(5))), 8: first[8]}
        # Unnormalised path sum with a terminal tag. Compare ratios.
        assert add(*last.values()) == add(one, scale(2, pp(3)))
        for z in (0, 8):
            assert scale(4, last[z]) == mul(add(pp(3), scale(2, one)), last[z+16])
    # Provision a full pair per G in advance, even if only one slot is written.
    ticks = [1+int(len(layer) == 128) for layer in traces]
    assert ticks[:2] == [2, 1]
    for _, e, w, end, _ in histories:
        assert w+e <= 2*ticks[0] and w+end <= 2*sum(ticks[:2])
    assert weights(lambda e, w, end: (ticks[0], sum(ticks[:2]))) == clean


def terminal_price(traces, W, exact_gt, add, mul, scale, zero, one, a, p):
    # Coefficients indexed by final address and total length K. Each integer
    # counts signed paths BEFORE summing across different costs.
    from fractions import Fraction as Q
    from math import comb

    def frame(i):
        return 2+bin(i).count("1") % 2

    steps = len(traces)
    assert steps == 76
    ng = sum(1+int(len(layer) == 128) for layer in traces)
    assert ng == 108
    powers = [one]
    for _ in range(2*ng+4):
        powers.append(mul(a, powers[-1]))

    # Independent calculation of the medium column of G^76.
    x, y = one, zero
    for _ in traces:
        x, y = add(mul(a, x), scale(-1, mul(p, y))), add(mul(p, x), mul(a, y))
    ref = mul(x, x)
    assert add(ref, mul(y, y)) == one
    assert exact_gt(ref, Q(8700999, 10**7)) and exact_gt(scale(-1, ref), Q(-8701, 10000))

    table = [[] for _ in range(16)]
    for src in range(16):
        paths = [Counter() for _ in range(32)]
        paths[src][0] = 1
        for layer in traces:
            out = [Counter() for _ in range(32)]
            for (i, j), (k, c, left, right) in layer.items():
                assert k == 2*c-left-right
                flips = (i ^ j) & (31 if len(layer) == 128 else 16)
                sign = (-1)**bin(i & flips).count("1")
                for n, v in paths[i].items():
                    out[j][n+k] += sign*v
            paths = out
        for j, row in enumerate(paths):
            column = zero
            for k, v in row.items():
                if not v:
                    continue
                assert ng <= k <= 2*ng
                # S is the integer open-path cost with BOTH visits included.
                s, rem = divmod(k-frame(src)-frame(j), 2)
                assert rem == 0
                pool = (k-(frame(src)-2)+1)//2
                assert s == pool-frame(j)
                table[src].append((j, s, k, v))
                column = add(column, scale(v, powers[k]))
            assert column == mul((x, y)[j >> 4], W[j % 16][src])

    parity_on_subspace(table, powers, exact_gt, add, mul, scale, zero, one, a, p)
    def check(weights):
        total = add(*weights)
        assert exact_gt(total, 10**14)
        diff = add(weights[0], scale(-1, weights[1]))
        assert exact_gt(diff, 0)
        assert exact_gt(add(scale(2, total), scale(-10**15, diff)), 0)

    def read(inputs):
        # A superposition at entry. The tag covers only these 76 ticks.
        amounts = {}
        for src, degree in inputs:
            for j, s, k, v in table[src]:
                term = scale(v, powers[k+degree])
                amounts[j, s] = add(amounts.get((j, s), zero), term)
        for mode, label in enumerate((lambda s: 0, lambda s: s % 2, lambda s: s)):
            groups = {}
            for (j, s), value in amounts.items():
                key = j, label(s)
                groups[key] = add(groups.get(key, zero), value)
            weights = [zero, zero]
            for (j, _), value in groups.items():
                q = j >> 4
                weights[q] = add(weights[q], mul(value, value))
            if mode == 0:
                assert weights == [ref, mul(y, y)]
            else:
                check(weights)

    for i in range(16):
        read([(i, 0)])
    for i in range(4):
        read([(4*i+j, 2+bin(j).count("1")) for j in range(4)])

    # An independent medium-only receipt of the exact number of pairs.
    # Final parity fixes f from ceil((76+f)/2), with f medium flips.
    check([add(*(scale(comb(steps, f)**2, mul(powers[steps+f], powers[steps+f]))
                 for f in range(q, steps+1, 2))) for q in (0, 1)])


def parity_on_subspace(table, powers, exact_gt, add, mul, scale, zero, one, a, p):
    # Difference of the two parity sums, with each initial and final frame.
    V = [[zero]*16 for _ in range(32)]
    for i, paths in enumerate(table):
        for j, s, k, v in paths:
            V[j][i] = add(V[j][i], scale((-1)**s*v, powers[k]))
    A = B = one
    for _ in range(76):
        A = mul(A, add(a, p))
        B = mul(B, add(a, scale(-1, p)))
    for j in range(16):
        sign = (-1)**bin(j).count("1")
        for i in range(16):
            assert mul(add(A, B), V[j+16][i]) == scale(sign, mul(add(A, scale(-1, B)), V[j][i]))

    # Keep the complete 4-dimensional input with both work bits prepared.
    Y = [[add(*(mul(row[4*i+b], powers[2+bin(b).count("1")]) for b in range(4)))
          for i in range(4)] for row in V]
    def gram(i, j):
        return add(scale(-1000 if i == j else 0, one),
                   *(mul(row[i], row[j]) for row in Y))

    def det(mat):
        if not mat:
            return one
        return add(*(scale((-1)**j, mul(v, det([r[:j]+r[j+1:] for r in mat[1:]])))
                     for j, v in enumerate(mat[0])))

    for n in range(1, 5):
        minor = [[gram(i, j) for j in range(n)] for i in range(n)]
        assert exact_gt(det(minor), 0)


def pair_refund(traces, offsets, local_invoice):
    # Allocate a new block for each GG. Only slots 0..3 ever receive digits.
    # A fifth and sixth slot are optional and can be given back together.
    assert all((m == 1) == (offsets[(t+1) % 76] == -1) for t, m in enumerate(offsets))
    for t, m in enumerate(offsets):
        if m != 1:
            continue
        witnessed = False
        for (i, j), (k, _, x, _) in traces[t].items():
            b = (i >> 4) ^ (t % 2)
            d = (x-2) ^ b
            left = k-1-((i ^ j) >> 4)
            for (v, z), (l, _, _, _) in traces[t+1].items():
                if v != j:
                    continue
                right = l-1-((j ^ z) >> 4)
                g, _, c1 = local_invoice(d, left, 1)
                _, _, c2 = local_invoice(g, right, -1)
                code = {1: "0", 2: "10"}
                digits = code[left]+code[right]
                assert 2 <= len(digits) <= 4
                for n1, n2 in ((2, 0), (3, -1)):
                    work1, work2 = c1-n1, c2-n2
                    assert work1 >= 0 and work2 >= 1
                    assert work1+work2 == c1+c2-2
                    if n2 == 0:
                        assert min(work1, work2) >= 1
                    free = 2*n1-left
                    assert right <= free+2*n2
                    assert n2 >= 0 or free >= right+2
                    tape = digits + "."*(2*n1-len(digits))
                    assert tape[4:] == "."*(-2*n2)
                    assert tape[:2*(n1+n2)] == digits.ljust(4, ".")
                    if d == 0 and left == right == 2:
                        assert (c1, c2) == (3, 1)
                        assert n2 == work1-1
                        witnessed = True
        assert witnessed


def four_bills(traces, offsets):
    # Compare at fixed input, indexing by both individual remainders.
    def cross(table):
        assert len(table) == 4
        return table[0, 0]+table[1, 1]-table[0, 1]-table[1, 0]

    for t, layer in enumerate(traces):
        if len(layer) != 128:
            continue
        for i in range(32):
            b = (i >> 4) ^ (t % 2)
            for split in (0, 1):
                for m in {0, offsets[t]}:
                    charge, raw, normal = {}, {}, {}
                    for (v, j), (k, c, x, y) in layer.items():
                        if v != i:
                            continue
                        d = (x-2) ^ b
                        f = (j >> 4) ^ ((t+1) % 2)
                        g = (y-2) ^ f
                        left, right = x+2*split*b*d, y+2*split*f*g
                        bill = c+split*(b*d+f*g)+m
                        charge[f, g] = bill
                        raw[f, g] = bill-left-right
                        normal[f, g] = 2*bill-left-right
                        assert normal[f, g] == k+2*m
                    paid_sites(b, d, m, split, charge)
                    assert cross(charge) == split-1
                    assert cross(raw) == 1-split
                    assert cross(normal) == 0
                    if t == i == m == 0:
                        assert charge == {(0, 0): 4, (0, 1): 4, (1, 0): 4, (1, 1): 3+split}
    assert len(traces[0]) == 128


def paid_sites(b, d, m, split, charge):
    # Reconstruct unnormalized bills from occurrences, without querying a price.
    # A position may be empty (0). The first entry includes all fixed costs.
    parts = {}
    for f, g in charge:
        local = (b*f, d*g)
        if split:
            parts[f, g] = (4+m, *local)
        else:
            parts[f, g] = (3+m-b*d, *local, 1-f*g)
        assert min(parts[f, g]) >= 0 and sum(parts[f, g]) == charge[f, g]
        if b == d == m == split == 0:
            # At the initial input f=g=1 means no old bit changed.
            old = (0, 0)
            new = (1-f, 1-g)
            assert charge[f, g] == 3+int(new != old)

    a, r, s, z = (parts[t] for t in ((0, 0), (0, 1), (1, 0), (1, 1)))
    shared = [(u, v, w, x) for u, v, w, x in zip(a, r, s, z)
              if not ((u == v and w == x) or (u == w and v == x))]
    assert shared == ([] if split else [(1, 1, 1, 0)])


def compare_pairings(layer, add, mul, scale, zero, one, p):
    # Two copies of the first column as a probability calculation only.
    # No extra readout is inserted into the coherent word.
    from fractions import Fraction as Q
    from pathlib import Path
    from runpy import run_path
    owner = run_path(str(Path(__file__).resolve().parents[2] / "04_CERTIFICATES" /
                         "vp_preparation_factorization_and_finite_cost.py"))
    powers = [one]
    for _ in range(6):
        powers.append(mul(powers[-1], p))
    law, pooled, separate = {}, {}, {}
    for (i, j), (k, c, x, y) in layer.items():
        if i:
            continue
        f = 1-(j >> 4)
        g = (y-2) ^ f
        assert x == 2
        law[f, g] = powers[k]
        pooled[f, g], separate[f, g] = c, c+f*g
    assert add(*law.values()) == one
    masses, totals = {}, [set(), set()]
    for (f, g), (u, v) in product(law, repeat=2):
        if f == u or g == v:
            continue
        masses[f, g] = mul(law[f, g], law[u, v])
        totals[f != g].add(tuple(bill[f, g]+bill[u, v] for bill in (pooled, separate)))
    assert len(masses) == 4 and set(masses.values()) == {powers[6]}
    assert add(*masses.values()) == scale(4, powers[6]) != zero
    assert totals == [{(7, 8)}, {(8, 8)}]
    # Given both local inventories {0,1}, the first record is uniform.
    # Fixing the matching leaves either diagonal or off-diagonal records.
    h = Q(1, 2)
    for r in (0, Q(1, 4), h):
        table = [[r, h-r], [h-r, r]]
        owner["four_record_check"](table)
        rows, cols, _, _, _, defect = owner["ingredients"](table)
        assert rows == cols == [h, h] and defect == 4*(r-Q(1, 4))**2
        for bill in (pooled, separate):
            mean = sum(table[f][g]*bill[f, g] for f, g in law)
            assert mean == (4-r if bill is pooled else 4)


def next_zero(traces, offsets, add, mul, scale, zero, one, p):
    glued_start(traces[0], traces[1])
    a, powers = (0, 1, 0, 0), [one]
    for _ in range(12):
        powers.append(mul(a, powers[-1]))
    return_paths(traces, add, mul, scale, zero, one, p)
    local_fractions(traces, add, mul, scale, one, p)
    def active(x, y, r):
        # First cut: f=0 is physical bit 1. Raw ratio p^r, clear denominators.
        u = powers[x+2*max(0, -r)]
        v = powers[y+2*max(0, r)]
        amp = add(scale(-1, mul(p, u)), mul(a, v))
        return mul(amp, amp), add(mul(u, u), mul(v, v))

    for t, layer in enumerate(traces):
        if len(layer) != 128:
            continue
        s = (t+1) % len(traces)
        def edge(h, i, j, data, split):
            k, cost, x, y = data
            b, f = (i >> 4) ^ (h % 2), (j >> 4) ^ ((h+1) % 2)
            d, g = (x-2) ^ b, (y-2) ^ f
            left, right = x+2*split*b*d, y+2*split*f*g
            gross = cost+split*(b*d+f*g)+offsets[h]
            flips = (i ^ j) & (31 if len(traces[h]) == 128 else 16)
            sign = (-1)**bin(i & flips).count("1")
            assert 2*gross-left-right == k+2*offsets[h]
            return f, g, left, right, gross, sign

        for split in (0, 1):
            forward = [dict() for _ in range(32)]
            for (j, z), data in traces[s].items():
                if z < 16:
                    _, _, left, right, bill, sign = edge(s, j, z, data, split)
                    forward[j][z] = (left, bill-right, sign)
            inputs = [dict() for _ in range(32)]
            for (i, j), data in layer.items():
                f, g, left, right, bill, sign = edge(t, i, j, data, split)
                inputs[i][f, g] = (j, right, bill-left-right, sign)
            for i, table in enumerate(inputs):
                null, prefix, signs = [], [], []
                for g in (0, 1):
                    j, x, r, e = table[0, g]
                    v, y, u, h = table[1, g]
                    assert j ^ v == 16 and forward[j].keys() == forward[v].keys()
                    exponents = set()
                    for z, (info, first, sig) in forward[j].items():
                        other, last, sig2 = forward[v][z]
                        assert (info, other, sig2) == (x, y, -sig)
                        exponents.add(first-last)
                    assert len(exponents) == 1
                    null.append(exponents.pop())
                    prefix.append(u-r)
                    signs.append(e*h)
                    if t == i == 0:
                        assert signs[-1] == 1 and prefix[-1] == null[-1]-1
                        assert null[-1] == (1-split)*g
                        for exp in (0, prefix[-1]):
                            hit, total = active(x, y, exp)
                            assert total != zero
                            assert hit == (zero if exp == null[-1] else mul(powers[12], total))
                assert null[1]-null[0] == prefix[1]-prefix[0] == 1-split
                assert signs[0] == signs[1]


def glued_start(first, second):
    # Order by intermediate f,g. Join on the very same address, take
    # the active medium output and retain the deterministic work bit.
    rows = []
    for j in (24, 16, 8, 0):
        k, a, left, cut = first[0, j]
        z = (j ^ 8) & 15
        l, b, same, right = second[j, z]
        assert cut == same and 2*(a+b-left-cut-right) == k+l-left-right
        rows.append((a, b, cut, right, a+b-left-cut-right))
    a, b, cut, right, raw = zip(*rows)
    assert a == (4, 4, 4, 3) and b == (3, 4, 3, 3)
    assert cut == (2, 3, 3, 2) and right == (2, 3, 2, 3)
    assert raw == (1, 0, 0, -1) and raw[2]-raw[0] == raw[3]-raw[1]


def source_increments(owner, coef, ring):  # Read only the original paid_step checks.
    import math
    import sys
    layers = []
    def collect(frame, event, arg):
        if event != "call" or frame.f_code is not owner["close"].__code__:
            return
        if frame.f_locals["msg"] != "recover all normalized commands":
            return
        data = frame.f_back.f_locals
        assert data["paid_step"] is frame.f_locals["x"]
        layer = {}
        for j, i, k, c in zip(data["rows"], data["cols"], data["k"], data["c"]):
            x, y = int(data["colour"][i])+2, int(data["next_colour"][j])+2
            mask = 31 if len(data["rows"]) == 128 else 16
            sign = (-1)**bin(int(i & (i ^ j) & mask)).count("1")
            raw = sign*owner["p"]**(int(c)-x-y)
            assert math.isclose(data["A"][j, i], raw, rel_tol=1e-13)
            layer[int(i), int(j)] = (int(k), int(c), x, y)
        layers.append(layer)

    previous = sys.getprofile()
    try:
        sys.setprofile(collect)
        owner["literal_clock"](coef)
    finally:
        sys.setprofile(previous)
    alternating_price(layers, coef)
    add, mul, scale, zero, one, _, p = ring
    for u, trial in enumerate((layers[:36], layers[36:]),1):
        assert sum(len(t) for t in trial) == 3072
        assert sum(bill for t in trial for _, bill, _, _ in t.values()) == 11136
        four_bills(trial, [0]*36)
        next_zero(trial, [0]*36, add, mul, scale, zero, one, p)
        later_actual(trial, *ring)
        same_letter(trial, u, *ring)
    print("Both #334 clocks: joint alarm zero or at least p^14; first bills 4,4,4,3; unnormalized joined scores 1,0,0,-1")


def return_paths(traces, add, mul, scale, zero, one, p):
    five_returns(traces, add, mul, scale, zero, one, p)
    first, second = traces[:2]
    a = (0, 1, 0, 0)
    power = [one]
    for _ in range(14):
        power.append(mul(a, power[-1]))
    assert power[2] == p and add(power[12], scale(4, power[6])) == one
    choices = {(2, 3, 3), (2, 2, 5), (3, 2, 2), (3, 1, 4), (5, 0, 6)}
    for u, v, w in choices:
        assert scale(2, p) == add(scale(2, power[2*u]), power[2*v], power[2*w])
    assert [(x, y) for x, y in product(choices, repeat=2)
            if sum(u+4-v-w for u, v, w in (x, y)) == 0] == [((2, 3, 3),)*2]

    def paths(i, mid, out, change):
        # Sum only AFTER the two invoices have been joined through j.
        signs, terms, exps = [], [], []
        for j in (mid, mid+16):
            k, c, left, cut = first[i, j]
            l, b, same, right = second[j, out]
            fee = 1+(j >> 4) if change and out < 16 and not mid & 8 else 0
            h = 2*(c+b+fee-left-cut-right)+left+right
            assert cut == same and h == k+l+2*fee and c > 0 and b+fee > 0
            sign = (-1)**(bin(i & (i ^ j)).count("1")+int(bool(j & 16) and out < 16))
            signs.append(sign)
            terms.append(scale(sign, power[h]))
            exps.append(h)
        assert (signs[0] == signs[1]) == bool((i ^ out) & 16)
        return add(*terms), exps

    for work in range(16):
        for mid in (work, work ^ 8):
            defect = 0
            for start in (0, 16):
                i, out = work+start, (mid ^ 8)+start
                diag, d = paths(i, mid, out, False)
                cross, c = paths(i, mid, out ^ 16, False)
                base = d[start >> 4]
                u, v, w = sum(d)-2*base+2, min(c)-base+5, max(c)-base+5
                assert (u, v, w) == (4, 6, 6)  # twice the exponents
                defect += sum(d)-sum(c)
                mass = add(mul(diag, diag), mul(cross, cross))
                assert mass != zero and mul(diag, diag) == mul(power[12], mass)
                alt, e = paths(i, mid, out, True)
                other, _ = paths(i, mid, out ^ 16, True)
                assert alt == diag
                if start == 0:
                    assert other == cross and e[1]-e[0] == (2 if mid & 8 else 4)
                else:
                    assert scale(1 if mid & 8 else 2, other) == cross
            assert defect == 0


def local_fractions(traces, add, mul, scale, one, p):
    powers = [one]
    for _ in range(5):
        powers.append(mul(powers[-1], p))
    shifted_clock(traces, add, mul, scale, one, p)
    def balanced(w):
        a, b, c, d = w
        return mul(p, add(a, b)) == add(c, d) and mul(p, add(a, c)) == add(b, d)

    # A tied cross term passes both fractions once the one-bit parity is dropped.
    assert balanced((one, one, one, powers[3]))
    assert powers[3] != one
    first, second = traces[:2]
    shifts = [1, -1, 0, 0]
    mid = (0, 8, 16, 24)
    gauge = dict(zip(mid, shifts))
    assert sum(gauge.get(j, 0) for i, j in first) == sum(gauge.get(j, 0) for j, k in second) == 0
    assert all(c+gauge.get(j, 0) > 0 for (i, j), (_, c, _, _) in first.items())
    assert all(c-gauge.get(j, 0) > 0 for (j, k), (_, c, _, _) in second.items())
    changed = [first[0, j][0]+2*gauge[j] for j in mid]
    assert changed[0]+changed[3]-changed[1]-changed[2] == 4
    assert not balanced([powers[k] for k in changed])
    for i in range(32):
        cuts = [i, i ^ 8, i ^ 16, i ^ 24]
        start, end = [], []
        for j in cuts:
            k, c, x, y = first[i, j]
            outputs = (j ^ 8, j ^ 24)
            pair = []
            for h in outputs:
                l, b, same, z = second[j, h]
                d = gauge.get(j, 0)
                assert y == same and 2*((c+d)+(b-d)-y)-x-z == k+l
                pair.append(powers[l])
            assert mul(p, pair[0]) == pair[1]
            start.append(powers[k])
            end.append(mul(powers[k], add(*pair)))
        assert start == end == [powers[k] for k in (2, 3, 3, 4)]
        assert balanced(start) and balanced(end)
        for j in cuts[:2]:
            # HH, FF, HF and FH are in the medium, at a fixed work outcome.
            h = j ^ 8
            paths = [first[i, m][0]+second[m, n][0]
                     for m, n in ((j, h), (j ^ 16, h), (j, h ^ 16), (j ^ 16, h ^ 16))]
            assert [x-paths[0] for x in paths] == [0, 2, 1, 1]


def shifted_clock(traces, add, mul, scale, one, p):
    # A charge on the medium alone. G occupies that same site at every tick.
    length = len(traces)
    bills = [0, 0]
    counts = [0, 0]
    cols = 32*length
    total = [scale(0, one)]*2
    powers = [add(one, p), one]
    for _ in range(6):
        powers.append(mul(p, powers[-1]))
    assert length % 2 == 0
    for t, layer in enumerate(traces):
        m = (-1)**t
        masses = [scale(0, one)]*32
        degree = Counter()
        for (i, j), (k, c, x, y) in layer.items():
            r = (i >> 4) ^ (t % 2)
            h = 1+((i ^ j) >> 4)
            s = (r+h) % 2
            n = (h+s-r)//2
            H = 1+r+m
            assert n >= 0 and r+2*n == h+s and H >= 0 and n+H >= 1
            assert 2*(n+H)-(1+r)-(1+s) == h+2*m
            assert 3 <= c <= 5 and c+m >= 1 and 2*(c+m)-x-y == k+2*m
            masses[i] = add(masses[i], powers[k+2*m+1])
            degree[i] += 1
            bills[0] += c
            bills[1] += c+m
        assert all(degree[i] in (2, 4) for i in range(32))
        assert all(v == (powers[3] if m > 0 else add(scale(2, one), p)) for v in masses)
        counts[t % 2] += len(layer)
        total[t % 2] = add(total[t % 2], *masses)
        # All paths, including the pair across the seam.
        assert m + (-1)**((t+1) % length) == 0
    assert add(*total) == scale(3*cols//2, one)
    assert total[0] == mul(powers[5], total[1]) and total[0] != total[1]
    if length == 36:
        assert bills == [11136, 11136] and counts == [1536, 1536]
    else:
        assert length == 76 and bills == [25536, 25664] and counts == [3520, 3392]
    scene_fractions(total, cols, add, mul, scale, one, p)
    assert traces[2] == traces[3]


def alternating_price(layers, original):
    # Diagonalize the shift by two stages. Compare full traces by winding
    # number so the tiny difference of two jobs is never formed as A - A.
    import math
    import numpy as np
    p = (math.sqrt(5.)-1)/2
    beta, z, L = 2*p*p, 2.**-20, 36
    assert len(layers) == 2*L
    size = 32
    columns = []
    for trial in (layers[:L], layers[L:]):
        Y = np.eye(size)
        for layer in trial:
            U = np.zeros_like(Y)
            mask = 31 if len(layer) == 128 else 16
            for (i, j), (k, c, x, y) in layer.items():
                sign = (-1)**bin(i & (i ^ j) & mask).count("1")
                U[j, i] = sign*p**((2*c-x-y)/2)
            Y = np.einsum("ij,jk->ik", U, Y)
        np.testing.assert_allclose(np.einsum("ki,kj->ij", Y, Y), np.eye(size), atol=1.e-13, rtol=0)
        columns.append(Y)
    reversed_block_price(layers, original, columns)
    def spectrum(shift):
        # Coefficients of f(2+shift-r), with the full 33 spatial modes.
        m = np.array([9., 11., 13.])
        c = 1/(35-m)
        x = np.sqrt(m*c)
        B = np.outer(x, x)-np.diag(x*x)
        N = 72
        val = np.zeros((N+1, 3, 3))
        val[0] = np.eye(3)
        total = val.copy()
        for j in range(1, 2*N+1):
            nxt = np.einsum("ij,bjk->bik", B-shift*np.diag(c), val)
            nxt[1:] += c[None, :, None]*val[:-1]
            val = (beta/j)*nxt
            total += val
        coeff = math.exp(-beta)*np.trace(total, axis1=1, axis2=2)
        rest = (m-1)*np.exp(-beta*(1+shift*c))
        for n in range(N+1):
            coeff[n] += rest.sum()
            rest *= beta*c/(n+1)
        assert min(coeff) > 0
        # (d + z + z^-1)^n. Average the two eigenvalues of each cell.
        d = 2 if shift == 0 else 17/4
        v = np.zeros(N+1)
        v[N//2] = 1
        out = np.zeros_like(v)
        for q in coeff[::2]:
            out += q*v
            v = d*v+np.roll(v, 1)+np.roll(v, -1)
        return out[N//2:]

    base, alt = spectrum(0), spectrum(0.5)
    np.testing.assert_allclose(base[:19], original[:37:2], atol=0, rtol=5.e-13)
    def values(coeff, change):
        b = z*p*p
        if change:
            fb = -16*L/2*math.log1p(-3*b+b*b)
        else:
            fb = -16*L*math.log1p(-b)
        Z = (359+2*coeff[0])*L*size
        diff = 0.
        for n in (1, 2):
            x, y = [(np.trace(M) if n == 1 else np.einsum('ij,ji', M, M)) for M in columns]
            v = 4*L*coeff[n*L//2]
            diff += v*(y-x)
            Z += v*x
        return math.log(Z)/beta, fb, math.log1p(diff/Z)/beta
    h, j, v = values(base, False)
    H, J, V = values(alt, True)
    assert 0.00155 < h-H < 0.00156 and -0.000105 < j-J < -0.000104
    assert 0.00145 < h-H+j-J < 0.00146
    assert 7.615e-97 < v < 7.616e-97 and 7.493e-97 < V < 7.494e-97
    assert 0.98404 < V/v < 0.98406
    print("36 clock, standard minus alternating, heat and feedback:", h-H, j-J)
    print("Two settings, original vs alternating:", v, V, V/v)


def scene_fractions(total, cols, add, mul, scale, one, p):
    from fractions import Fraction as Q
    part = [b for b, n in enumerate((9, 11, 13)) for _ in range(n)]
    degree = [sum(x != y for y in part) for x in part]
    assert sum(degree) == 2*359
    c = [Q(1, d+2) for d in degree]
    C = sum(c)
    spatial = sum(d*k for d, k in zip(degree, c))
    assert C == Q(4789, 3432) and spatial == 33-2*C

    # Reuse the raw column sums of the two old phase classes. No unitary
    # simplification of d*d is made. All entries lie in Q[p].
    even, odd = (scale(Q(2, cols), v) for v in total)
    zero = scale(0, one)
    def sub(x, y):
        return add(x, scale(-1, y))

    def check(x, y, equal):
        tab = [[add(one, scale(k, sub(g, one))) for g in (x, y)] for k in c]
        rows = [add(*r) for r in tab]
        sums = [add(*r) for r in zip(*tab)]
        Z = add(*rows)
        time = scale(C, add(one, one, x, y))
        assert Z == add(scale(2*spatial, one), time)
        det = sub(mul(tab[0][0], tab[-1][1]), mul(tab[0][1], tab[-1][0]))
        assert det == scale(c[0]-c[-1], sub(x, y))
        # Book 00 defect, numerator with common denominator Z^4.
        joint, mixed, K, defect = zero, zero, zero, zero
        for r, row in zip(rows, tab):
            for s, z in zip(sums, row):
                b, w = mul(r, s), mul(Z, z)
                joint = add(joint, mul(w, w))
                mixed = add(mixed, mul(w, b))
                K = add(K, mul(b, b))
                defect = add(defect, mul(sub(w, b), sub(w, b)))
        assert defect == add(joint, scale(-2, mixed), K)
        assert (defect == zero) == (det == zero) == equal
        return time, Z

    time, Z = check(one, one, True)
    assert time == scale(Q(4789, 56628), Z)
    time, Z = check(even, odd, False)
    assert time == scale(Q(23945, 231301), Z)
    assert Q(23945, 231301) > Q(4789, 56628)
    time, Z = check(mul(p, p), mul(p, p), True)
    assert time != scale(Q(4789, 56628), Z)
    # A one-unit offset displacement with non-increased gross cost
    # is separated from the baseline by the integer bound in §76.
    rise = C*spatial/(10*cols*33*(33+C/(10*cols)))
    assert rise > (Q(336, 10**8) if cols == 1152 else Q(159, 10**8))


def five_returns(traces, add, mul, scale, zero, one, p):
    one_comparison(traces, add, mul, scale, zero, one, p)
    # No intermediate measurement. Read the known suffix on fresh runs.
    from itertools import combinations, permutations

    def det(rows):
        terms = []
        for s in permutations(range(4)):
            value = one
            for row, i in zip(rows, s):
                value = mul(value, row[i])
            neg = sum(i > j for i, j in combinations(s, 2))
            terms.append(scale((-1)**neg, value))
        return add(*terms)

    cuts = (3, 23, 26, 32) if len(traces) == 36 else (3, 55, 58, 61)
    assert all(i % 8 == j % 8 for layer in traces[:2] for i, j in layer)
    a = (0, 1, 0, 0)
    powers = [one, a, p, mul(p, a), mul(p, p)]
    starts = []
    state = [one]+[zero]*31
    for lap in range(5):
        starts.append(state)
        parent = list(range(32))
        def root(i):
            while parent[i] != i:
                i = parent[i]
            return i

        probes = set()
        for t, layer in enumerate(traces, 1):
            rows = [[] for _ in range(32)]
            mask = 31 if len(layer) == 128 else 16
            for (i, j), (k, c, x, y) in layer.items():
                if state[i] == zero:
                    continue
                assert 2*c-x-y == k
                sign = (-1)**bin(i & (i ^ j) & mask).count("1")
                rows[j].append((i, scale(sign, mul(powers[k], state[i]))))
            state = [add(*(b for _, b in row)) if row else zero for row in rows]
            if t == 1 and lap == 3:
                assert zero not in state
            if t == 2:
                live = [j for j, b in enumerate(state) if b != zero]
                labels = list(range(32))
            if t <= 2 or t > cuts[-1]:
                continue

            # A label is the unknown sign relative to the target at cut 2.
            # Merge only if equality of a measured squared modulus forces it.
            after = [None]*32
            for j, row in enumerate(rows):
                sums = {}
                for i, x in row:
                    r = root(labels[i])
                    sums[r] = add(sums.get(r, zero), x)
                groups = [r for r in sums if sums[r] != zero]
                if not groups:
                    assert state[j] == zero
                    continue
                if len(groups) > 1:
                    assert t in cuts
                    probes.add((t, j))
                    for n in range(1, len(groups)):
                        for subset in combinations(groups, n):
                            assert add(*(sums[r] for r in subset)) != zero
                    for r in groups[1:]:
                        parent[r] = groups[0]
                after[j] = groups[0]
            labels = after
        assert len({root(i) for i in live}) == 1
        assert 1 <= len(probes) <= 15
    # Four independent directions and a fifth with no zero coordinates in
    # that basis fix the common factor. For every other block four suffice.
    assert all(det([v[::8] for v in group]) != zero for group in combinations(starts, 4))
    for block in range(1, 8):
        assert det([v[block::8] for v in starts[1:]]) != zero


def one_comparison(traces, add, mul, scale, zero, one, p):
    reached_comparison(traces, add, mul, scale, zero, one, p)
    from fractions import Fraction as Q
    powers = {-1: add(one, p), 0: one}
    for k in range(1, 8):
        powers[k] = mul(powers[k-1], p)
    assert add(powers[-1], powers[2]) == scale(2, one)  # parity is essential
    # Reference events on the old source; no price from a transported edge.
    def exponent(word):
        return word.count("A")+2*word.count("B")
    words = (("AA", "AB", "BA", "BB"), ("A", "B"))
    for candidates in words:
        events = [s+"A"*(4-exponent(s)) for s in candidates]
        assert all(exponent(s) == 4 for s in events)
        assert len(set(events)) == len(events)
        assert not any(x != y and x.startswith(y) for x in events for y in events)
    assert exponent("AB") == exponent("BA") == 3
    assert sum(map(len, words)) == 6
    gauges = {0: 1, 8: -1}
    for mode in ("same", "swap", "alternate", "middle", "extra"):
        mass = Counter()
        gross = 0
        for t, layer in enumerate(traces[:2]):
            for (i, j), (_, c, left, right) in layer.items():
                k = 1+((i ^ j) >> 4)
                if t == 0:
                    k += 1+int(bool((i ^ j) & 8))
                word = "B" if (i ^ j) & 16 else "A"
                if t == 0:
                    word += "B" if (i ^ j) & 8 else "A"
                assert word in words[t] and exponent(word) == k == 2*c-left-right
                m = {"same": 0, "swap": 3-k if t == 0 else 0,
                     "alternate": 1-2*t, "extra": 1,
                     "middle": gauges.get(j, 0) if not t else -gauges.get(i, 0)}[mode]
                assert c+m > 0
                gross += m
                mass[k, 2*(c+m)-left-right] += 1
        assert sum(mass.values()) == 192
        groups = [add(*(scale(n, powers[h]) for (l, h), n in mass.items() if l == k))
                  for k in range(1, 5)]
        observed = add(*(mul(powers[4-k], x) for k, x in enumerate(groups, 1)))
        target = scale(192, powers[4])
        assert (observed == target) == (mode == "same")
        if mode == "swap":
            assert gross == 0 and add(*groups) == scale(64, one)
            assert observed == scale(224, powers[4])
        if mode == "alternate":
            assert observed == add(target, scale(64, powers[6]))
        if mode == "middle":
            assert gross == 0 and observed == add(target, scale(6, powers[4]))
        if mode == "extra":
            assert mul(powers[2], target) == observed
        # Grouping ratios use a single reference; a common attenuation cancels.
        assert scale(Q(1, 7), observed) == add(*(
            mul(powers[4-k], scale(Q(1, 7), x)) for k, x in enumerate(groups, 1)))


def reached_comparison(traces, add, mul, scale, zero, one, p):
    from fractions import Fraction as Q
    powers = {-1: add(one, p), 0: one}
    for k in range(1, 7):
        powers[k] = mul(powers[k-1], p)
    mid = [j for i, j in traces[0] if i == 0]
    assert set(mid) == {0, 8, 16, 24}
    inputs = [(0, 0)]+[(1, j) for j in sorted(mid)]
    for mode in ("same", "alternate", "middle", "uniform", "shared", "outside"):
        score = zero
        changed = {(t, i, j) for t, layer in enumerate(traces[:2]) for i, j in layer
                   if mode == "outside" and t == 0 and i == 1}
        for idx, (t, i) in enumerate(inputs, 1):
            # Different positive preparation and detection weights on the five inputs.
            prior = Q(idx, 31+idx)
            ref = mul(scale(prior, one), powers[2 if mode == "shared" else 0])
            subtotal = zero
            count = 0
            for (src, j), (_, c, left, right) in traces[t].items():
                if src != i:
                    continue
                h = 1+((i ^ j) >> 4)+(1+int(bool((i ^ j) & 8)) if t == 0 else 0)
                fee = {"same": 0, "alternate": 1-2*t, "uniform": 1, "shared": 1,
                       "middle": (1-2*t)*int((j if t == 0 else i) == 8),
                       "outside": int((t, i, j) in changed)}[mode]
                raw = scale(prior, powers[2*(c+fee)-left-right])
                subtotal = add(subtotal, mul(powers[4-h], raw))
                count += 1
            assert count == (4 if t == 0 else 2)
            # p^(-2) = 2+p. Divide by the actual reference of this input.
            inv = add(scale(2, one), p) if mode == "shared" else one
            local = mul(subtotal, scale(1/prior, inv))
            assert mul(ref, local) == subtotal
            score = add(score, local)
        target = scale(12, powers[4])
        assert (score == target) == (mode in ("same", "shared", "outside"))
        if mode == "alternate":
            assert score == add(target, scale(4, powers[2]))
        if mode == "outside":
            assert len(changed) == 4 and all((t, i) not in inputs for t, i, _ in changed)
    assert add(powers[2], add(scale(2, one), p)) == scale(3, one)
    paid_orientations(traces, add, mul, scale, zero, one, p)


def paid_orientations(traces, add, mul, scale, zero, one, p):
    # §81. four_powers bounds the exponents without bounding the prices.
    # A column lists (hold, work only, medium only, both) in XOR order.
    patterns = ((2, 3, 3, 4), (4, 3, 3, 2), (4, 1, 5, 4), (4, 5, 1, 4))
    a = (0, 1, 0, 0)
    powers = [one]
    for _ in range(12):
        powers.append(mul(powers[-1], a))
    assert powers[2] == p
    def signed(i, j, h):
        return scale((-1)**bin(i & (i ^ j)).count("1"), powers[h])

    def gram(A, i, j, rows=BITS):
        return add(*(mul(A[r][i], A[r][j]) for r in rows))

    solutions = {}
    for choices in product(BITS, repeat=4):
        A = [[signed(i, r, patterns[choices[i]][i ^ r]) for i in BITS] for r in BITS]
        if all(gram(A, i, j) == (one if i == j else zero)
               for i in BITS for j in range(i+1)):
            solutions[choices] = A
    assert set(solutions) == {(0,)*4, (1,)*4}

    # The odd entry of the two-term split is fixed by the medium bit.
    B = [[zero if ((r ^ i) & 1) == 0 else signed(i >> 1, r >> 1, 1+((r ^ i) >> 1))
          for i in BITS] for r in BITS]
    for rev in (0, 1):
        A = solutions[(rev,)*4]
        pair = [[add(*(mul(B[r][k], A[k][i]) for k in BITS)) for i in BITS] for r in BITS]
        for i, j in product(BITS, repeat=2):
            assert gram(B, i, j) == (one if i == j else zero)
            if (i ^ j) < 2:
                rows = [r for r in BITS if (i ^ r) < 2]
                assert gram(A, i, j, rows) == (powers[2+2*rev] if i == j else zero)
                assert gram(pair, i, j, rows) == (powers[12] if i == j and not rev else zero)

    first, second = traces[:2]
    assert len(first) == 128 and len(second) == 64
    for i in range(32):
        for delta in BITS:
            j = i ^ (8*delta)
            k, c, x, y = first[i, j]
            assert k == 2*c-x-y == patterns[0][delta]
            # The two orientations are legal integral bills even at the same endpoints.
            assert 3 <= c+3-k <= 5 and 2*(c+3-k)-x-y == patterns[1][delta]
        for d in (0, 1):
            k, c, x, y = second[i, i ^ 8 ^ (16*d)]
            assert k == 2*c-x-y == 1+d
    # One reversed block out of eight. The original preparation is in block 0.
    defect = [(i, j, 3-k) for (i, j), (k, _, _, _) in first.items() if i % 8 == 1]
    assert all(i % 8 == j % 8 == 1 for i, j, _ in defect)
    assert sum(m for _, _, m in defect) == 0
    assert add(*(add(powers[8+4*m], scale(-1, powers[8])) for _, _, m in defect)) == scale(4, powers[8])
    # §82. The same completed cylinder and a fresh completion have identical
    # marginals. Condition also on the old flag to see the difference.
    from fractions import Fraction as Q
    false_yes = total = zero
    for n in (1, 2):
        for prefix in product((1, 2), repeat=n):
            k = sum(prefix)
            q = powers[2*(4-k)]
            prior = scale(Q(1, 2), powers[2*k])
            tail = [word for word in product((1, 2), repeat=4-k)]
            weights = [powers[2*sum(word)] for word in tail]
            assert add(*weights) == one and weights[0] == q
            total = add(total, mul(prior, q))
            false_yes = add(false_yes, mul(prior, mul(add(one, scale(-1, q)), q)))
    assert total == scale(3, powers[8]) and false_yes != zero
    # The original first command also sends a positive old A mass to Q.
    assert mul(p, add(one, scale(-1, p))) == powers[6] != zero
    one_late_bit(traces, add, mul, scale, zero, one, powers)
    exact_alphabet(add, mul, scale, zero, one, a, p, solutions, B)
    scene_old_bits(traces, add, mul, scale, zero, one, a, p)
    retained_book_event(traces, add, mul, scale, zero, one, p, solutions)


def one_late_bit(traces, add, mul, scale, zero, one, powers):
    # §83. No split, restart or projection at the seam. Exact in Z[sqrt(p)].
    from fractions import Fraction as Q

    def above(x, y):
        c, u, t, v = add(x, scale(-1, y))
        assert u == v == 0
        if not t:
            return c > 0
        cut = -Q(c)/t
        below_p = cut < 0 or cut*cut+cut < 1
        return below_p if t > 0 else not below_p

    def step(v, t, swapped):
        out = [zero]*32
        layer = traces[t]
        mask = 31 if len(layer) == 128 else 16
        for (i, j), (k, c, left, right) in layer.items():
            sign = (-1)**bin(i & (i ^ j) & mask).count("1")
            bill = c+(3-k if t == 0 and swapped else 0)
            h = 2*bill-left-right
            assert 1 <= h <= 4
            out[j] = add(out[j], scale(sign, mul(powers[h], v[i])))
        return out

    L = len(traces)
    assert L in (36, 76)
    threshold = mul(powers[12], powers[2])
    stop = 16 if L == 36 else 0
    factor = 1 if L == 36 else 2
    margin = scale(Q(1, 1250 if L == 36 else 4000), one)
    for started_reversed in (False, True):
        # Only block 000 can affect the first lap.
        v = [one]+[zero]*31
        for t in range(L):
            v = step(v, t, started_reversed)
        assert add(*(mul(a, a) for a in v)) == one
        assert all(any(a != zero for a in v[s:16:8]) for s in range(8))
        # The last two ticks preserve s. Mixed choices select one of the
        # two final columns below separately in each of the eight blocks.
        def parts(swapped):
            y = step(step(v, 0, swapped), 1, False)
            return [scale(factor, add(*(mul(a, a) for a in y[stop+s:stop+16:8])))
                    for s in range(8)]
        plain, other = parts(False), parts(True)
        assert all(above(y, x) for x, y in zip(plain, other))
        score = add(*plain)
        if started_reversed:
            assert above(score, add(threshold, margin))
        else:
            assert above(threshold, add(score, margin))
            for x, y in zip(plain[1:], other[1:]):
                changed = add(score, y, scale(-1, x))
                assert above(changed, add(threshold, margin))
        if L == 36:
            # The four columns of the altered block give an exact enclosure
            # of the trace change; all other columns cancel in the difference.
            diag = []
            for i in range(1, 32, 8):
                x = [one if j == i else zero for j in range(32)]
                for t in range(L):
                    x = step(x, t, started_reversed)
                diag.append(x[i])
            if not started_reversed:
                base = add(*diag)
            else:
                delta = add(*diag, scale(-1, base))
                assert any(above(delta, scale(Q(n, 1000), one)) and
                           above(scale(Q(n+1, 1000), one), delta) for n in (110, 187))


def reversed_block_price(layers, coef, before):
    # Same cut and price as §76. Swap block 001 only at stage 0.
    import math
    from fractions import Fraction as Q
    import numpy as np
    L, size, z = 36, 32, 2.**-20
    p = (math.sqrt(5.)-1)/2
    beta = 2*p*p
    # For a unitary clock ||I-Delta_0|| <= 1. Terms below order L cancel.
    assert Q(2236, 1000)**2 < 5  # beta = 3-sqrt(5) < 0.764
    assert 132*Q(764, 1000)**35/(359*math.factorial(36)) < Q(1, 10**46)
    assert 2*Q(236, 1000)/2**20 - Q(1, 10**46) > Q(45, 10**8)
    feedback = 2*math.log1p(z*(p-p*p)/(1-z*p))
    assert 4.5026e-7 < feedback < 4.5027e-7
    def turn(trial):
        Y = np.eye(size)
        for t, layer in enumerate(trial):
            U = np.zeros_like(Y)
            mask = 31 if len(layer) == 128 else 16
            for (i, j), (k, c, x, y) in layer.items():
                fee = 3-k if not t and i % 8 == 1 else 0
                U[j, i] = (-1)**bin(i & (i ^ j) & mask).count("1")*p**(c+fee-(x+y)/2)
            if not t:
                F = np.einsum("ki,kj->ij", U[16:, :16], U[16:, :16])
                diag = np.array([p if i % 8 == 1 else p*p for i in range(16)])
                np.testing.assert_allclose(F, np.diag(diag), atol=1.e-14, rtol=0)
            Y = np.einsum("ij,jk->ik", U, Y)
        return Y
    def signal(turns):
        x, y = turns
        Z = (359+2*coef[0])*L*size
        difference = 0.
        A, B = np.eye(size), np.eye(size)
        for k in range(L, len(coef), L):
            A, B = np.einsum("ij,jk->ik", A, x), np.einsum("ij,jk->ik", B, y)
            Z += 4*L*coef[k]*np.trace(A)
            difference += 4*L*coef[k]*np.trace(B-A)
        return math.log1p(difference/Z)/beta
    after = []
    for x, trial, n in zip(before, (layers[:L], layers[L:]), (187, 110)):
        y = turn(trial)
        np.testing.assert_array_equal(x[:, 0], y[:, 0])
        assert n < 1000*np.trace(y-x) < n+1
        after.append(y)
    u, v = signal(before), signal(after)
    assert 7.615e-97 < u < 7.616e-97 and 7.454e-97 < v < 7.455e-97
    print("Block 001: positive feedback increment, original and changed setting differences", feedback, u, v)


def exact_alphabet(add, mul, scale, zero, one, a, p, solutions, B):
    # §84. A *mathematical* postcomposition, not additional paid ticks.
    # The ordinary second tick and then GX on work give G on both wires.
    G = [[a, scale(-1, p)], [p, a]]
    V = [[p, scale(-1, a)], [a, p]]
    def tensor(A, B):
        return [[mul(A[i//2][j//2], B[i%2][j%2]) for j in BITS] for i in BITS]
    def compose(A, B):
        return [[add(*(mul(A[i][k], B[k][j]) for k in BITS)) for j in BITS] for i in BITS]
    left = tensor(G, G)
    right = tensor(V, V)
    assert [left, right] == [solutions[(r,)*4] for r in (0, 1)]
    X = [[zero, one], [one, zero]]
    I = [[one, zero], [zero, one]]
    assert compose(tensor(I, [r[::-1] for r in G]), B) == left
    signed_flip = compose(left, right)
    for i, j in product(BITS, repeat=2):
        expected = scale((-1)**(i//2+i%2), one) if i ^ j == 3 else zero
        assert signed_flip[j][i] == expected
        assert right[j][i] == scale((-1)**(i//2+i%2), left[j ^ 3][i])
    # Measure only the shift coefficient between the two active columns.
    # -1 is neither even nor 1 nor 2p-1 in Z[sqrt(p)]/4.
    def shifted(A):
        return add(*(mul(A[j][0], A[j ^ 1][1]) for j in BITS))
    c = add(scale(2, p), scale(-1, one))
    assert shifted(left) == c and shifted(right) == scale(-1, c)
    assert shifted(signed_flip) == scale(-1, one)
    residue = lambda x: tuple(v % 4 for v in x)
    for bad in (shifted(right), shifted(signed_flip)):
        assert any(v % 2 for v in bad) and residue(bad) not in (residue(one), residue(c))
    # Rays of individual columns do not record their relative signs.
    assert compose(tensor(X, X), left) != right
    old_mean(add, mul, scale, zero, one, p, left, right, B, X, I, tensor, compose)
    # §85. The old medium is read after the command. A fixed reader
    # separates G|0>,G|1>, but G|1> overlaps V|0>. No frequency comparison.
    def cross(A, i, C, j):
        return add(*(mul(r[i], s[j]) for r, s in zip(A, C)))

    p2 = mul(p, p)
    p4 = mul(p2, p2)
    p6 = mul(p4, p2)
    assert mul(c, c) == p6
    for A in (G, V):
        assert cross(A, 0, A, 1) == zero     # with a visible stage tag
        for i in (0, 1):
            wrong = cross(G, 1-i, A, i)
            assert mul(wrong, wrong) == (zero if A == G else p6)
    # Even on the full pair at fixed spectator values, there is a common
    # work component. Inputs 00 on the first tick, 10 on the second.
    overlap = cross(right, 0, B, 2)
    assert overlap == mul(a, c)
    assert cross(left, 0, B, 2) == zero
    from fractions import Fraction as Q
    for d in range(9):
        excess = scale(Q(d, 16), p4)
        loss = scale(Q(d, 8), p6)
        assert scale(2, mul(p2, excess)) == loss
        assert (loss == zero) == (d == 0)


def scene_old_bits(traces, add, mul, scale, zero, one, a, p):
    # §86. Form G12 on the actual scene, without substituting T^*T = I.
    # For different addresses the two spatial vertex factors never share
    # an edge-address. Equal vertices use the degree and the temporal leg.
    from fractions import Fraction as Q
    from itertools import combinations
    zones = [j for j, n in enumerate((9, 11, 13)) for _ in range(n)]
    edges = [(i, j) for i, j in combinations(range(33), 2) if zones[i] != zones[j]]
    c, d = [Q(1, 2+sum(i in e for e in edges)) for i in (0, 32)]
    assert len(edges) == 359 and (c, d) == (Q(1, 26), Q(1, 22))
    powers = [one]
    for _ in range(8):
        powers.append(mul(powers[-1], a))
    inv = mul(a, add(one, p))
    assert mul(inv, a) == one

    def minus(x, y):
        return add(x, scale(-1, y))

    def probes(layer, mode):
        mask = 31 if len(layer) == 128 else 16
        U = [{} for _ in range(32)]
        for (i, j), (k, bill, x, y) in layer.items():
            extra = {"same": 0, "common": 1, "rebate": -1, "one": int(i == 1),
                     "cross": int(i == 1 and j == 1), "reverse": 3-k if i % 8 == 1 else 0}[mode]
            h = 2*(bill+extra)-x-y
            assert -1 <= h <= 8
            U[i][j] = scale((-1)**bin(i & (i ^ j) & mask).count("1"), powers[h] if h >= 0 else inv)

        def dot(x, y):
            return add(zero, *(mul(x[j], y[j]) for j in x.keys() & y.keys()))

        def norm(i, r):
            return add(scale(1-r, one), scale(r, dot(U[i], U[i])))

        def mixed(m, n, b):
            return add(mul(mul(a, p), minus(n, m)), mul(minus(p, powers[4]), b))

        plain = all(dot(x, y) == zero for x, y in combinations(U, 2))
        spins = all(mixed(norm(0, c), norm(i, c), scale(c, dot(U[0], U[i]))) == zero
                    for i in range(1, 32))
        moved = mixed(norm(0, d), norm(8, c), zero) == zero
        return plain, spins, moved

    for layer in traces[:2]:
        assert probes(layer, "same") == (True, True, True)
        assert probes(layer, "common") == probes(layer, "rebate") == (True, True, False)
        assert probes(layer, "one") == (True, False, True)
    assert not probes(traces[0], "cross")[0]
    assert probes(traces[0], "reverse") == (True, True, True)


def retained_book_event(traces, add, mul, scale, zero, one, p, solutions):
    # §87. One fixed wiring of the old five-letter record. The projectors
    # for BOTH questions commute with the relative change of the paid pair.
    from fractions import Fraction as Q
    power = [one]
    for _ in range(10):
        power.append(mul(power[-1], p))
    prior, answer = {}, {}
    for letters in product("AB", repeat=5):
        word = "".join(letters)
        i = int("".join("01"[word[r] == "B"] for r in (0, 3, 2, 4, 1)), 2)
        prior[i] = power[5+word.count("B")]
        answer[i] = (word.startswith(("AAAA", "ABA", "BAA", "BB")),
                     word.startswith(("AAAA", "BAA")))
    assert len(prior) == 32 and add(*prior.values()) == one
    assert [add(*(prior[i] for i in prior if answer[i][t])) for t in (0, 1)] == [
        scale(4, power[4]), scale(2, power[4])]
    assert add(*(prior[i] for i in prior if i % 8 == 1)) == power[4]
    assert {answer[i] for i in prior if i % 8 == 1} == {(True, False)}
    assert all(any(answer[i] != answer[i ^ bit] for i in prior) for bit in (16, 8))

    # A common exact reader for an old partition exists iff two columns
    # with different answers are orthogonal even across implementations.
    A, B = (solutions[(r,)*4] for r in (0, 1))
    for i, j in product(BITS, repeat=2):
        assert add(*(mul(A[r][i], B[r][j]) for r in BITS)) != zero
    def blind(label):
        return {s for s in range(8) if len({label(s+8*i) for i in BITS}) == 1}
    assert blind(answer.__getitem__) == {1, 3, 4, 6}
    assert not blind(lambda i: i >> 4)

    target = scale(3, power[4])
    for reverse in (False, True):
        weighted = uniform = zero
        for t, layer in enumerate(traces[:2]):
            scores = [zero]*32
            for (i, j), (k, c, x, y) in layer.items():
                assert i % 8 == j % 8
                if reverse and t == 0 and i % 8 == 1:
                    assert answer[i] == answer[j]
                    c += 3-k
                h = 2*c-x-y
                assert 1 <= h <= 4
                scores[i] = add(scores[i], mul(power[h], power[4-k]))
            uniform = add(uniform, scale(Q(1, 64), add(*scores)))
            weighted = add(weighted, scale(Q(1, 2), add(*(mul(prior[i], scores[i]) for i in prior))))
        assert weighted == (add(target, scale(Q(1, 2), power[8])) if reverse else target)
        assert uniform == (add(target, scale(Q(1, 16), power[4])) if reverse else target)


def old_mean(add, mul, scale, zero, one, p, base, variant, B, X, I, tensor, compose):
    # §88. No inverse of the unknown first tick. Build both reference
    # reversals from the SECOND tick and bit permutations, then read once.
    from functools import reduce
    L, R = tensor(X, I), tensor(I, X)
    S = [[one if i == j//2+2*(j % 2) else zero for j in BITS] for i in BITS]
    reader = reduce(compose, (L, B, S, B, S, R, L, B, L))
    actual = [compose(reader, compose(B, A)) for A in (base, variant)]
    assert actual[0] == tensor(I, I)
    powers = [one]
    for _ in range(22):
        powers.append(mul(powers[-1], p))
    r = add(scale(2, powers[2]), powers[9])
    assert r == add(scale(32, p), scale(-19, one))
    def weight(bits):
        return powers[len(bits)+bits.count("B")]
    def score(w):
        return int(w.startswith(("AAAA", "ABA", "BAA", "BB")))+int(w.startswith(("AAAA", "BAA")))
    names = ("AA", "AB", "BA", "BB")
    start, shifts = zero, []
    for s, bits in enumerate(product("AB", repeat=3)):
        suffix = "".join(bits)
        f = [score(w+suffix) for w in names]
        def mean(U, prior):
            return add(*(scale(f[j], mul(prior[i], mul(U[j][i], U[j][i])))
                         for i, j in product(BITS, repeat=2)))
        assert mean(actual[0], [one]*4) == mean(actual[1], [one]*4)
        m, n = (mean(U, list(map(weight, names))) for U in actual)
        start = add(start, mul(weight(suffix), m))
        factor = (scale(-1, one) if s < 2 else
                  add(scale(3, one), scale(-2, r)) if s < 4 else r)
        change = add(n, scale(-1, m))
        assert change == mul(powers[9], factor)
        shifts.append(mul(weight(suffix), change))
    assert start == scale(6, powers[4])

    # Independent exact margin for the 8 possible locations of a reversal.
    # Sign of x+y*p via p=(sqrt(5)-1)/2 with integer comparisons only.
    def nonneg(z):
        x, u, y, v = z
        assert u == v == 0
        t = 2*x-y
        return (t >= 0 or 5*y*y >= t*t) if y >= 0 else (t >= 0 and t*t >= 5*y*y)
    tight = False
    for mask in range(1, 256):
        gap = add(*(z for i, z in enumerate(shifts) if mask & (1 << i)))
        if not nonneg(gap):
            gap = scale(-1, gap)
        assert nonneg(add(gap, scale(-1, powers[22])))
        tight |= gap == powers[22]
    assert tight
    old_bits = reduce(compose, (S, L, B, L, S, B, variant))
    Z = [[one, zero], [zero, scale(-1, one)]]
    assert old_bits == tensor(Z, Z)
    paid_echo(add, mul, scale, zero, one, p, base, variant, B, L, R, compose, actual[0])
    old_disagreement(add, mul, scale, zero, one, powers, actual, compose(B, base), weight, score, names, nonneg)
    two_orders(add, mul, scale, zero, one, powers, base, variant, B, L, R, S, compose, actual[0], score)


def paid_echo(add, mul, scale, zero, one, p, base, variant, B, L, D, compose, identity):
    # §88. Allow a second invocation of the tested tick. Include every
    # permutation in the clock and in the integer endpoint accounting.
    p2 = mul(p, p)
    amplitude = [one]
    for _ in range(4):
        amplitude.append(mul(amplitude[-1], (0, 1, 0, 0)))
    def audit(word, bills, feedback, count):
        cuts = []
        turn, edges, total = identity, 0, 0
        colours = [bin(i).count("1") % 2 for i in range(32)]
        orig = colours[:]
        for t, U in enumerate(word):
            turn = compose(U, turn)
            before = total
            nxt = [None]*32
            for i in range(32):
                for out in BITS:
                    entry = U[out][i//8]
                    if entry == zero:
                        continue
                    j = 8*out + i % 8
                    h = next(k for k, x in enumerate(amplitude) if entry in (x, scale(-1, x)))
                    colour = (colours[i]+h) % 2
                    assert nxt[j] in (None, colour)
                    nxt[j] = colour
                    bill = (4+h+colours[i]+colour)//2
                    assert 2*bill-(2+colours[i])-(2+colour) == h and 2 <= bill <= 5
                    edges += 1
                    total += bill
            assert None not in nxt
            assert total-before == bills[t]
            colours = nxt
            # P is the medium zero subspace. F = P U* Q U P.
            cuts.append((turn, colours))
            charge = feedback[t]
            for i, j in product((0, 1), repeat=2):
                f = add(*(mul(U[r][i], U[r][j]) for r in (2, 3)))
                assert f == (charge if i == j else zero)
        assert colours == orig and (edges, total) == (count, sum(bills))
        assert turn == identity
        return cuts

    for T in (base, variant):
        charge = p if T == variant else p2
        audit((T, B, L, B, D, T, D, L), (512, 208, 80, 208, 80, 512, 80, 80),
              (charge, p2, one, p2, zero, charge, zero, one), 512)
    receipt_check(add, mul, scale, zero, one, p, base, variant, B, D, audit)


def old_disagreement(add, mul, scale, zero, one, powers, actual, bare, weight, score, names, nonneg):
    # §89. Test just the inequality of the two original flags. Columns
    # in 'actual' are written in the fixed reference basis of §88.
    p, x = powers[1], powers[2]
    y = add(x, powers[9])
    minimum = mul(powers[15], add(x, y))
    assert nonneg(add(scale(2, minimum), scale(-45, powers[22])))
    assert nonneg(add(scale(46, powers[22]), scale(-2, minimum)))
    total = zero
    for bits in product("AB", repeat=3):
        suffix = "".join(bits)
        differs = [score(w+suffix) == 1 for w in names]
        assert differs == [w[1] == "B" and (w[0] == "B" or bits[0] == "A") for w in names]

        def probability(U, i):
            return add(*(mul(U[j][i], U[j][i]) for j in BITS if differs[j]))

        def rate(U):
            return add(*(mul(weight(w), probability(U, i)) for i, w in enumerate(names)))

        first, second = map(rate, actual)
        assert first == (x if bits[0] == "A" else mul(x, x))
        assert second == (y if bits[0] == "A" else mul(y, y))
        assert second == add(first, mul(powers[9], one if bits[0] == "A" else add(x, y)))
        gap = mul(weight(suffix), add(second, scale(-1, first)))
        assert nonneg(add(gap, scale(-1, minimum)))
        assert (gap == minimum) == (suffix == "BBB")
        total = add(total, mul(weight(suffix), first))
        # Bare output bits fail even on the standard word from AAAAA.
        if suffix == "AAA":
            assert not differs[0] and probability(bare, 0) == p
    assert total == scale(2, powers[4])

    # §90. Leave the tariff fixed. Present BA via the reference or BB
    # via the actual device. "actual" is U_ref^* U_test from §88.
    floor = scale(4, powers[9])
    assert floor == mul(powers[6], add(one, scale(-1, powers[6]))) != zero
    for changed, overlap in enumerate(actual):
        # The repeat-call decoder on the reference word has relative
        # matrix U_test^* U_ref, the transpose of overlap.
        assert mul(overlap[2][3], overlap[2][3]) == (floor if changed else zero)
        for bits in product("AB", repeat=3):
            answers = [score(w+"".join(bits)) == 1 for w in names]
            assert not answers[2] and answers[3]
            error = add(*(mul(overlap[2][j], overlap[2][j]) for j in BITS if answers[j]))
            assert error == ((powers[6] if bits[0] == "A" else floor) if changed else zero)
            # Route tags: identical, golden overlap, orthogonal.
            for tag in (one, p, zero):
                cross = mul(tag, overlap[2][3])
                assert (cross == zero) == (not changed or tag == zero)
                if changed:
                    assert mul(cross, cross) == mul(mul(tag, tag), floor)


def two_orders(add, mul, scale, zero, one, powers, base, variant, B, L, D, S, compose, identity, score):
    # §91. T, B occur exactly once on either route. K flips both bits.
    # Check both the four controlled stages and the expanded X/CX bill.
    K = compose(L, D)
    def perm(f):
        return [[one if i == f(j) else zero for j in BITS] for i in BITS]
    C = perm(lambda j: j ^ (j >> 1))
    E = perm(lambda j: j ^ (2*(j % 2)))
    assert compose(C, compose(E, C)) == S
    p, p2, e = powers[1], powers[2], powers[6]
    a = (0, 1, 0, 0)
    amps = [one, a, p, mul(p, a), p2]
    def inner(U, i, V, j, rows=BITS):
        return add(*(mul(U[r][i], V[r][j]) for r in rows))
    def dot(row, col):
        assert len(row) == len(col) == 4
        return add(*(mul(i, j) for i, j in zip(row, col)))
    def build(word):
        turn = identity
        for U in word:
            turn = compose(U, turn)
            # F on the actual old medium-zero input, with work unresolved.
            assert inner(U, 0, U, 1, (2, 3)) == zero
            if U in (S, C, E, L, D, K):
                continue
            for j in (0, 1):
                assert inner(U, j, U, j, (2, 3)) == (p if U == variant else p2)
        # Check each parity of the three low bits plus the program bit.
        for parity in (0, 1):
            start = [parity, 1-parity, 1-parity, parity]
            colour, edges, gross = start, 0, 0
            for U in word:
                after = [None]*4
                for i, j in product(BITS, repeat=2):
                    x = U[j][i]
                    if x == zero:
                        continue
                    h = next(k for k, b in enumerate(amps) if x in (b, scale(-1, b)))
                    target = (colour[i]+h) % 2
                    assert after[j] in (None, target)
                    after[j] = target
                    price = (4+colour[i]+target+h)//2
                    assert 2*price-4-colour[i]-target == h
                    edges += 1
                    gross += price
                colour = after
            assert start == colour
            assert (8*edges, 8*gross) == ((256, 880) if len(word) == 4 else (352, 1120))
        # The four eigenvalues of the turn are independent of the tariff.
        Q = identity
        for n in range(1, 5):
            Q = compose(Q, turn)
            assert add(*(Q[i][i] for i in BITS)) == (zero if n < 4 else scale(4, one))
        assert Q == identity
        return turn

    for T in (base, variant):
        turns = []
        for first, last in ((T, B), (B, T)):
            U = build((S, first, K, last))
            assert build((C, E, C, first, L, D, last)) == U
            turns.append(U)
        U, V = turns
        assert (U == V) == (T == base)
        cross = inner(U, 2, V, 3)
        assert mul(cross, cross) == (zero if T == base else scale(16, powers[9]))
        # BA and BB give opposite old verdicts on every suffix.
        # Check the entire averaged density, not only the diagonal.
        loss = zero if T == base else e
        ok = add(one, scale(-1, loss))
        for i in (2, 3):
            for j, k in product(BITS, repeat=2):
                mass = add(mul(U[j][i], U[k][i]), mul(V[j][i], V[k][i]))
                prior = ok if j//2 != i % 2 else loss
                work = mul(T[j % 2][1], T[k % 2][1])
                # The spectator work vector is A|B>; cancel the
                # squared first-wire hold amplitude of T = A ⊗ A.
                hold = p if T == base else p2
                assert mul(hold, mass) == (scale(2, mul(prior, work)) if j//2 == k//2 else zero)
                if j == k and j//2 == i % 2:
                    assert mul(U[j][i], U[j][i]) == mul(V[j][i], V[j][i])

        # §92. The selector is visible. Encode an old bit on that
        # wire alone, keeping the complete BA payload of the + run.
        # The three presentations x, g0, g1 have NO extra mode tag.
        u, v = [U[i][2] for i in BITS], [V[i][3] for i in BITS]
        blank = [zero]*4
        x, y, w = (u, blank), (blank, v), (blank, u)
        g0 = ([mul(a, t) for t in u], [mul(p, t) for t in u])
        g1 = ([scale(-1, mul(p, t)) for t in u], [mul(a, t) for t in u])
        def unpack(state, frames=(U, V)):
            assert len(frames) == len(state) == 2
            return [[dot(col, arm) for col in zip(*frame)]
                    for frame, arm in zip(frames, state)]
        def read_bit(state):
            left, right = state
            return ([add(mul(a, i), mul(p, j)) for i, j in zip(left, right)],
                    [add(mul(a, j), scale(-1, mul(p, i))) for i, j in zip(left, right)])
        assert read_bit(g0) == x and read_bit(g1) == w
        ba, bb = identity[2], identity[3]
        assert unpack(x) == [ba, blank] and unpack(y) == [blank, bb]
        # The exact controlled inverse is correct on all four old
        # inputs. Project onto BB. Both probes now point along y
        # after re-encoding, with equal weighted mass on this cell.
        for i in (2, 3):
            for j, turn in enumerate(turns):
                state = [blank, blank]
                state[j] = [turn[k][i] for k in BITS]
                decoded = unpack(state)
                assert decoded[j] == identity[i] and decoded[1-j] == blank
        assert unpack(w)[1][3] == cross
        for bit, state, coefficient, weight in ((0, g0, p, p), (1, g1, a, p2)):
            decoded = unpack(state)
            yes = decoded[1][3]
            assert decoded[0][3] == zero and yes == mul(coefficient, cross)
            assert mul(weight, mul(yes, yes)) == (zero if T == base else scale(16, powers[12]))
            # Negative control. With a surviving independent copy of
            # the original schedule, use that copy for the inverse.
            # Then f and the old bit are jointly readable even for V.
            restored = unpack(state, (U, U))
            assert read_bit(restored)[bit] == ba and read_bit(restored)[1-bit] == blank
        assert unpack(x, (U, U)) == [ba, blank] and unpack(y, (V, V)) == [blank, bb]

    # §93. Test the exact old effects on the empty vector supplied
    # directly at the reader. Test a dephased mixture as a control.
    omega = [p, mul(a, p), mul(a, p), p2]
    assert dot(omega, omega) == one
    def read(frame, flags):
        # A blank entering the WORD reaches the reader in a different
        # frame. Decoding that transported blank always returns omega.
        carried = [dot(row, omega) for row in frame]
        assert [dot(col, carried) for col in zip(*frame)] == omega
        on_blank = on_mixture = zero
        for col, wanted in zip(zip(*frame), flags):
            if wanted:
                amp = dot(omega, col)
                on_blank = add(on_blank, mul(amp, amp))
                on_mixture = add(on_mixture, *(mul(mul(z, z), mul(t, t))
                                               for z, t in zip(omega, col)))
        return on_blank, on_mixture
    # A valid single B tick has no old first-wire B event on its
    # empty input to the decoder. Universal positivity would fail.
    assert read(B, (0, 0, 1, 1))[0] == zero
    total = ordinary = transported = zero
    for suffix in product("AB", repeat=3):
        s = "".join(suffix)
        flags = [score(name+s) == 1 for name in ("AA", "AB", "BA", "BB")]
        mu = powers[3+s.count("B")]
        old = add(*(mul(z, z) for z, take in zip(omega, flags) if take))
        transported = add(transported, mul(mu, old))
        for first in (base, variant):
            direct = compose(B, first)
            old_work, _ = read(direct, (0, 1, 0, 1))
            assert old_work == (e if first == base else zero)
            q, _ = read(direct, flags)
            assert q == (zero if first == variant else (e if s[0] == "A" else powers[8]))
            plus = compose(B, compose(K, compose(first, S)))
            minus = compose(first, compose(K, compose(B, S)))
            qp, mp = read(plus, flags)
            qm, mm = read(minus, flags)
            assert mp == mm
            gap = add(qm, scale(-1, qp))
            if first == base:
                total = add(total, mul(mu, q))
                ordinary = add(ordinary, mul(mu, qp))
                assert gap == zero
                assert (mul(mu, q) == powers[14]) == (s == "BBB")
            else:
                assert gap == scale(8, e if s[0] == "A" else powers[12])
                assert (mul(mu, gap) == scale(8, powers[18])) == (s == "BBB")
    assert total == scale(2, powers[8])
    assert ordinary == p2 and transported == scale(2, powers[4])


def receipt_check(add, mul, scale, zero, one, p, base, variant, B, D, audit):
    # §94. At the fourth cut only work has been undone. After the
    # diagnostic cut run the transposed half so the clock is closed.
    a = (0, 1, 0, 0)
    p2 = mul(p, p)
    ordinary = scale(4, mul(p, p2))
    assert ordinary == (-4, 0, 8, 0)
    for T in (base, variant):
        changed = int(T == variant)
        diag, sine = (p, a) if changed else (a, p)
        A = [[diag, scale(-1, sine)], [sine, diag]]
        work = [[A[i%2][j%2] if i//2 == j//2 else zero for j in BITS] for i in BITS]
        half = (T, B, work, D)
        word = half+tuple([list(r) for r in zip(*U)] for U in reversed(half))
        charge = p if changed else p2
        cuts = audit(word, (512, 208, 208, 80, 80, 208, 208, 512),
                     (charge, p2, zero, zero, zero, zero, p2, charge), 576)
        desired = one if changed else ordinary
        for tick in (2, 4):
            U, colours = cuts[tick-1]
            for i in range(32):
                prior = bin(i).count("1") % 2
                mass = [zero, zero]
                for j in BITS:
                    amp = U[j][i//8]
                    if tick == 4:
                        assert colours[8*j+i%8] == ((bin(8*j+i%8).count("1") % 2) ^ changed)
                        if i//8 % 2 != j % 2:
                            assert amp == zero
                    if i//16 != j//2:
                        parity = prior ^ colours[8*j+i%8]
                        mass[parity] = add(mass[parity], mul(amp, amp))
                        r, x, t, y = amp
                        if parity:
                            assert r == t == 0
                            assert mul(amp, amp) == (2*x*y-y*y, 0, (x-y)**2+y*y, 0)
                        else:
                            assert x == y == 0
                assert add(*mass) == desired
                if tick == 2:
                    assert mass[0] == (p2 if changed else mul(ordinary, p))
                else:
                    assert mass[changed] == zero
                    assert mass[1-changed] == desired

        kept_copies(add, mul, scale, zero, one, p, T, B, D, changed)


def kept_copies(add, mul, scale, zero, one, p, T, B, D, changed):
    # §95. Store the status in two real cells by the forward Sk10
    # commands. Undo BT by the SAME retuned word of §88, leaving the
    # cells alone. Four active bits (m,w,r1,r2) and three spectators.
    Z = scale(-1, p)
    a = (0, 1, 0, 0)
    g = [[a, Z], [p, a]]
    axes = range(16)
    def pair(U):
        return [[U[i//4][j//4] if i%4 == j%4 else zero for j in axes] for i in axes]
    def perm(f):
        return [[one if i == f(j) else zero for j in axes] for i in axes]
    def writer(b):
        X = perm(lambda j: j ^ b)
        G = [[g[int(bool(i&b))][int(bool(j&b))] if i^j in (0,b) else zero
              for j in axes] for i in axes]
        return [X, G, X, perm(lambda j: j ^ (b if j//8 else 0))]
    def apply(U, x):
        out = [zero]*16
        for j, coeff in enumerate(x):
            if coeff != zero:
                for i in axes:
                    if U[i][j] != zero:
                        out[i] = add(out[i], mul(U[i][j], coeff))
        return out
    def columns(word):
        basis = [[one if i == j else zero for i in axes] for j in axes]
        for U in word:
            basis = [apply(U,col) for col in basis]
        return basis
    L = perm(lambda j: j ^ 8)
    cold = [p, mul(a,p), mul(a,p), mul(p,p)]
    assert add(*(mul(t, t) for t in cold)) == one
    before = [pair(T), pair(B)]
    write = writer(2) + writer(1)
    after = [L, pair(B), pair(D), pair(T), pair(D), L]
    word = before + write + after
    # An exact conjugacy of complete turns gives identical heat
    # spectra, including inputs on which neither cell was blank.
    assert columns(after) == [list(r) for r in zip(*columns(before))]
    assert columns(before + after) == columns([])
    assert columns(word + before) == columns(before + write)

    amounts = [one, a, p, mul(a,p), mul(p,p)]
    target = p if changed else amounts[4]
    for parity in (0, 1):
        orig = [(bin(i).count("1")+parity)%2 for i in axes]
        colour = orig[:]
        edges = gross = 0
        for t, U in enumerate(word):
            nxt = [None]*16
            for i, j in product(axes, repeat=2):
                x = U[j][i]
                if x == zero:
                    continue
                h = next(k for k, z in enumerate(amounts) if x in (z, scale(-1,z)))
                c = (colour[i]+h)%2
                assert nxt[j] in (None, c)
                nxt[j] = c
                bill = (4+colour[i]+c+h)//2
                assert 2*bill-4-colour[i]-c == h and 2 <= bill <= 5
                edges += 1
                gross += bill
            assert None not in nxt
            colour = nxt
            if t+1 in (10,16):
                assert colour == orig
            if not parity:
                # P U* Q U P on every input with medium 0.
                val = (target if t in (0,13) else amounts[4] if t in (1,11)
                       else one if t in (10,15) else zero)
                for i,j in product(range(8), repeat=2):
                    assert add(*(mul(U[r][i],U[r][j]) for r in range(8,16))) == (
                        val if i == j else zero)
        assert (8*edges,8*gross) == (3328,10624)

    q = one if changed else scale(4,mul(p,mul(p,p)))
    for start in BITS:
        m, w = divmod(start,2)
        state = [cold[i%4] if i//4 == start else zero for i in axes]
        for tick,U in enumerate(word,1):
            state = apply(U,state)
            if tick < 10:
                continue
            assert add(*(mul(t,t) for t in state)) == one
            yes = [zero,zero]
            for j,x in enumerate(state):
                if x == zero:
                    continue
                now, work, bit = j//8, (j//4)%2, j%2
                assert j%4 == 3*bit
                if tick == 10:
                    assert bit == now
                if tick == 16:
                    assert work == w
                    if changed:
                        assert now == m and bit != m
                if bit != m:
                    c = (bin(j).count("1")%2) ^ m ^ w
                    yes[c] = add(yes[c],mul(x,x))
            assert add(*yes) == q
            if tick == 10:
                assert yes[0] == (mul(p,p) if changed else mul(q,p))
            if tick == 16:
                assert yes[0] == mul(q,q)
                assert yes[1] == mul(q,add(one,scale(-1,q)))


def later_actual(traces, add, mul, scale, zero, one, a, p):
    # §95. Recover all four signed 16x16 blocks on the 34 actual
    # suffix layers of either 36-tick schedule. They are g_ij W_t.
    assert len(traces) == 36
    g = [[a, scale(-1,p)], [p,a]]
    powers = [one, a, p, mul(a,p), mul(p,p)]
    x,y = one,zero
    for layer in traces[2:]:
        mask = 31 if len(layer) == 128 else 16
        entry = {}
        for (i,j),(k,c,left,right) in layer.items():
            assert 2*c-left-right == k
            sign = (-1)**bin(i & (i^j) & mask).count("1")
            entry[i,j] = scale(sign,powers[k])
        for i,j in product(range(16), repeat=2):
            u = entry.get((i,j),zero)
            for k,l in product((0,1),repeat=2):
                assert mul(a,entry.get((i+16*k,j+16*l),zero)) == mul(u,g[l][k])
        x,y = add(mul(a,x),scale(-1,mul(p,y))),add(mul(p,x),mul(a,y))
        assert x != zero and y != zero and add(mul(x,x),mul(y,y)) == one
    for tick,bit in ((28,2),(34,1)):
        support = set(traces[tick])
        assert support == {(i, (i ^ (bit if i & 8 else 0)) ^ z)
                           for i in range(32) for z in (0,16)}


def same_letter(traces, u, add, mul, scale, zero, one, a, p):
    # §96. Original 36 commands. No intermediate measurement. Only
    # the paid exponents of the FIRST layer can be reversed.
    def minus(x,y):
        return add(x, scale(-1,y))
    def times(*factors):
        x = one
        for y in factors:
            x = mul(x,y)
        return x
    def turn(j, reversed_first):
        vec = [one if i == j else zero for i in range(32)]
        for t,layer in enumerate(traces):
            nxt = [zero]*32
            mask = 31 if len(layer) == 128 else 16
            for (i,r),(k,bill,left,right) in layer.items():
                if vec[i] == zero:
                    continue
                if not t and reversed_first:
                    assert (i&7) == (j&7)
                    bill += 3-k
                h = 2*bill-left-right
                assert h == (6-k if not t and reversed_first else k)
                sign = (-1)**bin(i & (i^r) & mask).count("1")
                nxt[r] = add(nxt[r], scale(sign, mul(powers[h], vec[i])))
            vec = nxt
        return vec
    def ip(x,y):
        assert len(x) == len(y)
        return add(*(mul(t,b) for t,b in zip(x,y)))
    def sumcols(vecs, weights):
        return [ip(x,weights) for x in zip(*vecs)]
    powers = [one]
    for _ in range(24):
        powers.append(mul(a,powers[-1]))
    assert len(traces) == 36 and u in (1,2)
    c,s = one,zero
    for _ in range(2*u):
        c,s = minus(mul(a,c),mul(p,s)),add(mul(p,c),mul(a,s))
    assert c == (powers[6] if u == 1 else minus(scale(2,powers[12]),one))
    gap = times(powers[12],c,c)
    assert gap != zero
    blank = [p,powers[3],powers[3],powers[4]]
    records = {}
    for d in (0,1):
        cols = [turn(4*d+r, False) for r in BITS]
        diff = [[minus(x,y) for x,y in zip(turn(4*d+r,True),cols[r])] for r in BITS]
        start = sumcols(cols,blank)
        assert ip(start,start) == one
        for bit in (1,2):
            # Read zero on one physical tape, ignore the medium,
            # work port and the second tape. The old letter is tested
            # in its actual transported basis K|d>, K=G^(2u).
            def same(vec):
                test = (scale(-1,s),c) if d else (c,s)
                return [ip((vec[j],vec[j+4]),test)
                        for j in range(32) if not (j & (4|bit))]
            assert all(x == zero for x in same(start))
            delta = [same(col) for col in diff]
            # Orthogonal errors of equal norm prove the formula for
            # EVERY subset, including coherent sums on fresh tapes.
            for i,j in product(BITS,repeat=2):
                assert ip(delta[i],delta[j]) == (gap if i == j else zero)
            # Just reading the untransported bit gives false alarms
            # even at the unmodified price.
            bad = [x for j,x in enumerate(start) if (j&4) == 4*d and not (j&bit)]
            assert ip(bad,bad) == times(scale(4,powers[6]),s,s,s,s) != zero

        # §97. If the physical tapes agree for both old letters, their
        # fresh bits cannot steer the orientation of the first gate.
        for mask in range(16):
            changed = [b if mask >> i & 1 else zero for i,b in enumerate(blank)]
            whole = [add(x,y) for x,y in zip(start,sumcols(diff,changed))]
            assert ip(whole,whole) == one
            disagree = [x for j,x in enumerate(whole) if j%4 in (1,2)]
            assert (ip(disagree,disagree) == zero) == (mask in (0,15))
            if mask in (0,15):
                assert all(x == zero or j%4 == (0 if j&8 else 3)
                           for j,x in enumerate(whole))
                records[d,mask//15] = whole
            joint_alarm(d, mask, whole, changed, c, s, powers, add, mul, scale, ip)

    def branch(d, rev, work):
        return [x for j,x in enumerate(records[d,rev]) if ((j>>3)&1) == work]
    def rot(n):
        x,y = one,zero
        for _ in range(n):
            x,y = minus(mul(a,x),mul(p,y)),add(mul(p,x),mul(a,y))
        return x,y
    def norm(z):
        i,j,k,l = z
        assert j == l == 0
        return i*(i-k)-k*k
    # Columns in the old frame. The initial letter is unknown to the
    # reader. Access to all remaining output registers is allowed.
    t = powers[6]
    b = scale(2,powers[3])
    h,k = rot(34)
    medium = [rot(36), (scale(-1,k),h)]
    tables = [[(c,scale(-1,mul(t,s))), (zero,mul(b,s))],
              [(mul(b,c),zero), (mul(t,c),s)]]
    for w in (0,1):
        for d in (0,1):
            mixed = ip(branch(d,0,w),branch(1-d,1,w))
            assert mixed in (times(b,b,t,c,s),scale(-1,times(b,b,t,c,s))) and mixed != zero
        for rev in (0,1):
            x,y = tables[rev][w]
            assert ip(branch(0,rev,w),branch(1,rev,w)) == zero
            for d in (0,1):
                vec = records[d,rev]
                col = (scale(-1,y),x) if d else (x,y)
                for m in (0,1):
                    j = 16*m+8*w+(0 if w else 3)
                    data = vec[j],vec[j+4]
                    back = ip(data,(c,s)),ip(data,(scale(-1,s),c))
                    assert back == tuple(mul(z,medium[rev][m]) for z in col)
            weight = add(mul(x,x),mul(y,y))
            assert ip(branch(0,rev,w),branch(0,rev,w)) == weight != zero
            if rev != w:
                # A single old-basis question, possibly with the labels exchanged.
                assert (x == zero) == bool(w) and (y == zero) != bool(w)
                continue
            # A normalized perfect binary effect would invert this integer.
            assert norm(weight) == ((-31,289),(-16511,5249))[u-1][w]
            if u == w == 1:
                assert weight == scale(17,powers[12]) and mul(x,x) == powers[24]


def joint_alarm(d, mask, state, part, c, s, powers, add, mul, scale, ip):
    # §98. Both complaints are orthogonal events on the SAME
    # output. The transported question is used only on tapes 00.
    from fractions import Fraction
    def ge(x,y):
        i,j,k,l = add(x,scale(-1,y))
        assert j == l == 0
        if k == 0:
            return i >= 0
        q = Fraction(-i,k)
        return (q < 0 or q*q+q < 1) == (k > 0)
    def square(x):
        return mul(x,x)
    def powp(k):
        return powers[2*k]
    p = powp(1)
    test = (scale(-1,s),c) if d else (c,s)
    off = [x for j,x in enumerate(state) if j%4 in (1,2)]
    both = [ip((state[j],state[j+4]),test) for j in range(0,32,8)]
    alarm = add(ip(off,off),ip(both,both))
    e = [(mask >> i)&1 for i in BITS]
    def imbalance(i,j):
        return add(scale(e[i]-e[0],p),scale(e[3]-e[j],powp(2)))
    z = mul(powp(3),add(square(imbalance(1,2)),square(imbalance(2,1))))
    mass = ip(part,part)
    assert ge(mass,z)
    assert ip(off,off) == scale(2,mul(powp(6),z))
    assert ip(both,both) == mul(mul(powp(6),square(c)),add(mass,scale(-1,z)))
    assert (alarm == (0,0,0,0)) == (mask == 0)
    if mask not in (0,15):
        assert ge(z,scale(2,powp(9))) and ge(mass,powp(4))
    if mask:
        assert ge(alarm,powp(12))
        assert (alarm == powp(12)) == (mask == 15 and c == powp(3))
        contribution = mul(powp(d+1),alarm)
        floor = mul(powp(8),powp(8))
        minimum = mul(powp(2),powp(12))
        assert ge(contribution,minimum) and not ge(scale(2,floor),minimum)
        assert (contribution == minimum) == (d == 1 and mask == 15 and c == powp(3))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions are required.")
    interrupts()
    for params in product(BITS, range(2), range(2)):
        program(*params)
    cancellation()
    heat()
    print("OK  moving uncalled lines, interrupted parity and signed orbit cancellation")
    old_pair()
    visible_return()
    coherent_return()
    closed_paths()
    golden_return()
    repeated_call()
    near_record()
    two_tapes()
    exact_word_sign()
    ring = occupied_writer()
    print("Two consecutive readings: 6912 recovered exponents per word, 256 changed by a balanced fee")
    permutation_slope()
    two_port_return(*ring)
    two_old_questions(*ring)
    occupied_cut(*ring)
    one_quiet_control(*ring)
    delay_response(*ring)
    registered_answer(*ring)
    retained_prefix_scale(*ring)
    occupied_answers(*ring)
    read_only_on_no(*ring)
    print("Active invoices: unequal scene degrees detect each offset even at unchanged joint weight")
    print("One cut slope separates balanced fees and archive twists; fixed-angle and overlap controls verified")
    one_retained_bound(*ring)
    print("Prepaid pairs: 8 vs 14, same gross bill and old digits, full price gap above 0.0000016")
    print("Return receipts: exact inverse everywhere; adjoint detects the price of the occupied pair")
    print("Crossed orders: registered middle distinguishes a surcharge hidden by the full return")
    print("Two places: all 76 stages on lap two, each discount makes C-J negative on a reachable hold")
    print("Separate purchases: no refund, positive local charges, same shifted operator as §59")
    print("Two old changes: 75 then 76 stages, every discounted work flip shares its unit with the pair")
    print("First two ticks: exact retained pair counts can move output odds by at least 1/2")
    print("76 ticks: price parity alone moves the active fraction from 0.8700999... to 1/2 within 1e-15")
    print("Parity tag: exact response loss on the full prepared subspace, active fraction below 0.50037")
    print("Same gross bills (3,1): no refund (2,0) or one untouched pair returned (3,-1)")
    print("Four outcomes: raw ratio p versus 1, same normalized product at all parallel inputs")
    print("Paid sites: disjoint dependence gives equal increments, one joint bit realizes the pooled discount")
    print("M1: equal local inventories can cost 7 or 8; statistical independence fixes one coupling only")
    print("Next medium zero: raw null ratios (1,p) or (1,1), original preparation gives p^6 for both")
    print("Joined Cost-Info before normalization: independent increments on the active return")
    print("Two medium inputs: only defect 0 pairs with its opposite, one active input hides a changed ratio")
    print("Single-site fractions: two old marginals fix the four gains, identical paths can hide a changed cut")
    print("Command scale: alternating bills keep all pairs, old phase odds change by p^4, total mass rises by half")
    print("G12 temporal share: 4789/56628 vs 23945/231301; scene independence detects phase gains only")
    print("One blank, five laps: all signs tied by the paid suffix; cut 1 of lap 4 covers all 32 addresses")
    print("One comparison on 192 arrows: target 3p^4; alternating, middle, swapped and uniform charges detected")
    print("Reached inputs: one local reference per input, 12 paid arrows; a rescaled reference hides the surcharge")
    print("Unitary paid blocks: precisely two orientations, coherent return p^6 or zero")
    print("Old event vs fresh completion: same 3p^4, positive false yes on old no")
    print("One final medium bit: 2 P78 < p^7 detects the original orientation on all 76-tick words")
    print("Exact G X CX: the reversed orientation would implement a deterministic relative minus")
    print("Old medium bit: common reader error d*p^6/8, tagged readers can agree on every old bit")
    print("G12: old bit in two codes detects raw gain at different degrees, but not a unitary reversal")
    print("Book I: both recorded answers unchanged, score rises by p^8/2 (source) or p^4/16 (uniform)")
    print("Natural order: one old mean after a forward check from tick two, exact margin p^22/2")
    print("Repeated tested tick: coherent identity, 8 layers, 512 edges, gross 1760, feedback changes twice")
    print("One calibrated comparison: old disagreement 2p^4, least increase p^15*(2p^2+p^9) at BBB")
    print("Same current tariff: BA vs BB error at least 4p^9 times squared tag overlap on a reversal")
    print("Same-time orders: 880 each or 1120 expanded, identical heat, exact error p^6 on a reversed block")
    print("Visible selector: exact verdict forces at least 16p^12 old-bit error per reversal without a spare tag")
    print("One empty input: direct loss at least p^14, order gap at least 8p^18, dephased gap zero")
    print("Old status: odd endpoints cannot certify a certain flip, both retuned work returns cost 2016 over 8 stages")
    print("Delayed read: two kept copies, 3328 arrows, bill 10624 and identical heat over 16 ticks")
    import sys
    if "--clock" in sys.argv[1:]:
        clock_comparison(ring)
        print("One final medium bit: Q38 < p^7 detects all eight orientations, margin > 1/1250")
        clock_writer_comparison()
        second_lap_check()
        clock_scale_derivative()
