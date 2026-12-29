#!/usr/bin/env python3
"""Streaming comparison on two actual golden tapes. Exact adversarial checks.

Only the phase and the instruction are available to the controller. The
external replay keeps the read words to test the controller independently.
"""
import argparse
from itertools import product

from check_continuation import current_depth
from check_observations import interval
from check_precision_cost import length, require


def machine(first, second):
    """Commands in a cycle: L expects a B, R expects an A, W waits.
    The first input is physically left of the other after A/B, right after B/A.
    A record (line, actions) charges one letter on that line, or an idle.
    Missing transitions immediately refute. The rejecting sink is not live.
    """
    table = {
        "start": (0, {"A": "A", "B": "B"}),
        "A": (1, {"A": "start", "B": (0, 0)}),
        "B": (1, {"B": "start", "A": (1, 0)}),
    }
    for i, cycle in enumerate((first, second)):
        require(set("LR") <= set(cycle) <= set("LRW"), "both sides revisited")
        for k, instruction in enumerate(cycle):
            line, letter = {"L": (i, "B"), "R": (1-i, "A"), "W": (None, "")}[instruction]
            table[i, k] = (line, {letter: (i, (k+1) % len(cycle))})
    return table


def children(table, q, x, y):
    line, targets = table[q]
    for a in (("A", "B") if line is not None else ("",)):
        u = x+a if line == 0 else x
        v = y+a if line == 1 else y
        dest = targets.get(a)
        gap = current_depth(u, v)
        require((gap is None) == (dest is None), ("strict refutation", x, y, line, a))
        yield dest, u, v, length(a) if a else 1, gap


def signature(u, v):
    """Non-refutations on (A∞,A∞), (A∞,B∞), (B∞,A∞), (B∞,B∞)."""
    return tuple(int(x == y) for x in interval(u) for y in interval(v))


def tree(table, limit=12):
    times = [0]*(limit+1)
    roles = {}

    def visit(q, x, y, t, h):
        require(t < 12*limit+20, ("motion stalled", q))
        require(roles.setdefault(q, signature(x, y)) == signature(x, y), "residual role")
        for dest, u, v, step, new in children(table, q, x, y):
            top = limit if new is None else min(new, limit)
            for k in range(h+1, top+1):
                times[k] = max(times[k], t+step)
            if top < limit:
                visit(dest, u, v, t+step, new)

    visit("start", "", "", 0, 0)
    require(len(roles) == len(table), "reachability")
    require(set(roles.values()) == {
        (1, 0, 0, 1), (1, 0, 0, 0), (0, 0, 0, 1),
        (0, 0, 1, 0), (0, 1, 0, 0),
    }, "five different four-corner tests")
    return times[1:]


def graph(table):
    """Scan simple paths. Include every compatible live edge and back edge."""
    witnesses = []
    bound = 0

    def visit(q, x, y, t, path, states):
        nonlocal bound
        h = current_depth(x, y)
        paid = length(x)+length(y)
        if q in states:
            old_x, old_y, old_t, old_h, old_step = states[q]
            old_paid = length(old_x)+length(old_y)
            wasted = t-old_t-paid+old_paid
            drift = length(x)-length(y)-length(old_x)+length(old_y)
            if wasted or (isinstance(q, tuple) and drift):
                witnesses.append((path, old_step))
            else:
                require(t-2*h == old_t-2*old_h, "cannot remove this cycle")
            return
        bound = max(bound, t-2*h)
        require(len(states) < len(table), "simple path")
        states[q] = (x, y, t, h, len(path))
        for dest, u, v, cost, _ in children(table, q, x, y):
            if dest is not None:
                visit(dest, u, v, t+cost, path+[(q, dest, u[len(x):], v[len(y):], cost)], states)
        del states[q]

    visit("start", "", "", 0, [], {})
    if not witnesses:
        require(bound <= 2*(len(table)-1), "finite simple-path cap")
        return bound

    # Pump a concrete cycle. Coordinates at large word lengths are
    # bounded using twice the shorter prefix length plus two. The first
    # two turns are compared against exact, closed intervals.
    path, m = witnesses[0]
    n = len(table)
    require(m < len(path) <= n, "short witness")
    q, x, y, t = "start", "", "", 0
    history = path[:m]+path[m:]*(4*n)
    require(len(history) <= 4*n*n, "finite obstruction")
    for pos, (src, dest, a, b, cost) in enumerate(history):
        require(src == q and table[src][1][a+b] == dest, "replayed commands")
        q, x, y, t = dest, x+a, y+b, t+cost
        if pos < len(path)+len(path)-m:
            require(current_depth(x, y) is not None, "must remain compatible")
    require(t-2*min(length(x), length(y))-2 > 2*(n-1), "unbounded loss")
    return None


def parity_machine():
    """One extra parity bit in the common-prefix state, no free outside clock."""
    table = machine("LRR", "LRR")
    for parity, label in enumerate(("start", "odd")):
        other = "odd" if not parity else "start"
        a, b = "A"+str(parity), "B"+str(parity)
        table[label] = (0, {"A": a, "B": b})
        first = 0 if parity else 1  # first read at contact, LRR or RRL
        table[a] = (1, {"A": other, "B": (0, first)})
        table[b] = (1, {"A": (1, first), "B": label})
    del table["A"], table["B"]
    return table


def schedule(selected, limit):
    """Choose fast levels from the initial task, then read a single stream."""
    times = [0]*(limit+1)

    def visit(x, y, h, turn=None):
        if turn is None:
            line = int(len(x) != len(y))
        else:
            lower, j, k = turn
            path = "RRL" if j in selected else "LRR"
            line = lower if path[k] == "L" else 1-lower
        for a in "AB":
            u, v = (x+a, y) if line == 0 else (x, y+a)
            depth = current_depth(u, v)
            top = limit if depth is None else min(depth, limit)
            t = length(u)+length(v)
            for goal in range(h+1, top+1):
                times[goal] = max(times[goal], t)
            if top == limit:
                continue
            if turn is not None:
                new = (lower, j+2, 0) if k == 2 else (lower, j, k+1)
            elif len(u) == len(v) and u != v:
                new = (int(u > v), length(u[:-1])+2, 0)
            else:
                new = None
            visit(u, v, top, new)

    visit("", "", 0)
    return tuple(times[1:])


def frontier(limit=8):
    """Compare every non-dominated bound with the unrestricted decision tree.
    The three possibilities per level are the individual lower bound, one
    extra tick, and the cost of giving priority to the next level.
    """
    from check_continuation import feasible
    profiles = []
    for bits in product((0, 1), repeat=limit):
        if bits[0]+bits[1] != 1 or any(x+y > 1 for x,y in zip(bits, bits[1:])):
            continue
        selected = {j+1 for j,b in enumerate(bits) if b}
        deadlines = tuple(2*j+4+int(j+1 in selected)-int(j in selected)
                          for j in range(1, limit+1))
        require(schedule(selected, limit) == deadlines, "controlled exchange of one tick")
        require(sum(deadlines) == limit*(limit+1)+4*limit-bits[0], "cancellation")
        require(feasible(tuple(enumerate(deadlines, 1))), "arbitrary line selection")
        for k in range(limit):
            lowered = tuple((j, t-int(j == k+1)) for j,t in enumerate(deadlines, 1))
            require(not feasible(lowered), ("dominated schedule", selected, k))
        profiles.append(deadlines)
    # Every bound in the box satisfying the two local conditions dominates
    # at least one profile. A looser deadline can always be truncated to +5.
    for ds in product((3,4,5), repeat=limit):
        permitted = all(y != 3 or x >= 5 for x,y in zip(ds, ds[1:]))
        covered = any(all(cost <= 2*i+d for i, (d,cost) in enumerate(zip(ds, row), 1))
                      for row in profiles)
        require(permitted == covered, "complete upper set")
    return len(profiles), 3**limit


def ray(prefix, tail):
    """One finite stem followed by a single letter forever."""
    return prefix.rstrip(tail), tail


def value(s):
    w, a = s
    return interval(w)[int(a == "B")]


def both(pairs):
    return pairs | {(v, u) for u, v in pairs}


def experiments():
    base = {("", ""), ("A", ""), ("B", ""), ("AA", ""), ("AB", ""),
            ("A", "A"), ("B", "B")}
    contact = {("A"+"B"*i, "B"+"A"*j) for i, j in product(range(3), repeat=2)}
    wrong = {("AA","B"), ("AB","BB"), ("AB","BAB")}
    suite = {(ray(x, a), ray(y, b)) for x,y in both(base | contact | wrong)
             for a,b in product("AB", repeat=2)}
    suite |= both({(ray("AA","B"), ray("A","B"))})
    early = both({(ray("", "A"), ray("B", "A"))})
    late = both({(ray("A", "B"), ray("BAA", "B"))})
    require(len(suite) == 58 and early | late <= suite, "finite trial bank")
    require(all(max(len(x[0]),len(y[0])) <= 3 for x,y in suite), "constant tails")
    return suite, early, late


def rejection_time(table, x, y, steps=63):
    """The recorded verdict and elapsed time are the only outputs of a trial."""
    i = [0, 0]
    q, t = "start", 0
    for _ in range(steps):
        line, dest = table[q]
        if line is None:
            a = ""
        else:
            w, tail = (x,y)[line]
            a = w[i[line]] if i[line] < len(w) else tail
            i[line] += 1
        t += 2 if a == "B" else 1
        if a not in dest:
            return t
        q = dest[a]
    return None


def failures(table, t1=4, t2=12):
    cases, first, last = experiments()
    bad = set()
    for x, y in cases:
        t = rejection_time(table, x, y)
        if (t is None) != (value(x) == value(y)):
            bad.add((x,y))
        if (x,y) in first and (t is None or t > t1):
            bad.add((x,y))
        if (x,y) in last and (t is None or t > t2):
            bad.add((x,y))
    return bad


def identification():
    cases, first, last = experiments()
    good = machine("LRR", "LRR")
    require(not failures(good), "attainment")
    require({rejection_time(good, *q) for q in first} == {4}, "first wrong letter")
    require({rejection_time(good, *q) for q in last} == {11}, "third wrong letter")
    for order in (("LRR", "RLR"), ("RLR", "LRR")):
        bad = failures(machine(*order))
        require(len(bad) == 1 and bad <= first and not failures(machine(*order), 5, 12),
                "each early clock matters")
    for order in (("LRR", "LR"), ("LR", "LRR")):
        bad = failures(machine(*order))
        require(len(bad) == 1 and bad <= last and not failures(machine(*order), 4, 13),
                "each late clock matters")
    longer = good.copy()
    longer["A"] = (1, {"A": "pause", "B": (0, 0)})
    longer["pause"] = (None, {"": "start"})
    require(len(longer) == 10 and not failures(longer) and graph(longer) is None,
            "same test bank, repeated idle on a matched A")
    # All one-entry redirects, including early false rejections, and
    # all one-line switches. Additional one-state idles may also halt.
    mutations = 0
    for q, (line, trans) in good.items():
        trial = good.copy()
        trial[q] = (1-line, trans)
        require(failures(trial), ("changed chosen input", q))
        mutations += 1
        for dest in [None]+list(good):
            trial[q] = (None, {"": dest} if dest is not None else {})
            require(failures(trial), ("idle/reject", q, dest))
            mutations += 1
            for letter in "AB":
                if dest == trans.get(letter):
                    continue
                changed = trans.copy()
                if dest is None:
                    del changed[letter]
                else:
                    changed[letter] = dest
                trial[q] = (line, changed)
                require(failures(trial), ("changed edge", q, letter, dest))
                mutations += 1
    return len(cases), len(first | last), mutations


def minimum_bank():
    """Lower bounds within the 58 ordered pairs with their specified clocks.
    Each false reader supplies a subset that a sufficient selection must hit.
    Only the blind search in check_identification.py tests sufficiency.
    """
    from check_identification import SILENT, records
    suite, early, late = experiments()
    data = records()
    quick = records(12)
    require(set(quick) <= set(data) <= suite, "outside the comparison bank")
    for bank, horizon in ((data,126), (quick,12)):
        for (x,y), time in bank.items():
            due = 4 if (x,y) in early else 12 if (x,y) in late else horizon
            require(time == (due if value(x) != value(y) else SILENT), "exact CSV target")

    base = machine("LRR", "LRR")
    long_fail, short_fail = set(), set()

    def quick_errors(m, first=4, last=12):
        bad = set()
        for x,y in suite:
            t = rejection_time(m, x, y)
            clock = first if (x,y) in early else last if (x,y) in late else 12
            if (t is not None and t <= clock) != (value(x) != value(y)):
                bad.add((x,y))
        return bad

    def witness(m):
        require(len(m) <= 9, "within capacity")
        for tests, bad in ((long_fail, failures(m)), (short_fail, quick_errors(m))):
            if bad:
                tests.add(frozenset(bad))
                tests.add(frozenset((y,x) for x,y in bad))  # swap physical lines

    require(not quick_errors(base), "short rule on the full bank")
    hidden = base.copy()
    hidden["A"] = (1, {"A": "delay", "B": (0, 0)})
    hidden["delay"] = (None, {"": "start"})
    require(not quick_errors(hidden).intersection(quick) and
            not failures(hidden).intersection(data), "ten states pass both experiments")
    for q, (side, transitions) in base.items():
        for letter in "AB":
            for dest in [None]+list(base):
                if transitions.get(letter) == dest:
                    continue
                alt = base.copy()
                edges = transitions.copy()
                if dest is None:
                    del edges[letter]
                else:
                    edges[letter] = dest
                alt[q] = (side, edges)
                witness(alt)

    # Read twice on the lower side then only on the upper side forever.
    # This loses an old distinction despite meeting the four short clocks.
    lazy = base.copy()
    lazy[0, 1] = (0, {"B": (0, 2)})
    lazy[0, 2] = (1, {"A": (0, 2)})
    witness(lazy)
    for first, second in (("LRR","RL"), ("RL","LRR"), ("LRR","LR"), ("LR","LRR")):
        alt = machine(first, second)
        bad = quick_errors(alt)
        if "RL" in (first,second):
            require(len(bad) == 1 and bad <= early and not quick_errors(alt, 5, 12),
                    "each early deadline matters in short version")
        else:
            require(len(bad) == 1 and bad <= late and not quick_errors(alt, 4, 13),
                    "each late deadline matters in short version")
        witness(alt)

    forced = set().union(*(s for s in long_fail if len(s) == 1))
    require(len(forced) == 16 and forced <= set(data), "compulsory individual trials")
    pending = [s for s in long_fail if s.isdisjoint(forced)]
    rest = sorted(suite-forced)
    require(len(rest) == 42 and pending, "remaining alternatives")
    require(all(not all(p in s for s in pending) for p in rest), "17 trials cannot suffice")
    completions = [forced | {p,q} for i,p in enumerate(rest) for q in rest[i+1:]
                   if all(p in s or q in s for s in pending)]
    require(completions == [set(data)], "the sole possible 18-subset")

    forced_short = set().union(*(s for s in short_fail if len(s) == 1))
    x, y, z = ray("A","B"), ray("B","A"), ray("","B")
    c, k, s, t = ray("BA","B"), ray("BAB","A"), ray("AB","A"), ray("ABB","A")
    triples = {(x,c), (s,k), (t,c)}
    disjoint = [{(x,x),(z,z)}, {(y,y),(z,y)}, triples, {(b,a) for a,b in triples}]
    used = forced_short.copy()
    require(len(used) == 12 and used <= set(quick), "mandatory short trials")
    for family in disjoint:
        require(frozenset(family) in short_fail and used.isdisjoint(family), "separate witness")
        require(len(family.intersection(quick)) == 1, "covers a new family")
        used |= family
    require(len(quick) == 16, "matches the short lower bound")
    require(sum(12 if t == SILENT else t for t in quick.values()) == 176, "gross budget")
    require(sum(rejection_time(base,*p) or 12 for p in quick) == 150, "early stops")
    return len(forced), len(rest)*(len(rest)-1)//2, len(forced_short), len(disjoint)


def print_experiments():
    """Export the finite black-box test without accessing the controller."""
    suite, first, last = experiments()
    print("prefix_1,repeat_1,prefix_2,repeat_2,refutation,short_ticks,long_ticks")
    for x, y in sorted(suite):
        long = 4 if (x,y) in first else 12 if (x,y) in last else 126
        print(*x, *y, int(value(x) != value(y)), min(long,12), long, sep=",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", action="store_true", help="emit the finite test inputs as CSV")
    if parser.parse_args().trials:
        print_experiments()
        return
    # Exact one-pass comparators with only two or three phases per contact.
    for slow in ("LR", "RL"):
        times = tree(machine(slow, slow))
        require(len(machine(slow, slow)) == 7, "seven states")
        for h, actual in enumerate(times, 1):
            if h >= 5:
                require(actual == 3*h+(1 if slow == "LR" else -1), "alternation")
        print(slow, times)
    phases = ("LRR", "RLR", "RRL")
    for a, b in product(phases, repeat=2):
        table = machine(a, b)
        times = tree(table)
        peak = max(t-2*h for h, t in enumerate(times, 1))
        require(len(table) == 9, "nine states")
        require(graph(table) == peak == 4+int("RRL" in (a,b)), "phase ordering")
        if a == b:
            print(a, times)
    # Both extra effort and sustained imbalance must be tested.
    cases = 0
    for size in range(2, 6):
        for seq in product("LRW", repeat=size):
            if not set("LR") <= set(seq):
                continue
            cycle = "".join(seq)
            for a, b in ((cycle, "LRR"), ("RLR", cycle)):
                exact = graph(machine(a,b))
                ok = "W" not in cycle and 2*cycle.count("L") == cycle.count("R")
                require((exact is not None) == ok, "cycle classification")
                if len(cycle) <= 3:
                    sample = tree(machine(a,b), 7)
                    if not ok and len(cycle) == 2:
                        require(sample[-1] >= 3*7-1, "one slow orientation suffices")
                cases += 1
    print(cases, "labelled machines including both signs of drift, waits and both orientations")
    alternate = parity_machine()
    require(len(alternate) == 12 and graph(alternate) == 5, "counter in paired state")
    times = tree(alternate)
    require(all(t == 2*h+(3 if h%2 == 0 else 5) for h,t in enumerate(times, 1)),
            "phase selection")
    print("parity", times)
    print("profiles and upper budgets", frontier())
    print("verdict trials, timed subset, single changes", identification())
    print("long essentials and pairs, short essentials and groups", minimum_bank())
    print("PASS: streaming comparison and bounded joint Cost-Info")


if __name__ == "__main__":
    main()
