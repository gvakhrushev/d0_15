"""Price of the extra distinction in check_gr_one_history.py.

Run python3 -B 02_REGISTRY/gr_assembly/check_gr_history_price.py.
The clock calculation assumes the physical implementation of §7. The
replay of named paths uses #716's units separately. Neither is an axiom
of the logical verification contract.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import math
import numpy as np

import check_gr_one_history as old
from check_gr_one_history import BITS, gr, need
import check_debit as ledger


def named_edges():
    # (92) is an all-future receipt, not a finite sample of deadlines.
    charge = {}
    for z, t in product("abc", repeat=2):
        if z == t:
            continue
        c = 13 + int(t > z)
        need(ledger.decide(z, t, 1, c) == (True, 0), "six comparisons for every tail")
        ok, witness = ledger.decide(z, t, 1, c-1)
        need(not ok and ledger.price(z, witness+1) > c-1+ledger.price(t, witness),
             "removing one tick must lose a real continuation")
        need(ledger.decide(z, t, 1, 14)[0], "uniform payment")
        charge[z, t] = c
    loops = []
    for w in ("bacb", "bcab"):
        path = list(zip(w, w[1:]))
        loops.append(sum(charge[e] for e in path))
        need(sum(14 for _ in path) == 42, "same receipt on all edges")
    need(loops == [40, 41], "three-step controls")
    print("Named loops: exact local minima", loops, "uniform 42,42")


def inserted_use(signs, m, sigma, end, h, gamma, q):
    """Signed projections of the complete transfers on occupied pairs.
    A constant symbol is a relative action, never a reset of h.
    """
    b = old.polarity(m, signs, end)
    word = old.send(b, signs, sigma)
    B, t, s = map(int, word[0:6:2])
    r = B
    start = (r, h, gamma)
    wire = []
    relative = gamma
    for i, f in enumerate((B, t, s, 1)):
        u = h
        if i == 1:
            r ^= h
        h ^= f
        if i == 1:
            r ^= h
        if i in (1, 2):
            relative ^= u ^ h
        wire.append(str(u ^ h) + "0")
        h ^= f
    need(r == B ^ t and relative ^ gamma == sigma, "receive by changes on an occupied line")
    need("".join(wire) == word and h == start[1], "eight observed symbols")
    need((t, s) == (sigma & (signs[0] ^ signs[1]), sigma & (1 ^ signs[0] ^ signs[1])),
         "correct split of submission")
    # XOR and controlled-X are on occupied cells. Each numbered line
    # corresponds to one macro handover (openings for its subgates add).
    # 1 was r ^= t at the second pair of symbols above.
    r ^= end & (1-signs[0])               # 2
    r, h = h, r                           # 3
    need(h == m, "hold across a real handover")  # 4
    gamma ^= h ^ q                        # 5, test the old bit against q
    need(gamma ^ start[2] == (m != q), "use before uncomputing")  # 6
    gamma ^= h ^ q                        # 7
    r, h = h, r                           # 8
    r ^= end & (1-signs[0])               # 9
    r ^= h                                # 10, undo through the same line
    h ^= t
    r ^= h
    h ^= t
    need((r, h, gamma) == start, "restore every occupied wire")
    return word


def controls():
    mismatch = 0
    for a, b, m, sigma, end, h, g, q in product(BITS, repeat=8):
        word = inserted_use((a, b), m, sigma, end, h, g, q)
        need(old.read(word, (a, b), end) == (m, sigma), "same two late answers")
        if not end:
            mismatch += (int(word[0]) != m)
    need(mismatch == 32, "loss if the translation is dropped")
    # The complete permutation, including the two rejected pair formats.
    # 0,1,2,3 mean AA,AB,BA,BB. No conditioning of the total cost on success.
    for signs in product(BITS, repeat=2):
        for end in BITS:
            seen = [set() for _ in range(10)]
            for v in product(range(4), repeat=5):
                r, s, h, g, q = v
                good = all(i in (1, 2) for i in v)
                flip = 3 if good and s == 2 and signs[0] != signs[1] else 0
                wrap = 3 if good and end and not signs[0] else 0
                L = 2+len(v)*2+sum(bin(i).count("1") for i in v)
                for i in range(10):
                    if i in (0, 9):
                        r ^= flip
                    if i in (1, 8):
                        r ^= wrap
                    if good and i in (2, 7):
                        r, h = h, r
                    if good and i in (4, 6) and h != q:
                        g ^= 3
                    y = r, s, h, g, q
                    if i == 5 and good:
                        m = v[0] ^ flip ^ wrap
                        need(h == m and ((g != v[3]) == (m != q)), "live verdict")
                    seen[i].add(y)
                    I = 2+2*len(y)+sum(bin(j).count("1") for j in y)
                    need(L == I and 2*L-L-I == 0, "paid equal length and joined credit")
                need(y == v, "restoration also on refusals")
            need(all(len(s) == 4**5 for s in seen), "whole space at every step")
    print("Live response, restoration and prices: all 4^5 inputs, both endings and 4 sign pairs")


def ring(l, theta):
    """All lists in a reduced version of (П4): one submitted bit, z,
    polarity and a fixed refused format. Full 9^l by 9^l contact via
    its two graphs; no need to materialize a dense joint matrix.
    """
    size = 9**l
    idx = np.arange(size, dtype=np.int64)
    top = idx // (size//9)
    lam, z, b = top//4, (top//2) % 2, top % 2
    moved = np.where(top == 8, top, 4*lam + 2*(z ^ theta ^ lam) + (b ^ lam))
    step = 9*(idx % (size//9)) + moved
    need(np.array_equal(np.sort(step), idx), "moving ring")
    inv = np.argsort(step)
    rev = {}
    for name, bit in (("same", 0), ("lambda", 4), ("b", 1)):
        flip = np.where(idx % 9 == 8, idx, idx-idx % 9+((idx % 9) ^ bit))
        need(np.array_equal(flip[flip], idx), "contact is an involution")
        matches = int(np.count_nonzero(step == flip))
        rev[name] = matches
        # Count ALL actual open-to-joint and joint-to-joint losses on
        # the forward and inverse legs, both internal contact parities.
        delay = 0
        for op in (step, inv):
            delay += size**2-size
            for k in range(1, l-1):
                left = idx if k % 2 else flip
                right = flip if k % 2 else idx
                delay += int(np.count_nonzero(right[op] != left))
        need(delay == 2*(size**2-size)+(2*l-4)*(size-matches), "rank of new delays")
    need(rev["lambda"] == 1 and rev["same"]+rev["b"] == 6, "complement on correct proposals")
    need(rev["same"] == (5 if theta == 0 else 1), "independent fixed order")
    return rev


def heat_and_loss():
    """Direct small cyclic clock control with the full scene trace.
    The growing clock with births, old releases and both V uses is
    treated analytically. Integers below count the diagonal of F.
    """
    _, spatial, c = gr.execution.thermal_coefficients()
    beta = gr.execution.BETA
    eye = np.eye(33)
    I = np.arange(16)
    X, Y = I//4, I % 4
    hand = 4*Y+X
    keep = X == Y
    open_ = np.ones(16, dtype=bool)
    l = 4

    def clock(setting, mode):
        events = []
        def append(p, op):
            events.append((p, op))
        def forward(x):
            # λ and the old polarity, reversible with the same old λ.
            return x ^ (setting & (x//2))
        op = 4*forward(X)+Y
        use = 4*X + (Y ^ (X % 2))
        for _ in range(2):
            for j in range(l):
                append(open_ if j == 0 else keep, op)
            if mode != "short":
                # Hold the signed result, use on a separate occupied
                # coordinate, undo and return. Two new full legs.
                bit = {"open": 0, "same": 0, "lambda": 2, "b": 1}[mode]
                for j in range(l):
                    active = open_ if j == 0 or mode == "open" else Y == (X ^ (bit if j % 2 == 0 else 0))
                    append(active, op)
                for phase in (use, I, use):
                    append(open_, phase)
                for j in range(l):
                    active = open_ if j == 0 or mode == "open" else Y == (X ^ (bit if j % 2 == 0 else 0))
                    append(active, op)
            for j in range(l):
                append(open_ if j == 0 else keep, op)
        append(open_, hand)
        D = 16*len(events)
        paths = np.concatenate([((i+1) % len(events))*16+op for i, (_, op) in enumerate(events)])
        p = np.concatenate([p for p, _ in events])
        need(np.array_equal(np.sort(paths), np.arange(D)), "unitary full clock")
        # Spectrum of U from the actual temporal cycles. Include each
        # phase, 33 vertex modes, both Hodge degrees and the 359 modes.
        seen, spectrum = set(), []
        for i in range(D):
            if i in seen:
                continue
            j, n = i, 0
            while j not in seen:
                seen.add(j)
                j, n = int(paths[j]), n+1
            need(j == i, "cycle")
            spectrum.append(n)
        heat = 359*D
        for period in sorted(set(spectrum)):
            cos = np.cos(2*math.pi*np.arange(period)/period)
            d = eye-spatial-2*cos[:, None, None]*np.diag(c)
            heat += 2*spectrum.count(period)*np.exp(-beta*np.linalg.eigvalsh(d)).sum()
        delays = int(np.count_nonzero(p & ~p[paths]))
        return D, heat, delays, tuple(sorted(spectrum))

    results = {}
    for setting in BITS:
        base = clock(setting, "short")
        for mode in ("short", "open", "same", "lambda", "b"):
            ans = clock(setting, mode)
            results[mode, setting] = ans
            if mode == "short":
                continue
            R = ans[0]-base[0]
            need(227*R <= ans[1]-base[1] <= 557*R, "rank bound for added stages")
            need(ans[3] == results["open", setting][3], "same clock across contacts")
        need(base[2] == results["open", setting][2], "no new loss on open transfers")
    ranks = {}
    for mode in ("short", "open", "same", "lambda", "b"):
        x, y = (results[mode, i] for i in BITS)
        need(x[3] == y[3] and x[1] == y[1], "exact temporal spectrum, same heat")
        ranks[mode] = y[2]-x[2]
    need(ranks == {"short": 16, "open": 16, "same": 32, "lambda": 16, "b": 0},
         "raw cost before gain normalization")
    Z0, Z1 = results["short", 0][1], results["open", 0][1]
    print("Small clock: positive added heat", math.log(Z1/Z0)/beta, "signed rank changes", ranks)


def full_field():
    # Observe the native threshold arrays before forming signed totals.
    counter = Counter()

    def observe(k, side, left, right, width, up, down):
        def negate(column_set):
            # Reverse the order of the old threshold indices in one
            # column on both arms. Negating its signed count then flips
            # the orientation of each product before enumeration.
            return (tuple(-v for v in column_set[0]),) + tuple(column_set[1:])
        gain_b, loss_b = gr.transitions(negate(left), negate(right), width)
        need((gain_b, loss_b) == (down, up), "complement of each signed comparison")
        counter[k, side] += 2*(gain_b-loss_b)

    def consume(n, rows, gain, *, matter=False):
        need(set(rows) == set(product(range(74), (-1, 1))), "both independent signs")
        nonzero = 0
        for (i, side), (up, down) in rows.items():
            original = 2*(up-down)
            opposed = counter[i, side]
            r = -Q(side*original, gain)
            if not matter:
                need(r == (Q(3, 16) if i == 66 and n != 16384 else 0), "old physical price")
            if original:
                nonzero += 1
                signs = int(up > down), int(up < down)
                for args in product(BITS, repeat=6):
                    inserted_use(signs, *args)
            for extra, expected in ((0, r), (original, 2*r), (opposed, 0)):
                need(-Q(side*(original+extra), gain) == expected, "same old gain")
            for repeats, flips in product(range(4), repeat=2):
                factor = 1 + repeats - flips
                measured = (1+repeats)*original + flips*opposed
                need(measured == factor*original, "mixed full audits")
                if factor > 0:
                    need(-Q(side*measured, gain*factor) == r, "preserve actual gain")
        counter.clear()
        if matter:
            need(nonzero > 2, "multicomponent control")
        print(n, "148 rows in original units, nonzero", nonzero,
              "open and lambda preserve, same doubles, b cancels")

    old.field(observe_pair=observe, observe_rows=consume)
    n = 64
    T = n**12*math.isqrt(n)
    point = (n//16+1, n//16-1, -n//16)
    read = gr.execution.material_wave(n, [Q(1, 5), -Q(1, 7)], point)
    rows = gr.four_addresses(n, read, cuts=gr.old_cuts(n, read), observe_pair=observe)
    consume(n, rows, 32*(2*T)**4//n**8, matter=True)


if __name__ == "__main__":
    named_edges()
    controls()
    for length in (4, 5, 6):
        first, second = (ring(length, theta) for theta in BITS)
        need(second["same"]-first["same"] == first["b"]-second["b"], "opposite rank")
        print("All list graphs", length, first, second)
    heat_and_loss()
    old.affine_window()
    full_field()
