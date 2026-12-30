#!/usr/bin/env python3
"""Exact service and old-reader tests for ONE_COMPARISON_RU §§6я.1–6я.3."""
from dataclasses import dataclass
from fractions import Fraction as F
from heapq import heappop, heappush
from itertools import product

from check_precision_cost import G, ONE, P, ZERO, length, require, scale


@dataclass(frozen=True)
class Edge:
    dest: int
    ticks: int
    marks: int


def simple_paths(graph, q, visited=(), path=()):
    """Empty path, simple open paths and simple cycles at q."""
    if q in visited:
        if q == visited[0]:
            yield path, True
        return
    yield path, False
    for e in graph[q]:
        require(0 <= e.dest < len(graph) and e.ticks >= 1 and e.marks in (0, 1), e)
        yield from simple_paths(graph, e.dest, visited+(q,), path+(e,))


def cost(path):
    return sum(e.ticks for e in path)


def amount(path):
    return sum(e.marks for e in path)


def thresholds(graph, q, size):
    """Shortest deadlines to serve n signs from q, including internal actions.
    Unreachable orders are left out. All physical edge costs are positive.
    """
    queue = [(0, 0, q)]
    visited, out = set(), {}
    while queue:
        t, n, s = heappop(queue)
        if (s, n) in visited:
            continue
        visited.add((s, n))
        out.setdefault(n, t)
        for e in graph[s]:
            if n+e.marks <= size:
                heappush(queue, (t+e.ticks, n+e.marks, e.dest))
    return out


def calibrate(graph):
    phases = range(len(graph))
    paths = [list(simple_paths(graph, q)) for q in phases]
    cycles = [path for rows in paths for path, closed in rows if closed and amount(path)]
    if not cycles:
        return None
    alpha = min(F(cost(c), amount(c)) for c in cycles)
    h = tuple(max(alpha*amount(path)-cost(path) for path, closed in rows if not closed)
              for rows in paths)
    require(alpha >= 1 and min(h) >= 0, "units")
    require((alpha == 1) == any(all(e.ticks == e.marks for e in c) for c in cycles),
            "unit circuit")
    if alpha == 1:
        require(not any(h), "spurious phase")
    for q in phases:
        for e in graph[q]:
            require(e.ticks + h[q] >= alpha*e.marks + h[e.dest], "negative remainder")
        menu = thresholds(graph, q, len(graph)-1)
        require(max(alpha*n-t for n, t in menu.items()) == h[q], "late deadline witness")
    # Count all offsets including ticks interrupted in the middle of an edge.
    for c in cycles:
        if alpha*amount(c) != cost(c):
            continue
        pulses = [p for e in c for p in [0]*(e.ticks-1)+[e.marks]]
        for offset in range(len(pulses)):
            count = 0
            for t in range(4*len(pulses)+1):
                require(count >= t/alpha-2*amount(c), "lost a whole period")
                count += pulses[(offset+t) % len(pulses)]
    return alpha, h


def all_small_graphs():
    # All directed graphs on two labelled phases, at most one edge per
    # ordered pair. Allow missing, zero-progress, slow and fast edges.
    good = failed = fractional = tight = 0
    kinds = [None]+list(product((1, 2, 3), (0, 1)))
    for labels in product(kinds, repeat=4):
        graph = [[Edge(t, *labels[2*q+t]) for t in range(2) if labels[2*q+t]]
                 for q in range(2)]
        result = calibrate(graph)
        if result is None:
            failed += 1
            continue
        alpha, h = result
        good += 1
        fractional += alpha.denominator > 1
        tight += alpha == 1
    require(failed and fractional and tight and good+failed == 7**4, "coverage")
    print(f"{good} productive graphs | {failed} no productive circuit | "
          f"{fractional} fractional clocks | {tight} unit clocks")


def runs(graph, q, n):
    """Enumerate competitors with exactly n marks on graphs with one per edge."""
    if n == 0:
        yield q, 0
        return
    for e in graph[q]:
        require(e.marks == 1, "single-mark comparison")
        for end, rest in runs(graph, e.dest, n-1):
            yield end, e.ticks+rest


def service():
    warm = [[Edge(1, 1, 0)], [Edge(0, 1, 1)]]
    require(calibrate(warm) == (2, (0, 1)), "warm-up")
    for t in range(97):
        f, partial = divmod(t, 3)
        n, phase = f, int(partial == 2)
        f += partial > 0
        require(t == f+2*n+phase, "lost warm-up")
    unit = [[Edge(0, 1, 1), Edge(1, 1, 0)], [Edge(0, 1, 1)]]
    require(calibrate(unit) == (1, (0, 0)), "warm-up no longer compelled")
    transient = [[Edge(1, 1, 1), Edge(1, 2, 1)], [Edge(1, 2, 1)]]
    alpha, h = calibrate(transient)
    require((alpha, h) == (2, (1, 0)), "transient phase")
    for n in range(1, 10):
        require(2*n+h[0]-alpha*n-h[1] == 1, "one hidden transient")
        require(min(t for _, t in runs(transient, 0, n)) == 2*n-1, "cheaper first move")
    graph = [[Edge(1, 1, 1)], [Edge(0, 3, 1), Edge(1, 2, 1)]]
    alpha, h = calibrate(graph)
    b = [thresholds(graph, q, 1)[1] for q in range(2)]
    require(alpha == 2 and h == (1, 0) and b == [1, 2], "future prices")
    require(list(runs(graph, 1, 1)) == [(0, 3), (1, 2)], "two allowed terminals")
    require(3+b[0]-b[1] == 2+b[1]-b[1] == 2, "one retained job")
    no_loop = [[graph[0][0]], [graph[1][0]]]
    other = [thresholds(no_loop, q, 16) for q in range(2)]
    for n in range(17):
        witnesses = [q for q in range(2) if other[q][n]+h[q] == alpha*n]
        require(witnesses == [1-n%2], "no single order for both phases")

    # Alternating live transitions, uniform starting phase independent of input.
    # Exact joint identities in Q(p) after clearing the common denominator 2.
    laws = alternatives = defeated = preserved = 0
    for r in range(1, 8):
        mean = extra = ZERO
        terminal = [ZERO, ZERO]
        for symbols in product("AB", repeat=r):
            word = "".join(symbols)
            n, mass = length(word), scale(length(word))
            for q in (0, 1):
                last = (q+n)%2
                t = sum(1+2*((q+i)%2) for i in range(n))
                require(t == 2*n+h[last]-h[q], "initial and final calibration")
                terminal[last] += mass
                mean += G(t)*mass
                extra += G(t+b[last]-b[q]-2*n)*mass
                cheaper = False
                for end, price in runs(graph, q, n):
                    require(price >= alpha*n-h[q]+h[end], "unaccounted alternative")
                    require(price+b[end]-b[q] >= 2*n, "full residual price")
                    if b[end] <= b[last]:
                        require(price >= t, "preserved future")
                    if b[last] <= b[q]:
                        require(t >= 2*n, "lost initial promise")
                    cheaper |= price < t
                    alternatives += 1
                # From a given state do not select the initial deadline
                # by the outcome. Initial calibration works for both ends
                # simultaneously exactly when their phase advantages agree.
                if n % 2 == 0:
                    require(b[last] == b[q] and t == 2*n, "same initial promise")
                    preserved += 1
                defeated += cheaper
                laws += 1
        require(mean == G(4*r)*(G(2)-P) and extra == ZERO, "window law")
        require(terminal == [ONE, ONE], "unbalanced phases")
        require(scale(2*r)*scale(2*r) != scale(4*r)*scale(r), "BORN obstruction")
    require(defeated and preserved, "missing controls")
    print(f"{laws} weighted paths | {alternatives} alternatives | "
          f"{defeated} cheaper without the promise | {preserved} equal end phases")


def reader(table):
    """Rows list the possible successor sets for each permitted move.
    A choice is made before receiving a sign. No enabled move can be empty.
    """
    states = frozenset(range(len(table)))
    require(all(row and row <= states for moves in table for row in moves), "bad moves")
    safe = [states]
    for _ in states:
        safe.append(frozenset(q for q in states if any(row <= safe[-1] for row in table[q])))
    keep = {}
    for q in states:
        for a, row in enumerate(table[q]):
            if row <= safe[-1]:
                keep[q] = a
            if all(q not in s or row <= s for s in safe[:-1]):
                require(q in safe[-1], "local handover did not close")
        local = any(all(q not in s or row <= s for s in safe[:-1]) for row in table[q])
        require(local == (q in safe[-1]), "single transfer")
    require(safe[-1] == set(keep), "not a fixed point")
    # Check independently by static choices of one move per state, then
    # arbitrary reachability from the proposed initial state.
    possible = set()
    for policy in product(*(range(len(moves) or 1) for moves in table)):
        for q in states:
            reachable = {q}
            todo = [q]
            while todo:
                s = todo.pop()
                if not table[s]:
                    break
                for t in table[s][policy[s]]:
                    if t not in reachable:
                        reachable.add(t)
                        todo.append(t)
            else:
                possible.add(q)
    require(possible == safe[-1], "stationary policy disagreement")
    return safe, keep


def reader_tests():
    # All undominated and dominated combinations of successor sets on two states.
    moves = [frozenset({0}), frozenset({1}), frozenset({0, 1})]
    tables = [tuple(s for s, used in zip(moves, bits) if used)
              for bits in product((0, 1), repeat=len(moves))]
    cases = steady = finite = 0
    for table in product(tables, repeat=2):
        sets, keep = reader(table)
        cases += 1
        steady += len(keep)
        finite += len(sets[1]-sets[-1])
    # Acyclic chains attain the full bound |Q| before the last state vanishes.
    for n in range(1, 17):
        chain = [(frozenset({s+1}),) for s in range(n-1)]+[()]
        sets, keep = reader(chain)
        require(list(map(len, sets)) == list(range(n, -1, -1)) and not keep, "sharp bound")
    # One reachable good branch is insufficient. In the first mode the
    # available action must guess a sign. Wrong guess goes to a blocked mode.
    guessing = [(frozenset({0, 1}), frozenset({0, 1})), ()]
    require(not reader(guessing)[1], "guessed the input")
    succeeds = [[True, False], [False, True]]
    require(all(any(row[b] for row in succeeds) for b in range(2)) and
            not any(all(row) for row in succeeds), "wrong order of quantifiers")
    # Reading 1 creates a pending zero. In that phase any *legal* next sign
    # is the forced 0. The two row types can use different operations.
    coded = [(frozenset({0, 1}),), (frozenset({0}),)]
    require(set(reader(coded)[1]) == {0, 1}, "legal 0/10 alphabet")
    print(f"{cases} branching readers | {steady} sustainable states | "
          f"{finite} one-step false positives | 16 sharp horizons")


if __name__ == "__main__":
    all_small_graphs()
    service()
    reader_tests()
