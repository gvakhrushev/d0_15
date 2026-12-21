"""Finite checks for §§29–32. No extra work register and no fitted parameters."""
from collections import Counter
from itertools import product

BITS = range(4)
ZONES = (9, 9, 11, 13)
SIZES = (1, 8, 11, 13)
SCALE = 3432


def cycles(op, states):
    todo = set(states)
    assert set(map(op, todo)) == todo
    lengths = Counter()
    while todo:
        start = x = min(todo)
        n = 0
        while x in todo:
            todo.remove(x)
            n += 1
            x = op(x)
        assert x == start
        lengths[n] += 1
    return lengths


def program(f, ready, split):
    # At the input of this illustrative transfer the two-bit f is available.
    commands = ([2, 1, 0] if split else [3, 0]) * 2
    T = len(commands)
    states = set(product(range(T), BITS, BITS))

    def W(x):
        j, r, s = x
        mask = commands[j]
        if mask:
            r ^= f & mask
        elif ready:
            r, s = s, r
        return (j+1) % T, r, s

    def V(x):
        j, r, s = x
        if ready and commands[:j].count(0) % 2:
            return j, r, s ^ 3
        return j, r ^ 3, s

    n = 2*T if ready and f else T
    expected = Counter({n: 16*T//n})
    assert cycles(W, states) == expected
    assert cycles(lambda x: V(W(x)), states) == expected
    for x in states:
        assert x != V(x) and V(V(x)) == x and W(V(x)) == V(W(x))
        u = x
        for _ in range(n):
            assert u != V(x)
            u = W(u)
        assert u == x
    for r, s in product(BITS, repeat=2):
        a = b = (0, r, s)
        for _ in range(T):
            a, b = W(a), V(b)
        delta = f if ready else 0
        assert a == (0, r ^ delta, s ^ delta)
        assert b == (0, r, s)


def sign(r):
    return (-1)**((r >> 1) + (r & 1))


def interrupts():
    for r in BITS:
        assert sign(r ^ 2) == -sign(r)
        assert sign(r ^ 3) == sign(r)
        # A second physical state with the same parity can change the old label.
        assert r ^ 3 != r
        for f in BITS:
            # The original r can be read if the partial correction is accessible.
            assert sign(r ^ (f & 2))*sign(f & 2) == sign(r)
    # With no retained mask, the same intermediate readout supports opposite old signs.
    assert 0 ^ 2 == 2 ^ 0 and sign(0) != sign(2)


def signed_counts(f, ready, hostile):
    # The phase is applied at each D, as in the historical control (СкМ153).
    counts = Counter()
    seen = set()
    for r, s in product(BITS, repeat=2):
        if (r, s) in seen:
            continue
        u, v, total, n = r, s, 1, 0
        while (u, v) not in seen:
            seen.add((u, v))
            n += 1
            for _ in range(2):
                if hostile and not (f & 2) and u & 2:
                    total *= -1
                u ^= f
                if ready:
                    u, v = v, u
        assert (r, s) == (u, v)
        counts[n, total] += 1
    return counts


def cancellation():
    for f, ready, hostile in product(BITS, range(2), range(2)):
        counts = signed_counts(f, ready, hostile)
        N = int(bool(ready and f))
        b, c = counts[1, -1], counts[2, -1]
        assert 8*N+b == (8*ready if hostile else 8*N)
        assert c == 0
        for k in range(1, 18):
            # Moments of W^T. Other powers have zero trace by the stage clock.
            tr = sum(n*s**(k//n)*v for (n, s), v in counts.items() if k % n == 0)
            assert tr == 16 - (8*N+b)*(2-2*(k % 2 == 0)) - c*(
                4*(k % 2 == 0)-4*(k % 4 == 0))
    # Also test the general formula when the long orbits carry negative signs.
    for n in (1, 2):
        for k in range(1, 18):
            plus = n*int(k % n == 0)
            minus = plus*(-1)**(k//n)
            assert plus+minus == 2*n*int(k % (2*n) == 0)


def heat_moments(n, moving, order):
    """Exact traces of [3432 (I-Delta)]^k on TWO n-cycles, k <= order.

    Use the four equitable classes in the row-normalized frame, then restore
    all 7+10+12 zero-sum directions. Independent loop coordinates are the
    W shift at the owner and the exchange of the two orbits elsewhere.
    """
    d = [SCALE//(35-z) for z in ZONES]
    edges = [[] for _ in ZONES]
    for i, j in product(range(4), repeat=2):
        if ZONES[i] != ZONES[j]:
            edges[i].append((j, 0, 0, d[i]*SIZES[j]))
        elif i == j == 0:
            edges[i].extend([(0, 1, 0, d[i]), (0, -1, 0, d[i])])
        elif i == j:
            edges[i].append((j, 0, int(moving), 2*d[i]))
    assert all(sum(e[-1] for e in row) == SCALE for row in edges)
    rows = [Counter({(i, 0, 0): 1}) for i in range(4)]
    for k in range(order+1):
        trace = sum(row[i, 0, 0] for i, row in enumerate(rows))
        if not moving or k % 2 == 0:
            trace += sum((SIZES[j]-1)*(2*d[j])**k for j in (1, 2, 3))
        yield 2*n*trace
        new = [Counter() for _ in rows]
        for i, row in enumerate(rows):
            for (j, shift, other), weight in row.items():
                for target, step, flip, w in edges[j]:
                    new[i][target, (shift+step) % n, other ^ flip] += weight*w
        rows = new


def heat():
    for T in (4, 6):
        differences = []
        for moving in (False, True):
            a, b = (list(heat_moments(n, moving, 24)) for n in (T, 2*T))
            assert a[0] == 2*T*33 and b[0] == 4*T*33
            gap = [2*x-y for x, y in zip(a, b)]
            assert all(x >= 0 for x in gap) and not any(gap[:T])
            assert gap[T] == 8*T*(SCALE//26)**T
            differences.append(gap)
        old, moving = differences
        assert all(x <= y for x, y in zip(moving, old))
        assert moving[T+3] < old[T+3]
        print("T =", T, "paired heat moment gap at T =", moving[T],
              "after scaling by 3432^T")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions are required.")
    interrupts()
    for params in product(BITS, range(2), range(2)):
        program(*params)
    cancellation()
    heat()
    print("OK  moving uncalled lines, interrupted parity and signed orbit cancellation")
