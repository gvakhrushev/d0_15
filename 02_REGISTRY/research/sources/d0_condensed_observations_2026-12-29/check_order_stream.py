#!/usr/bin/env python3
"""Exact checks for the nested service of P10 in PRICE_OF_ORDER_RU §§6е–6и."""
from functools import lru_cache
from fractions import Fraction as F
from itertools import product

from check_precision_cost import G, ONE, ZERO, require, scale
from order_stream import (SIZES, VERTICES, ZONE, block, counts, deadline, decode, encode,
                          expand, fib, old_decode, old_encode, order_rank, order_unrank,
                          packing, precision, quota, read_tape, reserve, rho_power,
                          split_cells, stop, ticks, width, write_tape)


def frontier(points):
    """Minimal pairs for the coordinatewise order."""
    out = []
    for pair in sorted(set(points)):
        if not out or pair[1] < out[-1][1]:
            out.append(pair)
    return tuple(out)


@lru_cache(maxsize=None)
def add(left, right):
    return frontier((a+c, b+d) for a, b in left for c, d in right)


@lru_cache(maxsize=None)
def children(rows, zone):
    result = ((0, 0),)
    for dest, n in enumerate(SIZES):
        if dest != zone:
            for _ in range(n):
                result = add(result, rows[dest])
    return result


@lru_cache(maxsize=None)
def predecessor(targets, d):
    a, b, c = fib(d+1), fib(d), fib(d-1)
    require(c > 0, "need at least two signs between levels")

    def up(x, k):
        return (x+k-1)//k

    cap = min(max(up(r, a), up(s, b)) for r, s in targets)
    return frontier((x, min(max(0, up(r-x*a, b), up(s-x*b, c))
                            for r, s in targets)) for x in range(cap+1))


def feasible(limits):
    rows = (((0, 1), (1, 0)),)*3
    for left, right in reversed(list(zip(limits, limits[1:]))):
        rows = tuple(predecessor(children(rows, s), right-left) for s in range(3))
    return tuple(any(a <= 1 and b == 0 for a, b in row) for row in rows)


def menu():
    # Exact universal bounds, including tests where a final 1 is still unpaid.
    first = []
    for reserve, limit in ((0, 4), (1, 12), (2, 22), (3, 49)):
        limits = [0]
        for n in range(1, limit+1):
            limits.append(reserve+width(max(map(sum, counts(n)))))
            votes = feasible(limits)
            require(all(votes) == (n < limit), ("first failure", reserve, n, votes))
        first.append((reserve, n, limits[-1]))
    ready, pending = fib(9), fib(8)
    require(11*3+13*2 > ready+pending == 55, "four-layer obstruction")
    require(21+2*3 <= ready and 21 <= pending, "three-layer construction")
    # Cross-check one-step resource conversion from both phases.
    checks = 0
    for d in range(2, 10):
        for s, t in product((0, 1), repeat=2):
            ref = sorted("".join(bits) for bits in product("01", repeat=d)
                         if "11" not in "".join(bits) and (not s or bits[0] == "0")
                         and int(bits[-1]) == t)
            for i, bits in enumerate(ref):
                require(write_tape(d, s, t, i) == bits and read_tape(bits, s) == (t, i),
                        "phase at interruption")
                checks += 1
            require(len(ref) == fib(d+1-s-t), "wrong successor count")
    print(f"first failures (reserve, level, deadline) {first} | {checks} phase transitions")


def algebraic_gap():
    # Norm of z - rho^d y in the power basis over Q(p).
    def norm(z, y, d):
        rows = []
        for i in range(3):
            rows.append([G(int(i == j))*z-G(a)*y for j, a in enumerate(rho_power(d+i))])
        (a, b, c), (d1, e, f), (g, h, k) = rows
        det = a*(e*k-f*h)-b*(d1*k-f*g)+c*(d1*h-e*g)
        return det.a**2-det.a*det.b-det.b**2

    def counts_to_mass(m):
        return [G(i, j) for i in range(m+1) for j in range(m+1-i) if i+j]

    cases = 0
    masses = counts_to_mass(6)
    for d, z, w in product(range(1, 4), masses, masses):
        for n in range(6*d, 7*d+1):
            y = scale(n)*w
            require(abs(norm(z, y, d)) >= 1, "repeated vertex without mass change")
            cases += 1
    require(norm(ZERO, ONE, 1) == 2574**2 and norm(G(2), ZERO, 2) == 2**6,
            "norm control")
    require(norm(ONE, ONE, 0) == 0, "missing equality case")
    print(f"{cases} nonzero integral norms for endpoint returns")


def allocations():
    # Parent cell count and phase are enough. One state covers every
    # path of its final zone, including any labels of the internal edges.
    tested = cells = paths = assignments = 0
    phases = set()
    for origin in range(3):
        states = {(origin, 0, 1)}
        for j in range(1, 9):
            d = ticks(j)-ticks(j-1)
            following = set()
            for zone, phase, bins in sorted(states):
                seen = [0, 0, 0]
                occupied = {}
                for row in packing(j, origin, zone, phase, bins):
                    tested += 1
                    phases.add((phase, row.phase))
                    require(seen[row.last] == row.first_path and row.size, "path partition")
                    seen[row.last] += row.size
                    key = row.parent, row.phase
                    require(0 <= row.parent < bins and
                            row.first_cell == occupied.get(key, 0), "overlap")
                    occupied[key] = row.first_cell+row.size*row.width
                    require(occupied[key] <= fib(d+1-phase-row.phase), "subcell overflow")
                    require(row.width == quota(j, origin, row.last, row.phase), "quota")
                    following.add((row.last, row.phase, row.width))
                    paths += row.size
                    cells += row.size*row.width
                require(tuple(seen) == counts(block(j))[zone], "lost path")
                assignments += 1
            states = following
    require(len(phases) == 4, "pending-zero transitions")
    print(f"{assignments} allocations | {tested} packed rows | {paths} paths | {cells} reserved cells")


def roundtrips():
    # Extremal and interior ranks for all endpoints and starting vertices.
    words = cuts = 0
    for zone, last, n in product(range(3), range(3), range(1, 11)):
        size = counts(n)[zone][last]
        if size:
            for k in {0, size//2, size-1}:
                path = order_unrank(zone, last, k, n)
                require(order_rank(zone, path) == (last, k), "path rank")
                words += 1
    for start, pattern in product(range(len(ZONE)), range(3)):
        layers = 8 if start in (0, 9, 20) else 4
        x, path = start, []
        for i in range(stop(layers+1)):
            exits = VERTICES[ZONE[x]]
            x = exits[(0, -1, (i*i+17*x+start) % len(exits))[pattern]]
            path.append(x)
        parts = list(encode(start, path))
        tape = "".join(parts)
        require(len(parts) == layers and "11" not in tape, "bad tape")
        recovered = tuple(decode(start, tape))
        for j, part in enumerate(parts, 1):
            require(len(part) == ticks(j)-ticks(j-1), "length")
            require(recovered[j-1] == tuple(path[stop(j-1):stop(j)]), "wrong path")
            if j in (1, 3, layers):
                require(list(encode(start, path[:stop(j+1)])) == parts[:j], "preview")
                require(tuple(decode(start, tape[:ticks(j)-1])) == recovered[:j-1],
                        "read before deadline")
                require(tuple(decode(start, tape[:ticks(j)])) == recovered[:j],
                        "late answer")
                cuts += 1
    for func, args in ((read_tape, ("11", 0)), (read_tape, ("1", 1)),
                       (order_rank, (0, (8,))), (order_rank, (2, (33,))),
                       (write_tape, (5, 1, 0, fib(5))), (order_unrank, (0, 0, 0, 1))):
        try:
            func(*args)
        except ValueError:
            continue
        raise AssertionError(("forbidden", func, args))
    print(f"{words} path ranks | {cuts} stable cuts | 6 rejected inputs")


def rank_windows():
    """Exact determinants for all triples and recurrences for all quadruples."""
    def pol(zone, n):
        a, b = [size for i, size in enumerate(SIZES) if i != zone]
        return tuple(sum(c*u for c, u in zip((a*b, a+b, 1), col))
                     for col in zip(*(rho_power(n+k) for k in range(3))))

    def det(rows):
        (a, b, c), (d, e, f), (g, h, k) = rows
        return a*(e*k-f*h)-b*(d*k-f*g)+c*(d*h-e*g)

    def paths(n):
        for zones in product(range(3), repeat=n):
            if all(a != b for a, b in zip(zones, zones[1:])):
                yield [pol(s, n-1-i) for i, s in enumerate(zones)]

    rows = tuple(det(x) for x in paths(3))
    require(rows == (29744, -20592, -25168, 20592, -24336, 20592,
                     -20592, 16848, -20592, 17424, 20592, -14256),
            "independent coordinates")
    windows = 0
    for matrix in paths(4):
        c = [(-1)**j*det(matrix[:j]+matrix[j+1:]) for j in range(4)]
        require(c[0]*c[-1] != 0, "failed continuation")
        require(all(sum(u*v for u, v in zip(c, col)) == 0 for col in zip(*matrix)),
                "wrong recurrence")
        bad = [row[0] for row in matrix]
        bad[-1] += 1
        require(sum(u*v for u, v in zip(c, bad)) != 0, "one-unit corruption missed")
        windows += 1
    print(f"{len(rows)} bases | {windows} relations | {windows} rejected perturbations")


def balance():
    """Audit the two signed coordinates, irrational floors and actual tapes."""
    def phi(n):
        return G(fib(n+1), fib(n))

    def perron_check(n, zone, last, k):
        # Confirm k < n*(rho+s)/(rho*(rho+t)) < k+1 by two integer
        # eliminations at the unique positive root of the cubic.
        def sign(m):
            if m == 0:
                return 1
            # f = -m*rho^2 + (n-m*t)*rho + n*s.
            # At its positive root x^2 = v*x+w, x^3-359*x-2574
            # has the sign of the linear residue (v^2+w-359)*x + v*w-2574.
            v, w = n-m*SIZES[last], n*SIZES[zone]
            a, b = v*v+w*m-359*m*m, v*w-2574*m*m
            if not a:
                return (b > 0)-(b < 0)
            if a*b >= 0:
                return 1 if a > 0 else -1
            value = -m*b*b-v*b*a+w*a*a
            return (1 if a > 0 else -1)*((value > 0)-(value < 0))

        require(sign(k) == 1 and sign(k+1) == -1, ("wrong cubic floor", n, zone, last, k))

    examined = rounded = 0
    for zone, a in product(range(3), (256, 257, 511, 512, 5500, 100000, 10**25+3)):
        k = precision(a)
        require(256*fib(k+2) <= a < 256*fib(k+3), "rounding scale")
        for b in {(a+1)//2, a, 2*a//3}:
            parts = split_cells(zone, a, b)
            require(tuple(map(sum, zip(*parts))) == (a, b), "lost cell")
            require(min(min(z) for z in parts) > 0, "empty phase")
            x, y = expand(a, b, k)
            require(expand(x, y, -k) == (a, b), "inverse")
            for units, col in zip((x, y), zip(*(expand(*z, k) for z in parts))):
                tally = 0
                left, right = (i for i in range(3) if i != zone)
                for i, amount in enumerate(col[:-1], 1):
                    tally += amount
                    if i <= SIZES[left]:
                        perron_check(i*units, zone, left, tally)
                    else:
                        perron_check((len(col)-i)*units, zone, right, units-1-tally)
                    rounded += 1
            examined += 1
    require(G(3*4096)*scale(24) < G(F(1, 2)), "universal reserve")
    require(G(3*4096**2)*scale(48) < G(F(1, 4)), "positive survival reserve")
    print(f"{examined} exact allocations | {rounded} cubic floors")

    cuts = tapes = 0
    for start, clock in product((0, 9, 20), ((1, 3, 12), (2, 3, 12))):
        x, path = start, []
        for i in range(1, 76):
            exits = VERTICES[ZONE[x]]
            x = exits[(29*i+3*x+start) % len(exits)]
            path.append(x)
            t = reserve(i, *clock)-clock[2]
            target = G((i+1)**clock[0])
            require(phi((t-1)*clock[1]) < target <= phi(t*clock[1]), "clock rounding")
        for phase in range(2):
            tape = old_encode(start, path, clock, phase)
            require(len(tape) == deadline(len(path), clock) and "11" not in tape, "paid time")
            require(int(tape[-1]) == phase, "wrong final phase")
            require(list(old_decode(start, tape, clock)) == path, "wrong path")
            for i in (1, 2, 4, 8, 16, 32, 64, 75):
                limit = deadline(i, clock)
                for e in (0, 1):
                    decoded = list(old_decode(start, tape[:limit-e], clock))
                    require(decoded == path[:i-e], "extra access")
                    cuts += 1
            tapes += 1
    try:
        old_encode(0, [9], (0, 1, 0))
    except ValueError:
        pass
    else:
        raise ArithmeticError("an uncalibrated small allocation was admitted")
    print(f"{tapes} old addresses | {cuts} timely cuts | small allocation rejected")


if __name__ == "__main__":
    menu()
    algebraic_gap()
    allocations()
    roundtrips()
    rank_windows()
    balance()
