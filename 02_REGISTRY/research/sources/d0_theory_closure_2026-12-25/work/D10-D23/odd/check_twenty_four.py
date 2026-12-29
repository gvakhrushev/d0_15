"""Exact controls for (13), (16) and (21)."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product

import sympy as s

from check_odd import W, N, ZERO, NEG, free_components


def edges(k):
    def phase(i):
        return (k[abs(i)-1] * (1 if i > 0 else -1)) % N

    def factor(i):
        return 0 if i > 0 else (N//2 + phase(i)) % N

    for a, b, omit in W[:8]:
        eq = (abs(a)-1, abs(b)-1, (factor(-a)-factor(b)) % N, omit)
        yield (phase(a)+phase(b)) % N != 0, eq


def graph():
    # For a fixed component of H*P, active words are full by skewness.
    # At a large peak (16) adds inactive words.
    linear, peak, plane = 0, 0, 0
    for k in product(range(N), repeat=4):
        graph_edges = tuple(edges(k))
        active = [e for flag, e in graph_edges if flag]
        if k != ZERO and k[3] != NEG[3] and free_components(active):
            linear += 1
            first = k[2] == k[3] == 0 and (k[0] == 0) != (k[1] == 0)
            second = (k[3] not in (0, N//2) and k[0] == k[1] == (-k[2]) % N
                      and k[0] in (k[3], (-k[3]) % N))
            assert first or second
        for r, t in combinations_with_replacement(range(4), 2):
            forced = [e for flag, e in graph_edges if flag or e[-1] not in (r, t)]
            if k[3] != NEG[3]:
                peak += 1
                assert not free_components(forced)
            else:
                for part in free_components(forced):
                    if 3 not in part:
                        assert all(k[i] == N//2 for i in part)
                plane += 1
    print("linear exceptions away from zero and minus on 3", linear)
    print("component tests at a peak, off and on plane 3", peak, plane)


def null_test():
    # The linear kernel is detected by the quadratic test.
    h = s.Matrix([[0, 1, 0, 0], [1, 0, 0, 0],
                  [0, 0, -1, 0], [0, 0, 0, -1]])
    r = [s.eye(4)[:, i] for i in range(4)]
    m, x, y = s.symbols("m x y", real=True)
    v = x*r[2]+y*r[3]
    for a, b in ((0, 1), (1, 0)):
        p = -r[a]*v.T-v*r[b].T
        assert p.T*h+h*p == s.zeros(4) and p**3 == s.zeros(4)
        q = s.eye(4)+m*p+m**2*p**2/2
        assert (q.T*h*q).expand() == h
        both = (q+q.inv()-2*s.eye(4)).expand()
        assert both == (m**2*(x**2+y**2)*r[a]*r[b].T).expand()
        covered = 0
        for letter, second, omit in W[:8]:
            if b+1 not in (abs(letter), abs(second)) or omit == b:
                continue
            u = s.eye(4)[:, [i for i in range(4) if i != omit]]
            assert u.T*both.T*both*u != s.zeros(3)
            assert u.T*h*p*u != s.zeros(3)
            covered += 1
        assert covered == 2
        print("parity", a, "words detecting the square", covered, "value",
              s.factor(both[a, b]))


def critical():
    # Blocks [2^q, 2^(q+1)). Summability of the leakage at even
    # boundaries does not require summability of all partial tails.
    expense = Q(0)
    first = Q(0)
    for k in range(1, 13):
        start = 2**k
        tail = Q(0)
        for i in reversed(range(start, 2*start)):
            tail += Q(1, i*(i+1))
            first += tail
        assert tail == Q(1, 2*start)
        expense += tail
    assert expense < Q(1, 2) and first > 2
    print("12 blocks, total at boundaries", expense, "all tails > 2")
    x = Q(2, 3)
    p, q = 2, x
    for m in range(2, 65):
        p, q = q, x*q-p
        assert q != x
    print("cosine 1/3 cannot repeat, checked m=2..64")


if __name__ == "__main__":
    graph()
    null_test()
    critical()
