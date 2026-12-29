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


def main():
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
    print("PASS: all live transitions determined up to renaming states and exchanging inputs")


if __name__ == "__main__":
    main()
