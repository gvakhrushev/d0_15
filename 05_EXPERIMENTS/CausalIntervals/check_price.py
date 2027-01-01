#!/usr/bin/env python3
"""Join the decimal inputs in the supplied study to the §7 integer replay.

Compare all 74 signed coordinates before any reduction. Work with integers
before the study converts its results to floats. No claim is made about
admission of the probes.
"""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "90_ARCHIVE/d0_closure_2026_12_22"))
sys.path.insert(0, str(ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18"
                       / "followups/2026-12-18"))
from check_interval import homogeneous
import d0_closure_checks as paper
import check_gr_execution as clock

ORIGIN = (0,)*4
# Upper triangular entries of the six generators in the actual clock.
SIGNS = tuple(int(A[i, j]) for A, (i, j) in zip(clock.scene.old.bases, paper.BASIS))
ORDER = (*range(16), *range(64, 74), *range(16, 64))
need = paper.need



def study_rows(kind, n):
    """Inspect the original integer table before its float-only return.

    No change to the archival source, arguments or arithmetic. The profile
    hook only reads the returning stencil frame and is removed on failure too.
    """
    data = {}
    def capture(frame, event, value):
        if event == "return" and frame.f_code is paper.stencil.__code__ and value is not None:
            for name in ("diff", "denom", "price", "norm"):
                data[name] = frame.f_locals[name]
    previous = sys.getprofile()
    try:
        sys.setprofile(capture)
        published, density, _, _ = paper.stencil(kind, n)
    finally:
        sys.setprofile(previous)
    rows = [tuple(Q(v*n*n, data["denom"]) for v in pair) for pair in data["diff"]]
    local = Q(int(data["price"])*n*n, data["norm"])
    need(float(local) == density and all(
        tuple(map(float, pair)) == tuple(reading) for pair, reading in zip(rows, published)),
        "integer table does not match the reported values")
    return rows, local


def last_interior(n, t, row):
    """Return the number of interior marks hit by the unmatched suffix.

    Use units of one copy (common multiplicity cancels). The two signs
    are separate experiments. Rank is zero-based and fixed before the vote.
    """
    length, paths = 16*t, 11*13*(11+13)
    g = 288*paths*length**3*(n//16)**4
    gap = abs(row)*paths*(2*t)**4/n**8  # |Delta K_*|/32 per polarity
    need(gap.denominator == 1 and gap <= length*g, "invalid gap")
    first = length*g - int(gap)
    probe = (length-2)*g + (g-1)
    missed = max(0, length-1 - first//g)
    need((probe >= first) == (missed > 0) == (abs(row) > Q(9, 8*isqrt(n))),
         "exact rank compared to capacity")
    return missed


def receiver():
    # Exhaust the possible counts for a small list. Real addresses are
    # tested from their integer counts in last_interior, never by sampling.
    length, g = 4, 2
    size = length*g
    for a in range(size+1):
        for b in range(size+1):
            keep = min(a, b)
            first = size - abs(a-b)
            def votes(rank):
                return (rank < keep or (rank >= first and a > b),
                        rank < keep or (rank >= first and b > a))
            need(tuple(map(sum, zip(*(votes(i) for i in range(size))))) == (a, b),
                 "full occupancy")
            def report(rank, m, version):
                left, right = votes(rank)
                if rank // g == length-1:
                    return 0  # no non-wrapping increment here
                old = m ^ (1-left)
                return old ^ (1-(left, right)[version])
            probe = (length-1)*g-1
            conflict = report(probe, 0, 1) == report(probe, 1, 0)
            failed = sum(report(i, m, v) != m for i in range(size-g)
                         for m in (0, 1) for v in (0, 1))
            need(failed == 2*max(0, abs(a-b)-g) and conflict == (failed > 0),
                 "first reading")
    # Move a single discrepancy away from the named probe. The new order
    # keeps both counts. Without the declared schedule the implication fails.
    x = [0]*(size-g-1) + [1]*(g+1)
    x[0], x[probe] = x[probe], x[0]
    need(sum(x) > g and x[probe] == 0, "free permutation control")


def issued_base(kind, n):
    node, edge = paper.prepared(kind, n)

    @lru_cache(None)
    def read(x):
        # The original coordinate scale has doubled to include edge midpoints.
        odd = [i for i, v in enumerate(x) if v % 2]
        pos = tuple(v // 2 for v in x)
        if not odd:
            values = node(pos)
            return values[:16] + (0,)*48 + values[16:]
        need(len(odd) == 1, "not an edge midpoint")
        r = odd[0]
        row = [0]*74
        for a in (0, 1):
            k = 16 + 24*a + 6*r
            row[k:k+6] = [s*v for s, v in zip(SIGNS, edge(pos, r, a))]
        return tuple(row)
    return read


def signed(markers, base, n, t, orient_rotations=True):
    raw = clock.issued_differences(n, base, markers, widths=(n**6, t))
    scale = Q(n**8, 32*(2*t)**4)
    for j in ORDER:
        if orient_rotations and 16 <= j < 64 and SIGNS[(j-16) % 6] < 0:
            # Reversing a basis vector exchanges the two sides and changes the sign.
            yield tuple(s*int(x)*scale for s, x in zip((-1, 1), reversed(raw[j])))
        else:
            yield tuple(s*int(x)*scale for s, x in zip((-1, 1), raw[j]))


def cut(markers, base, n, t, powers, degree):
    # Use the same issued centre for the two endpoints. Only the new data
    # are rounded, without first aligning the old numerators to n(n+1).
    old = base(ORIGIN)
    m = Q(n+1, n)
    def end(factor):
        values = [v*factor**d for v, d in zip(old, powers)]
        delta = tuple((v + Q(1, 2)) // 1 - w for v, w in zip(values, old))
        need(all(abs(i+j) < 8*n**6 for i, j in zip(old, delta)), "window")
        return int(clock.issued_differences(n, base, markers, {ORIGIN: delta},
                                            widths=(n**6, t)))
    return Q((end(m) - end(1/m))*n*n, 32*(2*t)**4) / (m**degree - m**(-degree))



def compare_limits(data, n, rows, initial, local, current):
    """Pair balance B and three independent changes of the grid data.

    All four profiles have identity frame at the origin. No fitted factor.
    Deliberately leave the triple count and both individual scalar rows out
    of the predicted errors. Compare to those measurements afterwards.
    """
    B = data["balance"]
    time = sum(rows[0])/2
    lam = (-B - 3*time)/10
    s00 = (B - 7*time)/10
    waves = [(-2*local-4*lam+sign*current)/6 for sign in (1, -1)]
    scalar = [sum(rows[j])*v/(6*n**6) for j, v in enumerate(initial[64:66], start=16)]
    errors = [lam-data["lambda"], s00-data["S_uu"], time+data["E_uu"]]
    for a, b, c in zip(waves, data["wave"], scalar):
        errors.extend((a-b, a-c))
    error = max(abs(x) for x in errors)
    need(error*n**2 < 200, ("crossed identities", n, error))
    return error


def main():
    paper.mp.dps = 70
    need(SIGNS == (1, 1, 1, -1, -1, -1), "generator convention changed")
    markers = clock.literal_retention()
    receiver()
    samples = homogeneous(report=False)
    agreement = 0
    scale = [1]*16 + [0]*48 + [-1]*10
    relative = [0]*64 + [1, -1] + [0]*8
    for kind in ("extra", "line", "circle", "transverse", "radiation"):
        previous = None
        for n in (8, 16, 32, 64, 128, 256):
            base, t = issued_base(kind, n), n**12
            rows = list(signed(markers, base, n, t))
            published, density = study_rows(kind, n)
            need(len(published) == len(rows) == 74, "coordinates")
            for j, pair in enumerate(rows):
                need(pair == published[j], (kind, n, j))
                agreement += 2
            if kind == "extra" and n in (64, 128):
                # Separate regime (Sk43g). One pending receipt, fixed 256 starts.
                bound = Q(147456*256, n**4)
                need(all((abs(x) <= bound) == (n == 64) for j in (0, 16) for x in rows[j]),
                     "one pending receipt")
            if n == 16 and kind == "transverse":
                wrong = list(signed(markers, base, n, t, orient_rotations=False))
                need(any(rows[i] != wrong[i] for i in range(26, 74)), "swapped sign control")
            if n not in (16, 64, 256):
                continue
            local = cut(markers, base, n, t, scale, 2)
            current = cut(markers, base, n, t, relative, 1)
            a, b = base(ORIGIN)[64:66]
            reference = (a*sum(rows[16])-b*sum(rows[17]))/(2*n**6)
            need(abs(local-density)*n**3 < 100, "unaligned scale test")
            need(abs(current-reference)*n**3 < 100, "unaligned current test")

            if (kind, n) in samples:
                err = compare_limits(samples[kind,n], n, rows, base(ORIGIN), local, current)
                need(previous is None or 10*err <= previous, "two independent implementations")
                previous = err
                if n == 256:
                    print(kind, "crossed calibration error:", f"{float(err):.6g}")

            # Use the later resolution and the (Sk43ch) window, without taking
            # the older one-pending-receipt tolerance from the source study.
            if kind == "extra":
                t *= isqrt(n)
                fine = list(signed(markers, base, n, t))
                cap = Q(73728*(n//16)**4*n**8, t)
                failing = {j for j, row in enumerate(fine) if any(abs(v)>cap for v in row)}
                need(failing == {0, 5, 10, 15, 16, 17}, ("failed coordinates", n, failing))
                for j in failing:
                    target = -Q(15, 8) if j >= 16 else -Q(15, 16)
                    need(all(abs(v-target) < Q(1,n*n) and abs(v)>cap for v in fine[j]),
                         "both signs on the extra branch")
                missed = [tuple(last_interior(n, t, x) for x in row) for row in fine]
                need(all((s > 0) == (j in failing) for j, pair in enumerate(missed) for s in pair),
                     "fixed mark and both presentations")
                print("interior marks hit on e00, ell0:", missed[0], missed[16])
                need(current == 0 and abs(local) < Q(1, n*n), "short conditions")
                print("extra n, tolerance, W_e00, W_ell0:", n, cap,
                      *(f"{float(v):.10g}" for row in (fine[0], fine[16]) for v in row))
    need(agreement == 4440, "incomplete coverage")
    print(agreement, "exact one-sided densities match. The time and scalar rows reject C=15/16.")


if __name__ == "__main__":
    main()
