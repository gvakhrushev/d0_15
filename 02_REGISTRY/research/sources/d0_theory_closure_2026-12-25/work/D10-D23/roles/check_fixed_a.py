"""Неподвижные A,c, ранние стороны и две прежние хронологии. Python 3."""
from fractions import Fraction as Q
from itertools import permutations, product

from check_availability import H, J, O, P, R, W, compose, inverse, swap
from check_one_order import actions, inversion


def verify(name, flip, keep):
    # actions checks the actual permutations, both relations of (Ск19),
    # both sides of every input and every right continuation.
    ids, table, inv, neg, labels, early, right, z = actions(flip, keep)
    size, n = len(ids), len(labels)
    calls = dict(zip(labels, early))
    for v, op in zip(labels, early):
        calls[neg[v]] = [z[s] for s in op]
    assert len(calls) == 2*n
    pairs = {v: i for i, g in enumerate(labels) for v in (g, neg[g])}
    sides = {v: op[0]//size for v, op in calls.items()}
    aligned = {v: op[size] % size in (v, neg[v]) for v, op in calls.items()}

    def order(a, c, d):
        return table[table[c][inv[a]]][d]

    def loss(a, c, d):
        f = order(a, c, d)
        return f if f != order(a, d, c) else None

    def count(v, f, target):
        return sum((target == d) ^ (target == f) for d in (v, neg[v]))

    # Check the normalized group as a whole, independently of the criterion.
    def quaternion(a):
        relative = {table[inv[a]][v] for v in calls}
        return (len(relative) == 8
                and all(table[x][y] in relative for x, y in product(relative, repeat=2))
                and all(table[x][x] == neg[0] for x in relative - {0, neg[0]})
                and any(table[x][y] != table[y][x]
                        for x, y in product(relative, repeat=2)))

    groups = {a: quaternion(a) for a in calls}
    active = ground = opposite = passed = 0
    bad_alignment = good_alignment = False
    bounds = set()
    for i, j, k in permutations(range(n), 3):
        for a, c, d in product(*[(labels[l], neg[labels[l]]) for l in (i, j, k)]):
            f = loss(a, c, d)
            swapped = order(a, d, c)
            anchors = {i, j, k}
            for target in range(size):
                t = int(target in calls)
                fixed = [count(q, f, target) for q in labels]
                rows = [count(q, f if l in anchors else loss(a, q, d), target)
                        for l, q in enumerate(labels)]
                p0, p1 = (Q(sum(v), 2*n) for v in (fixed, rows))
                ok = target == f and t and n == 4
                assert p0 == (1-Q(t, 2*n) if target == f else Q(t, 2*n))
                assert (Q(1, 2) < p0 < Q(9, 10)) == (p0 == Q(7, 8)) == bool(ok)
                assert (Q(3, 4) < p1 < 1) == (set(rows) == {1, 2}) == bool(ok)
                if t:
                    assert (p1 > Q(7, 10)) == bool(ok)
                if target == f:
                    bounds.add((p0, p1))
                if not ok:
                    continue
                ground += 1
                assert len({pairs[v] for v in (a, c, d, target)}) == 4
                side_ok = sum(sides[v] for v in (a, c, d, target)) != 2
                g = table[inv[a]][c]
                assert table[a][g] == c and inv[g] == table[inv[c]][a]
                op, witness = calls[d], calls[a]
                first = witness[op[witness[inv[g]]]]
                second = witness[witness[op[g]]]
                assert first == right[inv[g]][op[0]]
                assert second == z[right[g][op[0]]]
                returns = second % size == target, first % size == target
                assert returns[0] == (swapped == neg[target])
                assert returns[0] == (loss(a, d, neg[c]) == target)
                if returns[0]:
                    opposite += 1
                    if aligned[target]:
                        assert groups[a]
                assert groups[a] == side_ok == all(returns)
                passed += int(side_ok)
                bad_alignment |= aligned[target] and not side_ok
                good_alignment |= not aligned[target] and side_ok
            active += int(f is not None)
    assert (bad_alignment, good_alignment) == (name == 'swap_split', name == 'swap_four')
    if name == 'five':
        assert (Q(9, 10), Q(7, 10)) in bounds
    if name == 'missing':
        assert (Q(1), Q(3, 4)) in bounds
    if name in ('split', 'swap_split'):
        assert ground > 0 and passed == 0
    if name in ('four', 'one_flip', 'three_flip', 'swap_four'):
        assert ground == opposite == passed > 0
    print(f'{name}: N={n} flips={len(flip)} active={active} fixed={ground} '
          f'opposite={opposite} Q8={passed}')


def same_register(h):
    hq, pr = compose(h, W), compose(P, R)
    ids, mul, inv, neg, _, early, right, z = actions([h, hq], [P, pr])
    n = len(ids)
    split = [early[i] for i in (2, 0, 1, 3)]
    four = [[n*(side ^ (g == 0)) + mul[neg[g] if side else g][x]
             for side in (0, 1) for x in range(n)] for g in map(ids.get, (P, R, O, pr))]
    for x in range(2*n):
        for u in four:
            assert u[u[x]] == z[x]
            assert all(u[t[x]] == t[u[x]] for t in right)
        for u, v in permutations(four, 2):
            assert u[v[u[x]]] == v[x] and u[v[v[x]]] == z[u[x]]

    def singletons(ops, x, i, j, k):
        out = ops[i][ops[j][ops[k][x]]]
        return tuple((out == v[x]) - (out == z[v[x]]) for v in ops)

    for x, i, j, k in product(range(2*n), range(4), range(4), range(4)):
        assert singletons(split, x, i, j, k) == singletons(four, x, i, j, k)

    def corrections(ops, ok):
        labels = [u[0] % n for u in ops]
        a, c, d, target = labels
        assert a == ids[P] and target == ids[pr]
        assert mul[mul[c][inv[a]]][d] == target
        assert mul[mul[d][inv[a]]][c] == neg[target]
        assert (mul[d][mul[inv[c]][a]] == target) == ok
        names = [v for u in labels for v in (u, neg[u])]
        bits = []
        for c, d in product(names, repeat=2):
            t = mul[mul[c][inv[a]]][d]
            active = t != mul[mul[d][inv[a]]][c]
            for b in names + [None]:
                bits.append((target == b) ^ (active and target == t))
        return bits

    assert corrections(four, True) == corrections(split, False)
    print(f'common register: states={2*n}, right={n}, all relative triples and '
          '576 late bits identical, inverse start separates')


if __name__ == '__main__':
    verify('four', H, [])
    verify('one_flip', [O], H[1:])
    h = compose(P, inverse(H[3]))
    verify('three_flip', [compose(h, t) for t in H[:3]], [P])
    verify('five', H, [P])
    verify('missing', H[1:], [P])
    verify('seven', H, J[1:])
    s = bytes(swap(i) for i in range(32))
    verify('swap_four', [compose(s, t) for t in H], [])
    verify('swap_split', [s, compose(s, W)], [P, compose(P, R)])
    t = bytes(inversion(i) for i in range(32))
    h = compose(P, inverse(t))
    verify('split', [h, compose(h, W)], [P, compose(P, R)])
    same_register(h)
