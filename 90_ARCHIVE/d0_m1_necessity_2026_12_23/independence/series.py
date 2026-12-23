"""Exact old-name group tests on the existing GR clock.

The finite products below are counts of legible input lists. They are not
probabilities conditional on the success of an experiment. No clock edges
are added. We keep sign reversal and response magnitude separate.
"""
from collections import defaultdict
import contextlib
from fractions import Fraction as Q
import io
from itertools import product
import json
from math import prod

from check_access import clock, issued_base, need, paper


def placements(n=5):
    """All two images, earlier writes and nonempty groups up to size n."""
    full = (1 << n)-1
    best, known = defaultdict(int), defaultdict(int)
    samples = 0
    groups = [(z, z.bit_count()) for z in range(1, full+1)]
    for u, v, w in product(range(full+1), repeat=3):
        # The zero and one output spins have opposite signs.
        # Unknown version. Both spins are visible to the auditor.
        plus = ~(u ^ w) & ~(v ^ w) & full
        minus = (u ^ w) & (v ^ w)
        need(plus | minus == full ^ (u ^ v), "blind iff the versions disagree")
        a, b = u.bit_count(), v.bit_count()
        samples += len(groups)
        # Same images, one rule chosen before the offered group.
        options = defaultdict(list)
        for z, size in groups:
            pos, neg = (z & plus).bit_count(), (z & minus).bit_count()
            options[size].append((abs(pos-neg), pos+neg))
        for size, scores in options.items():
            key = a, b, size
            best[key] = max(best[key], min(x for x, _ in scores))
            known[key] = max(known[key], min(y for _, y in scores))
    for key in best:
        a, b, size = key
        need(best[key] == known[key] == max(0, size-abs(a-b)), "maximum guaranteed gain")
    return samples


def endpoints(n=5):
    """Entire observation fibres for all 2**(3*n) labelled words."""
    all_bits = (1 << n)-1
    hidden = 0b10101 & all_bits
    both = defaultdict(set)
    visible = {}
    legible = set()
    names = range(all_bits+1)
    # At levels in hidden, the second of two offered ranks is blind.
    for rank, version, old in product(names, repeat=3):
        read = old ^ (version & rank & hidden) ^ (rank >> 1)
        end = old.bit_count() % 2
        both[rank, read].add(end)
        visible[rank, read, version] = end
    for (rank, _), facts in both.items():
        need(len(facts) == 1+(rank & hidden != 0), "whole fibre obstruction")
        if len(facts) == 1:
            legible.add(rank)
    need(len(visible) == 1 << (3*n), "restoring the version restores injectivity")
    share = Q(len(legible), 1 << n)
    predicted = prod(Q(1, 2) if hidden >> i & 1 else Q(1) for i in range(n))
    need(share == predicted, "exact product on signed words")
    # Relabel the internal pair at each common end.
    for bits in names:
        orbit = {bits ^ j ^ (j << 1) for j in range(1 << (n-1))}
        need(orbit == {x for x in names if (bits ^ x).bit_count() % 2 == 0}, "two orbits")
    # One reused hidden version can cancel in an even block.
    need(all(((u ^ s) ^ (v ^ s)) == (u ^ v)
             for u, v, s in product((0, 1), repeat=3)), "correlated alternative")
    return {"records": len(visible), "legible": str(share)}


def widths(raw, n, k):
    T = n**12
    L = 16*T
    N = (n//8)**4
    D = 11*13*(11+13)
    g = 288*D*L**3*N
    tau = Q(73728*N*n**8, T)
    need(tau == 18 and k*k < L, "fixed resolution")
    values, gaps = [], []
    need(len(raw) == 74 and all(len(row) == 2 for row in raw), "all rows")
    for pair in raw:
        for sign, dy in zip((-1, 1), pair):
            x = Q(sign*int(dy)*n**8, 32*(2*T)**4)
            dk = abs(int(dy))*D
            H, remainder = divmod(dk, 32)
            need(remainder == 0 and H <= L*g and abs(x) == tau*H/g,
                 "exact cardinality on one polarity")
            values.append(x)
            gaps.append(H)
    sizes = (1, k, k*k, L)
    worst = []
    for multiple in sizes:
        # k and k² are possible prefix lengths of the unaltered table.
        b = g*multiple
        lost = max(Q(min(b, H), b) for H in gaps)
        need(lost == min(1, max(map(abs, values))/(18*multiple)), "group size")
        worst.append(lost)
    return values, worst


def profiles():
    paper.mp.dps = 183
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    reports = []
    for profile in ("extra", "line", "transverse", "radiation", "circle"):
        survives = [Q(1)]*4
        for k in range(3, 13):
            n = 4**k
            center = issued_base(profile, n)
            raw = clock.issued_differences(n, center, marker, widths=(n**6, n**12))
            x, risk = widths(raw, n, k)
            peak = max(map(abs, x))
            need(peak < 18, "all the original count bounds at this centre")
            if profile == "extra":
                need(all(abs(x[2*i+side] - target) < Q(1, n*n)
                         for i, target in [(0, -Q(15, 16)), (64, -Q(15, 8)), (65, -Q(15, 8))]
                         for side in (0, 1)), "both signs of the constant obstruction")
                need(abs(risk[0] - Q(5, 48)) < Q(1, n*n), "persistent loss")
                need(risk[1] == risk[0]/k and risk[2] == risk[0]/(k*k), "critical series")
            if profile in ("transverse", "line"):
                need(peak < Q(1, n), "solution test")
            survives = [v*(1-d) for v, d in zip(survives, risk)]
            if k in (3, 6, 12):
                reports.append({"profile": profile, "k": k, "n": n,
                    "peak": f"{float(peak):.11g}",
                    "loss": [f"{float(d):.11g}" for d in risk],
                    "legible": [f"{float(v):.11g}" for v in survives],
                    "lost_full": f"{float(1-survives[-1]):.11g}"})
        if profile == "extra":
            need(0 < survives[0] < Q(1, 2) < survives[1] < survives[2] < survives[3] < 1,
                 "the whole group can mask the same physical defect")
        if profile in ("transverse", "line"):
            need(survives[0] > Q(999, 1000), "preserved distinction through ten issues")
    return reports


def run():
    return {"image_tests": placements(), "blocks": endpoints(),
            "width_divided_by_g": ["1", "k", "k^2", "L"], "centres": profiles()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
