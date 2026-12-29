"""Finite verification of §§4–7 in ORDERS_RU.md, Python 3, standard library only."""

from itertools import combinations, permutations, product


def audit(
    name,
    elements,
    one,
    mult,
    bar,
    side,
    back,
    bit,
    *,
    expected_reverse,
    expected_sign_rule,
    exact_pair_test,
    expected_post,
    expected_bit_sign,
    expected_empty=None,
):
    group = set(elements)
    places = list(product((0, 1), group))
    z = bar(one)
    for x in group:
        assert mult(x, one) == mult(one, x) == x
        assert {mult(x, g) for g in group} == group
        assert {mult(g, x) for g in group} == group
        assert bar(bar(x)) == x != bar(x)
        assert bit(x) in {-1, 1}
    assert all(mult(mult(x, y), w) == mult(x, mult(y, w)) for x, y, w in product(group, repeat=3))

    def cmd(q, place):
        i, g = place
        return i ^ side(q), mult(q if not i else back(q), g)

    def continued(place, word):
        i, g = place
        return i, mult(g, word)

    def signed(place):
        i, g = place
        return i, bar(g)

    assert side(one) == 1 and back(one) == z
    for q in group:
        assert cmd(q, (0, one))[1] == q
        assert {cmd(q, p) for p in places} == set(places)
        for p, w in product(places, group):
            assert cmd(q, continued(p, w)) == continued(cmd(q, p), w)

    rev = all(cmd(bar(q), cmd(q, p)) == p for q, p in product(group, places))
    sign = all(cmd(bar(q), p) == signed(cmd(q, p)) for q, p in product(group, places))
    empty = all(cmd(bar(q), cmd(q, (0, one)))[1] == one for q in group)
    assert empty == (expected_reverse if expected_empty is None else expected_empty)
    assert rev == expected_reverse
    assert sign == expected_sign_rule
    assert all(bit(bar(x)) == -bit(x) for x in group) == expected_bit_sign
    questions = 0
    for q, r, p in product(group, group, places):
        i, x = cmd(q, cmd(r, p))
        j, y = cmd(r, cmd(q, p))
        assert i == j
        if i:
            if name == "S3":
                assert (bit(x) != bit(y)) == (q not in (r, bar(r)))
            continue
        different = q not in (r, bar(r))
        if different or exact_pair_test:
            assert (bit(x) != bit(y)) == different, (name, q, r, p)
        questions += int(different)
    assert questions == len(group) ** 2 * (len(group) - 2)
    post = any(bit(mult(a, b)) != bit(mult(b, a)) for a, b in product(group, repeat=2))
    assert post == expected_post
    print(
        name,
        len(group) // 2,
        "pairs,",
        questions,
        "tests, empty return",
        empty,
        "inverse",
        rev,
        "sign",
        sign,
        "post",
        post,
    )
    return cmd


def symmetric():
    els = list(permutations(range(3)))
    one = (0, 1, 2)
    z = (1, 0, 2)
    t = (0, 2, 1)

    def mult(a, b):
        return tuple(a[i] for i in b)

    s = mult(mult(z, t), z)
    a, b = mult(z, t), mult(t, z)
    assert a != b
    bar = {one: z, z: one, t: s, s: t, a: b, b: a}

    def invbit(q):
        return -1 if q in (z, t, s) else 1

    for second, third in product((z, t, s), repeat=2):
        back = {**bar, a: second, b: third}
        audit(
            "S3",
            els,
            one,
            mult,
            bar.get,
            lambda q: int(q not in (a, b)),
            back.get,
            invbit,
            expected_reverse=(second == third),
            expected_empty=True,
            expected_sign_rule=False,
            exact_pair_test=True,
            expected_post=False,
            expected_bit_sign=False,
        )


def quaternion_or_dihedral(quaternion, swap):
    els = list(product(range(4), range(2)))
    one = (0, 0)
    z = (2, 0)

    def mult(a, b):
        i, j = a
        k, second_side = b
        return (i + (-1) ** j * k + 2 * quaternion * j * second_side) % 4, j ^ second_side

    def side(q):
        return 1 if q in (one, z) else swap

    def back(q):
        return q if swap and q not in (one, z) else mult(z, q)

    cmd = audit(
        "Q8" if quaternion else "D8",
        els,
        one,
        mult,
        lambda q: mult(z, q),
        side,
        back,
        lambda q: (-1) ** (q[0] // 2),
        expected_reverse=bool(quaternion),
        expected_sign_rule=True,
        exact_pair_test=True,
        expected_post=True,
        expected_bit_sign=True,
    )
    if quaternion:
        reps = [(0, 0), (1, 0), (0, 1), (1, 1)]
        for signs in product((-1, 1), repeat=4):
            values = dict(zip(reps, signs))
            values.update({mult(z, g): -b for g, b in zip(reps, signs)})
            for words in combinations(els, 3):
                if len({(i % 2, j) for i, j in words}) < 3:
                    continue
                rows = {tuple(values[mult(g, w)] for w in words) for g in els}
                assert len(rows) == 8
    if not quaternion:
        t = (0, 1)
        assert all(cmd(t, cmd(t, (i, g))) == (i, g) for i, g in product((0, 1), els))


def alternating():
    els = list(product(range(2), range(2), range(3)))
    one = (0, 0, 0)
    z = (1, 1, 0)

    def mult(q, r):
        u, v, j = q
        a, b, k = r
        for _ in range(j):
            a, b = b, a ^ b
        return u ^ a, v ^ b, (j + k) % 3

    def bar(q):
        u, v, j = q
        return u ^ 1, v ^ int(j != 2), j

    def back(q):
        u, v, j = q
        return [(1 ^ v, 1, 0), (u, 1, 1), (u, u, 2)][j]

    def bit(q):
        return (-1) ** q[0]

    cmd = audit(
        "A4",
        els,
        one,
        mult,
        bar,
        lambda q: int(q[2] != 2),
        back,
        bit,
        expected_reverse=False,
        expected_sign_rule=False,
        exact_pair_test=True,
        expected_post=True,
        expected_bit_sign=True,
    )

    c, d = (1, 0, 0), (0, 0, 1)
    assert mult(c, d) == bar(mult(d, c))
    assert bit(mult(c, d)) != bit(mult(d, c))
    probe = (0, 0, 2)
    for i in (0, 1):
        answer = set()
        for g in els:
            row = []
            p = (i, g) if not i else cmd(one, (i, g))
            for w in (one, c):
                t = (0, mult(p[1], w))
                row.extend((bit(t[1]), bit(cmd(probe, t)[1])))
            answer.add(tuple(row))
        assert len(answer) == len(els)
    for g in els:
        for a, b in ((one, z), (z, one)):
            i, name = cmd(a, cmd(b, (0, g)))
            assert i == 0 and bit(name) == bit(g)
    print(
        "A4, post-loss opposite partners, all names separated, "
        "both base returns pass the immediate bit"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    symmetric()
    for flip in (0, 1):
        quaternion_or_dihedral(1, flip)
    quaternion_or_dihedral(0, 1)
    alternating()
