"""#715 and #716 on one history. Run from the repository root, python3 -B.
This tests a countermodel to the deadline and record bound, not GR admission.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import isqrt
from pathlib import Path
import sys

import check_gr_compatibility as gr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "research/sources/d0_origin_credit/checks"))
import check_account as acct

BITS = (0, 1)
U = 22**2
P = ("00", "10")


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


def polarity(m, signs, end=False):
    # §7.7ж.5. No submission or truth bit is an input here.
    return m if end else m ^ (1 - signs[0])


def send(b, signs, sigma):
    B = b ^ (1 - signs[sigma])
    t = sigma & (signs[0] ^ signs[1])
    return P[B] + P[t] + P[sigma ^ t] + "10"


def read(code, signs, end=False):
    B, t, s = (P.index(code[i:i+2]) for i in (0, 2, 4))
    sigma = s ^ t
    need(code[6:] == "10" and t == (sigma & (signs[0] ^ signs[1])), "bad frame")
    m = B ^ t ^ ((1 - signs[0]) if end else 0)
    return m, sigma


def test_cut(tables, end):
    first, use, final = defaultdict(list), defaultdict(set), set()
    for i, signs in enumerate(tables):
        for m in BITS:
            b = polarity(m, signs, end)
            for s in BITS:
                wire = send(b, signs, s)
                need(read(wire, signs, end) == (m, s), "return")
                first[i, wire[:2]].append((m, s, signs[s]))
                use[i, wire[:4]].add((m, signs[s]))
                final.add((i, wire))
    N = 2*len(tables)
    diff = 2*sum(a != b for a, b in tables)
    D = 2*abs(sum(a-b for a, b in tables))
    need((len(first), len(use), len(final)) == (N, N+diff, 2*N), "actual records")
    need(all(len(v) == 1 for v in use.values()), "same functional answer")
    lost = 0
    for x, y in first.values():
        need(x[1] != y[1] and (x[0] != y[0]) == (x[2] != y[2]), "early pair")
        lost += x[0] != y[0]
    need(lost == diff and diff >= D, "disjoint collisions")
    if all(a >= b for a, b in tables) or all(a <= b for a, b in tables):
        need(diff == D, "sharp matching")


def translations():
    for rows in product(tuple(product(BITS, repeat=2)), repeat=4):
        for end in (False, True):
            test_cut(rows, end)
    # Two independent addresses and both arms on the same old input.
    for L in (2, 3, 4):
        for u, m, theta, z, s, sign0, sign1, other in product(
                range(L), *([BITS]*7)):
            signs = sign0, sign1
            b = polarity(m, signs, u == L-1)
            wire = send(b, signs, s)
            m1, s1 = read(wire, signs, u == L-1)
            zp = z ^ theta ^ s
            step = (u+m) % L - u == 1 and not other
            need(step == (m1 == 1 and u+1 < L and not other), "wrap or other letters")
            need(((zp == z) and not other) == (s1 == theta and not other), "whole version")
            B = int(wire[0])
            need((b == B) == bool(signs[s]), "physical sign")
            for gamma in BITS:
                # (В88–89): the new use of the literal condition can
                # differ. The previous use is recovered via actual t.
                t = int(wire[2])
                need(gamma ^ B ^ (1-sign0) ^ t == gamma ^ b, "old conditional")
                need((gamma ^ b == gamma ^ B) == bool(signs[s]), "uncorrected reuse")
    for a, c, m, B, h0, h1, valid, inside, zero, clear in product(BITS, repeat=10):
        # Contracted W ... C* ... W on the occupied bits. The effective
        # controls are evaluated after W; the second pass reaches that
        # very same middle address. 'valid' includes format and question.
        def V(left, right, h):
            h = list(h)
            if valid and inside and zero and h[m]:
                left, right = right, left
            if valid and clear:
                h[1-B] ^= 1
            if valid and inside and zero and h[m]:
                left, right = right, left
            return left, right, tuple(h)
        seed = (a, c, (h0, h1))
        once = V(*seed)
        need(V(*once) == seed, "complete second passage")
        swapped = valid and inside and zero and clear and B != m
        need(once[:2] == ((c, a) if swapped else (a, c)), "first return")
    print("Both arm orders, ending, other letters and first versus second return checked")


def paths():
    # Source labels and edge increments are recorded separately.
    nodes = {point: j for j, point in enumerate(acct.SITES)}
    # Arbitrary late references after every reachable leaf. The actual
    # continuation and the reference need not start in the same zone.
    for z, qz in product(acct.ZONES, repeat=2):
        choices = len(acct.OUT[qz])
        need({i % choices for i, _ in enumerate(acct.words(z, 2))} ==
             set(range(choices)), "reference reachability")
    home = (1, 0)
    u = ((0, 0), (2, 0), home)
    orders = list(acct.words(1, 3))
    tables = acct.census(6)
    fib = acct.slots(40)
    W, whole = tables[3][1], tables[6][1]
    a, b = (acct.minimum(w, U, fib) for w in (W, whole))
    need((W, whole, a, b) == (10472, 108631736, 8, 27), "original frontiers")
    codes = tuple(acct.codes(a))
    need(len(codes) == len(set(codes)) == 34, "original tree")
    # All 117 labelled twin pairs, not one selected old truth.
    twins, inverse = {}, {}
    for i, j in product(range(9), range(13)):
        for m in BITS:
            first = ((0, i), (2, j))[::1-2*m]
            v = first + (home,)
            twins[v] = (13*i+j, m)
            inverse[13*i+j, m] = v
    R = len(twins)//2
    need(W - 2*R <= (U-R)*len(codes), "leave all other tails")
    need(whole - 2*R <= U*fib[b] - R*len(codes), "full before-issue tree")
    # Withhold complete subtrees: ordinary paths cannot reach their prefixes.
    rest = [v for v in orders if v not in twins]
    rank = {v: i for i, v in enumerate(rest)}
    leaves = {}
    first = defaultdict(set)
    ready = defaultdict(set)
    proposals = (u, (u[1], u[0], home))
    for v in orders:
        w = u + v
        steps = tuple((nodes[r]-nodes[l]) % 33 for l, r in zip((home,)+w, w))
        pos = nodes[home]
        rebuilt = []
        for delta in steps:
            pos = (pos+delta) % 33
            rebuilt.append(acct.SITES[pos])
        need(tuple(rebuilt) == w, "separate records")
        v2 = tuple(rebuilt[3:])
        # Each possible next named vertex in the walk is admitted.
        # For a twin the two complete proposals return to the same home.
        possible = [z for z in range(3) if z != v2[-1][0]]
        for next_site in acct.OUT[v2[-1][0]]:
            s = possible.index(next_site[0])
            if v2 in twins:
                index, m = twins[v2]
                signs = (1, 0)
                wire = send(polarity(m, signs), signs, s)
                need(wire in codes, "genuine optimal leaf")
                first[index, wire[:2]].add(m)
                ready[index, wire[:4]].add(m)
                recovered, submission = read(wire, signs)
                need(submission == s, "late proposal")
                out = inverse[index, recovered]
            else:
                z, r = divmod(rank[v2], len(codes))
                index, wire = R + z, codes[r]
                out = rest[(index-R)*len(codes)+codes.index(wire)]
            need(index < U and len(wire) <= a, "occupied slots and time")
            # Equality at all late references follows from identical singleton
            # supports, including references outside the issued prefix.
            key = index, wire
            need(leaves.setdefault(key, u+out) == w, "two observers disagree")
    need(len(leaves) == W + 2*R and set(leaves.values()) == {u+v for v in orders}, "all tails")
    need(len(first) == 2*R and all(x == {0, 1} for x in first.values()), "no early decoder")
    need(len(ready) == 4*R and all(len(x) == 1 for x in ready.values()), "first use")
    # Test the actual conflicting query and the same-price prefix substitution.
    v0, v1 = inverse[0, 0], inverse[0, 1]
    q = u + v0
    need((q == u+v0) != (q == u+v1), "early collision must matter")
    wrong_u = proposals[1]
    need(wrong_u+v0 != q and tables[3][wrong_u[-1][0]] == W, "caught prefix swap")
    print("W", W, "U", U, "a,b", a, b, "leaves available", U*len(codes),
          "actually used", len(leaves), "early / ready", len(first), len(ready))


def prefix_trial():
    # Second test. The actual submission occupies the second old loop.
    # Change the representation of the prefix, never the old task.
    home = (1, 0)
    triples = (((0, 0), (2, 0), home), ((2, 0), (0, 0), home))
    tails = tuple(acct.words(1, 3))
    codes = tuple(acct.codes(8))
    need(U*len(codes) < 2*len(tails), "shared evidence must fail")
    checked = 0
    for signs in product(BITS, repeat=2):
        traces = set()
        for m, s in product(BITS, repeat=2):
            b = polarity(m, signs)
            B = b ^ (1-signs[s])
            given = triples[m] + triples[s]
            issued = triples[B] + triples[s]
            need(issued not in traces, "prefix permutation")
            traces.add(issued)
            i, j = triples.index(issued[:3]), triples.index(issued[3:])
            recovered = triples[i ^ signs[0] ^ signs[j]] + triples[j]
            for rank, tail in enumerate(tails):
                leaf, pos = divmod(rank, U)
                z = codes.index(codes[leaf])*U + pos
                need(recovered+tails[z] == given+tail, "prefix and independent tail")
                checked += 1
        need(len(traces) == 4, "no marker")
    # A different control: strict one-pool budgets really separate 4 from 5.
    need(4*len(tails) <= U*acct.slots(10)[10] < 5*len(tails), "tight control")
    print("Prefix permutation, complete old orders", checked, "tight control 4 vs 5")


def reserve(k, ell, nu):
    # No enumeration of enormous trees. n of the ticket is nu.
    need(1 <= ell <= k and 1 <= nu <= k and (nu == 1 or k >= 2*ell), "packet size")
    counts = acct.census(3*k+5)
    slots = counts[nu][1]**2
    fib = acct.slots(2*counts[-1][1].bit_length()+4)
    candidates = []
    for length in range(3*k, 3*k+3):
        fronts = []
        for size in (length, length+3):
            W = counts[size][1]
            a = acct.minimum(W, slots, fib)
            C = slots*fib[a]
            if 100*W > 99*C:
                break
            need(a >= 8*ell and slots*fib[a-8*ell] >= 2**(k-ell), "early addresses")
            need(2**(k-ell)*fib[8*ell] <= C-W, "whole disjoint subtrees")
            fronts.append(a)
        if len(fronts) == 2:
            candidates.append((length, *fronts))
    need(candidates, "no admissible length")
    return candidates[0]


def products():
    # Every submission word can coexist with one fixed vector of B.
    for ell in range(1, 9):
        for observed in product(BITS, repeat=ell):
            prior = set()
            for settings in product(BITS, repeat=ell):
                old = tuple(x ^ s for x, s in zip(observed, settings))
                packet = [send(m, (1, 0), s) for m, s in zip(old, settings)]
                need(tuple(int(code[0]) for code in packet) == observed, "common B")
                prior.add(tuple(read(code, (1, 0))[0] for code in packet))
            need(len(prior) == 2**ell, "all independent inputs")
    for k in range(1, 51):
        for nu in {1, k}:
            reserve(k, max(1, k//2), nu)
    for k in range(1, 51):
        reserve(k, k, 1)
    print("All words through 8 simultaneous arms and both prices through k=50 checked")


def affine_window():
    # Same unit as (П9), independent of absolute q, D2, copy or gain.
    # x_0 changes by 2 in the integer grid per physical edge h.
    for n in (64, 256, 1024, 4096):
        T, M = n**12*isqrt(n), n**6
        h = Q(1, n)
        need((T*h*h/(4*M)).denominator == 1, "central rounding")
        for side in (-1, 1):
            point = -Q(24, 32)*h*h*(side*h*h/(4*M))
            need(point*M/h**4 == -side*Q(3, 16), "all-scale central formula")
        boxes = n//16
        for j in range(-boxes//2, boxes//2):
            ruler = 1 + j*h/4
            target = Q(3, 16)/ruler
            scale = T*h*h/(4*M*ruler)
            for side in (-1, 1):
                r = (side*scale + Q(1, 2)) // 1
                got = Q(24*M*n*n, 32*T)*side*r
                need(abs(got-target) <= Q(3*M*n*n, 8*T) and got > Q(1, 7),
                     "both signs on the interior box")
    need(not any((x**3-359*x-2574) % 5 == 0 for x in range(5)), "cubic")
    print("Central formula, both signed rounding bounds throughout the box and cubic checked")


def disputed_path(N, G, D, signed, k, plan):
    """An interior and a last mark from the actual unmatched suffix.
    Work per common q*D2 unit. A separate copy index just extends k.
    """
    length, a, before = plan
    home = (1, 0)
    loops = (((0, 0), (2, 0), home), ((2, 0), (0, 0), home))
    u = loops[0]
    extra = u[:length-3*k]
    # Submission 0 here names the changed setting. Relabelling both
    # arms changes no old equality test.
    signs = (int(signed > 0), int(signed < 0))
    need(D > G and D % 2 == 0, "actual unmatched interior")
    for i in ((N-D)//2, N//2-1):
        last = 2*i >= N-G
        need(last == (i == N//2-1), "unmatched rank")
        address = tuple(map(int, format(i, "0%db" % (k-1))))
        need(len(address) == k-1, "width")
        common = u + tuple(v for bit in address for v in loops[bit])
        ref = common + loops[0] + extra
        for deadline in (a, before):
            # Allocate one real depth-(deadline-8) prefix per address.
            pad = deadline-8-2*len(address)
            need(pad >= 0, "explicit address")
            early = defaultdict(set)
            for m in BITS:
                w = common + loops[m] + extra
                b = polarity(m, signs, last)
                for arm in BITS:
                    choices = [z for z in acct.ZONES if z != w[-1][0]]
                    proposal = (choices[arm], 0)
                    history = w + (proposal,)
                    need(all(x[0] != y[0] for x, y in zip((home,)+history, history)), "legal history")
                    setting = choices.index(history[-1][0])
                    prefix = "0"*pad + "".join(P[d] for d in address)
                    code = prefix + send(b, signs, setting)
                    need(len(code) == deadline, "actual budget")
                    early[code[:-6]].add(w == ref)
                    data = code[pad:-8]
                    rank = tuple(P.index(data[j:j+2]) for j in range(0, len(data), 2))
                    old, submitted = read(code[-8:], signs, last)
                    rec = u + tuple(v for bit in rank for v in loops[bit]) + loops[old] + extra
                    need(rec == w and submitted == arm, "late original order")
            need(len(early) == 2 and all(vals == {True, False} for vals in early.values()),
                 "different old equality verdicts at the same prefix")


def field(*, observe_pair=None, observe_rows=None):
    for n in (64, 256, 16384):
        T = n**12*isqrt(n)
        M = n**6
        def affine(x):
            row = [0]*74
            for i in (0, 5, 10, 15, 64, 65):
                row[i] = M
            row[64] += x[0]*n**5//8
            return tuple(row)
        vacuum = n == 16384
        actual = gr.execution.mixed_wave(n, 21, -125, 0, centres=True) if vacuum else affine
        rows = gr.four_addresses(n, actual, cuts=gr.old_cuts(n, actual), observe_pair=observe_pair)
        need(set(rows) == set(product(range(74), (-1, 1))), "all 148 comparisons")
        # Divide out the same q*D2 from both counts and gain.
        gain = 32*(2*T)**4//n**8
        G = 576*(16*T)**3*(n//16)**4
        N = 16*T*G
        peak = Q(0)
        k = (N-1).bit_length()
        printed = reserve(k, 1, 1)
        for (i, side), (up, down) in rows.items():
            diff = 2*abs(up-down)
            D, rem = divmod(diff, 16)
            need(not rem and D % 2 == 0 and D <= N, "group and paired polarities")
            r = Q(diff, gain)
            need(r == Q(9, 8*isqrt(n))*Q(D, G), "same gain")
            if vacuum or i != 66:
                need(r == 0, "unexpected residual")
            else:
                need(Q(2*side*(up-down), gain) == Q(-3, 16), "sign convention")
                need(Q(D, G) == Q(isqrt(n), 6), "affine obstruction")
                disputed_path(N, G, D, up-down, k, printed)
            peak = max(peak, Q(D, G))
        if observe_rows is not None:
            observe_rows(n, rows, gain)
        if vacuum:
            need(any(up == down > 0 for up, down in rows.values()), "cancelled changes")
        print("n", n, "148 comparisons, max D/G", peak, "group bits per q*D2 unit", k,
              "ticket (tail,a,b)", printed)


if __name__ == "__main__":
    translations()
    paths()
    prefix_trial()
    products()
    affine_window()
    field()
