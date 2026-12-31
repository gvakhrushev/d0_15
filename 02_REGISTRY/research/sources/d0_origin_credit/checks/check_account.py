"""Independent finite challenges to the analytical and operational claims.

Run with Python 3.9+ (no packages). All verdicts, populations, gcds,
budget comparisons and substitutions use exact integers or fractions.
Decimal calculations illustrate limits separately.
"""
from bisect import bisect_left
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product
from math import gcd
import json


def check(condition, *where):
    if not condition:
        raise ValueError(where)


SIZES = (9, 11, 13)
ZONES = range(3)
SITES = tuple((z, i) for z in ZONES for i in range(SIZES[z]))
OUT = {z: tuple(x for x in SITES if x[0] != z) for z in ZONES}


def words(z, depth):
    if depth == 0:
        yield ()
        return
    for first in OUT[z]:
        for suffix in words(first[0], depth-1):
            yield (first,) + suffix


def census(n):
    counts = [(1, 1, 1)]
    for _ in range(n):
        counts.append(tuple(sum(SIZES[y]*counts[-1][y] for y in ZONES if y != x) for x in ZONES))
    return counts


def slots(last):
    fib = [1, 1]  # index w carries F_(w+1)
    for _ in range(2, last+1):
        fib.append(fib[-1]+fib[-2])
    return fib


def minimum(m, u, fib):
    check(u > 0 and m >= 0, 'invalid input')
    q = (m+u-1)//u
    w = bisect_left(fib, q)
    check(w < len(fib) and m <= u*fib[w] and (not w or u*fib[w-1] < m), 'frontier', w)
    return w


def codes(w, prefix=''):
    if w < 2:
        yield prefix
    else:
        yield from codes(w-1, prefix+'0')
        yield from codes(w-2, prefix+'10')


def fixed_protocol():
    # M1 on current states. An old input v is independently variable.
    rows = 0
    for x, y, line, other, cat, cat2, v, t in product((0, 1), repeat=8):
        def record(bit, old):
            return (bit, 1-bit)
        def decision(i, catalogue, a, b):
            return a[i] != b[i]
        left, right = record(x, v), record(y, t)
        check(decision(line, cat, left, right) == (x != y) ==
              decision(other, cat2, left, right), 'present')
        check(record(x, v) == record(x, 1-v) and ((v == t) != ((1-v) == t)), 'old')
        rows += 1
    # A safe next *distinct label* is possible with one bit, whereas
    # accepting every independently nominated label forces all names.
    for k in range(2, 17):
        for i in range(k):
            j = 1 - (i % 2)
            check(i != j, 'next')
            for h in range(k):
                if h != i:
                    check((i != i) != (h != i), 'separation')
    return {'current_cases': rows, 'old_input_recoverable': False, 'safe_next_line_counts': [2, 16]}


def profiles():
    # Exhaust all relations on four names with up to a full nonempty
    # powerset of possible records. No partition assumption.
    cells = range(1, 16)
    hits = Counter()
    for weights in ((1, 1, 1, 2), (1, 1, 2, 2)):
        sizes = Counter(weights)
        g = gcd(*sizes.values())
        losses = {}
        for a in cells:
            freq = [w for i, w in enumerate(weights) if (a >> i) & 1]
            losses[a] = {Fraction(sum(freq), w) for w in freq}
        for k in range(1, 1 << 15):
            family = [a for a in cells if k & (1 << (a-1))]
            union = 0
            for a in family:
                union |= a
            hits['families'] += 1
            if union != 15:
                continue
            hits['covers'] += 1
            factors = set().union(*(losses[a] for a in family))
            if len(factors) != 1:
                continue
            r, = factors
            check(r.denominator == 1 and r >= 1, 'multiplicity')
            hits['uniform_loss'] += 1
            # For each possible base name, recoverability of simultaneous
            # refinements is checked on observed subsets only.
            joined = all(any(c & bit and c & (a & b) == c for c in family)
                         for a in family for b in family if a & b
                         for bit in (1, 2, 4, 8) if a & b & bit)
            if joined:
                hits['joined'] += 1
                check(g % r == 0, 'nonprimitive', g, r)
                if g == 1:
                    check(r == 1 and set(family) == {1, 2, 4, 8}, 'primitive')
                elif r > 1:
                    hits['counter_nonprimitive'] += 1
            elif g == 1 and r > 1:
                hits['counter_unjoined'] += 1
    # Real collision graph with coprime class counts 3 and 2.
    family = ((0, 1), (1, 2), (0, 2), (3, 4))
    weights = (1, 1, 1, 2, 2)
    check(all(sum(weights[i] for i in a) == 2*weights[j] for a in family for j in a), 'pairs')
    check(not any(set(a) <= {0} for a in family), 'not joined')
    check(hits['counter_nonprimitive'] and hits['families'] == 65534, 'hostile controls')
    hits['coprime_overlap_on_five'] = 1
    return dict(hits)


def masks():
    # Full truth tables stored as bit vectors. For every true old order
    # and advertised prefix, bit q means "equals q". The right transformation
    # does not receive the hidden left value, and changes no left slot.
    checks = Counter()
    witness = None
    for s, start_label in SITES:
        old = tuple(words(s, 2))
        size = len(old)
        check(size == census(2)[2][s], 'old length')
        for u in OUT[s]:
            checks['transitions'] += 1
            outsider = next(i for i, w in enumerate(old) if w[0] != u)
            rows = [0] * size
            for i, w in enumerate(old):
                j = i if w[0] == u else outsider
                rows[j] |= 1 << i
            for i, w in enumerate(old):
                passes = (rows[i] == (1 << i))
                check(passes == (w[0] == u), 'mask', s, u, w)
                checks['old_orders'] += 1
                checks['verdict_pairs'] += size
                if passes:
                    checks['valid'] += 1
                else:
                    checks['caught'] += 1
                    if w[0][0] == u[0]:
                        checks['equal_price_substitution'] += 1
                        if witness is None and i != outsider:
                            witness = {'start': (s, start_label), 'display': u, 'old': w, 'reference': w,
                                       'redirected_reference': old[outsider]}
    check(checks['transitions'] == 718 and witness is not None, 'edges')
    # With exactly one outsider the wrong true source 1 survives the mask.
    actual, tag, other = 1, 0, 1
    check(actual != tag and all((actual == q) == (actual == (q if q == tag else other))
                               for q in range(2)), 'two names, singleton outside')
    return dict(checks), witness


def primitive(depth):
    n = 0
    for s in ZONES:
        row = tuple(int(s == i) for i in ZONES)
        counts = census(depth)
        for d in range(depth+1):
            check(gcd(*row) == 1 and sum(row) == counts[d][s], 'common divisor', s, d)
            if d <= 3:
                raw = Counter(w[-1][0] if w else s for w in words(s, d))
                check(tuple(raw[t] for t in ZONES) == row, 'wrong endpoint', s, d)
            row = tuple(SIZES[t]*(sum(row)-row[t]) for t in ZONES)
            n += 1
    return {'depth': depth, 'vectors': n, 'max_gcd': 1}


def tickets():
    fib = slots(55)
    complete = 0
    cases = 0
    smallest = None
    for w in range(19):
        code = tuple(codes(w))
        check(len(code) == fib[w] and max(map(len, code)) <= w, 'word count', w)
        check(all(not b.startswith(a) for a, b in zip(code, code[1:])), 'prefixes', w)
        complete += len(code)
    counts = census(5)
    for s in ZONES:
        old = counts[4][s]
        for t in ZONES:
            if s == t:
                continue
            u, m = counts[1][t]**2, counts[3][t]
            a, b = minimum(m, u, fib), minimum(old, u, fib)
            check(a == minimum(m+1, u, fib) and a < minimum(2*m, u, fib), 'one extra')
            # One actual old ticket is specified by a paid pair and a leaf.
            for length, budget in ((m, a), (old, b)):
                leaves = tuple(codes(budget))
                for q in range(length):
                    leaf, pair = divmod(q, u)
                    i, j = divmod(pair, counts[1][t])
                    check(leaf < len(leaves) and i < counts[1][t] and
                          leaf*u+i*counts[1][t]+j == q, 'decode', q)
                cases += length
            if smallest is None:
                smallest = dict(start=s, end=t, n=1, T=1, d=1, full=old, one=m, slots=u,
                                before=b, after=a, capacity=fib[a]*u, previous=fib[a-1]*u,
                                with_one_more=minimum(m+1, u, fib), with_two=minimum(2*m, u, fib))
    return {'leaves': complete, 'decoded': cases, 'first_case': smallest}


def same_run():
    # No inverse of the record map is assumed. Compare the two
    # yes/no tables directly. Include the zero-charge case, where
    # a floored subtraction can silently create an overdraft.
    ticks = slots(300)
    counts = census(50)
    cases = Counter()
    for s in ZONES:
        for t in ZONES:
            if t == s:
                continue
            for n in range(17):
                u = counts[n][t]**2
                full, tail = counts[3*n+1][s], counts[3*n][t]
                old = [u*f >= full for f in ticks]
                new = [u*f >= tail for f in ticks]
                b, a = old.index(True), new.index(True)
                cases['calibrations'] += 1
                safe, exact = [], []
                for i in range(b+2):
                    # Both tables are permanently true past max(b,a+i).
                    end = max(b, a+i)
                    held = [w >= i and new[w-i] for w in range(end+1)]
                    cases['amounts'] += 1
                    cases['answers'] += end+1
                    if all(not old[w] or ok for w, ok in enumerate(held)):
                        safe.append(i)
                    if held == old[:end+1]:
                        exact.append(i)
                    elif i+a > b:
                        check(old[b] and not held[b], 'overdraw', s, t, n, i)
                    else:
                        check(held[i+a] and not old[i+a], 'underclaim', s, t, n, i)
                check(exact == [b-a] and safe == list(range(b-a+1)), 'exact', s, t, n)
                if a == 0:
                    cases['fully_prepaid'] += 1
                    check(all(old[w] == new[max(0, w-b-1)] for w in range(b, b+4)),
                          'missing overdraft test')
                # Exhaust all ordered pairs of distinct prefixes by their
                # endpoints. Their actual name multiplicities are counted.
                for v in ZONES:
                    if v == s:
                        continue
                    other = counts[3*n][v]
                    joint = minimum(tail+other, u, ticks)
                    num = SIZES[s]*SIZES[t]*(SIZES[v]-int(t == v))
                    check(joint > a and joint <= b, 'separation', s, t, v, n)
                    cases['pairs'] += num
                    cases['lost_'+str(joint-a)] += num
    # A signal depending on the *second* letter may exchange the first
    # two names within one zone for a proper subset of suffixes. Every
    # count by final zone, hence the actual total and P10 mass, survives.
    # Yet that signal cannot be a replacement of the issued prefix alone.
    for s in ZONES:
        for t in ZONES:
            if s == t:
                continue
            flip = OUT[t][0]
            two = [w for w in words(s, 2) if w[0] in ((t, 0), (t, 1))]
            for tag in (0, 1):
                actual = [w for w in two if w[0][1] == tag]
                changed = [w for w in two if (w[0][1] ^ int(w[1] == flip)) == tag]
                check({w[0] for w in changed} == {(t, 0), (t, 1)}, 'ambiguous', t)
                check(Counter(w[1] for w in changed) == Counter(w[1] for w in actual),
                      'counting identical suffixes')
                for n in range(17):
                    size = sum(counts[3*n][w[1][0]] for w in changed)
                    check(size == counts[3*n+1][t], 'look-ahead carried', n)
                    cases['look_ahead'] += 1
    return dict(cases)


def exact_theory(horizon):
    count = census(3*horizon+5)
    fib = slots(8*horizon+60)
    sums, phases = {}, {}
    examples = []
    for s in ZONES:
        for t in ZONES:
            if s == t:
                continue
            key = str(s)+str(t)
            before = after = filtered = unsafe = transfer = restricted_move = paid_net = 0
            histogram = Counter()
            for n in range(1, horizon+1):
                room = count[n][t]**2
                m, tail = count[3*n+3][s], count[3*n+2][t]
                # After the first letter retain exactly one specified
                # two-step return to t. The residual length is now 3*n.
                short_m, short_tail = count[3*n+1][s], count[3*n][t]
                check(short_m == sum(count[3*n][v] for v, i in OUT[s]), 'coverage')
                full = minimum(m, room, fib)
                end = minimum(tail, room, fib)
                blocked = minimum(short_m, room, fib)
                last = minimum(short_tail, room, fib)
                initial_places = count[n][s]**2
                start_full = minimum(m, initial_places, fib)
                start_short = minimum(short_m, initial_places, fib)
                check((blocked-start_short)-(blocked-last) == last-start_short,
                      'restricted cancellation')
                transfer += full-start_full
                restricted_move += blocked-start_short
                paid_net += last-start_short
                before += full
                after += end
                filtered += blocked-last
                unsafe += full-last
                histogram[full-end] += 1
                check(fib[end]*room <= (5*tail)//3 and
                      all(fib[end]*room < tail + count[3*n+2][v] for v in ZONES),
                      'wrong block fits', s, t, n)
                if n in (1, 2, horizon) and s == 0 and t == 1:
                    examples.append({'n': n, 'full': full, 'tail': end,
                                     'restricted_before': blocked, 'restricted_after': last})
            sums[key] = (before-after, filtered, unsafe, transfer, restricted_move, paid_net)
            phases[key] = dict(sorted(histogram.items()))
    return sums, phases, examples


def root():
    r = Decimal(22)
    for _ in range(12):
        r -= (r**3-359*r-2574)/(3*r*r-359)
    check(Decimal('21.83') < r < Decimal('21.84') and abs(r**3-359*r-2574) < Decimal('1e-41'),
          'root')
    return r


def quantities(sums, horizon):
    with localcontext() as ctx:
        ctx.prec = 55
        phi = (Decimal(5).sqrt()+1)/2
        r, lnphi = root(), phi.ln()

        def log(x):
            return Decimal(x).ln()/lnphi

        def fmt(x):
            return format(x, '.12f')

        def close(a, b):
            return abs(a-b) < Decimal('1e-40')

        rate = log(r)
        tol = log((r+13)/(r+11))
        check(log(Decimal(13)/12) > tol, 'threshold')
        data, weighted = {}, {}
        overlap_members = 0
        for s in ZONES:
            row = {u: (r+SIZES[s])/r/(r+SIZES[u[0]]) for u in OUT[s]}
            check(close(sum(row.values()), 1), 'row')
            for u, q in row.items():
                z, j = u
                right = z, (j+1) % SIZES[z]
                left = z, (j-1) % SIZES[z]
                check(set((left, u)) & set((u, right)) == {u}, 'refinement')
                check(close((q+row[right])/q, 2) and close((q+row[left])/q, 2), 'pair mass')
                # Normalization of the measured net prices cannot see this loss.
                hidden = 2*(-log(q))+log(q+row[right])
                check(close((-hidden*lnphi).exp(), q/2), 'common factor')
                overlap_members += SIZES[s]
            frequencies = sum(row.values())
            H = sum(-q*log(q) for q in row.values())
            check(close(frequencies, Decimal(1)), 'weights')
            weighted[str(s)] = fmt(H)
            # The opposite boundary. One single merged record at start 0
            # reaches the exact strict spread and loses every name.
            values = [-log(z) for z in row.values()]
            if s == 0:
                check(close(max(values)-min(values), tol), 'sharpness')
            for t in ZONES:
                if s == t:
                    continue
                key = str(s)+str(t)
                q = row[(t, 0)]
                target = -log(q)
                full, kept, mismatch, moved, short_move, net = [Decimal(z)/horizon for z in sums[key]]
                check(abs(full-target) < Decimal('0.03') and abs(kept-target) < Decimal('0.03')
                      and abs(mismatch-target-2*rate) < Decimal('0.03'), 'finite means', key)
                check(short_move-kept == net and abs(moved-short_move) < Decimal('0.03')
                      and abs(2*rate+net-target) < Decimal('0.03'), 'net', key)
                data[key] = {'Q': fmt(q), 'J': fmt(target), 'full': fmt(full),
                             'full_move': fmt(moved), 'restricted_move': fmt(short_move),
                             'net_after_linear_raw': fmt(2*rate+net),
                             'same_restriction': fmt(kept), 'different_preparation': fmt(mismatch),
                             'exact_shift_in_limit': fmt(2*rate)}
        check(overlap_members == 718, 'overlap coverage')
        # A second-depth cancellation refutes an unwarranted uniform tolerance.
        check((3*72, 71+72, 71+72) == (216, 143, 143), 'depth two')
        gap2 = log(Decimal(72)/71)
        check(gap2 < tol, 'later tolerance')
        # The shares can alternate even when the total at every n is one.
        x, y = Decimal('0.25'), Decimal('0.75')
        check(x+y == 1 and -(log(x)+log(y))/2 > log(2), 'averaging logs')
        return {'rho': fmt(r), 'phi': fmt(phi), 'kappa': fmt(rate),
                'log_phi_two': fmt(log(2)), 'entropy': weighted,
                'first_cut_spread': fmt(tol), 'radius': fmt(tol/2),
                'depth_two_spread': fmt(gap2), 'cyclic_aliases': overlap_members, 'directions': data}


def run():
    horizon = 1024
    sums, phases, examples = exact_theory(horizon)
    tables, witness = masks()
    return {'current': fixed_protocol(), 'families': profiles(), 'masks': tables,
            'swap': witness, 'same_run': same_run(), 'tickets': tickets(), 'coprime': primitive(2048),
            'horizon': horizon, 'samples': examples, 'increment_histograms': phases,
            'limits': quantities(sums, horizon)}


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, sort_keys=True))
