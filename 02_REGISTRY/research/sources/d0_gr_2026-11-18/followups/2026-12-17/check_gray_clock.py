"""Finite Gray clocks. Run python3 -B -W error check_gray_clock.py (NumPy).
A fixed G/SourceI port and ordered CX on wires. No address-pair gate.
All counts include routing, both SourceI calls per Z, and KH8 timing.
"""
from collections import Counter
from functools import lru_cache
from math import asin, cos, pi, remainder, sin, sqrt

import numpy as np


P = (sqrt(5) - 1) / 2
THETA = asin(P)
G = np.array([[sqrt(P), -P], [P, sqrt(P)]])
TOL = 3e-10


def need(test, what):
    if not test:
        raise AssertionError(what)


def mul(a, b):
    # Explicit contraction avoids platform-specific BLAS status warnings.
    return np.einsum("ij,j...->i...", a, b)


def parity(x):
    return bin(x).count("1") % 2


def gray(j):
    return j ^ (j >> 1)


def cx(u, v):
    return ("CX", u, v)


# Chronological KH8, an identity on every input, including auxiliaries.
PAD = (cx(0, 1), cx(1, 2), cx(0, 1), cx(1, 2), cx(0, 2))
ACT = ("G",)
SRC = ("SourceI",)


class Paid:
    def __init__(self, n):
        self.n, self.d = n, 1 << n
        self.eye = np.eye(self.d, dtype=complex)
        self.h = tuple(parity((self.d - 1) ^ i) for i in range(self.d))
        self.label = self.h
        self.count = Counter()
        self.inverse_g = 0

    @lru_cache(None)
    def matrix(self, op):
        if op == ACT:
            return np.kron(np.eye(self.d // 2), G)
        if op == SRC:
            # One i-character of quaternion left multiplication.
            # On the conjugate character both calls also square to -1.
            return np.diag([1, 1j] * (self.d // 2))
        _, u, v = op
        need(u != v and 0 <= u < self.n and 0 <= v < self.n, "wire CX")
        return self.eye[:, [i ^ (((i >> u) & 1) << v) for i in range(self.d)]]

    @lru_cache(None)
    def charge(self, op, labels):
        # For every supported arrow check KH7 with Info = 2 + label.
        a = self.matrix(op)
        rows, cols = np.nonzero(a)
        lengths = 1 + (rows != cols).astype(int) if op == ACT else np.zeros_like(rows)
        need(np.allclose(abs(a[rows, cols])**2, P**lengths, atol=1e-14,
                         rtol=0), "squared magnitudes")
        old, new = np.array(labels), np.full(self.d, -1)
        new[rows] = (old[cols] + lengths) % 2
        twice = lengths + 4 + old[cols] + new[rows]
        need(np.all(new >= 0) and np.all(twice % 2 == 0) and
             np.all(twice > 0), "integer gross work on all arrows")
        return tuple(new.tolist())

    def stage(self, op, matrix):
        # Expand each letter, no zero-time CX, inverse or swap.
        for letter in PAD + (op,):
            self.count[letter[0]] += 1
            self.label = self.charge(letter, self.label)
            matrix = mul(self.matrix(letter), matrix)
        return matrix

    def edge(self, start, end, k):
        flip = start ^ end
        need(flip > 0 and not (flip & (flip - 1)), "Gray neighbors")
        t = flip.bit_length() - 1
        controls = [i for i in range(self.n) if i != t]
        route = (cx(t, 0), cx(0, t), cx(t, 0)) if t else ()
        a = self.eye
        mask = 0
        exponents = [0] * self.d
        for j in range(self.d // 2):
            # X G X = G^{-1}. Reverse orientation when start has target bit 1.
            sign = (-1)**(parity(mask & start) ^ ((start >> t) & 1))
            for x in range(self.d):
                exponents[x] += sign * 2 * k * (-1)**parity(mask & x)
            for op in route:
                a = self.stage(op, a)
            z = (SRC, SRC) if sign < 0 else ()
            if sign < 0:
                self.inverse_g += 2*k
            for op in z + (ACT,)*(2*k) + z + route:
                a = self.stage(op, a)
            change = gray(j) ^ gray((j + 1) % (self.d // 2))
            u = controls[change.bit_length() - 1]
            mask ^= 1 << u
            a = self.stage(cx(u, t), a)
        need(mask == 0 and self.label == self.h, "closed Walsh parity")
        power = self.d * k * (-1)**((start >> t) & 1)
        need(exponents == [power if x in (start, end) else 0
                           for x in range(self.d)], "exact Walsh table")
        return a


def rotation(clock, start, end, c, s):
    a = clock.eye.copy()
    a[np.ix_([start, end], [start, end])] = [[c, -s], [s, c]]
    return a


def orbit(a):
    cols = [np.eye(len(a))[:, 0]]
    for _ in range(1, len(a)):
        cols.append(mul(a, cols[-1]))
    return np.column_stack(cols)


def target_only(clock):
    # With all other wires only targets, every generator preserves X_j.
    d = clock.d
    j = 1
    x = clock.eye[:, [i ^ (1 << j) for i in range(d)]]
    for op in [ACT, SRC] + [cx(0, v) for v in range(1, clock.n)]:
        a = clock.matrix(op)
        need(np.array_equal(mul(a, x), mul(x, a)), "target-only commutant")
    plus = (clock.eye + x) / 2
    root = clock.eye[:, 0]
    goal = (root + mul(x, root)) / sqrt(2)
    need(abs(np.linalg.norm(mul(plus, root))**2 - 0.5) < TOL and
         np.array_equal(mul(plus, goal), goal) and
         abs(np.linalg.norm(goal-root) - sqrt(2-sqrt(2))) < TOL,
         "unreachable target at sharp distance")
    swap_roles = clock.matrix(cx(j, 0))
    need(np.linalg.norm(mul(swap_roles, x) - mul(x, swap_roles)) > 1, "role reversal")


def run(n):
    clock = Paid(n)
    d = clock.d
    path = [gray(i) for i in range(d)]
    need(sorted(path) == list(range(d)) and path[:2] == [0, 1], "Gray path")
    err = lambda k: abs(remainder(d*k*THETA - pi/2, 2*pi))
    k = next(k for k in range(1, 100000) if d**2.5 * err(k) < 1/8)
    c, s = cos(d*k*THETA), sin(d*k*THETA)
    m = ideal = clock.eye
    for start, end in zip(path, path[1:]):
        a = clock.edge(start, end, k)
        need(np.linalg.norm(a - rotation(clock, start, end, c, s)) < TOL,
             "paid edge including entire complement")
        m = mul(a, m)
        ideal = mul(rotation(clock, start, end, 0, 1), ideal)
    counts = clock.count
    total = sum(counts.values())
    ng = d*k*(d-1)
    # For every edge pay d/2 Walsh CX and two 3-CX swaps per nonport mask.
    routed = sum((x ^ y) != 1 for x, y in zip(path, path[1:]))
    raw_cx = (d-1 + 6*routed)*(d//2)
    ns = 4*(clock.inverse_g//(2*k))
    need(counts["G"] == ng and counts["SourceI"] == ns and
         0 < clock.inverse_g < ng and total == 6*(ng + ns + raw_cx),
         "full independent timing ledger")
    need(np.linalg.norm(m.imag) < TOL and
         np.linalg.norm(mul(m.conj().T, m)-clock.eye) < TOL, "orthogonality")
    m = m.real
    root = clock.eye[:, 0]
    need(np.linalg.norm(mul(m.T, root) - (c*root-s*clock.eye[:, 1])) < TOL,
         "backward root in reserve plane")
    det = 2 * (1-c)**(d//2) * (1+c)**(d//2-1)
    gap = np.linalg.svd(clock.eye-m, compute_uv=False)[-1]
    need(abs(np.linalg.det(clock.eye-m)-det) < TOL and gap > 1/d, "no +1")
    bound = d**2.5 * err(k)
    frames = [orbit(m), orbit(m.T)]
    for frame, limit in zip(frames, [orbit(ideal), orbit(ideal.T)]):
        need(np.linalg.norm(frame-limit, 2) <= bound + TOL and
             np.linalg.cond(frame) <= (1+bound)/(1-bound), "both orbit bounds")
    reverse = frames[1][path, :]
    need(np.linalg.norm(np.tril(reverse, -1)) < TOL and
         np.linalg.norm(np.diag(reverse) - (-s)**np.arange(d)) < TOL,
         "backward triangular pivot products")
    moved = frames[1]
    for _ in range(d-1):
        moved = mul(m, moved)
    need(np.linalg.norm(moved - frames[0][:, ::-1]) < TOL, "orbit reversal")
    target_only(clock)
    print(f"n={n} k={k} G={ng} (inverse={clock.inverse_g}) SourceI={ns} "
          f"CX={counts['CX']} ticks={total} gap={gap:.6f} "
          f"cond(+/-)={np.linalg.cond(frames[0]):.6f}/"
          f"{np.linalg.cond(frames[1]):.6f} target-only obstruction OK")


if __name__ == "__main__":
    for n_bits in (3, 4):
        run(n_bits)
