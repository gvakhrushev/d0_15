"""Paid fixed-deadline extension and the field test on the same conventions.

Run from the 1b3bec7a4 handoff with the new tower directory. Tiny clocks test
all blocks of the extension. The port control uses the entire #334 port word.
The field computation uses the original integer counter on its large grids.
Do not interpret a finite matrix control as a simulation of the full grid.
"""

import contextlib
import io
from importlib import import_module, util
import json
import math
from itertools import permutations
from fractions import Fraction as Q
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import sys

import numpy as np
import scipy.sparse as sp

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent
ROOT = ARCHIVE.parents[1]
sys.path.insert(0, str(ARCHIVE))
wave = import_module("check_wave")
KERNEL, require = wave.KERNEL, wave.require
expansion = import_module("check_constant")
replay = import_module("replay")

sys.path.insert(0, str((ROOT / KERNEL).parent))
pr = import_module("check_gr_execution")

P = pr.p
V = np.array([P**0.5, P])
G = np.array([[V[0], -P], [P, V[0]]])
W = sp.csr_matrix(V[:, None])


def eye(n):
    return sp.eye(n, format="csr")


def pair(a, b):
    return sp.block_diag((a, b), format="csr")


def both(a):
    return pair(a, a)


def kron(a, b):
    return sp.kron(a, b, format="csr")


def bound(m):
    return float(np.max(np.abs(m.data if sp.issparse(m) else m), initial=0.0))


def zero(m, label):
    require(bound(m) < 3.0e-11, (label, bound(m)))


def perm(dst):
    n = len(dst)
    require(np.array_equal(np.sort(dst), np.arange(n)), "missing receipt")
    return sp.csr_matrix((np.ones(n), (dst, np.arange(n))), shape=(n, n))


def growth(d):
    """Keep A, append one letter at every B address."""
    return pair(eye(1), kron(eye(d - 1), W))


def port(turn):
    """Read every physical stage from the existing one-issue port control."""
    unit = np.arange(4)
    last = np.array([0, 2, 1, 3]) if turn else unit
    c = pr.complete_birth([unit, unit, last], turn, mode="port")
    f = c["g"].shape[0]
    require((c["ticks"], f) == (44, 4097), "expected the original port")
    widths = [1 + (1 << j) for j in range(13)] + [f] * 31
    cuts = np.cumsum([0] + widths)
    require(cuts[-1] == c["size"], "port dimensions")
    p = c["P"].diagonal().astype(bool)
    moves = []
    for j, (i, o) in enumerate(zip(cuts, cuts[1:-1])):
        op = c["S"][o : cuts[j + 2], i:o].tocsr()
        birth = widths[j + 1] != widths[j]
        if birth:
            zero(op - growth(widths[j]), "literal old birth")
        moves.append((op, p[o : cuts[j + 2]], birth))
    require(sum(a.nnz for a, _, _ in moves) == c["S"].nnz, "no skipped transition")
    return moves, c["g"], (c["ones"], c["middle"]), c


def old_socket(c):
    """C, first pair, last pair, word, e track. No postselection."""
    L, S, g, R = (c[k] for k in ("ticks", "S", "g", "R"))
    C = np.eye(2)
    head = np.zeros((2, 2))
    final = np.zeros((2, 2))
    x = np.zeros((S.shape[0], 2))
    e = np.zeros((L, 2))
    for t in range(1, L + 4):
        returned = R @ (g @ x[S.shape[1] :])
        new = S @ x[: S.shape[1]] + returned
        b = np.einsum("i,ij->j", V, returned[:2])
        new[:2] += np.outer(V, head[1] - b)
        C, head, final, x, e = (
            np.einsum("ij,jk->ik", G.T, final),
            np.einsum("ij,jk->ik", G, C),
            np.array([e[-1], b]),
            new,
            np.vstack((head[0], e[:-1])),
        )
        zero(C - (np.eye(2) if t == L + 3 else 0.0), "single-port return")
    return L + 3


def old_deadline():
    unit = np.arange(4)
    flip = np.array([0, 2, 1, 3])
    old = pr.complete_birth([unit, flip], 1, mode="released")
    new = pr.complete_birth([unit, unit], 0, old, (11, [unit, flip], 1), "released")
    a, b = old_socket(old), old_socket(new)
    require(a < b, "the old socket has output I, the longer program has 0")
    return dict(first=a, extended=b, at_first=["identity", "zero"])


def short(old, bad):
    """Small word. The second release borrows an actual earlier letter.

    The four fresh bits are (c, selector, h[0], h[1]). S swaps a and c
    if h=BA, C swaps h on one faulty setting, then S acts again. In a
    good run C can still swap h on selector 1, outside the enabled S.
    Two paid passages are inverse on every input. This is a timing and
    memory control. The quantitative K* test uses the actual port below.
    """
    d = old + 1
    moves = []
    for j in range(4):
        op = growth(d)
        d = op.shape[0]
        moves.append((op, np.r_[True, np.arange(d - 1) % 2 == 0], True))
    full = np.ones(d, dtype=bool)
    moves.append((eye(d), full, False))
    x = np.arange(16 * old)
    a, c, t, h = (x >> 4) & 1, (x >> 3) & 1, (x >> 2) & 1, x & 3
    change = ((h == 2) & (t == 0)) if old > 1 else np.zeros_like(x, dtype=bool)
    exchange = perm(x + np.where(change, (c - a) * 8, 0))
    effect = (t == 1) | ((t == 0) & bad)
    act = perm(x + np.where(effect & ((h == 1) | (h == 2)), 3 - 2 * h, 0))
    for _ in range(2):
        for mat in (exchange, act, exchange):
            moves.append((pair(eye(1), mat), full, False))
    moved = (exchange @ act @ exchange).tocsc().indices
    failures = int(np.count_nonzero((x >> 4) != (moved >> 4)))
    require((failures > 0) == bool(bad and old > 1), "the first receipt is decisive")
    require(np.array_equal(moved[moved], x), "late restoration is exact even on failure")
    g = pair(eye(1), perm(16 * (x // 16) + 4 * (x % 4) + (x // 4) % 4))
    return moves, g, failures


class Tower:
    """Every listed operation has its own stage. R is the G1-G6 incidence."""

    def __init__(self):
        self.p = [np.ones(2, dtype=bool)]
        self.op, self.inc, self.out, self.g, self.banks = [], [], [], [], []
        self.fresh = []
        self.mass = np.ones(1)
        self.push(sp.csr_matrix(G))
        self.push(both(W), birth=True)
        self.mass = V.copy()

    def push(self, a, mask=None, birth=False):
        i, j = a.shape
        require(j == len(self.p[-1]) and (i > j) == birth, "stage shape")
        self.op.append(a)
        self.inc.append(a if birth else None)
        self.p.append(np.ones(i, dtype=bool) if mask is None else mask)
        require(len(self.p[-1]) == i, "cut shape")

    def append(self, moves, g):
        d = g.shape[0]
        initial = len(self.mass)
        bits = sum(int(born) for _, _, born in moves)
        require(all(born == (r < bits) for r, (_, _, born) in enumerate(moves)), "birth times")
        require(bits % 2 == 0 and bits > 0, "two equal registers")
        half = 1 << (bits // 2)
        n = np.arange(d - 1)
        dst = (n // half**2) * half**2 + half * (n % half) + (n // half) % half
        zero(g - pair(eye(1), perm(dst)), "swap of the two fresh lists")
        self.banks.append((len(self.op), bits // 2, initial - 1))
        embedding = eye(initial)
        word = eye(initial)
        for op, mask, birth in moves:
            if birth:
                embedding = op @ embedding
                self.mass = op @ self.mass
            else:
                zero(op @ self.mass - self.mass, "movement preserves name masses")
            word = op @ word
            first = op if birth else eye(op.shape[0])
            early = mask if birth else np.ones_like(mask)
            self.push(pair(first, op), np.r_[early, mask], birth=birth)
        zero(word - embedding, "two passages restore every earlier direction")
        zero(g @ embedding - embedding, "the handover fixes the fresh column")
        self.fresh.append(embedding)
        self.g.append(g)
        self.push(both(g))
        self.push(kron(G.T, eye(d)))
        self.out.append((len(self.op), self.mass))
        self.push(kron(G, eye(d)))
        return self

    def seal(self):
        # Omit just the output space of the final return. Its full image
        # goes into the birth details and the initial stage. No zero column.
        w = [len(x) for x in self.p[:-1]]
        k = np.cumsum([0] + w)
        self.cut = k
        n = int(k[-1])
        self.size = n
        last = w[-1]
        R = [None] * len(w)
        pull = eye(last)
        for j in range(len(w) - 1, 0, -1):
            J = self.inc[j - 1]
            if J is None:
                R[j] = sp.csr_matrix((w[j], last))
            else:
                prev = J.T @ pull
                R[j] = pull - J @ prev
                pull = prev
        R[0] = pull
        self.R = sp.vstack(R, format="csr")
        self.U = sp.hstack(
            (
                sp.block_diag([sp.csr_matrix((2, 0))] + self.op[:-1], format="csr"),
                self.R @ self.op[-1],
            ),
            format="csr",
        )
        self.P = sp.diags(np.concatenate(self.p[:-1]).astype(float), format="csr")
        self.Q = eye(n) - self.P
        self.D = self.Q @ self.U @ self.P
        zero(self.U @ self.U.T - eye(n), "all rows of the unitary")
        # The old and new e-data have their own birth delays. No price
        # is computed from the prepared columns alone.
        gram = self.D @ self.D.T
        shift = self.Q @ self.U @ self.Q
        zero(gram + shift @ shift.T - self.Q, "all archive exits")
        values = gram.diagonal()
        zero(gram - sp.diags(values), "birth and work spectra")
        self.j = tuple(int(np.sum(abs(values - x) < 1.0e-10)) for x in (1.0, P))
        require(sum(self.j) == int(np.sum(abs(values) > 1.0e-10)), "unexpected eigenvalue")
        # Independent heat check: a block diagonal gauge removes every
        # field-dependent movement. The original list swaps are retained.
        frames = [eye(2)]
        plain = []
        swaps = {at - 2 for at, _ in self.out}
        for r, edge in enumerate(self.op):
            if self.inc[r] is not None or r == 0 or r in swaps:
                zero(frames[-1] - eye(edge.shape[1]), "frame before a birth")
                plain.append(edge)
                frame = eye(edge.shape[0])
            else:
                plain.append(eye(edge.shape[0]))
                frame = edge @ frames[-1]
            if r < len(self.op) - 1:
                frames.append(frame)
        zero(frame - eye(last), "closed gauge on every old input")
        U0 = sp.hstack(
            (sp.block_diag([sp.csr_matrix((2, 0))] + plain[:-1], format="csr"), self.R),
            format="csr",
        )
        gauge = sp.block_diag(frames, format="csr")
        zero(gauge @ U0 - self.U @ gauge, "full heat conjugacy, P is held fixed")
        zero(gauge @ gauge.T - eye(n), "isometric on all paid directions")
        # Birth-detail decomposition gives all temporal eigenphases.
        # Orbits of pairs of words in the tensor basis (v,v-perp).
        # All older factors are arbitrary. The zero pattern was born earlier.
        T = len(w)
        self.periods = [(T, 2), (T - 2, 2)]
        for start, a, old in self.banks:

            def length(i, j):
                return T - start - (a + j if j else i)

            freq = [1] + [1 << (i - 1) for i in range(1, a + 1)]
            for i in range(a + 1):
                if i:
                    self.periods.append((length(i, i), 2 * old * freq[i]))
                for j in range(i, a + 1):
                    count = freq[i] * freq[j] if j > i else freq[i] * (freq[i] - 1) // 2
                    if count:
                        self.periods.append((length(i, j) + length(j, i), 2 * old * count))
        require(sum(t * r for t, r in self.periods) == n, "full dimension by cycles")
        launch = np.zeros((n, 2))
        launch[:2] = np.eye(2)
        x = launch.copy()
        for r, op in enumerate(self.op):
            x = self.U @ x
            if r + 1 < len(w):
                i, j = k[r + 1], k[r + 2]
                require(not x[:i].any() and not x[j:].any(), "a premature output")
                for deadline, mu in self.out:
                    if r + 1 == deadline:
                        zero(x[i:j] - np.kron(np.eye(2), mu[:, None]), "timely labelled answer")
            else:
                zero(
                    x - np.einsum("ij,jk->ik", launch, G), "real wrap after restoring the payload"
                )
        return self

    def compare(self, old):
        require(len(old.out) + 1 == len(self.out), "successive releases")
        d = old.size
        f = old.cut[-2]
        w = eye(self.size)[:, :d]
        move = both(self.fresh[-1])
        t = sp.block_diag([eye(f), sp.csr_matrix((self.cut[-2] - f, 0)), move], format="csr")
        zero(t.T @ t - eye(d), "physical inclusion")
        zero(self.U @ t - w @ old.U, "step on the continued input")
        zero(self.P @ t - t @ old.P, "same cut")
        zero(self.D @ t - t @ old.D, "detector")
        zero(self.D.T @ t - t @ old.D.T, "adjoint and squared response")
        zero((self.D.T @ (self.D @ t)) - t @ (old.D.T @ old.D), "same positive effect")
        zero(self.U @ w[:, :f] - w @ old.U[:, :f], "all prefix edges, not just two good inputs")
        require(bound(self.U @ w - w @ old.U) > 0.1, "do not commute the autonomous wraps")
        for r, _ in old.out:
            i, j = old.cut[r : r + 2]
            if j < d:
                zero(t[:, i:j] - w[:, i:j], "both maps agree before the last receipt")
            else:
                require(bound(t[:, i:j] - w[:, i:j]) > 0.9, "the two roles of the last socket")
        # Every input before the last socket has the same initial segment.
        v_old = eye(old.size)[:, :2]
        v_new = w @ v_old
        for _ in range(len(old.op) - 1):
            v_old = old.U @ v_old
            v_new = self.U @ v_new
            zero(v_new - w @ v_old, "the old deadline uses W, including the last receipt")
        # The literal letters of every previous input, including coherent
        # superpositions of refused names, reach the next handover.
        i, j = old.cut[-2:]
        v = w[:, i:j]
        for _ in range(len(self.op) - len(old.op)):
            v = self.U @ v
        zero(v - t[:, i:j], "T follows the actual continuation, not a new preparation")


def tiny():
    old = Tower()
    a, b, _ = short(1, False)
    old.append(a, b).seal()
    rows = []
    for bad in (False, True):
        a, b, failed = short(16, bad)
        c = Tower()
        c.append(*short(1, False)[:2]).append(a, b).seal()
        c.compare(old)
        # A direct spectral check of the first, small complete clock.
        rows.append(
            dict(
                earlier=old.size,
                now=c.size,
                at=[r for r, _ in c.out],
                archive=c.j,
                wrong_first_letters=failed,
            )
        )
    require([x["wrong_first_letters"] for x in rows] == [0, 32], "mismatches before repair")
    require(rows[0]["at"] == [15, 29], "chronological word lengths")
    t = len(old.op)
    vals = np.linalg.eigvals(old.U.toarray())
    ang = math.acos(V[0])
    roots = [np.exp(1j * (2 * np.pi * j + b) / t) for b in (-ang, ang) for j in range(t)]
    for count, rank in old.periods[1:]:
        roots.extend([np.exp(2j * np.pi * j / count) for j in range(count)] * rank)
    from scipy.optimize import linear_sum_assignment

    dist = abs(vals[:, None] - np.array(roots)[None, :])
    i, j = linear_sum_assignment(dist)
    require(np.max(dist[i, j]) < 2.0e-10, "direct temporal spectrum")
    return rows


def compare_pins(moves, g, late):
    """Move the real control of the third gate of the #474 port to the
    other occupied socket. Change both its uses in both paid traversals.
    There is no change to the old counter or the cut on the work stages.
    This small word checks the price and the input pairs. It has no grid."""
    words = np.arange(64**2)
    target, current, other = ((words // step) % 4 for step in (256, 64, 16))
    live = np.isin(current, [1, 2]) & np.isin(other, [1, 2])

    def gate(control):
        flip = (control == 2) & np.isin(target, [1, 2])
        return pair(eye(1), perm(words + np.where(flip, 256 * (3 - 2 * target), 0)))

    early_moves = list(moves)
    for index in (15, 25, 30, 40):
        op, cut, birth = moves[index]
        zero(op - gate(current), "actual occupied late switch")
        require(not birth and cut.all() and moves[index - 1][1].all(), "pinned on open sockets")
        early_moves[index] = (gate(np.where(live, other, current)), cut, birth)
    early = Tower().append(early_moves, g).seal()
    require(early.size == late.size and early.j == late.j, "equal full counts")
    zero(early.P - late.P, "same physical cut")
    zero(early.Q @ early.U @ early.Q - late.Q @ late.U @ late.Q, "same delayed block")
    require(bound(early.U - late.U) > 0.9, "the transfers must differ")
    # Compare full proper input words with the same early data, including
    # all values of the carried target. The only changed input is y[0].
    starts = words[(other == 1) & np.isin(current, [1, 2]) & np.isin(target, [1, 2])]
    require(len(starts) == 256, "early data")
    for entries, number in ((early_moves, 1), (moves, 2)):
        pre = entries[15][0] @ entries[14][0] @ entries[13][0]
        out = pre.tocsc().indices[1:] - 1

        def decode(offset):
            return np.stack([(out[starts + offset] // 4**j) % 4 for j in range(6)])

        require(
            np.all(np.sum(decode(0) != decode(16), axis=0) == number),
            "different pairs at identical tariff",
        )


def ports():
    controls = []
    for turn in (0, 1):
        moves, g, (one, mid), c = port(turn)
        k = Tower().append(moves, g).seal()
        compare_pins(moves, g, k)
        require(k.out[0][0] == old_socket(c) == 47, "first deadline")
        require(k.size == 286814, "full word without an inverse list swap")
        require(k.j == (one + 2048, mid + 2047), "added e-memory, all birth weights")
        controls.append(
            dict(turn=turn, size=k.size, time=k.out[0][0], archive=k.j, modes=425 * k.size)
        )
    require(
        controls[1]["archive"][0] - controls[0]["archive"][0] == 8,
        "two V and all 33 scene channels give 264 j(1)",
    )
    return controls


def rounded_power(x, degree):
    """Nearest x**(1/degree) by integer comparisons, ties go up."""
    x = Q(x)
    require(x > 0 and degree >= 1, "positive root")
    lo = 0
    hi = 1 << ((x.numerator.bit_length() + degree - 1) // degree)
    while lo + 1 < hi:
        y = (lo + hi) // 2
        if y**degree * x.denominator <= x.numerator:
            lo = y
        else:
            hi = y
    y = lo + int((2 * lo + 1) ** degree <= (2**degree) * x)
    require(
        (2 * y - 1) ** degree <= (2**degree) * x < (2 * y + 1) ** degree, "exact root interval"
    )
    return y


@lru_cache(None)
def matter(n, j, active):
    """The two different nonzero scalars solve the equations together.
    Setting both to zero keeps the same expanding metric."""
    t = 1 + Q(j, 2 * n)
    M = n**6
    row = [0] * 74
    row[0] = M
    row[5] = row[10] = row[15] = rounded_power(M**3 * t, 3)
    for a, power in enumerate((1, 7) if active else (0, 0)):
        c = Q(power, 15)
        row[64 + a] = rounded_power(M**15 * t**power, 15)
        row[66 + 4 * a] = expansion.nearest(4 * M * c / t)
        w = rounded_power((Q(M, n) * (Q(1, 3) + c)) ** 3 / t**2, 3)
        for i in (1, 2, 3):
            row[16 + 24 * a + 6 * i + i - 1] = w
    require(max(map(abs, row)) < 8 * M - n, "both signs have room")
    return tuple(row)


def matter_identities():
    import sympy as sy

    t = sy.symbols("t", positive=True)
    cf = t ** sy.Rational(1, 3)
    H = cf.diff(t) / cf
    phis = [sy.Rational(i, 15) * sy.log(t) for i in (1, 7)]
    T = sy.Rational(3, 2) * sum(phi.diff(t) ** 2 for phi in phis)
    equations = [3 * H**2 - T, -2 * H.diff(t) - 3 * H**2 - T]
    equations += [phi.diff(t, 2) + 3 * H * phi.diff(t) for phi in phis]
    require(all(sy.simplify(e) == 0 for e in equations), "curved two-scalar solution")
    require(sy.simplify(T - 1 / (3 * t**2)) == 0, "removing both sources")


@lru_cache(None)
def nested(n, j, beta=Q(1, 2)):
    """Downward quantization. All older raw entries are literal prefixes."""
    u = 1 + beta * Q(j, 2 * n)
    M = n**6

    def floor4(a):
        z = math.isqrt(math.isqrt(a.numerator // a.denominator))
        require(z**4 <= a < (z + 1) ** 4, "floor radical")
        return z

    row = [0] * 74
    row[0] = M
    row[5] = row[10] = row[15] = floor4(M**4 * u**3)
    value = floor4(M**4 / u**2)
    boost = floor4((beta * Q(M, 4 * n)) ** 4 / u)
    for a in (0, 1):
        row[64 + a] = value
        row[66 + 4 * a] = math.floor(-2 * M * beta / u)
        for i in (1, 2, 3):
            row[16 + 24 * a + 6 * i + i - 1] = boost
    require(max(map(abs, row)) < 8 * M - n, "inside both signed margins")
    return tuple(row)


def older_values(grids=(64, 256)):
    """Every coordinate of a coarse node and its outgoing links, including
    boundaries. Time links vanish and spatial midpoints have the same time.
    Two fresh issues use only one finer set of physical field values."""
    rows = []
    for n in grids:
        m = 4 * n
        for j in range(-n // 32, n // 32 + 1):
            origin = nested(n, 2 * j)
            finer = nested(m, 8 * j)
            for i, (x, y) in enumerate(zip(origin, finer)):
                radix = 4**5 if 16 <= i < 64 else 4**6
                require(x == y // radix, "old value changed during extension")
        rows.append(
            dict(
                n=n,
                next=m,
                times=n // 16 + 1,
                readings=74 * (n // 16 + 1),
                node_radix=4096,
                raw_link_radix=1024,
            )
        )
    return rows


def changes(n, s, length, field, markers):
    """One late submission. The denominator is fixed before the change."""
    T = n**12 * s
    unit = 32 * (2 * T) ** 4 // n**8
    slots = 576 * (16 * T) ** 3 * (n // 16) ** 4
    require(Q(16 * slots, unit * length) == Q(9, 8 * s * length), "one bank of end marks")
    ntime = n // 16 - 2
    stamp = sha256()
    failures = bad = worst = 0
    failed_rows = set()
    for j in range(-ntime // 2, ntime // 2):

        def read(pos):
            t = 2 * j + pos[0]
            if field == "C":
                return nested(n, t)
            return matter(n, t, field == "two")

        raw = pr.issued_differences(n, read, markers, widths=(n**6, T), jump=length)
        require(len(raw) == 74 and all(len(z) == 2 for z in raw), "all 74 rows")
        require(
            all(type(v) is int and v % 16 == 0 for z in raw for v in z), "exact integer changes"
        )
        stamp.update((str(j) + " " + ",".join(str(v) for z in raw for v in z) + "\n").encode())
        worst = max(worst, max(abs(v) for z in raw for v in z))
        refused = [
            (i, side)
            for i, z in enumerate(raw)
            for side, v in zip((-1, 1), z)
            if abs(v) > 16 * slots
        ]
        failures += len(refused)
        bad += bool(refused)
        failed_rows.update(i for i, _ in refused)
        if j == 0 and field != "two":
            target = {"C": -Q(15, 64), "empty": -Q(1, 3)}[field]
            require(
                all(
                    abs(Q(d * v, unit * length) - target) <= Q(1, n)
                    for d, v in zip((-1, 1), raw[0])
                ),
                "signs of the temporal response",
            )
    if field == "two":
        require(not failures, "did not recover the smooth solution")
    elif length * s == 1:
        require(not failures, "loose contact accepts the deviation")
    elif length * s >= 4 or (length * s == 3 and field == "C"):
        require(bad == ntime, "every free site should detect this source")
    return dict(
        field=field,
        n=n,
        s=s,
        step=length,
        tolerance=str(Q(9, 8 * s * length)),
        maximum=str(Q(worst, unit * length)),
        sites=ntime**4,
        failed_sites=bad * ntime**3,
        failed_signs=failures * ntime**3,
        rows=sorted(failed_rows),
        sha256_counts=stamp.hexdigest(),
    )


def amplifiers():
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    matter_identities()
    rows = []
    for n in (64, 256):
        root = math.isqrt(n)
        # The small depth family asks for every size up to log_4(n).
        depth = (n.bit_length() - 1) // 2
        for field in ("C", "two", "empty"):
            for length in range(1, depth + 1):
                rows.append(changes(n, 1, length, field, markers))
            rows.append(changes(n, root, 1, field, markers))
    return rows


def masks():
    """Compare the actual fibres of the two early questions.

    Linear relabelling of an already specified test transports both ends
    together. A new mask changes the physical pair being compared.
    """
    w = 5
    words = range(1 << w)
    records = vectors = 0
    for m in range(1, 1 << w):
        j = m & (-m)

        def recode(x):
            return x ^ ((m ^ j) if x & j else 0)

        require({recode(x) for x in words} == set(words), "no spare inputs")
        for tau in words:
            require(recode(recode(tau) ^ j) == tau ^ m, "one late bit changes this mask")
            require(recode(tau ^ m) ^ recode(tau) == j, "single late coordinate")
            paired = [x for x in words if (recode(x) ^ recode(tau)) & ~j == 0]
            require(set(paired) == {tau, tau ^ m}, "same fixed part of both versions")
            if m != j:
                require(((tau ^ m) ^ tau) & ~j != 0, "not a second ordinary one-bit test")
            vectors += 1
            for x in words:
                for z in words:
                    out = z ^ tau ^ x
                    require(recode(out) == recode(z) ^ recode(tau) ^ recode(x), "preserve z")
                    require((out == z) == (x == tau), "same contribution to the full trace")
                    records += 1
    return dict(bits=w, ordered_comparisons=vectors, original_z_inputs=records)


def contacts():
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    expansion.identities()
    result = []
    for n in (64, 256):
        for s in (1, math.isqrt(n)):
            result.append(expansion.run(pr, markers, n, 16, Q(1, 2), s))
    return result


def use_archive(file):
    """Cross-check the original PR. Its support files match #334."""
    global pr
    require(
        replay.digest(file) == "8d2d3a09436af4b06cb4af9f8c5aa73b78480be1734027ca6a1378ab8fe5c671",
        "expected the #474 kernel at e2d2f3ed",
    )
    spec = util.spec_from_file_location("counter_474", file)
    source = util.module_from_spec(spec)
    spec.loader.exec_module(source)
    require(
        source.p == P and source.scene is pr.scene and source.issued is pr.issued,
        "different supports",
    )
    pr = source


def chain_port(turn, mode, paths=None):
    """Hold the arrival fixed and vary growth, or keep the path fixed
    and test both deliveries. In each case the last bit occupies y0."""
    require(mode in ("ports", "fixed_socket", "either_edge", "observers", "early", "growth"),
            "late delivery")
    require((paths is not None) == (mode == "growth"), "one pair of occupied suffixes")
    inspect = mode in ("observers", "early", "growth")
    fixed = mode == "fixed_socket" or inspect
    two = mode != "ports"
    moves, g, _, _ = port(turn)
    original = moves[13:28]
    require(len(original) == 15, "one paid traverse")
    for m0, m1 in zip(original, moves[28:]):
        zero(m0[0] - m1[0], "same two traversals")
        require(np.array_equal(m0[1], m1[1]), "same cuts")
    w = np.arange(64**2)
    # x0 is the polarity and y0 the late input. With a fixed socket
    # x1,x2 are the two old neighbours; y2,y1 are new relative entries.
    X0, X1, X2, Y0, Y1, Y2 = (1024, 256, 64, 16, 4, 1)
    bits = (X1, X2, Y2, Y1) if two else (X2, Y2, X1)

    def digit(z, pos):
        return (z // pos) % 4

    def live(pos):
        return np.isin(digit(w, pos), [1, 2])

    def gate(dst):
        require(np.array_equal(dst[dst], w), "involution, also on refusals")
        return (pair(eye(1), perm(dst)), np.ones(len(w) + 1, dtype=bool), False)

    def arrival(slot):
        a, b = digit(w, slot), digit(w, Y0)
        return gate(w + np.where(live(slot) & live(Y0), (b - a) * (slot - Y0), 0))

    def add(src, dst):
        a, b = digit(w, src), digit(w, dst)
        return gate(w + np.where((a == 2) & live(dst), (3 - 2 * b) * dst, 0))

    zero(arrival(X2)[0] - original[1][0], "head is the old physical exchange")
    required = [0, 1, 2, 12, 13, 14]
    require(all(original[i][1].all() for i in required), "open apparatus")
    require(moves[12][1].all(), "open after growth")
    starts = w[(digit(w, Y0) == 1) & live(X2) & live(Y2) & live(X1)]
    if two:
        starts = starts[live(Y1)[starts]]
    require(len(starts) == (64 if two else 128), "all old polarities and turn inputs")

    def readers(diagonal, ends):
        # X1 is born E (the complement of o, or o XOR a).
        # No access to Y0, even as a control, before the old exchange.
        early = [original[0], add(X1, X0)]
        invert = gate(w + np.where(live(X1), (3 - 2 * digit(w, X1)) * X1, 0))
        decode = add(X2, X1) if diagonal else invert
        first = [add(X1, Y1), add(X2, Y1)]
        second = [add(X2, Y2), add(X1, Y2)]
        left = first[1][0] @ first[0][0]
        right = second[1][0] @ second[0][0]
        zero(left @ right - right @ left, "opposite reading schedules")
        for op in (left, right):
            zero(op @ op - eye(len(w) + 1), "each line can act and restore alone")
        audits = first + second
        launch = early + [original[1], decode]
        # For the next edge use the previous tip on that same side.
        source = Y2 if ends[0] == ends[1] else ends[1]
        return launch + audits + audits[::-1] + [add(ends[0], Y2), add(source, Y1)]

    def verify_readers(step, out, diagonal, ends):
        # Both last values and every initial value of polarity and old j.
        idx = np.r_[starts, starts + Y0]
        seen = out[idx]
        e, a = digit(idx, X1) - 1, digit(idx, Y0) - 1
        o = e ^ (a if diagonal else 1)
        verdict = o ^ a
        if step <= 2:
            require(np.array_equal(out[starts] + Y0, out[starts + Y0]), "all early evidence")
            if step == 2:
                on = live(X0)[idx]
                b = (digit(idx, X0) - 1) ^ (digit(idx, X2) - 1) ^ e
                require(np.array_equal(digit(seen, X0)[on], b[on] + 1), "E really controls b")
        if step in (4, 6, 8, 10, 12):
            require(np.array_equal(digit(seen, X1), o + 1), "first operand retained")
            require(np.array_equal(digit(seen, X2), a + 1), "second operand retained")
            for pos, active in [(Y1, step in (6, 8, 10)), (Y2, step == 8)]:
                delta = (digit(idx, pos) - 1) ^ (digit(seen, pos) - 1)
                require(np.all(delta == (verdict if active else 0)), "independent result")
        if step == 14:
            u, v = digit(idx, Y2) - 1, digit(idx, Y1) - 1
            tips = {X1: o, X2: a}
            first = tips[ends[0]] ^ u
            tips[ends[0]] = first
            second = tips[ends[1]] ^ v
            for pos, expected in [(X1, o), (X2, a), (Y2, first), (Y1, second)]:
                require(np.array_equal(digit(seen, pos), expected + 1), "growth at the selected end")

    def check_cut(common):
        # Transpose AB/BA at the still sealed input, keep AA and BB.
        # No conditioning on future acceptance. All proper pairs occur
        # with the same other coordinates and equal incoming amplitude.
        flip = gate(w + np.where(live(Y0), (3 - 2 * digit(w, Y0)) * Y0, 0))[0]
        incoming = V.copy()
        for op, _, born in moves[:13]:
            if born:
                incoming = op @ incoming
        zero(flip @ incoming - incoming, "actual input is invariant under the late swap")
        all_pairs = w[digit(w, Y0) == 1]
        require(len(all_pairs) == 1024, "every filling of the other five positions")
        require(np.all(incoming[1 + all_pairs] > 0), "both claims are live")
        stage = eye(len(w) + 1)
        for op, cut, born in common[:2]:
            require(not born and cut.all(), "no hidden rejection between the two issues")
            stage = op @ stage
            zero(stage @ flip - flip @ stage, "no early gate reads the order of s")
            dst = stage.tocsc().indices[1:] - 1
            require(np.array_equal(dst[all_pairs] + Y0, dst[all_pairs + Y0]),
                    "all other coordinates identical at each early stage")
            require(np.array_equal(digit(dst, Y0), digit(w, Y0)), "s still at the same socket")
        # Check each class separately. An adaptive decoder can choose
        # either report or silence independently in every class. The
        # truth is fixed, including its verdict, even on a wrong claim.
        o = (digit(starts, X1) - 1) ^ 1
        require(np.array_equal(digit(dst[starts], X1) - 1, 1 ^ o), "raw first sign")
        require(len(set(dst[starts] - Y0)) == len(starts), "full exposed view")
        # Read the verdict from both actual occupied targets, after
        # delivery. It can label an error but cannot be used as early data.
        for op, _, _ in common[2:8]:
            stage = op @ stage
        after = stage.tocsc().indices[1:] - 1
        samples = np.stack((starts, starts + Y0))
        left, right = [(digit(samples, pos) - 1) ^ (digit(after[samples], pos) - 1)
                       for pos in (Y1, Y2)]
        require(np.array_equal(left, right), "both audits agree on each claim")
        require(np.array_equal(o ^ left, digit(samples, Y0) - 1),
                "a visible verdict would fix the late input exactly")
        sound = int(np.sum(left[0] == left[1]))
        require(not sound, "no live class determines the verdict")
        truths = range(4)
        for truth in truths:
            old = (truth >> 1) ^ (truth & 1)
            for announced in (0, 1, old):
                correct = (left == announced).sum(axis=0)
                wrong = (left != announced).sum(axis=0)
                require(np.all(correct == wrong), "each issued pair pays one error")
        return dict(full_pairs=len(all_pairs), live_pairs=len(starts), fixed_truths=len(truths),
                    correct_per_issued_pair=int(correct.min()),
                    wrong_per_issued_pair=int(wrong.max()), sound_live_classes=sound)

    frames = []
    controls = []
    common = None
    cut_result = {}
    for pin in (X1, X2):
        if inspect:
            diagonal = mode == "observers" and pin == X2
            grow_from = pin if mode == "early" else X1
            ends = (grow_from, grow_from)
            if mode == "growth":
                ends = tuple(X2 if b else X1 for b in paths[len(frames)])
                require(len(ends) == 2, "two actual extensions")
            switches = readers(diagonal, ends)
            if mode in ("early", "growth"):
                if common is None:
                    common = switches[:12]
                    cut_result = {"early": check_cut(common)}
                else:
                    for (u, p, birth), (v, q, fresh) in zip(common, switches[:12]):
                        zero(u - v, "same physical action through both audits and their return")
                        require(birth == fresh and np.array_equal(p, q), "same early cuts")
        elif fixed:
            switches = [original[0], original[1], add(pin, Y2), add(Y2, Y1)]
        elif two:
            switches = [original[0], arrival(pin), add(X2, Y2), add(Y2, Y1)]
        else:
            switches = [original[0], arrival(pin), add(X2, Y2), add(Y2, X1)]
        word = switches + original[3:12] + list(reversed(switches))
        require(len(word) == (37 if inspect else 17), "length of the paid word")
        if inspect:
            require(all(bound(op - eye(len(w) + 1)) > 0.9 for op, _, _ in switches),
                    "no empty added gate")
        stage = eye(len(w) + 1)
        for r, (op, _, _) in enumerate(switches):
            stage = op @ stage
            out = stage.tocsc().indices[1:] - 1
            if inspect:
                verify_readers(r + 1, out, diagonal, ends)
            if not r:
                left = digit(out[starts], X0)
                right = digit(out[starts + Y0], X0)
                require(np.array_equal(left, right), "late value not used by early answer")
        widths = sum(
            (digit(out[starts], i) != digit(out[starts + Y0], i)).astype(int) for i in bits
        )
        hold = (X0, Y0, X1 if fixed or pin == X2 else X2) if two else (X0, Y0, Y1)
        if inspect:
            hold = (X0, Y0)
        for pos in hold:
            require(
                np.array_equal(digit(out[starts], pos), digit(out[starts + Y0], pos)),
                "no other submitted data changed",
            )
        signed = sum(
            digit(out[starts + Y0], i) - digit(out[starts], i) for i in bits
        )
        count = 1 if pin == X1 else (4 if mode == "observers" else 3)
        if mode == "growth":
            count = 1 + ends.count(X2)
        require(np.all(widths == count), "wrong size of the changed component")
        if two:
            expected = {X2 if fixed else pin} | ({Y1, Y2} if pin == X2 else set())
            if mode == "observers":
                expected = {X2} if pin == X1 else set(bits)
            if mode == "growth":
                expected = {X2} | {cell for end, cell in zip(ends, (Y2, Y1)) if end == X2}
            for i in bits:
                changed = digit(out[starts], i) != digit(out[starts + Y0], i)
                require(np.all(changed == (i in expected)), "identity of each affected register")
        require(int(np.max(abs(signed))) == count, "attained with one orientation")
        if inspect:
            # Each end can be the true submitted version, the other its claim.
            # Using only starts would force the late leg always to increase.
            truth = np.r_[starts, starts + Y0]
            other = truth + (3 - 2 * digit(truth, Y0)) * Y0
            actual = sum(digit(out[other], i) - digit(out[truth], i) for i in bits)
            require(min(actual) == -count and max(actual) == count, "both signed orientations")
        controls.append({"distance": count, "aligned": int(np.sum(abs(signed) == count))})
        k = Tower().append(moves[:13] + 2 * word, g).seal()
        frames.append(k)
    a, b = frames
    require(a.j == b.j and a.periods == b.periods and a.size == b.size, "equal price")
    require(a.out[0][0] == b.out[0][0] == (91 if inspect else 51), "new receipts are paid")
    require(bound(a.U - b.U) > 0.9, "physically different")
    zero(a.P - b.P, "same physical cut")
    zero(a.Q @ a.U @ a.Q - b.Q @ b.U @ b.Q, "all delayed directions")
    return dict(
        turn=turn, fixed=fixed, time=a.out[0][0], size=a.size, modes=425 * a.size,
        archive=a.j, pairs=len(starts), contacts=controls, **cut_result
    )


def relative_versions():
    """The suffix changes with no dependence on an outside reference.
    Test the actual fibres of the turned correction as well as the
    common old prefix. The other endpoint of the closed chain is free."""
    results = []
    for d in range(1, 9):
        allbits = (1 << d) - 1
        words = np.arange(1 << d)
        edges = words ^ ((words << 1) & allbits)
        inverse = np.argsort(edges)
        require(np.array_equal(edges[inverse], words), "all occupied inputs")
        # Complementing the reference and every vertex preserves all edges.
        flipped = words ^ allbits
        require(
            np.array_equal(edges, flipped ^ ((flipped << 1) & allbits) ^ 1),
            "no external orientation",
        )
        for j in range(d):
            result = inverse[edges ^ (1 << j)]
            diff = ((1 << (d - j)) - 1) << j
            require(np.all((words ^ result) == diff), "physical pair")
            require(np.array_equal(inverse[edges[result] ^ (1 << j)], words), "inverse exchange")
            for r in range(j + 1):
                mask = (1 << r) - 1
                require(np.all((words & mask) == (result & mask)), "an earlier reading changed")
            remainder = allbits ^ (1 << j)
            match = ((edges[:, None] ^ edges[None, :]) & remainder) == 0
            expect = (words[:, None] == words[None, :]) | (words[:, None] == result[None, :])
            require(np.array_equal(match, expect), "the two possible versions")
        delta = words[:, None] ^ words[None, :]
        for z in words:
            require(
                np.array_equal(edges[z ^ delta], edges[z] ^ edges[:, None] ^ edges[None, :]),
                "return in the same relative code",
            )
        results.append(dict(length=d, all_triples=len(words)**3, leaf=1, root=d))
    return results


def large_distances(markers):
    """Same #334 integer code, both signs, no derivative estimate used
    to decide admission. The two actual signs share their unshifted centre."""
    frames = import_module("check_frames")
    limits = import_module("check_limits")
    rows = []
    for n in (64, 256, 1024):
        M = n**6
        T = M*M
        U = 32*(2*T)**4 // n**8
        G = 576*(16*T)**3*(n//16)**4
        require(Q(16*G, U) == Q(9, 8), "common bank")
        for name in ("rest", "fixed", "moving", "vacuum"):
            vacuum = name == "vacuum"
            sample = limits.state(n, 0, 0, 0, 1) if vacuum else frames.inputs(n, name)
            d = (2 if vacuum else 3) * n**3
            require(d < 2*M, "signed margins")
            a = pr.issued_differences(n, sample, markers, widths=(M, T), jump=d)
            require(len(a) == 74 and all(len(p) == 2 for p in a), "both signs of all rows")
            require(all(type(x) is int and x % 16 == 0 for p in a for x in p), "integer marks")
            signed = [Q(sum(p), U) for p in a]
            i = 29 if vacuum else 40
            require(
                abs(signed[i]) > Q(9, 4) and max(map(abs, a[i])) > 16*G,
                "one contact must reject even if the first variation cancels",
            )
            if vacuum:
                require(abs(signed[i] - 4) < Q(1, n), "vacuum has a nonzero even response")
            else:
                require(abs(signed[40] - signed[45] - 6) < Q(4, n), "frame comparison")
            rows.append(dict(
                n=n, frame=name, distance=d, row=i, both=[str(Q(z, U)) for z in a[i]],
                even=str(signed[i]),
                invariant=None if vacuum else str(signed[40]-signed[45]),
                failures=sum(abs(x) > 16*G for p in a for x in p),
                digest=sha256(str([[str(v) for v in row] for row in a]).encode()).hexdigest(),
            ))
    return rows


def internal():
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    result = dict(versions=relative_versions())
    for name in ("ports", "fixed_socket", "either_edge"):
        result[name] = [chain_port(t, name) for t in (0, 1)]
        require(result[name][1]["archive"][0] - result[name][0]["archive"][0] == 8,
                "the same nonzero charged response on both assemblies")
    result["upper"] = large_distances(markers)
    return result


def observers():
    """Lossless codes at one fixed deadline and the same charged comparison."""
    def decodes(keys, target):
        return all(keys[x] != keys[y] or target[x] == target[y]
                   for x in range(4) for y in range(4))

    o, a, difference = (0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0)
    groups = {"o": 0, "a": 0, "xor": 0}
    for mapping in permutations(range(4)):
        early = tuple(v >> 1 for v in mapping)
        late = tuple(v & 1 for v in mapping)
        versions = tuple(zip(early, late))
        require(decodes(versions, o) and decodes(versions, a), "actual operands")
        able = [decodes(early, test) for test in (o, a, difference)]
        require(sum(able) == 1, "exactly one early partition")
        paired = all(decodes(tuple(zip(early, own)), difference) for own in (o, a))
        hit = any(all(early[x] != early[y] or difference[x] == difference[y]
                      for y in range(4)) for x in range(4))
        require(hit == paired == able[2] == (early[1] == early[2]), "single sound certificate")
        key = ("o", "a", "xor")[able.index(True)]
        groups[key] += 1
        # The real turned comparison is on errors, so any affine offset
        # of the input code has to cancel. Test all truth values and errors.
        linear = [v ^ mapping[0] for v in mapping]
        for truth in range(4):
            for claim in range(4):
                error = linear[truth ^ claim]
                require(error == mapping[truth] ^ mapping[claim], "correction on all inputs")
                require((error == 0) == (truth == claim), "whole version")
                require((error < 2) == (early[truth] == early[claim]), "omit only the late pair")
                for z in range(4):
                    require((z ^ error) ^ error == z, "restore both occupied signs")
    require(set(groups.values()) == {8}, "all three partitions realised")
    ports = [chain_port(t, "observers") for t in (0, 1)]
    require(ports[1]["archive"][0] - ports[0]["archive"][0] == 8,
            "unchanged charged contrast on the two turns")
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    fields = [changes(n, 1, d, field, markers)
              for n in (64, 256) for d in (1, 4) for field in ("C", "two")]
    return dict(codes=groups, ports=ports, fields=fields)


def early():
    """One serial wiring, two final tests, opposite internal growth, one price."""
    ports = [chain_port(t, "early") for t in (0, 1)]
    require(ports[1]["archive"][0] - ports[0]["archive"][0] == 8,
            "same charged contrast on the two turns")
    lengths = [item["distance"] for item in ports[0]["contacts"]]
    require(lengths == [1, 3] == [item["distance"] for item in ports[1]["contacts"]],
            "lengths read from both physical traversals")
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    fields = [changes(n, 1, d, field, markers)
              for n in (64, 256) for d in lengths for field in ("C", "two")]
    return dict(ports=ports, fields=fields)


def ranks_of(order):
    """The rank of the newest selected place among those already listed."""
    return tuple(sum(y < x for y in order[:j]) for j, x in enumerate(order) if j)


def realize(ranks):
    # Insert the next place in the sorted order. All previous comparisons survive.
    result = [0]
    for a in ranks:
        result = [j + int(j >= a) for j in result] + [a]
    return tuple(result)


def directions(ranks, r, i):
    """At a single transition read only the occupied initial segment."""
    require(i <= r and r + 2 <= len(ranks), "no future input")
    active = ranks[:r+1] == (0,) * r + (1,)
    return active and ranks[r+1] == i, active and ranks[r+1] == 0


def prefix_banks():
    # Iterate the actual orders, not independent bits or a table of lengths.
    bank = {x: ((), ()) for x in permutations(range(2))}
    result = [dict(k=0, orders=len(bank), maximum=[1, 1])]
    r = i = 0
    ports = {}
    for k in range(6):
        new = {}
        late = [0, 0]
        for order in permutations(range(k + 3)):
            ranks = ranks_of(order)
            require(realize(ranks) == order, "reconstruct the actual order")
            old = tuple(x - int(x > order[-1]) for x in order[:-1])
            require(ranks_of(old) == ranks[:-1], "all old relations preserved")
            sides = directions(ranks, r, i)
            # This transposition is for one transition only. The same
            # occupied set and both counts of the raw letters are preserved.
            other = list(ranks)
            if ranks[r+1] in (0, i):
                other[r+1] = i - ranks[r+1]
            swapped = realize(other)
            require(sorted(swapped) == list(range(k+3)) and
                    directions(ranks_of(swapped), r, i) == sides[::-1],
                    "preserve the one-step populations by exchanging two ranks")
            paths = tuple(p + (side,) for p, side in zip(bank[old], sides))
            new[order] = paths
            for j in (0, 1):
                late[j] += sides[j]
                require(paths[j][:-1] == bank[old][j], "retained history")
            if k == 2 and any(sides):
                require(not any(p[0] for p in paths), "common first continuation")
                suffixes = tuple(p[1:] for p in paths)
                require(ports.setdefault(ranks[:3], suffixes) == suffixes, "all extensions")
        size = len(new)
        require(size == (k + 3) * len(bank), "all insertion ranks")
        require(0 < late[0] == late[1] == size // math.factorial(r+3) < size, "two live sides")
        maxima = [max(1 + sum(x[j]) for x in new.values()) for j in (0, 1)]
        expect = 1 + (math.isqrt(8 * (k + 1) + 1) - 1) // 2
        require(maxima == [2, expect], "largest lengths of actual questions")
        result.append(dict(k=k + 1, orders=size, late=late, maximum=maxima,
                           fraction=str(Q(late[0], size))))
        if i == r:
            r, i = r + 1, 0
        else:
            i += 1
        bank = new
    return result, ports


def physical_paths():
    """The two changing sectors of the first nontrivial block.
    Port matrices are conditional on each legal header, not a pooled clock."""
    levels, assignments = prefix_banks()
    ports = []
    for word, paths in sorted(assignments.items()):
        pair = [chain_port(turn, "growth", paths) for turn in (0, 1)]
        require(pair[1]["archive"][0] - pair[0]["archive"][0] == 8,
                "charged response of both traversals")
        require(pair[0]["contacts"] == pair[1]["contacts"], "same two orientations")
        names = ["".join("A" if e else "O" for e in p) for p in paths]
        ports.append(dict(ranks=word, order=realize(word), paths=names, turns=pair))
    require(len(ports) == 2, "both sectors")
    measured = [max(p["turns"][0]["contacts"][j]["distance"] for p in ports)
                for j in (0, 1)]
    require(measured == levels[3]["maximum"], "matrix and all-prefix answers")
    return levels, ports


def growth_and_gr():
    """Keep the actual resolution, common refinement and every permitted sign."""
    from concurrent.futures import ProcessPoolExecutor
    from multiprocessing import get_context

    levels, ports = physical_paths()
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    # Start with a nonempty interior already at k=0. All four
    # issues come from the same J, including the first separation.
    meshes = [4 ** (3 + k) for k in range(4)]
    retained = older_values(meshes[:-1])
    # The independent integer counts can be computed concurrently.
    # On spawn, restore the same pinned kernel as the parent.
    kernel = Path(pr.__file__).resolve()
    other = kernel != ROOT / KERNEL
    tasks = {}
    fields = []
    with ProcessPoolExecutor(max_workers=3, mp_context=get_context("spawn"),
                             initializer=use_archive if other else None,
                             initargs=(kernel,) if other else ()) as pool:
        for k, n in enumerate(meshes):
            for d in range(1, max(levels[k]["maximum"]) + 1):
                for field in ("C", "two"):
                    tasks[k, d, field] = pool.submit(changes, n, 1, d, field, markers)
        for (k, d, field), task in tasks.items():
            counts = task.result()
            required = [d <= m for m in levels[k]["maximum"]]
            if field == "C" and d == 3:
                require(required == [False, True], "only the second law reaches three")
                require(counts["failed_sites"] == counts["sites"] and
                        counts["rows"] == [64, 65] and
                        counts["failed_signs"] == 4 * counts["sites"],
                        "both scalar equations and both orientations on every site")
            else:
                require(counts["failed_signs"] == 0, "all signs on every site pass")
            fields.append(dict(k=k, required=required, **counts))
            print(f"Growth, mesh {meshes[k]}, step {d}, field {field}",
                  file=sys.stderr, flush=True)
    return dict(laws=["distinct", "repeated"], levels=levels, ports=ports,
                retained=retained, fields=fields)


def width_run(j, s, beta, markers, *, full, on_shell=False):
    """One old signed change on the original 1/16 box. No change to the contact.
    A large n is sampled at named times only, never multiplied up to a full count."""
    n = 4**j
    M = n**6
    T = s * M**2
    require(T.bit_length() <= 1024, "exact path, without the wide-column shortcut")
    times = n // 16 - 2
    lo, hi = -times // 2, times // 2
    sample = range(lo, hi) if full else sorted({lo, 0, hi - 1})
    # Cancel the same q D2 in G and U. Divide 2 Γ h^4/M by
    # 2 * 33 * j(1) * (2 l - 4) * q D2 to obtain U.
    slots = 576 * (16 * T) ** 3 * (n // 16) ** 4
    unit = 32 * (2 * T) ** 4 // n**8
    require(32 * n**2 * (2 * T) ** 4 == unit * n**4 * M, "two-pass gain")
    require(Q(16 * slots, unit) == Q(9, 8 * s), "capacity in paid units")
    require(T % M**2 == 0 and M**2 <= T <= 2**j * M**2, "lawful widths")
    stamp, input_stamp = sha256(), sha256()
    scalars, other, bad, rows = [], 0, 0, set()
    for tick in sample:

        def read(pos):
            require(-2 <= pos[0] <= 2, "all raw input times covered by the digest")
            t = 2 * tick + pos[0]
            return matter(n, t, True) if on_shell else nested(n, t, beta)

        for dt in range(-2, 3):
            input_stamp.update((str(read((dt,))) + "\n").encode())
        if not on_shell:
            # Check old digits directly without changing the rounding of the 4 thresholds.
            nxt = nested(4 * n, 8 * tick, beta)
            for i, v in enumerate(read((0,))):
                require(v == nxt[i] // (4**5 if 16 <= i < 64 else 4**6), "old numeral")
        ds = pr.issued_differences(n, read, markers, widths=(M, T))
        require(len(ds) == 74 and all(len(z) == 2 for z in ds), "74 independent probes")
        require(all(type(v) is int and v % 16 == 0 for z in ds for v in z), "raw integer counts")
        stamp.update((str(tick) + " " + ",".join(str(v) for z in ds for v in z) + "\n").encode())
        refused = {(i, d) for i, pair in enumerate(ds) for d, v in zip((-1, 1), pair)
                   if abs(v) > 16 * slots}
        bad += len(refused)
        rows.update(i for i, _ in refused)
        scalars.extend(d * v for i in (64, 65) for d, v in zip((-1, 1), ds[i]))
        other = max(other, max(abs(v) for i, pair in enumerate(ds) if i not in (64, 65)
                               for v in pair))
        if on_shell or s * beta**2 <= Q(1, 2):
            require(not refused, "every old address passes")
        else:
            require(s * beta**2 == 1, "first differing issue only")
            require(refused == {(i, d) for i in (64, 65) for d in (-1, 1)},
                    "both scalar rows and exactly these rows fail")
        if not on_shell:
            require(ds[64] == ds[65], "same preparation on both scalar channels")
            if tick == 0:
                for i, target in [(0, -Q(15, 16) * beta**2), (64, -Q(15, 8) * beta**2)]:
                    for d, val in zip((-1, 1), ds[i]):
                        require(abs(Q(d * val, unit) - target) <= Q(1, n), "centre limit")

    def interval(low, high):
        # Two outward-rounded integers enclose all scaled readings. Decisions above are exact.
        return [low * s * 10**6 // unit, -((-high * s * 10**6) // unit)]

    out = dict(j=j, n=n, s=s, threshold_bits=T.bit_length() - 1,
               field="two" if on_shell else "C", input_sha256=input_stamp.hexdigest(),
               integer_sha256=stamp.hexdigest(), tested_times=len(sample),
               extent="all" if full else "three times only", failed_rows=sorted(rows),
               oriented_scalar_millionths=interval(min(scalars), max(scalars)),
               other_magnitude_millionths=interval(0, other)[1])
    if full:
        out.update(sites=times**4, failed_signs=bad * times**3)
    else:
        out.update(time_indices=list(sample), failed_sample_signs=bad)
    return out


def width_and_gr():
    """Two extensions of one finite prescription, with s selected before the field."""
    with contextlib.redirect_stdout(io.StringIO()):
        markers = pr.literal_retention()
    expansion.identities()
    matter_identities()
    J = 3
    M0 = (4**J)**6
    require((Q(15, 16)**2 * Q(32, 31) < 1
             and Q(15, 16)**4 * Q(33, 32) < 1
             and Q(7, 4)**4 < Q(15, 8)**4 * Q(31, 32)**3
             and Q(15, 8)**4 * Q(33, 32)**3 < 2**4), "uniform density margins")
    out = []
    # A small complete box and then the cap equal to the first signed denominator.
    for cap in (2**J, 2 * M0):
        K = cap.bit_length() - 1
        require(2**K == cap and K % 2 == 1, "dyadic cap at an odd exponent")
        beta = Q(1, 2**((K + 1) // 2))
        require(2 * cap * beta**2 == 1, "same field on the two branches")
        history = []
        for j in range(J, K + 1):
            require(2**j == min(2**j, cap), "same prefix")
            history.append(width_run(j, 2**j, beta, markers, full=j <= 4))
        branches = []
        for exact in (False, True):
            pair = [width_run(K + 1, v, beta, markers, full=K == J, on_shell=exact)
                    for v in (cap, 2 * cap)]
            require(pair[0]["input_sha256"] == pair[1]["input_sha256"], "same raw input")
            require(pair[0]["failed_rows"] == [], "capped branch passes")
            require(pair[1]["failed_rows"] == ([] if exact else [64, 65]), "first verdict")
            branches.extend(pair)
        # Only the successful continuation can be tested again on this field.
        after = width_run(K + 2, cap, beta, markers, full=K == J)
        out.append(dict(J=J, K=K, cap=cap, beta=str(beta), C=str(Q(15, 16) * beta**2),
                        common=history, first_separate=branches, after=after))
        print("Width, shared through", K, "split", K + 1, "cap", cap,
              file=sys.stderr, flush=True)
    return dict(box="1/16", step=1, scaled_threshold="9/8", cases=out)


def main():
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--only", choices=["tiny", "ports", "contacts", "old", "masks", "amplifiers",
                           "nested", "internal", "observers", "early", "growth", "width"]
    )
    ap.add_argument("--kernel474", type=Path)
    args = ap.parse_args()
    require(Path(pr.__file__).resolve() == ROOT / KERNEL, "pinned #334 counter")
    require(Path(expansion.__file__).resolve() == ARCHIVE / "check_constant.py", "counterexample")
    with contextlib.redirect_stdout(sys.stderr):
        replay.inputs(ROOT)
    if args.kernel474:
        use_archive(args.kernel474.resolve())
    checks = {"internal": internal, "observers": observers, "early": early,
              "growth": growth_and_gr, "width": width_and_gr}
    if args.only in checks:
        with contextlib.redirect_stdout(io.StringIO()):
            result = checks[args.only]()
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    outputs = {}
    for tag, fn in (
        ("tiny", tiny),
        ("ports", ports),
        ("contacts", contacts),
        ("old", old_deadline),
        ("masks", masks),
        ("nested", older_values),
        ("amplifiers", amplifiers),
    ):
        if not args.only or args.only == tag:
            with contextlib.redirect_stdout(io.StringIO()):
                outputs[tag] = fn()
    if not args.only:
        direct = {(row["n"], row["s"]): row for row in outputs["contacts"]}
        for row in outputs["amplifiers"]:
            if row["field"] == "C" and row["step"] == 1:
                other = direct[row["n"], row["s"]]
                require(other["refused_calls"] == row["failed_signs"], "two quantizations")
    print(json.dumps(outputs, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
