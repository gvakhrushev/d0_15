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
def nested(n, j):
    """Downward quantization. All older raw entries are literal prefixes."""
    u = 1 + Q(j, 4 * n)
    M = n**6

    def floor4(a):
        z = math.isqrt(math.isqrt(a.numerator // a.denominator))
        require(z**4 <= a < (z + 1) ** 4, "floor radical")
        return z

    row = [0] * 74
    row[0] = M
    row[5] = row[10] = row[15] = floor4(M**4 * u**3)
    value = floor4(M**4 / u**2)
    boost = floor4(Q(M, 8 * n) ** 4 / u)
    for a in (0, 1):
        row[64 + a] = value
        row[66 + 4 * a] = math.floor(-M / u)
        for i in (1, 2, 3):
            row[16 + 24 * a + 6 * i + i - 1] = boost
    require(max(map(abs, row)) < 8 * M - n, "inside both signed margins")
    return tuple(row)


def older_values():
    """Every coordinate of a coarse node and its outgoing links, including
    boundaries. Time links vanish and spatial midpoints have the same time.
    Two fresh issues use only one finer set of physical field values."""
    rows = []
    for n in (64, 256):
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


def main():
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--only", choices=["tiny", "ports", "contacts", "old", "masks", "amplifiers", "nested"]
    )
    ap.add_argument("--kernel474", type=Path)
    args = ap.parse_args()
    require(Path(pr.__file__).resolve() == ROOT / KERNEL, "pinned #334 counter")
    require(Path(expansion.__file__).resolve() == ARCHIVE / "check_constant.py", "counterexample")
    with contextlib.redirect_stdout(sys.stderr):
        replay.inputs(ROOT)
    if args.kernel474:
        use_archive(args.kernel474.resolve())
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
