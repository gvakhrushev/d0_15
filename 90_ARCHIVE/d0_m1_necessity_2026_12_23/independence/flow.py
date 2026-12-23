"""Two entropy accounts and the actual growing clock.

Use rational products before logs. Golden arithmetic uses Z[p] with
p^2 = 1 - p. Complete exercises include a non-Markov path family, a
coherent merge, a phase, a pointer, refusals, and all full work names.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import fsum, log

import numpy as np

from joined import L, M, N, X, Y, SWAP, rotate
from late import need, close


def marginal(path, label):
    out = defaultdict(F)
    for w, q in path.items():
        out[label(w)] += q
    return dict(out)


def divergences(law, assigned):
    need(sum(law.values()) == 1 and sum(assigned.values()) <= 1, "paid tree")
    return fsum(float(v)*log(v / assigned[u]) for u, v in law.items())


def accounts(path, cut=False, cover=False):
    """States in each tuple are the complete names at successive cuts."""
    need(sum(path.values()) == 1 and min(path.values()) > 0, "path law")
    end = marginal(path, lambda w: w[-1])
    head = marginal(path, lambda w: w[0])
    launch = {u: p * (F(5, 7) if cut else 1) for u, p in head.items()}
    raw = {w: launch[w[0]] for w in path}
    a = divergences(head, launch)
    b = a
    lag, dropped = 0., 0.
    for t in range(len(next(iter(path)))-1):
        mu = marginal(path, lambda w: w[t])
        nu = marginal(path, lambda w: w[t+1])
        h = marginal(path, lambda w: w[:t+1])
        plus = marginal(path, lambda w: w[:t+2])
        q = marginal(path, lambda w: w[t:t+2])
        r = {e: x * (F(len(q)+1, len(q)+2) if cut else 1) for e, x in q.items()}

        def allowance(index, masses):
            if not cover:
                return masses
            # The smallest terminal set containing every occurrence.
            return {i: sum(end[y] for y in {w[-1] for w in path if w[index] == i})
                    for i in masses}

        s, u = allowance(t, mu), allowance(t+1, nu)
        if cut:
            s = {i: (1+x)/2 for i, x in s.items()}
        need(all(s[i] >= v for i, v in mu.items()) and
             all(u[i] >= v for i, v in nu.items()), "old and new credit")
        memory = F()
        for past, mass in plus.items():
            e = past[-2:]
            memory += h[past[:-1]] * q[e] / mu[e[0]]
        need(memory <= 1, "past and transition budget")
        past_loss = fsum(float(x)*log(x*mu[j[-2]] / (h[j[:-1]]*q[j[-2:]]))
                         for j, x in plus.items())
        back = fsum(float(x)*log(nu[e[-1]]/x) for e, x in q.items())
        bill = 2 * divergences(q, r)
        credit = fsum(float(x)*log(s[i]/x) for i, x in mu.items())
        credit += fsum(float(x)*log(u[i]/x) for i, x in nu.items())
        need(min(past_loss, bill, credit, back) >= -2e-15, "nonnegative accounts")
        lag += past_loss
        dropped += back
        a += past_loss + bill + credit + back
        b += 2*past_loss + bill + credit
        for w in path:
            i, j = w[t:t+2]
            raw[w] *= r[i, j]**2 / (s[i]*u[j])
    close(a, fsum(float(x)*log(x/raw[w]) for w, x in path.items()), "histories")
    close(b, fsum(float(x)*log(x*x/(end[w[-1]]*raw[w])) for w, x in path.items()),
          "coherent amplitudes")
    return lag, dropped, a, b, raw


def controls():
    # Every subfamily (including missing past-edge combinations).
    words = list(product(range(2), repeat=3))
    count = 0
    for mask in range(1, 1 << len(words)):
        weights = {w: 2*i+1 for i, w in enumerate(words) if mask >> i & 1}
        path = {w: F(x, sum(weights.values())) for w, x in weights.items()}
        for cut, cover in product((False, True), repeat=2):
            accounts(path, cut, cover)
            count += 1
    hidden = {(0, 0, 0): F(1, 2), (1, 0, 1): F(1, 2)}
    lag, dropped, _, _, _ = accounts(hidden)
    close([lag, dropped], [log(2)]*2, "hidden past changes the next letter")
    merged = {(0, 0, 0): F(1, 2), (0, 1, 0): F(1, 2)}
    _, _, a, b, raw = accounts(merged)
    close([a, b], [log(2), 0], "recoverable only before erasure")
    need(set(raw.values()) == {F(1, 4)} and sum(raw.values()) == F(1, 2),
         "incoherent loss saturates the bound")
    need((F(1, 2)+F(1, 2))**2 == 1 and (F(1, 2)-F(1, 2))**2 == 0,
         "aligned or opposite signs")
    x = F(1, 10**8)
    cosine = (1-x*x)/(1+x*x)
    need(((1+cosine)/2)**2 + (x/(1+x*x))**2 == 1/(1+x*x) < 1,
         "arbitrarily weak distinguishing pointer")
    _, _, _, bound, reduced = accounts(merged, cover=True)
    close(bound, 2*log(2), "payment for both unsupported claims")
    need(set(reduced.values()) == {F(1, 16)}, "even parallel cannot deliver one")
    split = {(0, 0, 0): F(1, 3), (0, 1, 1): F(2, 3)}
    _, _, a, b, raw = accounts(split, cover=True)
    need(a == b == 0 and raw == split, "two fully identifiable receipts")
    discounted = {w: q*F(4, 9) for w, q in raw.items()}
    need({w: z/sum(discounted.values()) for w, z in discounted.items()} == split,
         "conditioning loses a common factor")
    return count


def golden(m):
    a, b = 1, 0
    for _ in range(m):
        a, b = b, a-b
    return a, b


def total(sizes):
    return tuple(sum(int(n)*golden(d)[k] for d, n in enumerate(np.bincount(sizes)))
                 for k in range(2))


def births():
    need(total(np.array([2, 4])) == (3, -4), "two cylinders in one packet")
    aggregates = [total(np.array(w)) for w in ([2, 4], [3, 3])]
    need(tuple(map(sum, zip(*aggregates))) == (1, 0) and
         not set(aggregates) & {golden(1), golden(2)}, "Kraft alone permits grouping")
    size = np.array([2])
    need(total(np.r_[1, size]) == (1, 0), "first actual issue includes A")
    for j in range(4*L):
        pair = size[:, None] + np.array([1, 2])
        # Even an adversarial ordering keeps each charge a single end.
        swap = (np.arange(len(size)) + j) % 3 == 1
        pair[swap] = pair[swap, ::-1]
        need(np.all(np.sort(pair-size[:, None], axis=1) == [1, 2]), "both lengths")
        size = pair.ravel()
        need(total(np.r_[1, size]) == (1, 0), "all failure and detection names")
    need(len(size) == N*N, "each list pair")
    return size


def work(move, size):
    # Transport the old masses, do not reinitialize them at a cut.
    pos = np.arange(len(size))
    identity = pos.copy()
    previous = size.copy()
    raw = np.zeros_like(previous)
    contact = np.ones_like(pos, dtype=bool)
    visible, active = 0, 0

    def handover(dest):
        nonlocal pos, previous
        nxt = np.empty_like(previous)
        nxt[dest] = previous[pos]
        need(np.array_equal(np.sort(dest), identity), "one incoming word per output")
        need(total(np.r_[1, nxt]) == (1, 0), "all paid addresses including the old A")
        cost, first, last = nxt[dest], previous[pos], nxt[dest]
        need(np.all(2*cost - first - last == 0), "actual unit work power")
        raw[:] += 2*cost - first - last
        pos, previous = dest, nxt

    for motion in (move, np.argsort(move)):
        for tick in range(L):
            handover(motion[pos//N]*N + pos % N)
            read = (pos//N == pos % N) | (tick+1 == L)
            active += int(np.count_nonzero(contact & ~read))
            visible += int(np.count_nonzero(read))
            contact = read
    need(np.array_equal(pos, identity), "full inversion on every input")
    handover(Y*N+X)
    need(np.all(raw == 0) and np.array_equal(previous[pos], size),
         "actual last swap carries even the nonexchangeable masses")
    fixed = int(np.count_nonzero(move == M))
    need(active == 2*(N*N-N)+(2*L-4)*(N-fixed), "two passes and both open ends")
    need(visible == 2*(N*N+(L-1)*N), "turn and final reading")
    # Two orders of the physical orientation, 33 detectors on each.
    return 2*33*active, fixed


def test_exchange(size):
    # Recover the real branch weights from the leaves. The primitive
    # exponents are stored as integers. Drop the common B marker once.
    swapped = size[Y*N+X]
    p = (5**.5-1)/2
    a = p**(size-2)
    b = p**(swapped-2)
    close([a.sum(), b.sum()], np.ones(2), "same source after the exchange")
    # Direct sums also work with strict warning checks on macOS Accelerate.
    cost = fsum(a * (swapped - size))
    loss = 0.
    old = a.copy()
    v = np.sqrt(b)
    while len(old) > 1:
        kids = old.reshape(-1, 2)
        old = kids.sum(axis=1)
        short, long = np.sqrt(kids/old[:, None]).T
        need(np.isin(np.round(short**2, 10), np.round([p, p*p], 10)).all(), "golden children")
        va, vb = v[::2], v[1::2]
        detail = short*vb-long*va
        loss += float(np.sum((short*detail)**2))
        v = short*va+long*vb
    close(v, [fsum(np.sqrt(a) * np.sqrt(b))], "actual J after g")
    gap = np.sum((np.sqrt(a)-np.sqrt(b))**2)
    need(p**2/2*gap <= loss + 2e-15 and loss <= gap+2e-15, "weighted details")
    if np.array_equal(size, swapped):
        close([cost, gap, loss], np.zeros(3), "exact transfer of the older question")
    else:
        need(cost > 0 and gap > 0 and loss > 0, "single-issue price alone misses the defect")
    return dict(surcharge=cost, loss=loss, distance2=float(gap))


def main():
    count = controls()
    size = births()
    need(np.any(size != size[Y*N+X]), "old origin is actually needed")
    a, b = work(rotate(None), size), work(SWAP[rotate(0)[SWAP]], size)
    invalid = test_exchange(size)
    # Same tree on both lists with a nonstandard orientation. No
    # branch permutation need be inserted in the actual operations.
    first = size.reshape(N, N).min(axis=1) - 2 - 2*L
    need(total(first) == (1, 0), "first-list marginal")
    both = 2 + first[X] + first[Y]
    need(np.any(first != 2*L + np.array([bin(int(x)).count("1") for x in M])),
         "the two arms need not use the conventional order")
    valid = test_exchange(both)
    need(work(rotate(None), both) == a and work(SWAP[rotate(0)[SWAP]], both) == b,
         "both tests of the full work count")
    need(a[1] == 4 and b[1] == 2 and b[0]-a[0] == 528,
         "determinant coefficient with both signs")
    return dict(accounts=count, letters=4*L, full_names=N*N+1,
                compatible=valid, incompatible=invalid, contact_difference=b[0]-a[0], fixed=[a[1], b[1]])


if __name__ == "__main__":
    print(json.dumps(main()))
