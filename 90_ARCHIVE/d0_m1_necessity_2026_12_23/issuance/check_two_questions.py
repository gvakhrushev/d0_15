"""Replay §7.7с.6 and check which questions its two prices distinguish."""
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np
import sympy as sp

from check_issuance import old_bit, one_hit, require, unmarked_verdicts, without_second

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18"
                       / "followups/2026-12-18"))
import check_gr_execution as gr  # noqa: E402


def exact(value):
    require(sp.expand(value) == 0, f"nonzero: {sp.expand(value)}")


p = (sp.sqrt(5) - 1) / 2
z = sp.Rational(1, 2**20)


def starts():
    # §7.7с.6 exchange of lengths 3 and 4, extra payment on the next BB.
    mu = (p, p**3, p**4)
    amplitude = (p, 1 + p, 1)
    exact(sum(mu) - 1)
    q = sum(m*f for m, f in zip(mu, amplitude))
    Z = sum(m*f*f for m, f in zip(mu, amplitude))
    exact(q - (1-p**5))
    exact(Z - 1)
    require(sp.expand(q - 1).is_negative, "old detector must see the mismatch")
    # Uniform attenuation passes the late test but violates the first receipt.
    require(sp.simplify(p/(p+p**2*p**2) - p).is_positive, "early test")
    # A real branch record destroys the phase in the reduced state.
    exact(p+p**2-1)
    require(all(x.is_positive for x in (p, p**2)), "common support")
    print("starts: Z=1, q=1-p^5; late-only common attenuation fails early")


def custody():
    verdicts = unmarked_verdicts()
    # Independent expansion of (Ск86ю.1) on previous_letter's 256 x 256
    # complete words. Bits 8 and 0 carry a and c. All other bits are live.
    x = np.arange(256*256)
    a, c = (x >> 8) & 1, x & 1
    z0 = (x >> 2) & 3
    valid = np.logical_and.reduce([np.isin((x >> j) & 3, (1, 2)) for j in (2, 4, 6)])
    for m in (0, 1):
        counts = []
        for interior, wrong, claim in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)):
            active = valid & (z0 == 1) & bool(interior)
            mark = ((x >> (6-2*m)) & 3) == 2
            beta = (x >> 8) ^ (active & mark & (a != c))
            agrees = (beta == 11) == claim
            b = m ^ ((x >> 1) & wrong)
            marked_now = valid & ((z0 == 1) == agrees)
            swap = active & marked_now & (b != m) & (a != c)
            V = x ^ (257*swap) ^ (marked_now * (3 << (4+2*b)))
            require(np.array_equal(V[V], x), "both passes on every word")
            # Older letters are fixed. Pair each moved word with its
            # admissible reverse as a FIRST input at the same prefix.
            prefix = x >> 9
            require(np.array_equal(prefix[V], prefix), "same older record")
            moved = a[V] != a
            false_hits = [np.bincount(prefix[moved & (a[V] == v)], minlength=128)
                          for v in (0, 1)]
            require(np.array_equal(*false_hits), "every prefix loses both certificates or neither")
            require(2*false_hits[0].sum() == moved.sum(), "each loss counted once")
            # V is onto. Pair actual first outputs differing only at a.
            # The true c after renewal is the low bit of the second output.
            depends = (V & 1) != (V[x ^ 256] & 1)
            require(np.array_equal(a[V] != a, depends & (a != c)), "opposite wire")
            # One comparison total. No reading of the first output in this statistic.
            excess = int((c[V] == a).sum() - (c == a).sum())
            require(excess == (a[V] != a).sum() == depends[a == 0].sum(), "one count")
            require(excess == c[V][a == 1].sum() - c[V][a == 0].sum(), "two balanced arms")
            counts.append(excess)
            # Full M1 comparison at the handover is always accurate.
            require(np.array_equal(a[V] ^ c[V], a ^ c), "simultaneous comparison")
            # No chosen meaning of the verdict. Check every invariant
            # table with two answers and a possible refusal.
            other = V[V ^ 1]
            for table in verdicts:
                values = np.asarray(table)[2*a + c]
                require(np.array_equal(values[V], values), "exchange changed the question")
                require(np.all(values[V] != values[V[other]]), "second output bypass")
                # Use all four pairs actually observed, one representative per pair.
                for i in (0, 1, 256, 257):
                    same = (a[V] == a[i]) == (values[V] == values[i])
                    require(np.array_equal(same, c[V] == c[i]), "two issued results")
            # A different task accepts exactly on agreement. Both old values
            # succeed, and R is faithful there, even if S loses the challenge.
            accepted = a[V] == c[V]
            require(np.array_equal(accepted, a == c) and
                    np.array_equal(a[V][accepted], a[accepted]) and
                    set(a[accepted]) == {0, 1}, "selective refusal")
            # Hold the old address fixed, h0=h1=z=AB. Offer both c on
            # each fixed choice. Can *any* record survive outside R?
            anchor = x[((x & 0xfc) == 0x54) & (c == 0)]
            require(len(anchor) == 256*2, "every old name and both independent submissions")
            silent = (V[anchor] ^ V[anchor+1]) == 256
            require(np.array_equal(silent, c[V[anchor]] == c[V[anchor+1]]),
                    "all remaining bits agree when the second signal collapses")
            unequal = anchor + (1-a[anchor])
            require(np.array_equal(silent, a[V[unequal]] != a[unequal]),
                    "only the old first holder reads the unequal challenge")
            require(not accepted[unequal].any(), "agreement rejects that challenge")
            require(np.array_equal(silent, (active & marked_now & (b != m))[anchor]),
                    "wrong internal response loses even a single local test")
            require(bool(silent.any()) == bool(excess), "same zero as the crossed count")

            # Forget S. Decode the old word except c from both completions,
            # without freezing any auxiliary OUTPUT on the full memory.
            certified = (other >> 1) == (x >> 1)
            require(np.all(V[x[certified] ^ 1] == (V[certified] ^ 1)),
                    "the same u, both initial c and distinct S")
            require(np.array_equal(certified[anchor], ~silent) and
                    np.array_equal(certified[anchor+1], ~silent),
                    "one old-word certificate exactly on the local test")
            if not excess:
                # Every other output fixed. Reverse both completions.
                # Even the whole old prefix including a cannot tell them apart.
                require(np.array_equal(other[other], x) and
                        np.array_equal(V[other], V ^ 1), "two compatible completions")
                require(np.array_equal(other >> 8, x >> 8) and
                        np.array_equal(c[other], 1-c), "old name fixed, verdict on c reversed")
                require(np.array_equal(accepted[other], ~accepted),
                        "without S, accepting a match would also certify a refusal")
                # Stronger access: retain all the original marks except c.
                # Directly rerun the alternative and compare with the criterion.
                skip = ~certified
                require(np.array_equal(skip, (V[x ^ 1] >> 1) != (V >> 1)),
                        "same test with a retained preparation")
                require(int(skip.sum()) == (16 if interior else 0),
                        "marks can replace a read on some successful inputs")
                require(not skip[anchor].any(), "both original marks AB remove this ambiguity")
                print("omitting S for c if all other inputs retained:", m, interior, int(skip.sum()))

            if interior and not wrong and m == 0:
                require(tuple(V[[0xA94, 0xA95, 0xAA5]]) == (0xA94, 0xAA5, 0xA95),
                        "one retained mark can supply the missing bit")
                # AB,AB and AB,BA with z = AB, the same last choice and c.
                left, right = 10*256 + 0x54, 11*256 + 0x64
                require((V[left] ^ V[right]) == 256 and (left ^ right) == 256+0x30,
                        "even truthful early letters can control repayment of h1")
        require(counts == [0, 0, 4, 1020], "same failures as the omitted-letter test")
        print("second c depends on the resubmitted letter, m =", m, counts)


def check_family():
    # Retain both signs, every row and the old controls of gr.old_dial.
    # A mark with different membership forces one dead local signal
    # for every prior writing. Equal membership can keep both live.
    from fractions import Fraction as Q
    for left, right in product(range(2), repeat=2):
        def lost(m, w, a):
            def signal(keep, c):
                return c if (w ^ (1-keep)) == m else a
            return sum(signal(k, 0) == signal(k, 1) for k in (left, right))
        require(all(min(lost(m, w, a) for w in range(2)) == (left != right)
                    for a, m in product(range(2), repeat=2)), "one common writing")
    markers = gr.late_marker_table()
    for n in (64, 256):
        m, t = n**6, n**12*math.isqrt(n)
        G = 192*3*(16*t)**3*(n//16)**4

        def affine(x):
            v = [0]*74
            for k in (0, 5, 10, 15, 64, 65):
                v[k] = m
            v[64] += x[0]*n**5//8
            return tuple(v)

        def wave(vacuum):
            return gr.material_wave(n, [Q(1, 5), -Q(1, 7)], (0, 0, 0), vacuum)

        for field, failed in ((affine, [66]), (wave(False), []), (wave(True), [1, 5])):
            rows = gr.issued_differences(n, field, markers, widths=(m, t))
            require(len(rows) == 74, "all independent coordinates")
            for sign in (0, 1):
                gap = [abs(pair[sign]) for pair in rows]
                require(all(k % 16 == 0 for k in gap), "whole marks")
                missing = [max(0, k//16 - G) for k in gap]
                require([i for i, count in enumerate(missing) if count] == failed,
                        "same obstruction after the best assignment")
                if field is affine:
                    require(Q(missing[66], G) == Q(math.isqrt(n), 6)-1, "affine excess")
        print("local test, both signs, affine row 66, minimal missing / G:", n, Q(math.isqrt(n), 6)-1)


def certificates():
    # One bit at the turn. A support may contain 0, 1, both or neither.
    # Waiting is always possible. No probability or compulsory launch assumed.
    bits = range(2)
    maxima = [-1]*3
    for table in product(bits, repeat=4):
        def Q(m, s):
            return table[2*m+s]
        for mask in product(bits, repeat=4):
            def can(q, v):
                return mask[2*q+v]
            if any(can(Q(m, s), 1-m) for m, s in product(bits, repeat=2)):
                continue
            missing = sum(not any(can(Q(m, s), m) for s in bits) for m in bits)
            for m in bits:
                if Q(m, 0) != Q(m, 1):
                    require(not any(can(q, 1-m) for q in bits), "false certificate possible")
            for b in product(bits, repeat=2):
                counts = [sum(b[m] == Q(m, s) for m in bits) for s in bits]
                gap = abs(counts[1]-counts[0])
                require(gap <= missing, "missing old values bound the difference")
                maxima[missing] = max(maxima[missing], gap)
    require(maxima == [0, 1, 2], "sharp with zero, one, two missing values")

    # Refusal report §5. The local socket sees Q, not the successful
    # earlier partner Y. Check BOTH possible signals, including after a miss.
    for r in bits:
        old_for_q = [set(), set()]
        for m, s in product(bits, repeat=2):
            x = (r, m, s, 0)
            y = (None, x, None)
            require((None, None, x) != y, "refusal after success")
            q = m ^ (r & s)
            require(y[1][1] == q ^ (r & s) == m, "old value accessible on Y or full word")
            old_for_q[q].add(m)
        require(old_for_q == ([{0, 1}, {0, 1}] if r else [{0}, {1}]), "same socket")
    print("missing old values 0,1,2; maximal signed count gaps:", maxima)


def receipt_cuts():
    # A terminal fraction of the old e output is collected before the
    # remaining work. The two preparations must see one early effect.
    x, y, eta, U, Z = sp.symbols("x y eta U Z", positive=True)
    def denominator(w):
        return w*eta*U + w*(1-eta)*Z + (1-w)*Z
    exact(denominator(x)-denominator(y) - (x-y)*eta*(U-Z))
    # Put a single extra unit on both arms. Even a small stopped portion
    # detects it only before the fee. Use exact golden arithmetic.
    for cut, amount in product((sp.S.One, p**2), (sp.S.One, p**8)):
        diff = (denominator(p)-denominator(p**2)).subs({U: cut, Z: p**2, eta: amount})
        require(sp.simplify(diff).is_positive == (cut == 1), "first possible fee")
    # Without unchanged continuation on the unselected e outcomes one may
    # have stopped weight p^3, late e weight p^4 and late b weight p^2.
    exact(p**3+p**4-p**2)


def late_one_step(clock):
    # Run the actual b path from its two birth rows to g, including
    # all refusals and both calls. The held e has the same initial fee.
    step, g = clock["S"], clock["g"]
    end = g.shape[0]
    def issue(fee):
        state = np.zeros(step.shape[0])
        state[:2] = fee*np.array([gr.a, gr.p])
        for _ in range(clock["ticks"]-1):
            gr.close(state[-end:], 0., "no earlier use of g")
            state = step @ state[:-end]
        gr.close(state[:-end], 0., "complete handoff")
        return g @ state[-end:]
    regular, charged = issue(1.), issue(gr.p)
    gr.close(np.sum(regular**2), 1., "baseline raw power")
    gr.close(charged, gr.p*regular, "all delivered amplitudes after one shared fee")
    Z = np.sum(charged**2)
    gr.close(Z, gr.p**2, "first charge on b")
    for x in (gr.p, gr.p**2):
        now = x/(x+(1-x)*Z)
        later = x*gr.p**2/(x*gr.p**2+(1-x)*Z)
        require(now > x, "a true early receipt detects the fee")
        gr.close(later, x, "one step later the normalized receipt loses the fee")
    print("one step late: both normalized shares unchanged; delivered b power:", float(Z))


def returned(tail):
    # One joint input (x,x) per word. The left list is advanced, the
    # right one retained. Read the actual return bit before using any bill.
    return [int((tail[c], a, b) == (a, b, c))
            for a, b, c in product(range(4), repeat=3)]


def signed_answers(a, b):
    # Re-pair already read lists. No change to the physical wiring.
    def comparisons(right):
        return (sum(x and not y for x, y in zip(a, right)),
                sum(y and not x for x, y in zip(a, right)))
    direct = comparisons(b)
    other = comparisons(b[2:] + b[:2])
    require(direct == (2, 0) and other == (4, 2), "unsigned count changes")
    signed = direct[0] - direct[1]
    require(signed == other[0]-other[1], "signed count survives")
    print("direct / re-paired (10, 01):", direct, other, "signed:", signed)
    return signed

def action():
    # Interpolation is linear in the spectral price. Check the first
    # mismatch exactly, avoiding subtraction of almost equal floats.
    t, jp, j1 = sp.symbols("t jp j1")
    def polynomial(x, y):
        return sp.cancel(((x-p**2*y)*t + (p*y-x)*t**2)/(p-p**2))
    g = polynomial(jp, j1)
    for point, value in ((0, 0), (p, jp), (1, j1)):
        exact(sp.simplify(g.subs(t, point) - value))
    for n in (1, 2, 3):
        gap = sp.simplify((t**n-polynomial(p**n, 1)).subs(t, p**2))
        exact(gap - (p**6 if n == 3 else 0))
    require(float(z) == gr.z and abs(float(p) - gr.p) < 1e-15, "Book III scale")
    print("standalone gate: strict lower bound z^3 p^6 / 3 =", float(z**3*p**6/3))

    # The actual two complete clocks, with the original early and late
    # controls, both paid passes, all 33 copies and no change to their code.
    unit = np.arange(4)
    jmid, jwork = -math.log1p(-gr.z*gr.p), -math.log1p(-gr.z)
    prices = []
    tails = (unit, np.array([0, 2, 1, 3]))
    signed = signed_answers(*(returned(tail) for tail in tails))
    per_match = 2 * 33 * (6 - 4)
    for turn, tail in enumerate(tails):
        clock = gr.complete_birth([unit, unit, tail], turn, mode="port")
        actual = gr.whole_receipt(clock, turn)
        late_one_step(clock)
        n, m = int(clock["ones"]), int(clock["middle"])
        tr, tr2 = n + m*p, n + m*p**2
        combined = sp.expand(g).coeff(t, 1)*tr + sp.expand(g).coeff(t, 2)*tr2
        exact(sp.simplify(combined - n*j1 - m*jp))
        moment = float(33*combined.subs({jp: jmid, j1: jwork}))
        require(abs(actual - moment) < 1e-11, "complete feedback at each sign")
        prices.append((n, m, float(actual)))
    (n0, m0, j0), (n1, m1, j2) = prices
    require(m0 == m1 and 33*(n1-n0) == 264, "actual count with two passes")
    require(abs((j2-j0)/(per_match*jwork) - signed) < 1e-9, "response from old bits")
    print("both clocks (unit, birth p, feedback):", prices, "gain 264*j(1)")


if __name__ == "__main__":
    old_bit()
    one_hit()
    without_second()
    starts()
    custody()
    check_family()
    certificates()
    receipt_cuts()
    action()
