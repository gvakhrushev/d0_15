"""Д8. Слова на стыке, знаки и цена без предположения о размере счётчика."""

from itertools import product, permutations
from math import prod
from fractions import Fraction

roles = tuple(range(4))
letters = tuple(range(8))


def mul(x, y):
    # p^a q^b times p^c q^d, with central bit 4. An optional extra bit is central.
    a, b, c, d = x & 1, (x >> 1) & 1, y & 1, (y >> 1) & 1
    return x ^ y ^ (4 * ((a * c + b * c + b * d) % 2))


def inv(x):
    return x if x & 3 == 0 else x ^ 4


def neg(state, z=4):
    return (state[0], state[1] ^ z)


def apply(rule, x, mul=mul):
    side, name = rule[x[0]]
    return (side, mul(name, x[1]))


def observe(first, second, start=(0, 0)):
    return apply(first, apply(second, start)), apply(second, apply(first, start))


def rule(q, flip):
    if flip:
        return ((1, q), (0, inv(q) ^ 4))
    return ((0, q), (1, q ^ 4))


def table_choices(q):
    # Second side may report any name. Bijection fixes the output side.
    states = tuple(product(range(2), letters))
    choices = []
    for flip, second in product(range(2), letters):
        u = ((flip, q), (1 - flip, second))
        if all(apply(u, apply(u, x)) == neg(x) for x in states):
            choices.append(u)
    return choices


def check_encounters():
    for x, y, z in product(letters, repeat=3):
        assert mul(mul(x, y), z) == mul(x, mul(y, z))
        assert mul(x, inv(x)) == 0 and mul(x, 4) == x ^ 4
    states = tuple(product(range(2), letters))
    count = passed = passed_all = trials = 0
    for us in product(*(table_choices(q) for q in roles)):
        count += 1
        if not all(observe(us[0], us[i])[0] == neg(observe(us[0], us[i])[1]) for i in roles[1:]):
            continue
        passed += 1
        if not all(
            any(
                i != j and any(len(set(observe(us[i], us[j], x))) == 2 for x in states)
                for j in roles[1:]
            )
            for i in roles[1:]
        ):
            continue
        passed_all += 1
        assert us in [tuple(rule(q, q == 0 or bit) for q in roles) for bit in (0, 1)]
        for r, t, i, sgn, side, x in product(roles, roles, roles, range(2), range(2), states):

            def walk(word):
                value = x
                for idx in reversed(word):
                    value = apply(us[idx], value)
                return neg(value) if sgn ^ side else value

            left = walk((r, t, i))
            right = walk((i, r, t))
            trials += 1
            if r == t or i not in [r, t]:
                assert left == right
            else:
                assert left == neg(right)
                assert left == (walk((t,)) if i == r else neg(walk((r,))))
    assert (count, passed, passed_all, trials) == (343, 8, 2, 8192)
    print(
        f"Q8: compatible pairs of side rules {count}, same-address {passed}, full {passed_all}, Sk19 {trials}"
    )


def parity(perm):
    return (-1) ** sum(i > j for pos, i in enumerate(perm) for j in perm[pos + 1 :])


def oriented(xs):
    r = tuple(x & 3 for x in xs)
    if len(set(r)) < 4:
        return 0
    return parity(r) * (-1) ** sum(x >> 2 for x in xs)


def price():
    gram = [[int(mul(x, y) == 0) - int(mul(x, y) == 4) for x in roles] for y in roles]
    assert gram == [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]

    # Intentionally unequal address counts, with one fixed label per column.
    def weight(x, r):
        return 1 + ((x % 4) + 2) * (r + 3) + (8 + r) * (x == r) + (x >= 4)

    W = [[weight(g, r) + weight(g ^ 4, r) for r in roles] for g in roles]
    L = [[weight(g, r) - weight(g ^ 4, r) for r in roles] for g in roles]
    N = prod(sum(weight(x, r) for x in letters) for r in roles)
    det = sum(parity(s) * prod(L[g][r] for r, g in enumerate(s)) for s in permutations(roles))
    perm = sum(prod(W[g][r] for r, g in enumerate(s)) for s in permutations(roles))
    assert det != 0

    def T(a, c, d):
        return mul(c, mul(inv(a), d))

    count = changed = unchanged = event = 0
    for xs in product(letters, repeat=4):
        a, c, d, b = xs
        u = T(a, c, d)
        v = T(a, d, c)
        assert u ^ v in (0, 4)
        f = u if u != v else -1
        event += int(f in (b, b ^ 4) and T(c, a, d) == u ^ 4)
        assert int(f == b) - int(f == b ^ 4) == oriented(xs)
        assert int(f == b) + int(f == b ^ 4) == abs(oriented(xs))
        losses = []
        for old in (b, -1):
            changed_bits = 0
            for item in (*letters, -1):
                for bit in (0, 1):
                    possible = [
                        new for new in (0, 1) if (new == (item == f)) == (bit == (item == old))
                    ]
                    assert len(possible) == 1
                    changed_bits += int(bit != possible[0])
            assert changed_bits == 4 * (old != f)
            losses.append(changed_bits // 2)
        count += losses[0] * prod(weight(x, r) for r, x in enumerate(xs))
        changed += losses[0]
        unchanged += losses[1]
    assert count == 2 * N - perm - det
    assert (changed, unchanged) == (488 * 2**4, 192 * 2**4)
    assert Fraction(event, 8**4) == Fraction(3, 32)
    print(
        f"Sk18-24: 4096 signed fillings, totals {changed} and {unchanged}; unequal W N={N} perm={perm} det={det} changes={count}"
    )


def sixteen(x, y):
    i, j = x % 8, x // 8
    k, b = y % 8, y // 8
    return (i + (-1) ** j * k + 4 * j * b) % 8 + 8 * (j ^ b)


def controls():
    # Q16 gives a wrong address with fully distinguishable orders.
    group = tuple(range(16))
    for x, y, z in product(group, repeat=3):
        assert sixteen(sixteen(x, y), z) == sixteen(x, sixteen(y, z))

    def other(q, state):
        a, x = state
        qi = next(g for g in group if sixteen(q, g) == 0)
        return 1 - a, sixteen(q if a == 0 else qi ^ 4, x)

    reps = roles + (8, 9, 10, 11)
    same_place = []
    for p, x in product(reps, product(range(2), group)):
        assert other(p, other(p, x)) == neg(x)
        for q in reps:
            if p == q:
                continue
            left, right = other(p, other(q, x)), other(q, other(p, x))
            assert left != right
            if p == 0 and x == (0, 0) and left == neg(right):
                same_place.append(q)
    assert same_place == [2, 8, 9, 10, 11]
    # Q8 x C2, only one failure in the support tests.
    rules = {q: rule(q, q & 3 == 0 or q >= 8) for q in reps}
    missed = [q for q in reps[1:] if len(set(observe(rules[0], rules[q]))) < 2]
    assert missed == [8]
    for p in reps[1:]:
        assert any(q != p and len(set(observe(rules[q], rules[p]))) == 2 for q in reps[1:])

    # More accessible memory. All pairs change the sign, even for eight roles.
    def large(q, start):
        t, g = start
        bit = sum((t >> j) & 1 for j in range(q + 1)) % 2
        return t ^ (1 << q), g ^ q ^ (8 * bit)

    for x in product(range(256), range(16)):
        for i in range(8):
            assert large(i, large(i, x)) == neg(x, 8)
            for j in range(i):
                assert large(i, large(j, x)) == neg(large(j, large(i, x)), 8)
    print(
        "Q16: all pairs differ but only 5/7 on the same address; Q8 x C2: 6/7; extra memory: 8 roles, all pairs"
    )


def thresholds():
    def observed(reps, nonabelian_square):
        def combine(x, y):
            return mul(x, y) ^ (4 if not nonabelian_square and x & y & 1 else 0)

        def T(a, c, d):
            inverse = next(v for v in (*reps, *(h ^ 4 for h in reps)) if combine(a, v) == 0)
            return combine(c, combine(inverse, d))

        count = 0
        weak = 0
        for a, c, d, b in product(reps, repeat=4):
            t = T(a, c, d)
            if t in (b, b ^ 4) and T(a, d, c) == t ^ 4:
                weak += 1
                count += int(T(c, a, d) == t ^ 4)
        return Fraction(count, len(reps) ** 4), Fraction(weak, len(reps) ** 4)

    quat = observed(roles, True)
    dihedral = observed(roles, False)
    large = observed(roles + (8, 9, 10, 11), True)
    assert quat == (Fraction(3, 32),) * 2
    assert dihedral == (Fraction(1, 32), Fraction(3, 32))
    assert large == (Fraction(3, 64),) * 2
    print("post-loss event (4): Q8 3/32, D8 1/32 (without swap 3/32), Q8 x C2 3/64")


if __name__ == "__main__":
    check_encounters()
    price()
    controls()
    thresholds()
