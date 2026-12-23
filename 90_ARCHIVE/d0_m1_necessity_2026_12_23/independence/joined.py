"""Paid splices after occupancy, before the last real issue.

Every equation about return and every coefficient of the logarithms
is checked on integer exponents. The controllers are not inserted into
the ordinary determinant. No input is selected on the value of its fee.
"""
import json
from itertools import product

import numpy as np

from late import need

L = 4
N = 4**L
M = np.arange(N)
CELLS = 4**np.arange(L)
LABELS = (M[:, None]//CELLS) % 4
RIGHT = (LABELS == 1) | (LABELS == 2)
TAG = np.where(RIGHT, 1, LABELS)
LENGTH = 2*L + ((LABELS & 1) + (LABELS >> 1)).sum(axis=1)
PROPER = np.all(RIGHT, axis=1)
SWAP = LABELS[:, (0, 2, 1, 3)] @ CELLS
X, Y = np.indices((N, N)).reshape(2, -1)
WIDTH = 14


def vectors():
    # All of AA, AB, BA, BB occur as controls. Row controls commute
    # when the control location is held fixed.
    for i in range(L):
        yield np.where(RIGHT[:, i], M ^ (3*CELLS[i]), M)
        for k, label in product(range(L), range(4)):
            if k == i:
                continue
            yield np.where(RIGHT[:, i] & (LABELS[:, k] == label), M ^ (3*CELLS[i]), M)


def rotate(k):
    y = LABELS.copy()
    if k is not None:
        y[RIGHT[:, k], k] ^= 3
    return np.roll(y, 1, axis=1) @ CELLS


def gauge(i, tick, x, y):
    if tick == 0 or tick == L:
        return np.zeros_like(x)
    # A nonconstant source cost even on the live diagonal.
    shape = TAG @ (2*np.arange(L)+1)
    return ((i+tick*shape[x]+(i+1)*shape[y]+2*(x == y)) % 5)-2


def receipt(head, tail, wire, label):
    need(np.all(head + wire + tail == 0), label)


def ledger(p, axes, code, shift=0):
    """Both passages, each direction separately, no grouping by outcome."""
    entry = np.zeros((4, WIDTH), dtype=np.int64)
    body = np.zeros((4, WIDTH), dtype=np.int64)
    price = np.zeros((4, WIDTH), dtype=np.int64)
    for i, motion in enumerate((p, np.argsort(p), p, np.argsort(p))):
        x = X.copy()
        y = Y.copy()
        h = np.zeros_like(x)
        inv = np.argsort(axes)

        def value(tick, a, b):
            return gauge(i, tick, inv[a], inv[b])

        for tick in range(L):
            # A is given the same extra unit on the marked contact.
            ref = 6+(i+tick) % 3 + shift*((tick == 1)-(tick == L-1))
            new = motion[x]
            d = value(tick, x, y)
            next_d = value(tick+1, new, y)
            actual = ref + next_d-d
            need(np.all((0 <= actual) & (actual < WIDTH)), "all true raw powers fit")
            need(np.all(h == d), "full prefix")
            h += actual-ref
            need(np.all(h == next_d), "all suffixes and heads match")
            need(np.all(LENGTH[x] == LENGTH[new]), "all cylinder masses")
            active = (tick == 0) | (x == y)
            waiting = (tick+1 < L) & (new != y)
            charge = actual[active & waiting]
            count = np.bincount(charge, minlength=WIDTH)
            if tick == 0:
                entry[i] = count
            elif tick < L-1:
                body[i] += count
                # One observed proper mismatch, chosen by the ordinary motion.
                w = np.flatnonzero((x == y) & PROPER[y] & waiting)
                need(len(w) and np.all(actual[w] == actual[w[0]]), "one real proper fee")
                price[i, actual[w[0]]] += 1
            else:
                need(not len(charge), "final opening")
            if code and tick:
                for g in vectors():
                    a, b = g[x], g[y]
                    need(np.all(LENGTH[x]+LENGTH[y] == LENGTH[a]+LENGTH[b]), "matched cylinder")
                    need(np.all((x == y) == (a == b)), "no change of joint rights")
                    receipt(d, -value(tick, a, b), 0, "finished B-only exchange")
            x = new
        need(not h.any(), "ordinary last receipt")
    return entry, body, price


def crossed(p, q):
    # Two physical slot orders. A is kept on its own complete path.
    for i, (s, t) in enumerate(((p, q), (np.argsort(p), np.argsort(q)))*2):
        first = np.argsort(t)[SWAP[s]]
        need(np.all(t[first] == SWAP[s]), "entry and exit commute")
        need(np.all(LENGTH[first] == LENGTH), "no loss at the open inlet")
        for k in range(L+1):
            a = first if k == 0 else SWAP
            old = gauge(i, k, X, Y)
            new = gauge(i, k, SWAP[a[X]], SWAP[SWAP[Y]])
            receipt(old, -new, 0, "forward mixed B")
            receipt(new, -old, 0, "reverse mixed B")


def hostile(p):
    # A site-dependent change of fee only on mismatches. Equality of
    # full ordinary answers never probes this exponent at a joint cut.
    g = next(vectors())
    d = ((LABELS[X, 0] == 2) & (LABELS[Y, 0] == 1)).astype(int)
    other = ((LABELS[g[X], 0] == 2) & (LABELS[g[Y], 0] == 1)).astype(int)
    need(not np.any(d[X == Y]), "all old open contacts")
    receipt(d, -d, 0, "direct disguise")
    extra = other-d
    receipt(d, -other, extra, "compensating forward cable")
    receipt(other, -d, -extra, "compensating reverse cable")
    need(np.any(extra < 0) and np.any(extra > 0), "neutral cable detects the change")
    need(np.all(1+extra >= 0) and np.all(1-extra >= 0), "one extra reference unit suffices")
    # Pair equal-mass terms before and after the involution. Their
    # sum factor p+p^{-1} is strictly greater than 2 for 0<p<1.
    need(np.all(g[g] == M) and np.all(LENGTH[g] == LENGTH), "involution of equal weights")
    idx = g[X]*N+g[Y]
    need(np.all(extra[idx] == -extra), "violates conditional Kraft on each changed pair")
    selected = (LABELS[p, 0] == 2) & (LABELS[M, 0] == 1)
    need(np.any(selected), "fee is actually incurred on P to Q")
    return dict(changed=int(np.count_nonzero(extra)), paid=int(np.count_nonzero(selected)))


def main():
    p = rotate(None)
    q = SWAP[rotate(0)[SWAP]]
    eq = SWAP[rotate(1)[SWAP]]
    fixed = [int(np.count_nonzero(move == M)) for move in (p, q, eq)]
    need(fixed == [4, 2, 2], "same two invalid starts")
    crossed(p, q)
    entry, body, price = ledger(p, M, True)
    for t in (q, eq):
        more, new, tariff = ledger(t, SWAP, False)
        need(np.array_equal(entry, more), "all open contacts paid")
        need(np.array_equal(price, tariff), "all proper fees agree")
        need(np.array_equal(new-body, (fixed[0]-fixed[1])*price), "all directions and charges")
    # Leave both full paths and relative prefixes unchanged but move
    # one working unit from the last contact to an interior one.
    _, tilted, _ = ledger(p, M, False, shift=1)
    need(np.any(tilted != body), "A and B simultaneous crossing is insufficient")
    expense = np.array([0, 1, 0, -1])
    future = np.append(expense[::-1].cumsum()[::-1], 0)
    need(future[0] == 0 and future[-1] == 0 and future[2] != 0,
         "one A-only crossing detects the shift")
    need(np.all(np.diff(-future) == expense), "true step recovered from adjacent cuts")
    return dict(lists=N, occupied=N*N, generators=len(list(vectors())), fixed=fixed,
                complete=int(entry.sum()), difference=(2*price.sum(axis=0)).tolist(),
                future=future.tolist(), hidden=hostile(p))


if __name__ == "__main__":
    print(json.dumps(main()))
