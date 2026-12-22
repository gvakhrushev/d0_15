"""Physical scope of the ordering in WORK_ORDER_RU.md. Run from the root.

The extra challenge uses two guaranteed origins and a paid reference on
the same full clock. No artificial price threshold is used for admission.
"""
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy import sparse as sp
from check_reproduction import c, contacts, single
from check_physical_necessity import original

if not __debug__:
    raise SystemExit("Run without -O")


def exact(a):
    return np.max(np.abs(a.data), initial=0.) < 1.e-11


def local(length, turn):
    one = np.arange(4)
    high = np.array([0, 2, 1, 3])
    return [one]*(length-1)+[high if turn else one]


def opposite():
    # Two different forwards and their distinct inverse checkpoints.
    length = 3
    clocks = [c.complete_birth(local(length, i), i) for i in range(2)]
    assert (clocks[0]["bare"] != clocks[1]["bare"]).nnz == 0
    assert clocks[0]["middle"] == clocks[1]["middle"]
    rows = []
    for x in clocks:
        Y = contacts(x, length, 1)[:, 0, :]
        assert np.array_equal(Y, Y[::-1])
        a, b = Y[0] & Y[-1], Y[1] & Y[-2]
        assert a.sum() == b.sum() == 64
        table = np.bincount(2*a.astype(int)+b.astype(int), minlength=4)
        assert table.sum() == 4096
        rows.append((int(x["ones"]), int((a & b).sum()), int((a | b).sum()), table))
    assert [r[:3] for r in rows] == [(6320, 4, 124), (6328, 2, 126)]
    for weights in product((0, 1), repeat=4):
        a, b, d, e = weights
        assert (rows[0][3]-rows[1][3]) @ weights == 2*(a+e-b-d)
    print("Same deadlines, (n1, both, either, 00/01/10/11)", rows)
    # A permutation of the actual commands preserving the turn. Equal
    # prices need not give the same named right at the first deadline.
    swap = local(3, 1)[-1]
    gates = [swap, swap, np.arange(4)]
    x = c.complete_birth(gates, 0)
    y = c.complete_birth(list(reversed(gates)), 0)
    assert (x["ones"], x["middle"]) == (y["ones"], y["middle"])
    assert (x["bare"] != y["bare"]).nnz == 0
    X, Y = (contacts(z, length, 1)[:, 0, :] for z in (x, y))
    named = np.flatnonzero(X[0] & X[1] & ~ (Y[0] & Y[1]))
    assert len(named) > 0
    print("Equal price, different named double confirmation", divmod(int(named[0]), 64))


class TwoIssues:
    """Join the two owner's schedules on disjoint old B columns.

    No patch of the owner's function. Both source clocks have the actual
    past. Only monomial columns on working stages can differ. The closing,
    birth details, paid old handoff and P are common. Recompute the Gram
    of QUP, heat conjugacy and all contacts on each assembled clock.
    """
    def __init__(self, turn):
        self.turn = turn
        self.past = c.complete_birth(local(2, turn), turn)
        a, b = (c.complete_birth(local(2, i), i, past=self.past) for i in range(2))
        for key in ("P", "R", "g", "bare"):
            assert (a[key] != b[key]).nnz == 0
        self.D = a["size"]
        self.width = 1+256**2
        self.first = a["S"].shape[1]-4*self.width
        self.low = a
        self.delta = b["S"]-a["S"]
        self.dframe = b["gauge"]-a["gauge"]
        self.closing = a["R"] @ a["g"]
        self.neutral = sp.hstack([a["bare"], self.closing], format="csr")
        self.I = sp.eye(self.D, format="csr")
        # Compare to the original single-address interface before use.
        alt = c.complete_birth(local(2, 0), 0, past=self.past,
                               alternate=(11, local(2, 1), 1))
        S, G = self.select(np.arange(256) == 11)
        assert (S != alt["S"]).nnz == 0 and (G != alt["gauge"]).nnz == 0

    def select(self, high):
        # Birth and full handoff contain no programmable columns.
        assert high.shape == (256,)
        chosen = np.zeros(self.D)
        chosen[self.first:] = np.tile(np.r_[0., np.repeat(high, 256)], 5)
        S = self.low["S"] + self.delta.multiply(chosen[:-self.width])
        G = self.low["gauge"] + self.dframe.multiply(chosen)
        return S.tocsr(), G.tocsr()

    def measure(self, high):
        S, G = self.select(high)
        a = self.low
        P, Q = a["P"], self.I-a["P"]
        U = sp.hstack([S, self.closing], format="csr")
        assert exact(G @ self.neutral-U @ G)
        assert exact(G @ G.T-self.I)
        assert exact(U @ U.T-self.I)
        D = self.past["size"]
        assert (S[:D, :D-257] != self.past["S"]).nnz == 0
        assert (S[D:D+257, D-257:D] != self.past["g"]).nnz == 0
        leave = Q @ U @ P
        gram = leave @ leave.T
        values = gram.diagonal()
        assert exact(gram-sp.diags(values))
        n1 = int((abs(values-1) < 1.e-11).sum())
        middle = int((abs(values-c.p) < 1.e-11).sum())
        assert middle == 127*257
        assert int((abs(values) > 1.e-11).sum()) == n1+middle
        Y = contacts(dict(P=P, S=S, g=a["g"]), 2, 256)
        assert np.array_equal(Y[0], Y[2])
        twice = Y[0] & Y[1] & Y[2]
        assert np.array_equal(twice[0], contacts(self.past, 2, 1).all(axis=0)[0])
        assert np.array_equal(twice.sum(axis=1), 4-2*high.astype(int))
        return n1, twice


def ask(system, j, copies):
    # 1 old setting replayed, 62 fresh challenges, 63 reference pairs.
    # All remaining B addresses are physically paid in the low setting.
    assert 0 <= j <= 62 and copies in (1, 2)
    high = np.zeros(256, dtype=bool)
    high[0] = system.turn == 1
    high[1:1+copies*j] = True
    high[125:125+2*31] = True
    n1, twice = system.measure(high)
    def common(start, groups, width):
        block = twice[start:start+groups*width].reshape(groups, width, 256)
        assert np.all(block == block[:, :1])
        return int(block.all(axis=1).sum())
    ref = common(125, 63, 2)
    offered = int(twice[0].sum())+common(1, 62, copies)
    assert ref == 190 and offered == 252-2*(system.turn+j)
    assert n1 == 100992+4*(2*system.turn+copies*j)
    return n1, offered, ref, offered >= ref


def full():
    values = []
    for x in (0, 1):
        system = TwoIssues(x)
        if not x:
            neutral, cut = system.neutral, system.low["P"]
        else:
            assert (neutral != system.neutral).nnz == 0
            assert (cut != system.low["P"]).nnz == 0
        # All j by the exact sum, both sides of each edge by the entire
        # Gram on 460315 states. No comparison discards a failed input.
        possible = [j for j in range(63) if 252-2*x-2*j >= 190]
        assert possible == list(range(32-x))
        m = max(possible)
        yes, no = (ask(system, j, 2) for j in (m, m+1))
        assert yes[3] and not no[3]
        assert yes[0] == 101240 and no[0] == 101248
        assert all(row[0]+4*row[1] == 102000 for row in (yes, no))
        # Changing to a single origin, keeping the other slot occupied
        # with a fixed low setting, breaks the price order.
        loose = ask(system, 32 if x == 0 else 30, 1)
        values.append(loose)
        print("old", x, "last", m, "pass / fail", yes, no, flush=True)
        del system
    assert values[0][0] == values[1][0] and not values[0][-1] and values[1][-1]
    print("One variable origin, equal full bills and opposite verdicts", values)


def fields():
    markers = c.literal_retention()
    for n in (8, 16, 32, 64):
        rows = original(n, "affine", markers)
        assert rows.shape == (74, 2) and np.all(rows[66] == 3/16)
        w = {(0,)*4: np.zeros(74, dtype=int)}
        w[(0,)*4][66] = 1
        step = original(n, "affine", markers, w)
        assert step == 96*n**40 == single(n, 0)
        saving = n**3*sum(single(n, k) for k in range(-n//2, n//2))
        scale = 512*n**44
        for p in (1, 256, 256**4):
            den = p*n**4
            for refdiff in (-step-1, -1, 0, 1, step-1):
                # Count offsets from the middle in units qD2.
                lo, mid, hi = ((refdiff+i*p*saving)//step for i in (-1, 0, 1))
                assert abs(F(3*(hi-lo), 32*den)-F(saving, scale)) < F(3, 32*den)
                assert abs(F(hi-mid, den)-F(16*saving, 3*scale)) < F(1, den)
        print("n", n, "74 x 2 rows, old 66", *rows[66],
              "price spread / (2 W) %.11f" % float(F(saving, scale)),
              "extra admissions per change %.11f" % float(F(saving, step*n**4)))


if __name__ == "__main__":
    opposite()
    full()
    fields()
    print("Admission to a specified task only. Physical selection open. GR_closed=false.")
