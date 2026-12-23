"""One old sign, adaptive storage, two public controls and rare inspections.

The menu, concentration and charged finite differences are tested separately.
No stochastic law of the physical execution is inferred from these enumerations.
"""
from collections import Counter
from contextlib import redirect_stdout
from fractions import Fraction as Q
import io
from itertools import combinations, product
import json

from check_access import clock, need


def dot(x, y):
    return bin(x & y).count("1") % 2


def fan(x, v):
    return x ^ ((v << 1) if x & 1 else 0)


def fold(x, a):
    return x ^ dot(a, x >> 1)


def inverse_shift(d, a, v):
    c = (d & 1) ^ dot(d >> 1, a)
    return c + 2*((d >> 1) ^ (v if c else 0))


def tests(p, d):
    masks = range(1 << (p-1))
    keys = Counter()
    for a, v in product(masks, repeat=2):
        shift = inverse_shift(d, a, v)
        keys[shift] += 1
        for x in range(1 << p):
            y = fold(fan(x, v), a)
            need(fan(fold(y ^ d, a), v) == x ^ shift, "delivered pair")
    return keys


def lost(menu, t):
    return sum(count*dot(d, t) for d, count in menu.items())


def score(f, menu):
    # Integer multiples of the energy, computed in two ways.
    n, m = len(f), sum(menu.values())
    need(sum(f) == 0, "centred signed comparison")
    before = sum(x*x for x in f)
    both = sum(k*sum((f[x]+f[x ^ d])**2 for x in range(n))
               for d, k in menu.items())
    eigen = [lost(menu, t) for t in range(1, n)]
    coeff = [sum((1-2*dot(x, t))*f[x] for x in range(n)) for t in range(1, n)]
    need(n*both == 4*sum((m-r)*c*c for r, c in zip(eigen, coeff)),
         "Walsh expansion of the actual paired answers")
    need(both <= 4*(m-min(eigen))*before, "no nonlinear code improves the bound")
    return both == 4*(m-min(eigen))*before


def menus():
    cases = sharp = functions = 0
    for p in range(1, 6):
        n = 1 << p
        for d in range(n):
            menu = tests(p, d)
            m = sum(menu.values())
            need((menu[0] == m if not d else menu[0] == 0), "change of version")
            lo, best = min((lost(menu, t), t) for t in range(1, n))
            need(4*lo >= m*bool(d), "universal inspection rate")
            if d > 1 and p >= 3:
                need(4*lo == m, "a surviving orthogonal tail attains 1/4")
            sharp += (4*lo == m)
            # With every coordinate reset except the pivot, there are only
            # two inputs left. Even on a blind rank their images almost never meet.
            if d > 1:
                need(n*menu[1] == m, "a new reservoir of blanks")
            need(score([1-2*dot(x, best) for x in range(n)], menu),
                 "optimal parity is attainable")
            score([2*((6*x*x+11*x+7) % n)+1-n for x in range(n)], menu)
            if p <= 3:
                for plus in combinations(range(n), n//2):
                    score([1 if x in plus else -1 for x in range(n)], menu)
                    functions += 1
            cases += m*n

    # Every setting can be precompensated by the writer if it is known
    # before code placement. A fixed nonzero offset then leaves a parity.
    rank = Counter()
    for a, v in product(range(4), repeat=2):
        shift = inverse_shift(2, a, v)
        need(any(not dot(t, shift) for t in range(1, 8)), "foreknowledge bypass")
        rank[shift] += 1
    need(min(lost(rank, t) for t in range(1, 8)) == 4, "no common bypass")

    # Two independent rank lists of lengths 3 with 1 and 2 blind places.
    # Pivot and another occupied letter are not changed by the versions.
    all_menu = Counter()
    ranks = []
    for a, b in product(range(3), repeat=2):
        d = 2*int(a == 0) + 4*int(b != 0)
        all_menu.update(tests(4, d))
        ranks.append(d)
    best = min((lost(all_menu, t), t) for t in range(1, 16))
    m = sum(all_menu.values())
    need(Q(all_menu[0], m) == Q(2, 9), "two clear draws")
    need(Q(best[0], m) == Q(7, 36) and lost(all_menu, 8) == best[0],
         "one bit costs exactly a quarter of the blind fraction")
    # Honest persistence through a second use. Compare independent versions
    # with a common hidden version on both releases.
    paths = {x: {x ^ (s*2) ^ (t*2) for s, t in product(range(2), repeat=2)}
             for x in range(8)}
    need(paths[0] == paths[2] and all(x ^ (s*2) ^ (s*2) == x
                                     for x, s in product(range(8), range(2))),
         "a common hidden choice can cancel")
    return dict(checked_transfers=cases, sharp_cases=sharp, balanced=functions,
                blind="7/9", best_loss=str(Q(best[0], m)), hidden=ranks)


def concentration():
    # Every map from four occupied inputs to four outputs, including reset.
    count = 0
    for a in product(range(4), repeat=4):
        sizes = Counter(a)
        B = max(sizes.values())
        for f in ((-1, 1, 1, -1), (-3, 2, 5, -4), (2, -2, 0, 0)):
            out = [sum(f[i] for i in range(4) if a[i] == y) for y in range(4)]
            need(sum(out) == 0 and sum(x*x for x in out) <= B*sum(x*x for x in f),
                 "concentration under arbitrary recoding")
            count += 1
    # Copy one sign to r extra places, initially all fixed.
    for r in range(1, 7):
        n = 2 << r
        g = [n//2] + [0]*(n-2) + [-n//2]
        need(sum(x*x for x in g) == n*(1 << r), "exact concentration multiplier")
    return count


def impulse(n, t, slot):
    M, T = n**6, n**12

    def read(p):
        row = [0]*74
        value = n**(5 if slot >= 64 else 4)*(0, 1, 0, -1)[(t+p[0]//2) % 4]
        if all(a % 2 == 0 for a in p):
            for i in (0, 5, 10, 15, 64, 65):
                row[i] = M
            if slot != 29:
                row[slot] += value
        elif slot == 29 and p[2] % 2:
            row[29] = value
        return tuple(row)
    return read, (M, T)


def spikes():
    with redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    answer = {}
    for slot in (5, 29, 64, 66):
        levels = {}
        for n in (32, 64, 256, 1024):
            load = Q(0)
            for t in range(4):
                read, widths = impulse(n, t, slot)
                rows = clock.issued_differences(n, read, marker, widths=widths)
                v = [[int(d)*Q(s*n**8, 32*(2*widths[1])**4)
                      for d, s in zip(row, (-1, 1))] for row in rows]
                need(len(v) == 74 and all(len(pair) == 2 for pair in v), "all rows")
                target = [Q(0)]*74
                if slot == 5:
                    # (Ск68), now on every phase of a full cell.
                    for i in (29, 36, 53, 60):
                        target[i] = Q((1, 0, -1, 0)[t], 2)
                    for i in (66, 70):
                        target[i] = Q((-1, 0, 1, 0)[t], 4*n)
                    error = Q(0)
                elif slot == 29:
                    for i in (5, 15):
                        target[i] = Q((-1, 0, 1, 0)[t], 2)
                    for i in (22, 36):
                        target[i] = Q((0, -1, 0, 1)[t], 2)
                    error = Q(1, n**4)
                elif slot == 64:
                    target[66] = Q((-3, 0, 3, 0)[t], 4)
                    error = Q(2, n**4)
                else:
                    for i in (5, 10, 15):
                        target[i] = Q((1, 0, -1, 0)[t], 4)
                    target[64] = Q((3, 0, -3, 0)[t], 4)
                    error = Q(2, n**4)
                need(all(abs(x-target[i]) <= error for i, pair in enumerate(v) for x in pair),
                     "nonvanishing raw response with vanishing field")
                load += sum(abs(x) for pair in v for x in pair)/(4*2664)
            limit = {5: Q(2), 29: Q(2), 64: Q(3, 4), 66: Q(3, 2)}[slot]/2664
            need(abs(load-limit) <= Q(1, 5328*n), "interior mean on all active copies")
            levels[n] = str(load)
        answer[slot] = levels
    return answer


if __name__ == "__main__":
    print(json.dumps(dict(menu=menus(), concentration=concentration(), loads=spikes())))
