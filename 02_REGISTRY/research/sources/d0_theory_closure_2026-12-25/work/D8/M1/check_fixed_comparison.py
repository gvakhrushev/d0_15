"""Finite tests for FIXED_COMPARISON_RU.md. --field also calls the original paid clock."""
from argparse import ArgumentParser
from fractions import Fraction as F
from itertools import product
from math import isqrt
import sys


def need(test, message):
    if not test:
        raise ArithmeticError(message)


bits = (0, 1)


def contact(a, move):
    """Two output reports on the two occupied settings c=0,1."""
    return tuple((c, a) if move else (a, c) for c in bits)


def tautology(a, receipt, r):
    """r=0 compares with incoming c. r=1 compares with incoming a."""
    return int(all(receipt[c][0] == (a if r else c) for c in bits))


def check_contacts():
    cases = 0
    for a, s0, s1, m, b in product(bits, repeat=5):
        moves = [m ^ b ^ (1-s) for s in (s0, s1)]
        rows = [contact(a, d) for d in moves]
        for c, j in product(bits, repeat=2):
            y, other = rows[j][c]
            need((y != other) == (a != c), "within-cut comparison survives even the swap")
            need(rows[j][a] == (a, a), "equal trial has identical labels")
        for r in bits:
            h0, h1 = [tautology(a, row, r) for row in rows]
            need((h0 ^ h1) == (s0 ^ s1), "a disagreement forces exactly one self-comparison")
            need((-1)**(b ^ m ^ r)*(h1-h0) == s0-s1, "both early signs")
        # All maps from the local output to the choice of reference.
        losses = []
        for choose in product(bits, repeat=2):
            h = [tautology(a, row, choose[row[a][0]]) for row in rows]
            losses.append(sum(h))
        need(min(losses) == int(s0 != s1), "local selector on diagonal")
        need(all(tautology(a, row, d) == 0 for d, row in zip(moves, rows)),
             "an informed selector can always change the question")
        need(sum(int(rows[0][c][0] != rows[1][c][0]) for c in bits) == (s0 != s1),
             "two first outputs determine the disagreement")
        cases += 1

    # Both versions swap. They retain the same genuine comparison, but
    # they fail the former literal request for the old letter at this port.
    for a in bits:
        swapped = contact(a, 1)
        need(tautology(a, swapped, 1) == 0 and swapped[1-a][0] != a,
             "the new criterion is strictly weaker than literal return")
    print("binary contacts", cases, "with both references and all four local policies")


def check_overlap():
    laws = [(F(i, 8), F(j, 8), F(8-i-j, 8)) for i in range(9) for j in range(9-i)]
    for u, v in product(laws, repeat=2):
        # D0=0,D1=1, the chosen bit is the proposed reference code.
        losses = [sum(u[k] if r else v[k] for k, r in enumerate(policy))/2
                  for policy in product(bits, repeat=3)]
        common = sum(min(x, y) for x, y in zip(u, v))
        need(min(losses) == common/2, "sharp overlap bound")
    print("receipt law pairs", len(laws)**2, "all eight deterministic decisions")


def check_tables():
    # One polarity half with three interior positions and one exempt position.
    # The second half is obtained by the reversible flip of the polarity.
    tables = list(product(bits, repeat=4))
    best = {}
    cases = 0
    for left, right in product(tables, repeat=2):
        totals = sum(left), sum(right)
        diff = totals[0]-totals[1]
        mismatch = sum(i != j for i, j in zip(left[:3], right[:3]))
        for early in product(bits, repeat=3):
            for reference in product(bits, repeat=3):
                signal = losses = 0
                for i, (b, r) in enumerate(zip(early, reference)):
                    a = i % 2
                    h0, h1 = (tautology(a, contact(a, b ^ (1-table[i])), r)
                              for table in (left, right))
                    signal += (-1)**(b ^ r)*(h1-h0)
                    losses += h0+h1
                need(signal == diff-(left[-1]-right[-1]), "signed estimate and omitted final place")
                need(abs(diff) <= 1+abs(signal) <= 1+mismatch <= 1+losses, "sharp bounds")
                best[totals] = min(best.get(totals, 6), losses)
                cases += 1
    need(len(best) == 25, "all table totals")
    for (u, v), loss in best.items():
        need(loss == max(0, abs(u-v)-1), "one reversed pair can hide in the last place")
    print("signed table tests", cases, "exact minima", len(best))


def observe_clock(original):
    """Read original.previous_letter's completed out arrays as in #646."""
    import numpy as np
    unit = np.arange(4)
    swap = unit[[0, 2, 1, 3]]
    clock = original.complete_birth([unit, swap], 1, mode="released")
    grown = original.complete_birth([unit, unit], 0, clock, (11, [unit, swap], 1), "released")
    observed = []

    def watch(frame, event, arg):
        if frame.f_code is not original.previous_letter.__code__:
            return None
        if event == "line":
            out = frame.f_locals.get("out")
            if out is not None and (not observed or observed[-1] is not out):
                observed.append(out)
        return watch

    saved = sys.gettrace()
    try:
        sys.settrace(watch)
        original.ordered_calls(grown, clock["ticks"])
    finally:
        sys.settrace(saved)
    need(len(observed) == 8, "all eight original permutations")
    return observed


def clock_checks(original):
    counts = []
    for mode, out in enumerate(observe_clock(original)):
        need(len(out) == 65536, "full old and fresh issue")
        for x, y in enumerate(out):
            need(out[y] == x and (x >> 9) == (y >> 9), "two releases and prefix")
            need(((x ^ (x >> 8)) & 1) == ((y ^ (y >> 8)) & 1), "all relational tests")
        if mode == 2:
            sample = [int(out[x]) for x in range(0x0B54, 0x0B58)]
            need(sample == [0x0B64, 0x0B65, 0x0A97, 0x0B97], "four signed words in the text")
        failures = 0
        for alpha in range(256):
            a = alpha & 1
            groups = []
            for version in bits:
                base = (alpha << 8) | 0x54 | (version << 1)
                raw = [int(out[base | c]) for c in bits]
                pair = tuple(((x >> 8) & 1, x & 1) for x in raw)
                need(pair in (contact(a, 0), contact(a, 1)), "the two allowed sources")
                groups.append((pair, raw[a]))
            first, second = groups[0][0], groups[1][0]
            need(first[a] == second[a] == (a, a), "local receipt, equal initial letters")
            loss = min(sum(tautology(a, row, decision[row[a][0]]) for row in (first, second))
                       for decision in product(bits, repeat=2))
            need(loss == int(first != second), "old holder cannot switch questions on the tie")
            if loss:
                failures += 1
                # An external reader of the entire current word has other inputs.
                need(groups[0][1] != groups[1][1], "full-record bypass is real")
        counts.append(failures)
    need(counts == [0, 0, 1, 255]*2, "source collisions on actual receipts")
    print("8 x 65536 within-cut comparisons preserved, forced ties by address", counts)


def wave_checks(m):
    for n in (1024, 4096, 16384):
        length = 16*n**12*isqrt(n)
        for defect in bits:
            read = m.original.mixed_wave(n, 21, -125, defect, centres=True)
            rows, slots, gain, _ = m.issued(n, m.markers, read)
            tolerance = F(slots, gain)
            forced = {}
            for i, pair in enumerate(rows):
                for sign, raw in zip((-1, 1), pair):
                    need(raw % 16 == 0, "integer differences")
                    # Bounds on the signed statistic. We do not simulate a
                    # microscopic assignment from knowledge of its total.
                    x = F(raw, gain)
                    scale = tolerance*(length-1)
                    lo, hi = (x-tolerance)/scale, (x+tolerance)/scale
                    if lo > 0 or hi < 0:
                        forced[i, sign] = 1 if lo > 0 else -1
                        need(min(abs(lo), abs(hi))*scale > F(19, 10), "finite discrepancy")
            want = {(1, -1): 1, (1, 1): -1, (5, -1): -1, (5, 1): 1} if defect else {}
            if not defect:
                need(not any(x for pair in rows for x in pair), "exact unperturbed wave")
            need(forced == want and len(rows) == 74 and all(len(row) == 2 for row in rows),
                 "all signed controls including the unperturbed wave")
            print("wave n", n, "defect", defect, "forced signs", forced)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--field", action="store_true", help="also run the original clock and wave")
    args = parser.parse_args()
    check_contacts()
    check_overlap()
    check_tables()
    if args.field:
        import check_m1 as m
        clock_checks(m.original)
        wave_checks(m)
