"""Sharp example in SHARP_RU.md. Python 3 standard library only."""

from itertools import product
from fractions import Fraction as Q

G = list(product(range(6), range(2)))
e, z = (0, 0), (3, 0)


def mul(a, b):
    i, j = a
    k, second_side = b
    return ((i + (-1) ** j * k + 3 * j * second_side) % 6, j ^ second_side)


def f(a):
    return 1 if a[0] < 3 else -1


def s(q):
    return int(q == e or q == z)


def U(q, x):
    side, g = x
    b = mul(z, q)
    return side ^ s(q), mul(b if side else q, g)


def measure(q):
    sq, comm = 0, 0
    for g in G:
        a, x = U(q, U(q, (0, g)))
        assert a == 0
        sq += int(f(x) == f(g))
        side = 1 ^ s(q)
        a, x = U(e, U(q, (side, g)))
        b, y = U(q, U(e, (side, g)))
        assert a == b == 0
        comm += int(f(x) == f(y))
    return Q(sq, len(G)), Q(comm, len(G))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    assert all(mul(mul(a, b), c) == mul(a, mul(b, c)) for a, b, c in product(G, repeat=3))
    assert all(
        mul(a, e) == mul(e, a) == a and any(mul(a, b) == mul(b, a) == e for b in G) for a in G
    )
    assert all(mul(g, z) == mul(z, g) and f(mul(z, g)) == -f(g) for g in G)
    X = list(product(range(2), G))
    assert all(len({U(q, x) for x in X}) == len(X) for q in G)
    for q, x in product(G, X):
        a, g = U(q, x)
        assert U(mul(z, q), x) == (a, mul(z, g))
        for r in G:
            assert U(q, (x[0], mul(x[1], r))) == (a, mul(g, r))
    assert measure(e)[0] == measure(z)[0] == 0
    checks = [measure(q) for q in G if q not in (e, z)]
    assert checks.count((Q(1, 3), 0)) == 4 and checks.count((0, 0)) == 6
    score = sum(a + b for a, b in checks) / (len(G) - 2)
    assert score == Q(2, 15)
    print("All ordered multiplications, signatures, right continuations and probes verified.")
    print("Anchored cost =", score, "mean contrast off anchor =", 1 - score / 2)
