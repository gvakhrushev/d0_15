"""Finite cross-checks of the pathwise claims. All comparisons are integer."""
from collections import Counter
import json
from math import isqrt

from check_shared import (BASE, SLOW, FAST, LIMIT, WORDS, FIB, JOINT, ORDINARY, NEXT,
                          ZONES, check, fee, sharp)


def high(n, offset=0):
    """floor(beta*n - offset/100), truncated as in Lean."""
    def cut(value):
        return max(0, (2*value*n - offset*(BASE//100))//BASE)
    check(cut(SLOW) == cut(FAST), "ambiguous rounding", n, offset)
    return cut(SLOW)


def pin_prices():
    # Compute the available leaves recursively as a function of the
    # remaining budget. Count paths by individual names, not zonal weights.
    paths = {x: 1 for x in NEXT}
    cap = [1, 1]
    while cap[-1] <= max(row[LIMIT]**2 for row in WORDS.values()):
        cap.append(cap[-1]+cap[-2])
    check(cap[1:] == FIB[2:len(cap)+1], "leaf capacity")
    chosen = Counter()
    spans = 0
    for t in range(1, LIMIT+1):
        paths = {x: sum(paths[y] for y in NEXT[x]) for x in paths}
        for x, count in paths.items():
            p = JOINT[x[0]][t]
            check(count == WORDS[x[0]][t], "folded multiplicity")
            check(cap[p+1] < count**2 <= cap[p+2], "joint price")
        for z, left, right in (("a", 108, 4), ("c", 158, 54)):
            p = JOINT[z][t]*BASE
            check(2*FAST*t - left*(BASE//100) < p < 2*SLOW*t - right*(BASE//100),
                  "zone band", t, z)
        z = "a" if JOINT["a"][t]*BASE + 54*(BASE//100) <= 2*SLOW*t else "c"
        check(t > 1 or z == "a", "one legal transition")
        chosen[z] += 1
        for n in range(1, LIMIT+1-t):
            check(JOINT[z][t]+1+JOINT["c"][n] <= JOINT[z][t+n], "bump", z, t, n)
            spans += 1
    return {"dates": dict(chosen), "lengths": LIMIT, "transfer_intervals": spans}


def path(z, length, last):
    """Any legal word of prescribed positive length and end zone."""
    marks = [z]
    for i in range(1, length):
        avoid = last if i+1 == length else ""
        marks.append(next(s for s in ZONES if s not in (marks[-1], avoid)))
    marks.append(last)
    return marks


def needed(f, z, i, j, prices=JOINT):
    return max(f[t]+prices[z[t]][j-t] for t in range(i+1))


def fill(f, z, i):
    # Independent test at every new step. Impose even the constraints
    # introduced *after* i, and try ticks from zero up to first success.
    moved = f[:i+1]
    for j in range(i+1, len(f)):
        total = moved[-1]
        for t in range(j):
            while total-moved[t] < JOINT[z[t]][j-t]:
                total += 1
        check(total == needed(f, z, i, j) <= f[j], "one extension", i, j)
        check(any(moved[t]+JOINT[z[t]][j-t] == total for t in range(j)), "last tick")
        moved.append(total)
    return moved


def misses(depth=84):
    checked = 0
    for t in range(1, depth+1):
        z0 = "a" if JOINT["a"][t]*BASE + 54*(BASE//100) <= 2*SLOW*t else "c"
        z = path(z0, t, "c")
        z += ["ab"[i % 2] for i in range(depth-t)]
        check(all(a != b for a, b in zip(z, z[1:])), "legal edges")
        f = JOINT[z0][:depth+1]
        f[t] += 1
        for j in range(1, depth+1):
            check(f[j] >= needed(f, z, j-1, j), "solvent")
            for i in range(j):
                check(f[j]-needed(f, z, i, j) == int(t == j), "one missing endpoint", t, i, j)
                checked += 1
    return {"omitted_dates": depth, "tested_windows": checked}


def accounts(depth=92):
    z = ["ac"[i % 2] for i in range(depth+1)]
    f = [high(i)+3*isqrt(i) for i in range(depth+1)]
    low = [high(i, 1) for i in range(depth+1)]
    top = [high(i) for i in range(depth+1)]
    loose = [j for j in range(1, LIMIT+1) if high(j) > high(j, 1)]
    check(loose and all(high(j)-high(j, 1) <= 1 for j in loose), "one tick")
    check(high(1)+1+JOINT["c"][3] < JOINT["a"][4] == high(1)+2+JOINT["c"][3],
          "both bridge ticks needed")
    windows = 0
    for n in range(1, depth+1):
        for i in range(n):
            check(low[n] >= top[i]+JOINT[z[i]][n-i], "independent date choices")
    for i in (0, 1, 7, 16, 35, 63):
        g = [pay-max(isqrt(j)-isqrt(i), 0) for j, pay in enumerate(f)]
        check(g[:i+1] == f[:i+1], "same state")
        for j in range(1, depth+1):
            check(f[j]-f[j-1] >= g[j]-g[j-1], "no later repayment")
            check(g[j] >= needed(g, z, j-1, j), "old reserve")
        for j in range(depth+1):
            for stop in range(j, depth+1):
                for prices in (JOINT, ORDINARY):
                    a = needed(f, z, j, stop, prices)-f[j]
                    b = needed(g, z, j, stop, prices)-g[j]
                    check(a == b, "old permission changed", i, j, stop)
                    windows += 1
        for u in (g, f):
            m = fill(u, z, i)
            check(m[i+1:] == fill(m, z, i)[i+1:], "not idempotent")
    return {"same_old_thresholds": windows, "bridge": [high(1), JOINT["c"][3], JOINT["a"][4]],
            "loose_dates": loose, "depth": depth}


def spellings(source, target, level):
    """One leaf per packet. Left costs one, right costs two."""
    tail = [x for x in source if x != target]
    check(0 <= level < len(tail), "level")
    table = {"0"*(level+1): target}
    for i in range(level):
        table["0"*i+"10"] = tail[i]
    # A binary comb for the remaining right subtree.
    prefix = "0"*level+"10"
    for label in tail[level:-1]:
        table[prefix+"0"] = label
        prefix += "10"
    table[prefix] = tail[-1]
    check(len(table) == len(set(table.values())) == len(source), "leaf per name")
    check(set(table.values()) == set(source), "covered")
    words = sorted(table)
    check(not any(y.startswith(x) for x, y in zip(words, words[1:])), "prefix")
    return table


def read(tape, tree):
    code, = [s for s in tree if tape.startswith(s)]
    return tree[code], tape[len(code):]


def witness(expensive, cheap, expected):
    # K=2. At cut zero the first issued packet starts at position 4.
    names = [(u, v) for u in NEXT["a", 0] for v in NEXT[u]]
    target = (("c", 0), ("a", 0))
    left = spellings(names, target, expected)
    right = spellings(names, target, 0)
    letters = [next(s for s, x in tree.items() if x == target) for tree in (left, right)]
    written = "10"+"".join(letters)
    seed = "100"
    x, tail = read((written+seed)[2:], left)
    y, rest = read(tail, right)
    check((x, y, rest) == (target, target, seed), "stale copy")
    charge = len(written)+2
    check(charge == expected+6, "decoder work")
    debit = JOINT["a"][7]+2+charge
    # The reserve costs P+2. Only one two-tick opening on the other side.
    check(cheap+2 < debit == expensive+2, "one tick changes the test")
    check(cheap+4 >= debit, "second opening would hide the distinction")
    check(cheap+2 >= debit-2, "omitting handling would hide the distinction")
    return {"pair_fee": charge, "coded_lengths": list(map(len, letters)),
            "expensive": expensive, "cheap": cheap, "level": expected, "full_debit": debit}


def panel():
    sizes = {s: sum(len(NEXT[u]) for u in NEXT[s, 0]) for s in ZONES}
    check(sizes == {"a": 502, "b": 476, "c": 458}, "packet sizes")
    for s, size in sizes.items():
        labels = [(u, v) for u in NEXT[s, 0] for v in NEXT[u]]
        check({j % size for j in range(502)} == set(range(size)), "menu")
        for level in range(457):
            x = labels[level]
            book = spellings(labels, x, level)
            check(book["0"*(level+1)] == x, "wrong address")
    cases = 0
    levels = Counter()
    for N in range(7, 32):
        # All integer quotes within the wider analytic 1.9 band.
        for B in range(high(2*N)-2, high(2*N)+4):
            if not (4*N*SLOW-19*BASE//10 < B*BASE < 4*N*FAST+19*BASE//10):
                continue
            for w in range(49):
                if 2*(w+3) >= N:
                    continue
                for extra in range(49-w):
                    base = JOINT["a"][N]+w+extra
                    ell = B+1-base-6
                    check(0 <= ell <= 456, "menu does not cover the threshold")
                    levels[ell] += 1
                    for gap in (0, 1, 2, 3, 50, 1000):
                        # Search the whole menu by intersecting the possible
                        # integer thresholds with (B, B+gap].
                        lo = max(6, B+1-base)
                        hi = min(462, B+gap-base)
                        check((lo <= hi) == (gap > 0), "frozen equivalence")
                        cases += 1
    check(JOINT["a"][7] == 89 and JOINT["a"][14] == high(14) == 179, "window")
    # An exact rooted history from zone a can postpone this payment.
    check(all(JOINT["a"][j] + JOINT["ac"[j%2]][14-j] <= 179 for j in range(14)),
          "same solvent past")
    return {"sizes": sizes, "menu": 502*457, "parameters_checked": cases,
            "levels_used": [min(levels), max(levels)], "reserved": JOINT["a"][7]+2,
            "one": witness(180, 179, 85), "permanent": witness(188, 187, 93)}


def two_readings():
    # Coarse public upper bounds on packet charges suffice for this arithmetic.
    K, w, N, L = 32, 2, 177, 266
    check(K*(w+3)+2*(w+4) <= N < K*(w+4) and 2*L == 3*N+1, "paired dates")
    records = 0
    for i in range(96):
        for extra in (0, 2, 3):
            def total(t):
                return high(t)+extra*isqrt(t)
            measured = []
            for start, period, count in ((i, L, 1), (i+1, N, w+4)):
                for m in range(1, count+1):
                    j = (K*m-1)//period+1
                    known = fee(WORDS["a"][period]**2)+w*j+2*(ORDINARY["a"][K]+6)*m-2*(m-j)
                    paid = total(start+period*(j+1))-total(start)
                    cutoff = paid-known
                    check(cutoff >= 0 and paid < known+cutoff+1, "load threshold")
                measured.append(cutoff+known)
            check(measured[0]-measured[1] == total(i+1)-total(i), "one step")
            records += 1
    return {"readings": records, "date": 2*L, "periods": [L, N]}


if __name__ == "__main__":
    sharp()
    print(json.dumps({"prices": pin_prices(), "omission": misses(), "alternatives": accounts(),
                      "frozen": panel(), "measurement": two_readings()}, sort_keys=True, indent=2))
