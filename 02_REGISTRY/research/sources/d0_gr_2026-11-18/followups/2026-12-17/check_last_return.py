"""Last return. Exact amplitudes, registered cuts and KR5 journal minima.

Run python3 -B -W error check_last_return.py, also with -O.
"""
from collections import Counter
from itertools import product

from check_retained_batch import (E, P, R, Z, bits, block, need, old, one,
                                  p, tail, zero)

T, W = old.T, old.W
CX = ('CX', (R, T))


def swap(a, b):
    return [('CX', pair) for pair in ((a, b), (b, a), (a, b))]


test = [('G', W)] + swap(E, T) + old.ZE + swap(E, T) + [('G', T)]


def forward(vec, gates):
    # Exact linear extension in Z[p] + sqrt(p) Z[p].
    out = {}
    for x, (a, b) in vec.items():
        for y, (c, d) in old.run(x, gates).items():
            u, v = out.get(y, (zero, zero))
            out[y] = u+a*c+p*b*d, v+a*d+b*c
    return {x: v for x, v in out.items() if v != (zero, zero)}


def mass(vec):
    need(all(a*b == zero for a, b in vec.values()), "square in Z[p]")
    return sum((a*a+p*b*b for a, b in vec.values()), zero)


def split(vec, mask):
    return [{k: v for k, v in vec.items() if bool(k[0] & mask) == b}
            for b in (0, 1)]


def primitive_checks():
    need(len(test) == 10, "LB193 command count")
    for spin, e, w in product(range(2), (0, E), (0, W)):
        init = (e | w, spin)
        # Both v on idle and Gv on the active zero.  The spectator undergoes G.
        plain = old.run(init, [('G', W)])
        for active in (False, True):
            prep = [('born', T)] + [('G', T)]*active
            got = old.run(init, prep+test)
            expected = dict(plain)
            if active:
                expected = forward(plain, [('born', T)])
                for key, (a, b) in expected.items():
                    if key[0] & T:
                        expected[key] = zero-a, zero-b
            need(got == expected, "LB193 on every old port and Spin column")
    # AD2 uses the next block's first birth, plus three actual commands.
    for spin, e, t in product(range(2), (0, E), (0, T)):
        got = old.run((e | t, spin), swap(E, T))
        exchanged = (T if e else 0) | (E if t else 0)
        need(got == {(exchanged, spin): (one, zero)}, "AD2 permutation")


def amplitudes(gates):
    need(gates[-1] == CX, "last encoder gate")
    columns = []
    for spin in range(2):
        init = (0, spin)
        before = old.run(init, gates[:-1])
        left, right = split(before, R)
        need(not split(right, T)[0], "IA35 head one has tail one")
        # Early IA36: omit CX literally on zero.  The final block pays it
        # on both branches before exposing the head.
        early = {**left, **forward(right, [CX])}
        final = old.run(init, gates)
        need(early == final and all(s == spin for _, s in final), "IA36")
        columns.append({x: a for (x, _), a in final.items()})
        for idle in (False, True):
            vec = old.run(init, [g for g in gates if g[0] == 'born']) if idle else final
            head0, head1 = split(vec, R)
            result = forward(head0, test)
            need(all(not x & R and s == spin for x, s in result), "preserved head")
            law = list(map(mass, split(result, T)+split(head1, T)))
            if not idle:
                q = mass(head1)
                need(P[2] < q and Z(2)*q < one, "physical collar")
                expected = [(one-q)*p, (one-q)*P[2], q, zero]
            else:
                expected = [p, zero, P[3], P[4]]
            need(law == expected and sum(law, zero) == one, "LB194")
    need(columns[0] == columns[1], "same amplitudes on both Spin inputs")
    return q


def base(word):
    return sum(1 + (op in ('born', 'G')) for op, _ in word)


def relax(rows, key, value):
    if key not in rows or value < rows[key]:
        rows[key] = value


def propagate(rows, word):
    # KR5. At each fixed successor retain the least leaf length, then the
    # least number of direct choices. A longer parallel sign leaf cannot win.
    for op, mask in word:
        after = {}
        for (x, d), (cost, n) in rows.items():
            if op in ('born', 'G'):
                relax(after, (x, 1-d), (cost+3-d, n+1))
                relax(after, (x ^ mask, d), (cost+2, n))
            else:
                need(op in ('CX', 'S'), "known gate")
                y = old.cx(x, mask) if op == 'CX' else x
                relax(after, (y, d), (cost+1, n))
        rows = after
    return rows


def transfer(gates, c):
    # Keep the full positive support up to the requested observation.
    table = {}
    for incoming in (0, 1):
        before = propagate({(0, incoming): (0, 0)}, gates[:-1])
        all_cross = [x for (x, _), (_, n) in before.items() if n == 0]
        need(len(all_cross) == 1 and bool(all_cross[0] & R) == c, "all-cross head")
        for last, head in product((False, True), (0, 1)):
            rows = {k: v for k, v in before.items() if bool(k[0] & R) == head}
            if last or head:
                rows = propagate(rows, [CX])
            witness = last and not head
            if witness:
                rows = propagate(rows, test)
            if head:
                need(any(x & T for x, _ in rows), "positive 11 still present")
            for (x, d), price in rows.items():
                if head and x & T:
                    continue  # a retained 10 rules out positive paths to 11
                y = int(bool(x & T)) if witness else None
                key = last, head, y, incoming
                relax(table.setdefault(key, {}), d, price)
    return table


def journals(words, tables):
    cases = 0
    for size in range(1, 5):
        # Also mix the two all-cross heads and the two switches in one path.
        for banks in product(words, repeat=size):
            for heads in bits(size):
                m = sum(head != bank[0] for head, bank in zip(heads, banks))
                for y in ((None,) if heads[-1] else (0, 1)):
                    a = m + (y == 0)
                    D = sum(base(words[key]) for key in banks) + 3*(size-1)
                    D -= heads[:-1].count(0)
                    if y is not None:
                        D += base(test)
                    for start in (0, 1):
                        rows = {start: (0, 0)}
                        for i, (bank, head) in enumerate(zip(banks, heads)):
                            last = i+1 == size
                            after = {}
                            for d, (cost, n) in rows.items():
                                key = last, head, y if last else None, d
                                for end, (length, count) in tables[bank][key].items():
                                    # AD2 swaps the old port into the archive.
                                    # Its three CX preserve d. No reset at a join.
                                    relax(after, end, (cost+length+3*(i > 0), n+count))
                            rows = after
                        need(set(rows) == {0, 1}, "both endpoint tags")
                        for end, (length, count) in rows.items():
                            target = a + ((a+start+end) % 2)
                            need(count == target and length == D+(target+1-start)//2,
                                 "sharp bound at fixed endpoint tag")
                        L = min(cost for cost, _ in rows.values())
                        signed = min(cost-3*d for d, (cost, _) in rows.items())
                        need(L == D+(a+1-start)//2, "minimum L")
                        need(signed == D+(a+start)//2-2-start, "minimum L-3d")
                        cases += 1
    print("KR5 journals M=1..4, both incoming tags, mixed banks:", cases)


def cuts(qs):
    # Nonuniform prefix laws. Count exact logarithm arguments per old rank.
    for size in range(1, 5):
        law = {(): one}
        for _ in range(size-1):
            law = {w+(b,): v*t for i, (w, v) in enumerate(law.items())
                   for b, t in enumerate((one-qs[i % 4], qs[i % 4]))}
        need(sum(law.values(), zero) == one, "prefix normalization")
        for enabled in bits(len(law)):
            success = zero
            poles = Counter()
            wanted = Counter({one: len(law)})
            for i, prob in enumerate(law.values()):
                q = qs[i % 4]
                first = q if enabled[i] else q+(one-q)
                poles[first] += 1
                if enabled[i]:
                    success += prob*(one-q)*P[2]
                    poles[p+P[2]] += 1  # one input, both witness outcomes
                    wanted[q] += 1
            need(not Z(sum(enabled))*P[size+2] < success, "LB192")
            need(poles == wanted, "LB195 with and without a last test")
    print("LB192 and LB195, all continuation sets through M=4")


if __name__ == "__main__":
    primitive_checks()
    words, tables, qs = {}, {}, []
    for c, sw in bits(2):
        raw = block(sw, c)
        need(raw[-len(tail):] == tail, "remove only the copy stage")
        gates = raw[:-len(tail)]
        words[c, sw] = gates
        tables[c, sw] = transfer(gates, c)
        qs.append(amplitudes(gates))
    need(qs[0] < qs[1] and qs[2] < qs[3], "positive switch on both banks")
    print("IA35-36, AD2, LB193-194 exact, both Spin columns and all four banks")
    cuts(qs)
    journals(words, tables)
