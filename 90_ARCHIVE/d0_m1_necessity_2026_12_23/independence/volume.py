"""Complete registers, existing finite stencils and hostile substitutions.

A tag names a repeat and is fixed before the input. It can neither
duplicate a physical payment nor reveal a choice of the hidden version.
"""
from collections import defaultdict
import contextlib
from fractions import Fraction as Q
from itertools import combinations, product
import io
import json

from check_access import clock, issued_base, need, paper
from tail import cutoff
from flags import window


def exhaustive():
    # The assignments of both versions may
    # be adversarial. Simulate all words and all independently chosen versions.
    slots, old = 5, 3
    size = {"codes": 0, "fibres": 0}
    for dead in product((0, 1), repeat=slots):
        for b in (1, 2, 3):
            survives = True
            for code in combinations(range(b*slots), old):
                # Relabelling old inputs conjugates the fibres. All images,
                # including repeats with different tags, must be kept.
                rank = [i//b for i in code]
                masks = [dead[i] << j for j, i in enumerate(rank)]
                versions = {sum(mask for j, mask in enumerate(masks) if z >> j & 1)
                            for z in range(1 << old)}
                fibres = {out: {out ^ m for m in versions} for out in range(1 << old)}
                count = len({frozenset(v) for v in fibres.values()})
                live = sum(not dead[i] for i in rank)
                need(count == 2**live, "all verifiable classes, independent choices")
                survives &= count > 1
                size["codes"] += 1
                size["fibres"] += len(fibres)
            need(survives == (b*sum(dead) < old), "strict tag cutoff")

    # The table is fixed before the audit. Include arbitrary reversals of B.
    # For all two-group count specifications the lower bound is sharp.
    best = defaultdict(lambda: old)
    for first, second in product(range(32), repeat=2):
        card = lambda a: (bin(a & 3).count("1"), bin(a >> 2).count("1"))
        diff = [abs(i-j) for i, j in zip(card(first), card(second))]
        total = sum(diff)
        hidden = [((first ^ second) >> i) & 1 for i in range(slots)]
        hit = max(sum(hidden[i] for i in z) for z in combinations(range(slots), old))
        need(hit >= min(old, total), "no cancellation by opposite discrepancies")
        key = card(first), card(second)
        best[key] = min(hit, best[key])
    for (a, b), val in best.items():
        need(val == min(old, sum(abs(i-j) for i, j in zip(a, b))), "simultaneous minimum")
    size["group_pairs"] = len(best)
    # One tied version across all ranks conserves a nonconstant parity.
    need(all((a ^ s) ^ (c ^ s) == a ^ c for a, c, s in product(range(2), repeat=3)),
         "shared version")
    # A tag carrying the physical s restores the entire input, even on blind ranks.
    need(all((a ^ s) ^ s == a for a, s in product(range(2), repeat=2)), "side channel")
    # A fixed table can protect one selected test, hiding the whole discrepancy elsewhere.
    groups = list(combinations(range(6), 2))
    d = {3, 5}
    need(not (set(groups[0]) & d) and any(set(z) == d for z in groups), "selection")
    return size


def count_window(profile, n, marker, base):
    # All time slices of a four-dimensional interior with its collar.
    # The inputs in d0_closure_checks.data for these profiles depend only
    # on time. Reuse the same stencil for spacelike translates exactly.
    need(profile in ("extra", "line") and n % 16 == 0, "homogeneous in three axes")
    edge, T, D = n//8, n**12, 11*13*(11+13)
    cells = edge**4
    L = 16*T
    g = 288*D*L**3*cells
    S = 148*cells*g
    unit = 32*(2*T)**4
    count, numerator, dual, peak = 0, 0, 0, 0
    for t in range(-edge//2, edge//2):
        def read(x):
            return base((x[0]+2*t, *x[1:]))

        raw = clock.issued_differences(n, read, marker, widths=(n**6, T))
        need(len(raw) == 74 and all(len(z) == 2 for z in raw), "full source")
        for row in raw:
            amounts = [abs(int(d)) for d in row]
            peak = max(peak, *amounts)
            # Max norm over indicators, l¹ within each signed pair.
            dual += max(amounts)*edge**3
            for a in amounts:
                H, rem = divmod(a*D, 32)
                need(rem == 0 and H <= g*L and a*n**8*g == 18*H*unit, "signed column")
                count += H*edge**3
                numerator += a*edge**3

    load = Q(count, S)
    mass = Q(numerator*n**4, unit)
    norm = Q(dual*n**4, unit)
    high = Q(peak*n**8, unit)
    need(mass == Q(148*18, 4096)*load and mass/2 <= norm <= mass, "exact paid norm")
    need(0 < high < 18, "passes the old constant-capacity test on this entire window")
    tag = (S + count - 1)//count
    need(count*(tag-1) < S <= count*tag, "smallest erasing alphabet")
    need(tag*count < S*L, "larger whole-table denominator misses the same loss")
    return tag, load, norm, high, S, count


def totals(profile, n, marker):
    tag, load, norm, high, S, count = count_window(profile, n, marker, issued_base(profile, n))
    first, depth = cutoff(S, count)
    need(first == depth and S % (1 << first) == 0, "exact early blocks")
    need(128*count < S <= 256*count if profile == 'extra' else first > 16,
         "seventh and eighth global old inputs")
    return (tag, load, norm, high, first, depth)


def run():
    out = exhaustive()
    # Continuum estimate independent of these samples. Integrate about t=1.
    dd = Q(15, 16)*(Q(3, 16)+Q(9, 4)+Q(3, 4))*Q(16, 15)**3
    error = dd*Q(1, 16)**2/6
    need(dd < 4 and 177*(Q(15, 2)+error) < 1332 < 178*(Q(15, 2)-error),
         "strict analytical tag separation")
    out["extra_limit_cutoff"] = 178
    paper.mp.dps = 110
    with contextlib.redirect_stdout(io.StringIO()):
        marker = clock.literal_retention()
    out["cut"] = {}
    for profile in ("extra", "line"):
        data = {n: totals(profile, n, marker) for n in (16, 64, 256)}
        out["cut"][profile] = {n: [r[0]] + [f"{float(z):.10g}" for z in r[1:4]]
                               for n, r in data.items()}
        out[profile + "_first_bit_and_depth"] = {n: row[4:] for n, row in data.items()}
        out[profile + "_endpoint"] = {n: window(r[1], r[3]) for n, r in data.items()}
        if profile == "extra":
            # For the local test the old register of one signed question
            # comprises g rows. Three fixed bits suffice for survival,
            # four admit an erasure. A truth table remains decodable.
            need(all(8*z[3] < 18 <= 16*z[3] and z[3] < 9 for z in data.values()),
                 "three and four old bits, long reading control")
            need([z[0] for z in data.values()] == [179, 178, 178]
                 and all(z[2] > Q(1, 1024) for z in data.values()),
                 "one fixed finite register kills the non-solution")
        else:
            need(data[16][0] < data[64][0] < data[256][0]
                 and data[16][2] > data[64][2] > data[256][2],
                 "price norm and finite alphabet comparison")
    return out


if __name__ == "__main__":
    print(json.dumps(run()))
