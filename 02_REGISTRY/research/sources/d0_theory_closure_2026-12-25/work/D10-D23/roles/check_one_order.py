"""Один подписанный вопрос, ранние действия, продолжения и цена. Python 3."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import prod

from check_availability import (H, J, P, R, W, Z, base_mul, compose, det,
                                finite_group, inverse)
from check_origin import raw_count, read_loop


def minor(m, rows, cols):
    if len(rows) == 1:
        return m[rows[0]][cols[0]]
    return sum((-1)**i*m[rows[0]][j]*minor(m, rows[1:], cols[:i]+cols[i+1:])
               for i, j in enumerate(cols))


def partial(m):
    return sum(minor(m, x, [0, 3])*minor(m, y, [1, 2])
               for x, y in (([0, 1], [2, 3]), ([2, 3], [0, 1])))


def inversion(i):
    # q,r,p,z have masks 1,2,8,16. Bit 4 simply indexes two identical copies.
    alpha = i & 19
    inv = base_mul(alpha, base_mul(alpha, alpha))
    return (base_mul(inv, 19) if i & 8 else inv) ^ ((i & 12) ^ 8)


def actions(flip, keep):
    ids, mul, inv = finite_group(flip+keep+[Z])
    size = len(ids)
    neg = mul[ids[Z]]
    labels = [ids[g] for g in flip+keep]
    switch = set(labels[:len(flip)])
    h = labels[0]
    states = range(2*size)

    def u(g, state):
        s, b = divmod(state, size)
        second = inv[g] if g in switch else mul[h][mul[g][inv[h]]]
        return (s ^ (g in switch))*size + mul[neg[second] if s else g][b]

    early = [[u(g, x) for x in states] for g in labels]
    right = [[x//size*size + mul[x % size][g] for x in states] for g in range(size)]
    z = right[ids[Z]]
    for x in states:
        assert z[x] != x and z[z[x]] == x
        for f in early:
            assert f[f[x]] == z[x]
            assert all(f[t[x]] == t[f[x]] for t in right)
        for f, g in permutations(early, 2):
            assert f[g[f[x]]] == g[x] and f[g[g[x]]] == z[f[x]]
    return ids, mul, inv, neg, labels, early, right, z


def memory(name, early, right, z):
    ops = early[:4]
    v = ops[1][ops[2][ops[1][0]]]
    assert z[v] == ops[1][ops[1][ops[2][0]]]
    states = range(len(z))
    assert {t[f[0]] for t in right for f in (states, *ops)} == set(states)
    # Any merge forces v and Zv together under allowed single moves.
    # Generating right letters suffice. Use the non-unit names of every call.
    steps = ops+[right[f[0] % len(right)] for f in early[1:]]

    def forces(x, y):
        classes = list(states)

        def root(j):
            while j != classes[j]:
                j = classes[j]
            return j

        queue = [(x, y)]
        for a, b in queue:
            i, j = root(a), root(b)
            if i != j:
                classes[i] = j
                queue.extend((g[a], g[b]) for g in steps)
        return root(v) == root(z[v])

    pairs = list(combinations(states, 2))
    assert all(forces(x, y) for x, y in pairs)
    for a, b, c in combinations(ops, 3):
        t = [a[b[c[x]]] for x in states]
        assert z[v] not in (v, t[v])
        for x in states:
            assert t[t[x]] == x and t[x] != x
            assert all(t[f[x]] == f[t[x]] for f in [a, b, c]+right)
    print(f"{name} early+right: states={len(z)}, forced_merges={len(pairs)}, "
          "deleting_any_early=counterexample")


def prices(name, labels, neg, loss):
    n, m = len(labels), 4
    rows = [[4, 0, 0, 2], [2, 4, 0, 0], [0, 2, 4, 0], [0, 0, 2, 4],
            [2, 0, 0, 0], [0, 2, 2, 0], [2, 0, 2, 0]][:n]
    count = {y: [(m+s*a)//2 for a in row] for x, row in zip(labels, rows)
             for y, s in ((x, 1), (neg[x], -1))}
    c = labels[0]
    by_c, occupied, full = [[0, 0] for _ in range(3)]
    matched = 0
    for a, x, y in product(count, repeat=3):
        f = loss[a, x, y]
        wt = count[a][0]*count[x][1]*count[y][2]
        matched += wt*(f == c)
        for b in count:
            for j, d in enumerate((b, None)):
                weight = wt*count[b][3]
                by_c[j] += weight*((f == c) ^ (d == c))
                occupied[j] += weight*(2*(f != d) - (f is not None and f not in count))
                full[j] += 2*weight*(f != d)
    b0 = count[c][3]
    assert by_c == [b0*(n*m)**3+(n*m-2*b0)*matched, n*m*matched]
    if name == "split":
        assert 2*matched == 2*m**3-rows[1][0]*minor(rows, [2, 3], [1, 2])
        field = partial(rows)
        assert field != det(rows) and field
        assert full == [504*m**4-field, 192*m**4]
        assert occupied == [440*m**4-field, 128*m**4]
    else:
        blocks = [[1, 2, 3]] + ([[4, 5, 6]] if n == 7 else [])
        assert 2*matched == 6*len(blocks)*m**3-sum(
            minor(rows, block, [0, 1, 2]) for block in blocks)
        field = sum(det([rows[0]]+[rows[i] for i in block]) for block in blocks)
        assert full == ([4754*m**4-field, 2184*m**4] if n == 7 else
                        [488*m**4-field, 192*m**4])
    print(f"{name}: U={matched}, single_c={by_c}, occupied={occupied}, "
          f"full={full}, field={field}")


def run(name, flip, keep, expected):
    ids, mul, inv, neg, labels, early, right, z = actions(flip, keep)
    signs = labels+[neg[x] for x in labels]
    assert len(set(signs)) == 2*len(labels)
    loss = {}
    for a, x, y in product(signs, repeat=3):
        f, g = mul[x][mul[inv[a]][y]], mul[y][mul[inv[a]][x]]
        assert f in (g, neg[g])
        loss[a, x, y] = None if f == g else f
    for c in signs:
        rows = {x: set() for x in signs}
        visible = [set() for _ in range(3)]
        for key, f in loss.items():
            if f == c:
                a, x, y = key
                assert loss[a, y, x] == neg[c]
                assert loss[c, y, x] == a
                if name == "split":
                    assert loss[x, y, a] not in (c, neg[c])
                else:
                    assert loss[x, y, a] == c
                for j, q in enumerate(key):
                    opposite = key[:j]+(neg[q],)+key[j+1:]
                    assert loss[opposite] == neg[c]
                    visible[j].add(min(q, neg[q]))
                rows[x].add((a, y))
        assert all(rows[x].isdisjoint(rows[y]) for x, y in combinations(signs, 2))
        assert all(sum(any((a, y) in rows[t] for t in (x, neg[x]))
                       for x in labels) <= 2 for a in signs)
        r = tuple(map(len, visible))
        width = len(set(map(frozenset, rows.values())))
        assert width == 1+2*r[1]
        if c == labels[0]:
            assert r == expected
            print(f"{name}: group={len(ids)}, visible={r}, rows={width}")
            if name in ("seven", "four"):
                memory(name, early, right, z)
            if name != "incomplete":
                prices(name, labels, neg, loss)
        elif name == "seven":
            assert r == ((6, 6, 6) if c == neg[labels[0]] else (3, 3, 3))
    if name in ("seven", "split"):
        for i, j in combinations(labels, 2):
            value = mul[i][j]
            assert any(mul[g][value] == neg[mul[value][g]]
                       for g in range(len(ids)))
        squares = [mul[i][i] for i in labels]
        if name == "seven":
            assert squares == [0]+[ids[Z]]*6
        else:
            assert squares[0] == squares[1] and squares[2:] == [ids[Z]]*2
    if name == "split":
        assert len(ids) == 64
        for perm in permutations(range(4)):
            a, x, y, b = [labels[k] for k in perm]
            f = loss[a, x, y]
            signed = int(f == b)-int(f == neg[b])
            data = [[int(i == j) for j in perm] for i in range(4)]
            assert signed == partial(data)
            assert signed == det(data)*((perm[0] < 2) == (perm[3] < 2))
        # The existing permutation code uses two copies of the 16-point set.
        assert len({bytes(g[x] for x in range(32) if not x & 4) for g in ids}) == 64
        assert all(not g[x] & 4 for g in ids for x in range(32) if not x & 4)
        assert all(mul[x][y] not in (0, ids[Z]) for x in labels[:2] for y in signs)
    if name == "four":
        i, j, k, b = labels
        assert loss[i, j, k] == b and loss[i, k, j] == neg[b]
        assert b not in labels[:3] and neg[b] not in labels[:3]


def angular(n):
    h, step, scale = Q(1, n), Q(1, n**6), n**12
    m = 16*scale

    def total(shift):
        whole = single = residues = 0
        for (r, t), s, u in product(permutations(range(4), 2), (-1, 1), (-1, 1)):
            for k, axis in enumerate((r, t, r, t)):
                if axis != 1:
                    continue
                v = read_loop(r, t, s, u, h, k, shift)
                for i, j, sign in ((r, t, s*u), (t, r, -s*u)):
                    data = [[sign*raw_count(v[x][j], scale) if y == i
                             else 2*scale*(x == y)
                             for y in range(4)] for x in range(4)]
                    # Actual relabelling of the lost position to B (index 3).
                    cols = [[row[y ^ i ^ 3] for y in range(4)] for row in data]
                    assert det(cols) == (2*scale)**3*data[i][i]
                    assert partial(cols) == 0
                    whole += det(cols)
                    b0 = (m+cols[0][3])//2
                    matches = (6*m**3-minor(cols, [1, 2, 3], [0, 1, 2]))//2
                    single += b0*(4*m)**3+(4*m-2*b0)*matches
                    residues += partial(cols)
        return h*h*whole/(32*(2*scale)**4), single, residues

    mid = total(0)
    slopes = []
    for sign in (-1, 1):
        end = total(sign*step)
        assert end[1:] == mid[1:]
        slope = h*(end[0]-mid[0])/(sign*step*h**4)
        assert abs(slope-Q(1, 2)) < h*h
        slopes.append(slope)
    print(f"n={n}: angular_full=({slopes[0]},{slopes[1]}), "
          "angular_single_c=(0,0), angular_split=(0,0)")


if __name__ == "__main__":
    run("four", H, [], (3, 3, 3))
    run("seven", H, J[1:], (6, 6, 6))
    run("incomplete", H, J[1:3], (3, 3, 3))
    t = bytes(inversion(i) for i in range(32))
    assert compose(t, t) == compose(W, inverse(R))
    assert all(compose(t, g, inverse(t)) == inverse(g) for g in (W, R))
    h = compose(P, inverse(t))
    run("split", [h, compose(h, W)], [P, compose(P, R)], (1, 2, 2))
    for n in (4, 64, 256):
        angular(n)
