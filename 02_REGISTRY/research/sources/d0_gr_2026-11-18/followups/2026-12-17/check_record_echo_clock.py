"""Paid one-bit monitor with an uncleared tape on a returning clock.

Direct gates on all 64 axes, all four neighbours per side, archive after
real readout, then the three-layer closure of ZC12c. No sampled histories.
"""
from itertools import product

import numpy as np

from check_local_contrast import G
from check_m1_return import check, mul, near, price, z
from check_record_echo import grouped, tint


def power_of(A, n):
    out = np.eye(len(A))
    while n:
        if n % 2:
            out = mul(out, A)
        A = mul(A, A)
        n //= 2
    return out


def closure():
    # Actual parity of the complete address is b. Work is the low bit.
    perm = np.zeros((64, 64))
    for j in range(32):
        for b in range(2):
            u = (j+1) % 32
            perm[2*u+(b ^ (bin(u).count("1") % 2)), 2*j+(b ^ (bin(j).count("1") % 2))] = 1
    first = np.kron(np.eye(32), G)
    second = first.T.copy()
    second[:2, :2] = G
    M = mul(perm, second, first)
    e = np.eye(64)[:, 0]
    basis = []
    for _ in range(64):
        basis.append(e)
        e = mul(M, e)
    gram = mul(np.array(basis), np.array(basis).T)
    near(np.linalg.cond(gram), (1+np.sqrt(5))/2, "root cyclic on the whole tape")
    return M


def run(E, F, M):
    power, tau = tint(2)
    H, I = np.diag([1., 0.]), np.eye(2)
    C = G.T@H@G
    mem, one = np.eye(32), np.eye(64)
    J = np.diag([1.]+[0.]*63)
    zero = 0*one
    W = one
    cut = J
    maps = [one]
    cost, length = 0., 0

    def full(P):
        return np.kron(mem, P)

    def advance(U, after, held=False, read=False, repeats=1):
        nonlocal W, cut, cost, length, maps
        check(repeats == 1 or held, "all repeated gates stand on a held cut")
        transferred = mul(U, cut)
        leak = transferred-mul(after, transferred)
        if held:
            near(leak, 0, "held coordinate test on full width")
        else:
            cost -= np.log1p(-z*np.linalg.eigvalsh(mul(leak.T, leak))).sum()
        # Each of these repetitions is a separate paid layer with zero leakage.
        check(repeats == 1 or np.linalg.norm(after-cut) == 0, "constant repeat")
        unitary = power_of(U, repeats)
        W = mul(unitary, W)
        maps = [mul(unitary, A) for A in maps]
        cut = after
        if read:
            maps = [mul(Q, A) for A in maps for Q in (after, one-after)]
        length += repeats

    def read_tape():
        advance(one, zero)
        for bit in range(5):
            advance(one, np.diag((np.arange(64) >> (bit+1)) & 1))
        advance(one, zero)

    def toggle(bit, P):
        flip = mem[:, np.arange(32) ^ (1 << bit) ^ 16]
        advance(np.kron(flip, P)+full(I-P), cut, True)

    def turn(P, count, moving=True):
        saved = cut
        if moving:
            advance(full(G.T), full(P), True)
        toggle(3, I-P)
        U = np.kron(np.eye(2), np.kron(G if count > 0 else G.T, np.eye(16)))
        advance(U, cut, True, repeats=abs(count))
        toggle(3, I-P)
        if moving:
            advance(full(G), saved, True)

    read_tape()
    advance(one, full(H))
    toggle(0, H)
    advance(full(G), full(mul(G, E, G.T)), read=True)
    turn(E, power)
    advance(one, full(H))
    toggle(1, H)
    advance(one, full(mul(G, F, G.T)), read=True)
    turn(F, power)
    advance(full(G.T), full(H))
    toggle(2, H)
    turn(H, -2*power, False)
    read_tape()
    near(mul(W.T, W), one, "archive inverse before the closure", 4e-12)
    near(sum(maps), W, "recording every interior cut versus coherent W", 4e-12)
    path = [H, E, C, F, H]
    unit = -np.log1p(-z)
    total = 193*unit+32*price([*path, 0*H], z)
    near(cost, total, "root and two deliveries, all five bases", 2e-17)
    bad = grouped(path, 2, tau, [1, 3])[0].sum()
    hidden = grouped(path, 2, tau, [])[0].sum()
    # The basis readings and the first/last H reduce the measured transitions
    # to P on this example. The initial tape can be any of its 32 words.
    old, new = np.arange(64)[None, :], np.arange(64)[:, None]
    diff = (old ^ new) >> 1
    flag = ((diff >> 3) & 1) == 1
    same = (diff & 1) == ((diff >> 2) & 1)
    correct = ((diff & 1) == 1-(old & 1)) & (((diff >> 2) & 1) == 1-(new & 1))
    parity = ((diff ^ (diff >> 1) ^ (diff >> 2) ^ (diff >> 4)) & 1) == 0

    def verify(ops, target):
        P = sum(A*A for A in ops)
        near(P.sum(axis=0), 1, "trace")
        near(P.sum(axis=1), 1, "unital")
        near(P[~(correct & parity)], 0, "two endpoints and helper parity")
        event = (P*(same & flag)).sum(axis=0)
        near(event.reshape(32, 2).sum(axis=1), target, "arbitrary initial tape")
        near(event.sum(), 32*target, "all-input mass")
        return P, event

    verify([W], hidden)
    P, event = verify(maps, bad)
    # Actual final measurement leaves its outcome, not the inverse image
    # of an unmeasured state. W^T acts after it on the measured basis.
    A = mul((mul(M, W.T)**2), P)
    near(A.sum(axis=0), 1, "closed measured operation")
    near(A.sum(axis=1), 1, "full recurrent occupation")
    T = A.copy()
    T[0, :] = 0
    support = power_of(T, 64)
    tail = mul(support, np.ones(64))
    check(np.max(tail) < 1-1e-11, "every input reached from one old axis")
    occ = np.linalg.solve(one-T, J[:, 0])
    near(occ, 1, "stopped occupation from one initial clean root", 2e-9)
    near(event@occ, 32*bad, "stopped readout with dirty repeated tapes", 1e-10)
    missed = event@tail
    near(event@(occ-tail)+missed, 32*bad, "finite stopping remainder", 1e-10)
    check(-1e-12 < missed <= tail.sum()+1e-9, "positive tail bound")
    # A rejection followed by a return is allowed even when the new tape
    # differs from the old tape. Reading only the final bits can fail.
    raw_same = ((new >> 1) & 1) == ((new >> 3) & 1)
    raw_flag = ((new >> 4) & 1) == 1
    if bad < 1e-20:
        check(np.sum(P*(raw_same & raw_flag)) > 1, "naive clean-tape inference fails")
    return 2*length+3, bad, hidden, cost/unit, np.max(tail)


if __name__ == "__main__":
    M = closure()
    h = np.diag([1., 0.])
    choices = [h, np.eye(2)-h, np.eye(2), 0*h]
    outcomes = [run(x, y, M) for x, y in product(choices, repeat=2)]
    check(sum(b < 1e-20 for _, b, _, _, _ in outcomes) == 1, "one accepted pair")
    check(sum(g < 1e-20 for _, _, g, _, _ in outcomes) == 1, "one coherent pair")
    check(len({v[0] for v in outcomes}) == 1, "common paid duration")
    print("one old axis, all 64 states reached, 16 pairs, accepted [H,H]")
    print("length, recorded, coherent, cost/j1, tail at 64:", outcomes[0])
    print("worst remaining diagonal at 64:", max(v[-1] for v in outcomes))
