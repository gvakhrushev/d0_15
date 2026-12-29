"""Д10. Частичная чётность и один старый вопрос при фиксированных A,C."""
from fractions import Fraction
from itertools import product

# Общие биты x,y,p,q,h,d,u,z,r. Нулевая запись есть единица, None есть нуль утраты.
X, Y, P, Q, H, D, U, Z, R = (1 << i for i in range(9))


def swap(g):
    return (g & ~15) | ((g & 3) << 2) | ((g & 12) >> 2)


def mul(a, b):
    if a & R:
        b = swap(b)
    sign = bin(a & b & 15).count("1") + bool(a & b & R)
    for i, j in ((Y, X), (Q, P), (D, H)):
        sign += bool(a & i and b & j)
    return a ^ b ^ (Z if sign % 2 else 0)


def word(*args):
    g = 0
    for a in args:
        g = mul(g, a)
    return g


def inv(a):
    b = a & ~R
    b ^= mul(b, b)
    return (swap(b) ^ R ^ Z) if a & R else b


def answer(a, c, d):
    first, second = word(c, inv(a), d), word(d, inv(a), c)
    return None if first == second else first


def early(flips, keep):
    # Проверяем обе стороны на пустом начале. Продолжение справа произвольно.
    commands = {g: (1, g, Z ^ inv(g)) for g in flips}
    base = flips[0]
    commands.update({g: (0, g, Z ^ word(base, g, inv(base))) for g in keep})
    assert len(commands) == len(flips) + len(keep)

    def call(g, state):
        side, name = state
        op = commands[g]
        return side ^ op[0], mul(op[1 + side], name)

    def neg(state):
        return state[0], state[1] ^ Z

    for side, i, j, k in product((0, 1), commands, commands, commands):
        start = side, 0
        assert call(i, call(i, start)) == neg(start)
        a = call(i, call(j, call(k, start)))
        b = call(k, call(i, call(j, start)))
        if i == j or k not in (i, j):
            assert a == b
        else:
            assert a == neg(b) == (call(j, start) if k == i else neg(call(i, start)))
    return {g: op[0] for g, op in commands.items()}


def bit(f, c, lost):
    delta = (c == lost) ^ (c == f)
    return delta ^ (c == lost)


def rate(labels, s, a, c, reverse=False):
    left = (labels[a] != labels[c]) ^ reverse
    outputs = [answer(a, c, d) if left else answer(a, d, c) for d in labels]
    hits = sum(bit(f, w, a) for f in outputs for w in s)
    assert hits == sum(f in s for f in outputs)
    return Fraction(hits, len(labels) * len(s))


def example(n, a, keep):
    flips = [mul(a, b) for b in (0, X, Y, mul(X, Y))]
    labels = early(flips, keep)
    s = set(labels) | {Z ^ b for b in labels}
    assert 0 not in s and len(s) == 2*n == 2*len(labels)
    assert {b for b in s if all(answer(b, c, d) in s | {None}
                                for c, d in product(s, repeat=2))} == (s if n == 4 else {a, Z ^ a})
    for b, c, d in product(s, repeat=3):
        f = answer(b, c, d)
        changes = sum((w == c) ^ (w == f) for w in s | {None})
        assert changes % 2 == int(f is not None and f not in s)
        if b == a and f is not None:
            h = {a, c, d, f}
            h |= {v ^ Z for v in h}
            assert len(h) == 8 and h <= s
            for t in s - h:
                assert answer(a, c, t) is None
                assert answer(c, t, d) not in s | {None}
                assert answer(t, c, d) not in s | {None}
    rates = {rate(labels, s, b, c) for b, c in product(labels, repeat=2) if b != c}
    assert max(rates) == rate(labels, s, a, flips[1]) == Fraction(1, n*n)
    theta = Fraction(sum(answer(a, c, d) is not None for c, d in product(s, repeat=2)), len(s)**2)
    assert theta == Fraction(6 if n <= 6 else 12, n*n)
    print(f"N={n}  even sources={4 if n == 4 else 1}  active={theta}  max bit={max(rates)}")


def orientation(n):
    # r меняет местами две кватернионные восьмёрки и имеет квадрат z.
    e = [0, Q, mul(P, Q)][:n//2]
    a, c = P, mul(P, R)
    labels = early([word(a, y, R) for y in e], [mul(a, y) for y in e])
    s = set(labels) | {Z ^ b for b in labels}
    assert 0 not in s and len(s) == 2*n
    wrong = rate(labels, s, a, c, True)
    assert wrong == Fraction(n-2, 2*n*n) > Fraction(1, 25)
    assert rate(labels, s, a, c) == 0
    print(f"N={n}  wrong order={wrong}  prescribed order=0")


if __name__ == "__main__":
    for g in range(512):
        assert mul(g, inv(g)) == mul(inv(g), g) == 0
    example(4, U, [])
    example(5, U, [word(U, H, D)])
    example(6, mul(U, P), [P, Q])
    example(7, U, [mul(U, v) for v in (P, Q, mul(P, Q))])
    example(8, H, [mul(H, v) for v in (P, Q, mul(P, Q), D)])
    orientation(4)
    orientation(6)
