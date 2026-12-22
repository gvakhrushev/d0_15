"""Tests for REPRODUCTION_RU.md. Run with python3 -B -W error, without -O.

Use the occupied S and P of #334. Compare timely contacts on the same
launch names. Field differences use the owner's original integer outputs.
"""
from fractions import Fraction as F
from itertools import product
import math
import numpy as np
from check_physical_necessity import c, original, family, half_up

if not __debug__:
    raise SystemExit("Run without -O")


def contacts(clock, length, old):
    """Pull every deadline back through the actual transfers, keeping A."""
    S, P = clock["S"], clock["P"].diagonal()
    N = 4**length
    width = old*N*N+1
    assert clock["g"].shape == (width, width)
    first = S.shape[1]-2*length*width
    states = np.arange(width)
    start = states.copy()
    bits = np.array([bin(i).count("1") for i in range(N*N)])
    result = []
    for j in range(2*length):
        offset = first+j*width
        transfer = S[offset+width:offset+2*width, offset:offset+width].tocoo()
        assert transfer.nnz == width and np.all(transfer.data == 1)
        dest = np.empty(width, dtype=int)
        dest[transfer.col] = transfer.row
        assert np.array_equal(np.sort(dest), start)
        states = dest[states]
        assert states[0] == 0 and P[offset+width] == 1
        labels = states[1:]-1
        assert np.array_equal(labels//(N*N), (start[1:]-1)//(N*N))
        # Depth (hence the open gross work) survives on each B path.
        assert np.array_equal(bits[labels % (N*N)], np.tile(bits, old))
        live = P[offset+width+states[1:]].astype(bool).reshape(old, N*N)
        if j < 2*length-1:
            assert np.all(live.sum(axis=1) == N)
            result.append(live)
        else:
            assert live.all() and np.array_equal(states, start)
    return np.array(result)


def compare(before, after, length, old):
    A, B = (contacts(x, length, old) for x in (before, after))
    assert before["middle"] == after["middle"]
    assert (before["g"] != after["g"]).nnz == 0
    assert (before["bare"] != after["bare"]).nnz == 0
    assert (before["R"] != after["R"]).nnz == 0
    lost = (A & ~B).sum(axis=2)
    assert np.array_equal(lost, (B & ~A).sum(axis=2))
    def overlaps(X):
        K = (X[1:] & X[:-1]).sum(axis=2)
        assert np.all(K == K[0])
        return K
    diff = overlaps(B)-overlaps(A)
    assert np.all(abs(diff) <= lost[1:]+lost[:-1])
    saving = before["ones"]-after["ones"]
    assert saving == diff.sum() > 0
    assert saving <= 2*lost.sum()-lost[0].sum()-lost[-1].sum()
    affected, = np.flatnonzero(lost.sum(axis=0))
    assert affected == (11 if old > 1 else 0)
    witness = np.flatnonzero(A[0, affected] & ~B[0, affected])[0]
    print("D", before["size"], "old", old, "slot", affected,
          "n1", before["ones"], after["ones"], "lost", lost[:, affected].tolist(),
          "first rejected pair", divmod(int(witness), 4**length))
    return A[:, affected], B[:, affected]


def clocks():
    one, swap = np.arange(4), np.array([0, 2, 1, 3])
    for length in (2, 3):
        keep = [one]*length
        change = keep[:-1]+[swap]
        before = c.complete_birth(change, 1)
        after = c.complete_birth(keep, 0)
        A, B = compare(before, after, length, 1)
        # An identification chosen separately at each deadline can fake
        # equal graphs despite the different counts of adjacent contacts.
        for i in range(len(A)):
            assert np.array_equal(np.sort(A[i]), np.sort(B[i]))
        if length == 2:
            full = c.complete_birth(change, 1, past=after)
            altered = c.complete_birth(change, 1, past=after,
                                       alternate=(11, keep, 0))
            compare(full, altered, length, 256)
            # Full spectra for two histories crossed with two versions
            # of a common continuation. The heat conjugates to the same
            # neutral operator. Choosing the middle total as the cap
            # makes (expensive, expensive) the only forbidden pair.
            dear_full = c.complete_birth(change, 1, past=before)
            dear_altered = c.complete_birth(change, 1, past=before,
                                            alternate=(11, keep, 0))
            for X in (dear_full, dear_altered):
                assert (X["R"] != full["R"]).nnz == 0
                assert (X["bare"] != full["bare"]).nnz == 0
                assert (X["g"] != full["g"]).nnz == 0
                assert X["middle"] == full["middle"]
            table = ((altered["ones"], full["ones"]),
                     (dear_altered["ones"], dear_full["ones"]))
            assert table == ((101764, 101768), (101768, 101772))
            print("Crossed old choices and new slot 11, n1", table)
            for clock in (full, altered):
                D = after["size"]
                assert (clock["S"][:D, :after["S"].shape[1]] != after["S"]).nnz == 0
                assert (clock["P"][:D, :D] != after["P"]).nnz == 0
                assert (clock["S"][D:D+257, D-257:D] != after["g"]).nnz == 0


def thresholds():
    # Whole-release comparison. Exact bounds in units u. The heat
    # may decrease, even though the prefix dimension increases.
    P, width = 1, 0
    for d, length in ((1, 2), (1, 2), (2, 5), (1, 2), (3, 7)):
        s = 4**d
        N = s**length
        if P > 1:
            assert P*(3*N*N//2-N)-F(2**20, 2*33) > 300*P
        width += P*(2*length-2)*s
        P *= N*N
        assert 31*width <= P
    print("Upper bound on width / (u P), 5 growing prefixes <", F(1, 31))
    # In an extra model with unit-cost repetitions, all thresholds
    # separate different integer n1. The hypotheses matter.
    for cap, dear, cheap in product(range(16), repeat=3):
        if cap < dear or dear <= cheap:
            continue
        first_forbidden = cap-dear+1
        assert cheap+first_forbidden <= cap < dear+first_forbidden
    print("Unit-price test separates all strict integer savings at caps 0..15")


def single(n, k):
    # 24 nonzero terms, both signs. A displacement of exactly 1/M.
    T = n**12
    ell = F(4*n+k, 4*n)
    z = F(n**4, 4)/ell
    return 16*T**3*12*(half_up(z)-half_up(-z))


def emissions(n, markers):
    # Each representative differs from the central reading by at most
    # one old sign. Use both neighbours as centres for all 74 comparisons.
    def changed(sign):
        def sample(X):
            v = family(X, "affine")
            inside = ((X >= -.5) & (X < .5)).all(axis=1)
            v[inside, 66] = sign/n**6
            return v
        return sample
    center = original(n, "affine", markers)
    assert np.all(center[66] == 3/16)
    err = np.zeros(2)
    for sign in (-1, 1):
        resp = original(n, changed(sign), markers)
        delta = abs(resp-center)
        err = np.maximum(err, [delta[np.r_[0:16, 64:74]].max(), delta[16:64].max()])
        # Actual one-step reading at three times, including a nonintegral
        # threshold. The test apparatus is translated with its origin.
        w = {(0,)*4: np.zeros(74, dtype=int)}
        w[(0,)*4][66] = sign
        for k in (-n//2, 0, n//2-1):
            def moved(X):
                return family(X + np.array([k/n, 0., 0., 0.]), "affine")
            assert original(n, moved, markers, w) == sign*single(n, k)
    assert max(err) <= 4/n**4
    # Same displacement on a four-dimensional unit cube. These y's
    # occur only at the bases. Reduction is additive for this joint move.
    count = n**3*sum(single(n, k) for k in range(-n//2, n//2))
    scale = 32*n**2*(2*n**12)**4//n**6
    assert scale == 512*n**44
    saving = F(count, scale)
    assert saving >= F(1, 6)-F(3, 8*n**4) > F(1, 7)
    print(n, *center[66], "%.11f" % float(saving), "%.11f" % float(2*saving),
          "%.5g %.5g" % tuple(err))
    # One new address on a finite repetition of the same mesh. In
    # units u*C the owner's one-bit reading is the spacing of the menu.
    step = single(n, 0)
    assert step == 96*n**40
    for copies in (1, 256, 256**5):
        slots = copies*n**4
        assert F(step, copies*scale) == F(3, 16*slots)
        # There are at least this many NEW addresses since the gain
        # is bounded by (2l-2) s per old address, s <= N and N^2 new pairs.
        assert count >= n**4*step//2
        assert count**2 > 8*(2*count//step+1)
        width = copies*count**2   # conservative lower bound on P_k
        for margin in (0, step//2, step-1):
            top = (width//2)*step+margin
            def number(price):
                j = (top-price)//step
                assert 0 <= j < width
                assert price+j*step <= top < price+(j+1)*step
                return j
            up, mid, low = (number(sign*copies*count) for sign in (1, 0, -1))
            assert abs(F(low-mid, slots)-F(16, 3)*saving) < F(1, slots)
            assert abs(F(3*(low-up), 32*slots)-saving) < F(3, 32*slots)
    print("Extra affordable one-address changes per old changed sign,",
          "exact first-stage ratio %.11f" % float(F(count, step*n**4)))
    return float(saving)


def main():
    clocks()
    thresholds()
    markers = c.literal_retention()
    print("n, central row 66 (both signs), one-step saving, pair separation,"
          " maximum node and link changes over both presentations")
    limit = .75*math.log(9/7)
    last = 1.
    for n in (8, 16, 32, 64):
        error = abs(emissions(n, markers)-limit)
        assert error < last
        last = error
    print("One-step limit %.12f. Denominator Xi/M." % limit)
    print("Conditional price resolution. No physical budget assumed. GR_closed=false.")


if __name__ == "__main__":
    main()
