"""Check two actual fixed-set charges independently of their price values.

For one pair per word replay every state and every edge of the forward
and inverse cyclic programs. For two pairs check every internal joint
contact and an adversary with the right to see the neighbouring word.
Also test a second, uncoupled implementation by exhaustive finite design.
"""
from itertools import product
import json

from late import need, ones


def fold(x, key, width):
    for bit in range(0, 2*width, 2):
        if (key >> bit) & 3 == 2 and (x >> bit) & 3 in (1, 2):
            x ^= 3 << bit
    return x


def device(width, length, perm):
    e = 4**width
    names = list(product(range(e), repeat=length))
    index = {v: i for i, v in enumerate(names)}
    turn = [index[(v[-1], v[0], perm[v[1]], *v[2:-1])] for v in names]
    undo = [-1]*len(names)
    enc, first = [], []
    for i, v in enumerate(names):
        undo[turn[i]] = i
        y = fold(v[0], v[1], width)
        need(ones(y) == ones(v[0]), "literal mass on AB / BA")
        enc.append(index[(y, *v[1:])])
        first.append(v[0])
    need(all(undo[turn[i]] == i and enc[enc[i]] == i for i in range(len(names))),
         "two bijections on the complete lists")
    return names, turn, undo, enc, first


def physical(perm):
    """A and B include AA and BB. On every edge count at the *new* Q."""
    width, length = 1, 4
    names, fwd, bwd, enc, first = device(width, length, perm)
    n = len(names)
    profile = [1, -1, 0, 1]
    exits = [0]*4
    states = 0
    for a, b in product(range(n), repeat=2):
        x, y = a, enc[b]
        label = first[y]
        total = 0
        # Evaluate the two full traces. No partial sampling after any W.
        for _ in range(2):
            for move in (fwd, bwd):
                debt = 0
                was_joint = True
                for tick in range(1, length+1):
                    x = move[x]
                    new = tick < length and enc[x] != y
                    need(new == (tick < length and x != b), "common answer unchanged")
                    fee = profile[label] if new else 0
                    charge = (1 - debt) + (1 + fee)
                    need(0 <= charge <= 4, "two confirmations")
                    # P to Q. Count by label before inserting any j value.
                    if was_joint and new:
                        need(charge == 2 + profile[label], "actual exponent")
                        exits[label] += 1
                    was_joint = not new
                    total += charge
                    debt = fee
                    states += 1
                need(debt == 0, "full turnaround")
            need(x == a and enc[y] == b, "raw round trip")
        need(total == 8*length, "common attenuation with both V's")
    fixed = [0]*4
    for b in range(n):
        if fwd[b] == b:
            fixed[first[enc[b]]] += 1
    expected = [2*(2*(n-1)*(n//4) + (2*length-4)*(n//4 - k)) for k in fixed]
    need(exits == expected, "all P to Q channels with both V's")
    return exits, states


def lists():
    on, size = physical(tuple(range(4)))
    off, count = physical((0, 2, 1, 3))
    # Only the folded good label survives in the difference.
    diff = [33*(y-x) for x, y in zip(on, off)]
    need(diff == [0, 2*33*(2*4-4)*2, 0, 0], "universal coefficient")
    profiles = 0
    for f in product((-1, 0, 1), repeat=4):
        for charge in (-1, 0, 1):
            actual = sum(d for i, d in enumerate(diff) if f[i] == charge)
            need(actual == (diff[1] if f[1] == charge else 0), "full class count")
        profiles += 1
    return dict(edges=size+count, profiles=profiles, signed_difference=diff)


def leaks():
    """Two orders. Exactly two good fixed words in each one.
    The first pair chooses a class. The second is flipped in the other
    class. Whole invalid words are untouched on each side.
    """
    sets, count = [], 0
    for keep in (1, 2):
        perm = tuple(x ^ 12 if x & 3 == 3-keep and x >> 2 in (1, 2) else x
                     for x in range(16))
        names, fwd, bwd, enc, first = device(2, 3, perm)
        fixed = [b for b, c in enumerate(fwd) if b == c]
        need(len(fixed) == 14, "two fixed valid words, twelve invalid")
        hidden, open_key = [0]*16, [0]*16
        for move in (fwd, bwd):
            for b, c in enumerate(move):
                if enc[c] != enc[b]:
                    hidden[first[enc[b]]] += 1
                    y, key, _ = names[enc[b]]
                    open_key[fold(y, key, 2)] += 1
                count += 1
        sets.append((hidden, open_key))
    need(sets[0][0] == sets[1][0], "any fee on the first physical word")
    # A fixed class on *logical* names, before choosing either endpoint.
    jump = sum(sets[1][1][x] - sets[0][1][x] for x in range(16) if x & 3 == 1)
    need(jump == 4, "access to B1 recovers the original fee")
    return dict(joint_inputs=count, fixed_per_setting=len(fixed),
                visible_change=0, decoded_change=jump)


def shifts(u):
    ans = []
    for t in range(1 << len(u)):
        y = 0
        for i, z in enumerate(u):
            if (t >> i) & 1:
                y ^= z
        ans.append(y)
    return ans


def design(a=3, w=3, old=4, options=2):
    """All deviations in units of 1/|X|. No floating point comparison."""
    x, t = 1 << a, 1 << w
    tables = [[[((y & (i+1)).bit_length() + ones(y ^ s ^ i)
                 + (s & m) + m*ones(y)) % 3 for y in range(x)]
               for s in range(t)] for i, m in product(range(old), range(options))]

    def rows(u):
        for table in tables:
            data = [[0]*3 for _ in range(x)]
            total = [0]*3
            for s, shift in enumerate(shifts(u)):
                for y, c in enumerate(table[s]):
                    data[y ^ shift][c] += x
                    total[c] += 1
            yield [[k-n for k, n in zip(row, total)] for row in data]

    def score(u):
        return sum(abs(k) for mat in rows(u) for row in mat for k in row)

    value, u = min((score(u), u) for u in product(range(x), repeat=w))
    need(value**2 <= (old*options*3*x*x)**2*t, "one design for all addresses")
    tested = 0
    for mat in rows(u):
        debt = sum(abs(k) for row in mat for k in row)
        for subset in range(1 << x):
            err = [sum(mat[y][r] for y in range(x) if (subset >> y) & 1) for r in range(3)]
            need(sum(map(abs, err)) <= debt, "all fixed subsets")
            tested += 1
    # After seeing u, pricing by the decoded y distinguishes equal-size sets.
    opposite = [[(y ^ z) & 1 for y in range(x)] for z in shifts(u)]
    gap = sum(opposite[s][1 ^ z] - opposite[s][z] for s, z in enumerate(shifts(u)))
    need(gap == t, "inverse after design")
    return dict(designs=x**w, best=u, debt_times_X=value, subsets=tested, unpriced_gap=gap)


def main():
    print(json.dumps({"two_V": lists(), "leak": leaks(), "fixed_tables": design()},
                     sort_keys=True))


if __name__ == "__main__":
    main()
