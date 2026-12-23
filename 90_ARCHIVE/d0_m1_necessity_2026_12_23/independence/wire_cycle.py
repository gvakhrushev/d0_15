"""Exhaustive two-list fee profiles, and a literal paid route on three pairs.

The first X controls a rotation of three places. AA/BB are real inputs.
Every mask is built from unconditional and singly-controlled exchanges.
No Monte Carlo samples and no tariff is chosen to make a profile cancel.
"""
import json

import numpy as np

from late import need

M = 3
N = 4**M
NAMES = np.arange(N, dtype=np.int32)
AT = np.arange(M)
MASK = np.array((1, 2))


def unpack(x):
    return (np.asarray(x)[..., None] >> (2*AT)) & 3


def pack(words):
    return (words << (2*AT)).sum(axis=-1)


def fmt(x):
    return np.where((x == 1) | (x == 2), 1, x)


def exchange(x, place, yes=True):
    x[..., place] ^= np.where((fmt(x[..., place]) == 1) & yes, 3, 0)


def cycle_bit(x, left, right):
    exchange(x, right, x[..., left] == 2)


def wire_ops():
    # On the proper bits, multiplication by X modulo X^3 + X + 1.
    for i, j in ((1, 2), (0, 1)):
        yield i, j
        yield j, i
        yield i, j
    yield 0, 1


def schedule():
    # Loop on all nonzero multipliers. Malformed words participate too.
    bits = unpack(NAMES)
    keys = np.arange(1 << (4*M-1), dtype=np.int32)[:, None]
    result = []
    for _ in range(7):
        now = np.broadcast_to(bits, (len(keys), N, M)).copy()
        for i in AT:
            exchange(now, i, ((keys >> i) & 1) == 1)
            for j in AT:
                if i == j:
                    continue
                for f, mark in enumerate((0, 3)):
                    phase = 2*M-1 + i - (2*j + f)
                    exchange(now, i, (now[..., j] == mark) & (((keys >> (M+phase)) & 1) == 1))
        need(np.all(fmt(now) == fmt(unpack(NAMES))), "every original AA/BB in place")
        result.append(pack(now).astype(np.int32))
        for i, j in wire_ops():
            cycle_bit(bits, i, j)
    proper = np.all(np.isin(unpack(NAMES), MASK), axis=1)
    need(np.array_equal(bits[proper], unpack(NAMES)[proper]), "field period on proper inputs")
    out = np.concatenate(result)
    need(np.all(np.sort(out, axis=1) == NAMES), "no erasure")
    return out


def shift(k):
    a = unpack(NAMES)
    if k is not None:
        exchange(a, k)
    return pack(np.roll(a, 1, axis=1))


def one_fee(maps, p):
    # The same sums over different input letters as in the actual detector.
    def at_contact(a, b):
        x = maps[:, a]
        y = maps[:, b]
        need(np.all((x == y) == (a == b)), "literal joint answer")
        rc = (x != y)
        return np.bincount(x[rc]*N+y[rc], minlength=N*N).reshape(N, N)
    out = []
    for move in (p, np.argsort(p)):
        inside = at_contact(move, NAMES)
        # Every row of the open input is occupied. Independence from move
        # follows from its bijectivity, checked numerically here.
        need(np.all(np.sort(maps[:, move], axis=1) == NAMES), "all first inputs")
        opening = len(maps) * (1 - np.eye(N, dtype=np.int64))
        out.append(opening + (M-2)*inside)
    return np.stack(out)


def priced_route(p):
    """All 4096 ordered addresses. New stage for every local command.
    Old rights are transported before the identity test. Use one nontrivial
    setting from the cycle to check the actual price at *every* stage.
    """
    mask = 1539
    a, b = np.indices((N, N)).reshape(2, -1)
    a, b = unpack(a), unpack(b)
    source = (a.copy(), b.copy())
    old = np.ones(len(a), dtype=bool)
    fee = np.zeros(len(a), dtype=int)
    total = fee.copy()
    paid = np.zeros((2, N, N), dtype=int)
    stages = 0

    def pay(x, y, live, direction=0, contact=False):
        nonlocal old, fee, stages
        stages += 1
        # Include *both* complete lists, even in a non-comparison step.
        val = np.where(live, 0, (pack(x)*13 + pack(y)*5 + stages) % 3 - 1)
        due = 2 + val - fee
        need(np.all((0 <= due) & (due <= 4)), "per-edge bill")
        total[:] += due
        debit = old & ~live
        if not contact:
            need(not debit.any(), "no unpaid change of eligibility")
        need(np.all(due[debit] == 2 + val[debit]), "P to Q amount")
        np.add.at(paid[direction], (pack(x)[debit], pack(y)[debit]), 1)
        old, fee = live, val

    def controls(inverse):
        ops = list(wire_ops())
        mask_ops = [(i, j, m) for i in AT for j in AT if i != j for m in (0, 3)]
        if not inverse:
            for i, j in ops:
                for x in (a, b):
                    cycle_bit(x, i, j)
                    pay(a, b, old)
        for i in AT:
            for x in (a, b):
                exchange(x, i, (mask >> i) & 1 == 1)
                pay(a, b, old)
        for i, j, m in mask_ops:
            bit = 3*M-1 + i - (2*j + int(m == 3))
            for x in (a, b):
                exchange(x, i, (((mask >> bit) & 1) == 1) & (x[:, j] == m))
                pay(a, b, old)
        if inverse:
            for i, j in reversed(ops):
                for x in (a, b):
                    cycle_bit(x, i, j)
                    pay(a, b, old)

    for attempt in range(2):
        for direction, move in enumerate((p, np.argsort(p))):
            for tick in range(M):
                a[:] = unpack(move[pack(a)])
                pay(a, b, old)
                check = (a == b).all(axis=1)
                controls(False)
                need(np.all((a == b).all(axis=1) == check), "transported names")
                live = check if tick < M-1 else np.ones_like(check)
                pay(a, b, live, direction, True)
                controls(True)
            if direction == 0:
                # Nontrivial turnaround twice, once on each V.
                exchange(b, 0, a[:, 0] == 2)
                pay(a, b, old)
    need(np.all(a == source[0]) and np.all(b == source[1]), "two receipts")
    need(np.all(total == 2*stages) and old.all(), "same raw exponent including refusals")
    return paid, stages, mask + 2**(4*M-1)


def main():
    maps = schedule()
    versions = [shift(k) for k in (None, 0, 1)]
    fixed = [int((v == NAMES).sum()) for v in versions]
    need(fixed == [4, 2, 2], "two wrong starts and all proper starts")
    profiles = [one_fee(maps, v) for v in versions]
    valid = np.all(np.isin(unpack(NAMES), MASK), axis=1)
    distinct = valid[:, None] & valid[None, :] & ~np.eye(N, dtype=bool)
    expected = distinct * (len(maps)*2 // (8*7))
    need(np.all(profiles[1] - profiles[0] == expected), "every fee on either direction")
    need(np.array_equal(profiles[1], profiles[2]), "every price cancels at equal count")
    for v in versions:
        paid, length, index = priced_route(v)
        need(np.all(2*one_fee(maps[index:index+1], v) == paid), "actual price, both V")
    # Inverting each mask at assessment reinstates the old address profile.
    # This is just one fixed rule on the exposed code and physical letters.
    single = [one_fee(NAMES[None, :], v) for v in versions]
    bad = single[1].sum(axis=0)-single[2].sum(axis=0)
    adv = int(bad[bad > 0].sum())
    need(adv > 0 and bad.sum() == 0, "revealed phase changes price at identical count")
    # On one traversal a tariff sensitive to the old names is exposed
    # by a single relabelling. Compare even at ZERO difference in count.
    loss = bad > 0
    def witness(g):
        return int((bad*loss[np.ix_(g, g)]).sum())
    single_checks = []
    for i in AT:
        for z in (None, 0, 1, 2, 3):
            x = unpack(NAMES)
            exchange(x, i, True if z is None else x[:, (i+1) % M] == z)
            single_checks.append(witness(pack(x)))
    need(min(single_checks) < adv, "one local exchange detects the excessive reading")
    print(json.dumps(dict(codes=len(maps), fixed=fixed, per_edge=int(expected.max()),
                          after_one=min(single_checks),
                          directions=2, outcomes=N*N, proper=int(distinct.sum()),
                          old_positive=adv, two_V_stages=length, arrows=N*N*length)))


if __name__ == "__main__":
    main()
