#!/usr/bin/env python3
"""Identify a deterministic reader solely from comparison_trials.csv.

No import of the instrument, the coordinate, the desired states or the
proposed rule. Numbering by first use factors out permutations, never a
choice of line. A state chooses one letter on tape 0 or 1, or waits one
tick. The successor can be any working state or an immediate refutation.
"""
import csv
from pathlib import Path

FILE = Path(__file__).with_name("comparison_trials.csv")
SILENT = -1
STOP = -1
WAIT = 2


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def records(horizon=126):
    require(horizon in (12,126), "unrecognized experiment")
    with FILE.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        require(next(reader) == ["prefix_1", "repeat_1", "prefix_2", "repeat_2",
                                 "refutation", "short_ticks", "long_ticks"], "header")
        data = {}
        seen = set()
        for w, a, v, b, bit, short, long in reader:
            for stem, tail in ((w, a), (v, b)):
                require(tail in {"A", "B"} and len(stem) <= 3 and
                        set(stem) <= {"A", "B"} and not stem.endswith(tail), "noncanonical tape")
            pair = ((w, a), (v, b))
            require(pair not in seen and bit in {"0", "1"}, "repeated or invalid test")
            seen.add(pair)
            deadline = short if horizon == 12 else long
            if deadline:
                limit = int(deadline)
                require(0 < limit <= horizon, "bad clock")
                require(bit == "1" or limit == horizon, "short silence needs a separate test")
                data[pair] = limit if bit == "1" else SILENT
        return data


def read(tape):
    w, tail = tape
    return (w[0], (w[1:], tail)) if w else (tail, tape)


def positions(tests):
    """All suffix pairs, including both independent advances."""
    tails = set(tests)
    while True:
        extra = {(read(x)[1], y) for x,y in tails} | {(x, read(y)[1]) for x,y in tails}
        if extra <= tails:
            break
        tails.update(extra)
    index = {p: i for i,p in enumerate(sorted(tails))}
    moves = []
    for x, y in sorted(tails):
        a, u = read(x)
        b, v = read(y)
        moves.append(((int(a == "B"), index[u,y]), (int(b == "B"), index[x,v]),
                      (0, index[x,y])))  # wait: no change of tapes
    return moves, [(limit, index[pair]) for pair, limit in sorted(tests.items())]


def identify(tests, capacity=9, horizon=126):
    """A positive label means reject by the stated tick. A negative one
    means remain silent up to the observation horizon, with no later test.
    """
    require(capacity >= 1 and horizon > 0, "nonpositive resource")
    moves, trials = positions(tests)
    states = [[None, None, None]]  # action, successor on A/wait, successor on B
    solutions = []
    nodes = 0

    def scan():
        nonlocal nodes
        nodes += 1
        silent = [{} for _ in states]
        reject = [{} for _ in states]
        needs = {}
        for outcome, pos in trials:
            keep = outcome == SILENT
            time = horizon if keep else min(outcome, horizon)
            q, visited = 0, set()
            while True:
                # Reaching the same state on the same remaining pair fixes
                # its time to rejection. Keep the tightest two bounds on it.
                if keep:
                    if time >= reject[q].get(pos, horizon+1):
                        return
                    if (q, pos) in visited:
                        break
                    silent[q][pos] = max(time, silent[q].get(pos, 0))
                else:
                    if time <= silent[q].get(pos, 0) or (q, pos) in visited:
                        return
                    reject[q][pos] = min(time, reject[q].get(pos, horizon+1))
                visited.add((q, pos))
                action = states[q][0]
                if action is None:
                    needs.setdefault((q, 0), []).append((keep, time, pos))
                    break
                symbol, pos = moves[pos][action]
                time -= 1+symbol
                if time < 0:
                    if not keep:
                        return
                    break  # the letter does not finish within the silent test
                dest = states[q][1+symbol]
                if dest is None:
                    needs.setdefault((q, 1+symbol), []).append((keep, time, pos))
                    break
                if dest == STOP:
                    if keep:
                        return
                    break
                if time == 0:
                    if not keep:
                        return
                    break
                q = dest

        if not needs:
            # Preserve any unknown entries. A partial solution is a family
            # of completions and must never pass as a unique full machine.
            solutions.append(tuple(tuple(row) for row in states))
            return

        # This order only chooses which unknown entry to branch on.
        def order(item):
            (q, slot), group = item
            first = min((t for k,t,_ in group if not k), default=horizon+1)
            return first, -len(group), q, slot

        (q, slot), group = min(needs.items(), key=order)
        if slot == 0:
            for action in (0, 1, WAIT):
                states[q][slot] = action
                scan()
        else:
            if all(not k for k,_,_ in group):
                states[q][slot] = STOP
                scan()
            if all(k or t > 0 for k,t,_ in group):
                for dest in range(len(states)):
                    if all(t < reject[dest].get(p, horizon+1) if k else t > silent[dest].get(p, 0)
                           for k,t,p in group):
                        states[q][slot] = dest
                        scan()
                # All not-yet-reached states are interchangeable. Their
                # instructions and outgoing edges will be chosen later.
                if len(states) < capacity:
                    states[q][slot] = len(states)
                    states.append([None, None, None])
                    scan()
                    states.pop()
        states[q][slot] = None

    scan()
    return nodes, solutions


def canonical(rows):
    """Breadth-first labels from the initial state. Output 0, 1 or WAIT."""
    found = [0]
    result = []
    for q in found:
        action, a, b = rows[q]
        require(action in (0,1,WAIT), "unconstrained choice")
        row = [action]
        for dest in ((a,) if action == WAIT else (a,b)):
            require(dest is not None, "unconstrained edge")
            if dest != STOP and dest not in found:
                found.append(dest)
            row.append(STOP if dest == STOP else found.index(dest))
        result.append(tuple(row))
    require(len(found) == len(rows), "unreachable allocated state")
    return tuple(result)


def small_check():
    """Check the search against all labelled two-state tables.
    The second label is unique once the initial state has been called 0.
    This tests finite silence, unfinished B, loops and partial solutions.
    """
    from itertools import product
    rows = [(a,u,v) for a,u,v in product((0,1), (-1,0,1), (-1,0,1))]
    rows += [(WAIT,u,None) for u in (-1,0,1)]
    tapes = [("", "A"), ("", "B"), ("A", "B"), ("B", "A")]
    pairs = list(product(tapes, repeat=2))

    def verdict(program, x, y, h):
        q, time = 0, 0
        while time < h:
            cmd, a, b = program[q]
            letter = "A"
            if cmd == 0:
                letter, x = read(x)
            if cmd == 1:
                letter, y = read(y)
            time += 2 if letter == "B" else 1
            q = a if letter == "A" else b
            if q == STOP:
                return time <= h
        return False

    def matches(partial, complete):
        return all(c is None or c == m
                   for row, truth in zip(partial, complete) for c,m in zip(row, truth))

    total = 0
    programs = list(product(rows, repeat=2))
    require(len(programs) == 441, "two-state machines")
    for h in (1,3,6):
        answers = {}
        for program in programs:
            flags = tuple(verdict(program,x,y,h) for x,y in pairs)
            answers.setdefault(flags, set()).add(program)
        for flags, models in answers.items():
            test = {pair: h if bit else SILENT for pair,bit in zip(pairs, flags)}
            _, leaves = identify(test, capacity=2, horizon=h)
            recovered = {p for p in programs if any(matches(l,p) for l in leaves)}
            require(recovered == models, ("lost or invented assignment", h, flags))
        total += len(answers)
    return total


def register_probes():
    """Supplement the short bank. Forecasts never enter the search or
    the elimination of competitors. Only repeatability of each bit is used.
    """
    base = {(x, y, 12 if t == SILENT else t): int(t != SILENT)
            for (x, y), t in records(12).items()}
    extra = {}
    with FILE.with_name("register_trials.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        require(next(reader) == ["prefix_1", "repeat_1", "prefix_2", "repeat_2",
                                 "ticks", "forecast"], "register probe header")
        for w, a, v, b, ticks, bit in reader:
            for stem, tail in ((w, a), (v, b)):
                require(tail in {"A", "B"} and set(stem) <= {"A", "B"} and
                        not stem.endswith(tail), "noncanonical register tape")
            key = (w, a), (v, b), int(ticks)
            require(key not in base and key not in extra and 1 <= int(ticks) <= 12
                    and bit in {"0", "1"}, "invalid or repeated cutoff")
            extra[key] = int(bit)
    probes = {**base, **extra}
    require(len(base) == 16 and len(extra) == 21, "register cutoff count")
    require(all(probes.get((y,x,t)) == bit for (x,y,t),bit in probes.items()),
            "both orientations of every register probe")
    return probes


def first_stop(table, row, x, y, ticks):
    """Use row once, then resume table on the unread suffixes."""
    used = 0
    while used < ticks:
        symbol = "A"
        if row[0] == 0:
            symbol, x = read(x)
        if row[0] == 1:
            symbol, y = read(y)
        used += 1 + int(symbol == "B")
        q = row[1 + int(symbol == "B")]
        if q == STOP:
            return used if used <= ticks else None
        row = table[q]
    return None


def reached(table, depth):
    """One access per live state, extended by up to depth further commands."""
    def successors(q, u, v):
        line, a, b = table[q]
        for symbol, dest in (("A",a), ("B",b)):
            if dest != STOP:
                yield dest, (u+symbol if line == 0 else u), (v+symbol if line == 1 else v)

    access = {0: ("", "")}
    for q in range(len(table)):
        for dest, u, v in successors(q, *access[q]):
            access.setdefault(dest, (u,v))
    contexts = {(q, *pair) for q,pair in access.items()}
    for _ in range(depth):
        contexts |= {next_row for ctx in contexts for next_row in successors(*ctx)}
    return contexts


def tight_probes(deadline):
    # A B^infty against B A B^infty, in both orders.
    pair = (("A","B"),("BA","B"))
    probes = {(x, y, deadline if (x,y) in (pair, pair[::-1]) else 12 if t == SILENT else t):
              int(t != SILENT) for (x,y),t in records(12).items()}
    require(sum(t for _,_,t in probes) == 152 + 2*deadline, "two earlier deadlines")
    return probes


def export_probes(variant):
    """Give the observer the schedule. The reader gets only the two tapes."""
    import sys
    base = tight_probes(12 if variant == "extended" else int(variant))
    bank = register_probes() if variant == "extended" else base
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["prefix_1", "repeat_1", "prefix_2", "repeat_2", "ticks",
                     "required_bit", "forecast_only"])
    for (x,y,t),bit in sorted(bank.items()):
        writer.writerow([*x, *y, t, base.get((x,y,t), ""), "" if (x,y,t) in base else bit])


def edge_rows(table, deadline):
    """Reach a chosen write from the rounded machine. Change a single
    subsequent row, then resume rounding. The device never sees a cutoff.
    """
    probes = tight_probes(deadline)
    target = {(-1,""): 0}  # reset
    for q, (_, a, b) in enumerate(table):
        for letter, dest in (("A",a),("B",b)):
            if dest != STOP:
                target[q,letter] = dest
    require(len(target) == 13, "reset and twelve non-terminal writes")
    contexts = {edge: set() for edge in target}
    work = 0
    for (x, y, ticks), bit in probes.items():
        stop = first_stop(table, table[0], x, y, ticks)
        require(int(stop is not None) == bit, "earlier observation of the same result")
        work += stop or ticks
        # A delay after a matched A,A can never affect a positive trial.
        if bit:
            require(read(x)[0] != read(y)[0], "refutation follows an immediate mismatch")
        else:
            require(x == y or {x,y} == {("A","B"),("B","A")}, "equal silent control")
        edge = (-1,"")
        while edge in target and ticks > 0:
            contexts[edge].add((x,y,ticks,bit))
            q = target[edge]
            if table[q][0] == 0:
                letter, x = read(x)
            else:
                letter, y = read(y)
            ticks -= 1 + int(letter == "B")
            edge = q, letter
    require(work == 150, "time to verdict or cutoff")
    allowed = {e: {row for row in local_rows(table)
                   if all(int(first_stop(table,row,x,y,t) is not None) == bit
                          for x,y,t,bit in witnesses)}
               for e,witnesses in contexts.items()}
    require(all(table[q] in allowed[e] for e,q in target.items()), "preserve intended row")
    separation = all(allowed[e].isdisjoint(allowed[f])
                     for e in target for f in target if target[e] != target[f])
    common = all(set.intersection(*(allowed[e] for e in target if target[e] == i))
                 == {table[i]} for i in range(9))
    if deadline in (8,9):
        require(separation and common, "different destinations and all incoming writes")
        require(sorted(map(len,allowed.values())) == [1]*9+[2,2,9,14],
                "thirteen substitution sets")
    else:
        require(not separation and not common, "this proof stops at the weaker deadline")


def extra_pause(table):
    """Sharp failure above 17r - eta for the sixteen tested pairs."""
    from fractions import Fraction as F
    for L, eta in ((F(71,4), F(0)), (F(17), F(1,2)), (F(33,2), F(3,4))):
        r = F(1)
        w = (r-eta + L-16*r)/2
        marks = [F(0)] + [w+(L-w)*i/8 for i in range(1,9)]
        require(w+eta > r and marks[-1] == L and marks[1] > w+2*r and
                all(y-x > 2*r for x,y in zip(marks[1:],marks[2:])), "extra nominal write")
        nominal, heads = F(0), [0,0]
        for t in range(1, 31):
            x = nominal + eta
            if r < x <= w+r:
                nominal = F(0)
            else:
                q, = [i for i,m in enumerate(marks) if abs(x-m) <= r]
                line, dest, _ = table[q]
                heads[line] += 1
                nominal = w if dest == 0 else marks[dest]
            if t % 3 == 0:
                require(heads == [t//3]*2 and nominal == 0 and t-2*min(heads) == t//3,
                        "unbounded unconfirmed work on A,A")


def local_rows(table):
    from itertools import product
    labels = range(STOP, len(table))
    rows = {(a, u, v) for a in (0,1) for u,v in product(labels, repeat=2)}
    rows |= {(WAIT, u) for u in labels}
    return rows


def row_controls(table, probes):
    """Every one-step substitution, followed by the same rounded reader.
    A test is usable at a prefix only when both consumed words agree.
    """
    require(len(table) == len(set(table)) == 9 and all(t[0] != WAIT for t in table),
            "nine pairwise distinct live rows")
    rows = local_rows(table)
    require(len(rows) == 210 and set(table) <= rows, "all local commands")
    observed = {p: int(first_stop(table,table[0],*p) is not None) for p in probes}
    require(observed == probes, "forecast mismatch at a measured cutoff")
    budgets = {}
    for x,y,t in probes:
        budgets[x,y] = max(t, budgets.get((x,y), 0))
    gross = sum(budgets.values())
    work = sum(first_stop(table,table[0],x,y,t) or t for (x,y),t in budgets.items())
    require((len(budgets),gross,work) == (31,311,285), "joint measurement time")
    contexts = reached(table, 2)
    require([len(reached(table,k)) for k in range(3)] == [9,13,19], "all written prefixes")
    for q,u,v in contexts:
        elapsed = len(u+v) + (u+v).count("B")
        possible = rows.copy()
        for ((w,a),(s,b),ticks), bit in observed.items():
            left, right = w+a*ticks, s+b*ticks
            if ticks <= elapsed or not left.startswith(u) or not right.startswith(v):
                continue
            x, y = (left[len(u):],a), (right[len(v):],b)
            possible = {r for r in possible if
                        int(first_stop(table,r,x,y,ticks-elapsed) is not None) == bit}
        require(possible == {table[q]}, ("ambiguous transition", q, u, v, possible))
    return len(contexts)*(len(rows)-1)


def hidden_drift(table, horizon):
    """Width 17, test radius 1. An actual scalar stores a slow drift.
    Bounds apply to every error in [-1,1]. The witness uses +1 afterwards.
    """
    from fractions import Fraction as F
    a = F(1, 17)
    eps = a / (4*horizon)
    marks = [(2+2*a)*i for i in range(9)]
    require(marks[-1]+a == 17 and all(x+a+1 < y-1 for x,y in zip(marks,marks[1:])),
            "separate perturbed readings")
    # For any error, the visible excess is at most the nominal offset.
    # Before horizon commands it cannot reach the waiting threshold a/2.
    require(horizon*eps < a/2 and horizon >= 12, "all cutoffs protected")
    nominal = marks[0]
    ticks = 0
    heads = [0,0]
    for block in range(1, 5):
        for _ in range(2*horizon+1):
            actual = nominal + 1
            match = [i for i,m in enumerate(marks) if m-1 <= actual <= m+a+1]
            require(len(match) == 1, "the signal alone selects a row")
            q, = match
            excess = max(0, actual-marks[q]-1)
            if excess >= a/2:
                nominal = marks[q]
            else:  # A on both inputs
                line, dest, _ = table[q]
                require(dest != STOP, "equal pair")
                heads[line] += 1
                nominal = marks[dest]+min(a,excess+eps)
            ticks += 1
        require(heads == [horizon*block]*2 and nominal == marks[0] and
                ticks-2*min(heads) == block, "one extra tick per cycle")


def check_register(tables):
    probes = register_probes()
    total = 0
    for table in tables:
        total += row_controls(table, probes)
        for deadline in range(8, 13):
            edge_rows(table, deadline)
        extra_pause(table)
        for t in (12, 37, 100):
            hidden_drift(table, t)
    require(total == 7942, "all alternatives in both orientations")
    print("register: 16 cutoffs, 13 incoming writes, separation and intersection at 8 and 9")
    print("register: 31 pairs, 37 cutoffs, 19 contexts per orientation,",
          total, "substitutions excluded, full-radius drift verified")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", choices=("8", "9", "extended"),
                        help="print a register test as CSV without running the search")
    opts = parser.parse_args()
    if opts.export:
        export_probes(opts.export)
        return
    print('two-state verdict profiles', small_check(), flush=True)
    before = None
    for t in (126, 12):
        data = records(t)
        nodes, solutions = identify(data, horizon=t)
        print("horizon", t, "trials", len(data), "partial assignments", nodes,
              "terminal tables", len(solutions), flush=True)
        tables = [canonical(rows) for rows in solutions]
        for table in tables:
            print(table)
        require(len(tables) == 2 and all(len(row) == 9 for row in tables), "two full tables")
        mirror = tuple(((1-q[0] if q[0] != WAIT else WAIT), *q[1:]) for q in tables[0])
        require(tables[1] == mirror, "not related by swapping the lines")
        require(before is None or set(before) == set(tables), "different machines at short cutoff")
        before = tables
    check_register(tables)
    print("PASS: all live transitions determined up to renaming states and exchanging inputs")


if __name__ == "__main__":
    main()
