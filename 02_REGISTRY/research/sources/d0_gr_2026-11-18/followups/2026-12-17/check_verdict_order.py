"""Verdict order: exact Z[p] tests, with p+p^2=1. No float comparisons.
Uses the actual LC/LB pointer words of the retained-batch regression.
Run python3 -B -W error check_verdict_order.py.
"""
from collections import defaultdict
from itertools import product
from check_retained_batch import (Z, p, one, zero, old, block, tail, need, dec)

H = Z(2**20)
C, B, F = 0, 1, 2


def physical_rates():
    """Real input grades of the paid forward circuit. Orthogonal old Spin
    pairs do not mix. No measurement of the hidden tail after outcome 0."""
    q = []
    for flip in (False, True):
        rates = []
        for spin in (0, 1):
            out = old.run((0, spin), block(flip)[:-len(tail)])
            mass = [zero, zero]
            for (x, s), (a, b) in out.items():
                need(s == spin and a*b == zero and old.label(x) in (0, 1),
                     "real address, exact parity, absent 11")
                mass[old.label(x)] += a*a+p*b*b
            need(sum(mass, zero) == one, "unit probability")
            rates.append(mass[1])
        need(rates[0] == rates[1], "old Spin untouched")
        q.append(rates[0])
    need(p*p < q[0] < q[1] and Z(2)*q[1] < one, "both appointments in collar")

    # The reference is rotated on the native source port independently,
    # with one equal-time Z/I KI11 switch on each side of the middle G.
    e, w = old.E, old.W
    x = []
    for mark in (old.ZE, [('CX', (e, w))]*2):
        gates = [('born', e), ('born', w)] + mark + [('G', e)] + mark + [('G', e)]
        for spin in (0, 1):
            mass = [zero, zero]
            for (r, s), (a, b) in old.run((0, spin), gates).items():
                need(spin == s and a*b == zero, "reference preserves Spin")
                mass[int(bool(r & e))] += a*a + p*b*b
            need(sum(mass, zero) == one, "reference complete")
            if not spin:
                x.append(mass[1])
            need(x[-1] == mass[1], "same reference")
    need(x == [p*p, Z(41)-Z(65)*p] and x[0] < x[1] < one < sum(x, zero),
         "two actual reference settings")
    print("q", *(dec(y) for y in q))
    print("x", *(dec(y) for y in x))
    return q, x


def layouts():
    # b and c reside on two separate lanes. Each gets one recipient and one
    # private copy. The carrier contains ALL columns of the two CNOT layers.
    reference = None
    for rc, rb in product((0, 1), repeat=2):
        layers = [[(i, 2+i if slot == time else 4+i)
                   for i, time in enumerate((rc, rb))] for slot in range(2)]
        perm = []
        for state in range(64):
            y = state
            for row in layers:
                for u, v in row:
                    if y & (1 << u):
                        y ^= 1 << v
            need((bin(state).count("1")-bin(y).count("1")) % 2 == 0, "final grade")
            perm.append(y)
        need(sorted(perm) == list(range(64)), "unitary on every input")
        if reference is None:
            reference = perm
        need(perm == reference, "same full W in every order")
        for val in range(4):
            need(perm[val] == 21*val, "both old records preserved")
    print("4 routings, 64 columns each: identical completion and exit grade")


def verdict(t):
    c, b, f = t
    return (c, c) != (b, f)


def tree(order, x, q, y):
    """Construct actual prefix fibres and detect if both verdicts remain.
    Gram mass emitted from each active parent is kept as an exact fraction.
    No assignment of an early branch to the algorithm is an input here."""
    atoms = {}
    for t in product((0, 1), repeat=3):
        mass = one
        for v, rate in zip(t, (x, q, y)):
            mass *= rate if v else (one-rate)
        need(zero < mass, "all eligible")
        atoms[t] = mass
    need(sum(atoms.values(), zero) == one, "complete joint distribution")
    active = [list(atoms)]
    nontrivial, full = [], 0
    for layer in order:
        following = []
        for parent in active:
            cells = defaultdict(list)
            emitted = zero
            for t in parent:
                cells[tuple(t[i] for i in layer)].append(t)
            for child in cells.values():
                if len({verdict(t) for t in child}) == 2:
                    following.append(child)
                else:
                    emitted += sum((atoms[t] for t in child), zero)
            total = sum((atoms[t] for t in parent), zero)
            if emitted == total:
                full += 1
            elif emitted != zero:
                nontrivial.append((emitted, total))
        active = following
    need(not active, "resolved on all records")
    return nontrivial, full


def determinant(effects):
    # One Spin component. Integer H=1/z removes all denominators,
    # then use the actual multiplicity r=4.
    d = one
    for e in effects:
        d *= H-e
    return d*d*d*d


def below_half():
    # A fixed four-switch template implements G^5 or G^1 on the born port.
    vals = []
    for rev in (False, True):
        gates = [('born', old.E), ('born', old.W)]
        for j in range(4):
            mark = old.ZE if rev and j < 2 else [('CX', (old.E, old.W))]*2
            gates += mark + [('G', old.E)] + mark
        for spin in (0, 1):
            y = zero
            for (r, s), (a, b) in old.run((0, spin), gates).items():
                need(spin == s and a*b == zero, "short calibration word")
                if r & old.E:
                    y += a*a+p*b*b
            if not spin:
                vals.append(y)
            need(y == vals[-1], "control on reference Spin")
    need(vals == [Z(2809)-Z(4545)*p, p*p], "reference angles")
    need(zero < vals[0] < vals[1] and Z(1000)*vals[1] < Z(499), "band")
    return vals


def partitions(n):
    if n == 1:
        yield ((0,),)
        return
    for order in partitions(n-1):
        for k in range(len(order)+1):
            yield order[:k]+((n-1,),)+order[k:]
            if k < len(order):
                yield order[:k]+(order[k]+(n-1,),)+order[k+1:]


def local_effects(order, rates):
    if len(order) == 1:
        return [one]
    out = []
    for k, group in enumerate(order[:-1]):
        a, b = one, one
        for i in group:
            a *= rates[i]
            b *= one-rates[i]
        if k:
            out.extend([one-a, one-b])
        elif len(group) > 1:
            out.append(one-a-b)
    return out+[one, one]


def all_orders(qs):
    from functools import lru_cache
    low, high = below_half()

    @lru_cache(None)
    def factor(group_rates, first):
        a, b = one, one
        for t in group_rates:
            a *= t
            b *= one-t
        return H-(one-a-b) if first else (H-(one-a))*(H-(one-b))

    for n, count in ((2, 3), (3, 13), (4, 75), (5, 541), (6, 4683)):
        checked = passing = 0
        for order in partitions(n):
            checked += 1
            # Only the local factor of the varied address can change.
            # All omitted factors are strictly positive, with fixed ranks.
            live = set()
            for k, group in enumerate(order[:-1]):
                rates = tuple(qs[0] if i == B else low for i in group)
                for l, i in enumerate(group):
                    alt = qs[1] if i == B else high
                    other = rates[:l]+(alt,)+rates[l+1:]
                    if factor(rates, k == 0) != factor(other, k == 0):
                        live.add(i)
            ok = live == {B}
            want = len(order) == 3 and len(order[0]) == 1 and order[1] == (B,)
            need(ok == want, "selection for unordered releases")
            passing += int(ok)
            if n == 3:
                # Check the general formula against the prefix tree, not just
                # against the same factorization. Compare Gram eigenvalues.
                for rates in product((low, high), qs, (low, high)):
                    given, full = tree(order, *rates)
                    expected = local_effects(order, rates)
                    need(full == expected.count(one), "constant rank")
                    for value in (a for a in expected if a != one):
                        pair = next((v for v in given if v[0] == value*v[1]), None)
                        need(pair is not None, "joint equality effect")
                        given.remove(pair)
                    need(not given, "no residual branch")
        need(checked == count and passing == (n-1 if n > 2 else 0), "order counts")
        print(n, "letters:", checked, "orders,", passing, "pass")


def comparison():
    qs, xs = physical_rates()
    layouts()
    all_orders(qs)
    results = {}
    schedules = {'first': [(C,), (B,), (F,)], 'joint': [(C, B), (F,)],
                 'last': [(B,), (C,), (F,)]}
    for key, steps in schedules.items():
        for iq, ix, iy in product(range(2), repeat=3):
            q, x, y = qs[iq], xs[ix], xs[iy]
            got, full = tree(steps, x, q, y)
            candidates = {'first': [q, one-q], 'joint': [x*(one-q)+(one-x)*q],
                          'last': [x, one-x]}[key]
            need(full == 2 and len(got) == len(candidates), "rank of live exits")
            for target in candidates:
                pair = next((v for v in got if v[0] == target*v[1]), None)
                need(pair is not None, "Gram of compressed transfer")
                got.remove(pair)
            result = determinant(candidates+[one]*full+[zero]*(2-len(candidates)))
            results[key, iq, ix, iy] = result
    for i, k in product(range(2), repeat=2):
        for mode in schedules:
            need(results[mode, i, k, 0] == results[mode, i, k, 1], "future test row")
        need(results['first', i, 0, k] == results['first', i, 1, k],
             "reference equation vanishes")
        for mode in ('joint', 'last'):
            need(results[mode, i, 1, k] < results[mode, i, 0, k],
                 "reference equation strictly positive")
        need(results['first', i, k, 0] < results['joint', i, k, 0],
             "free release order is observable in price")
        need(results['first', 0, i, k] < results['first', 1, i, k],
             "signed field row survives")
        need(results['last', 0, i, k] == results['last', 1, i, k],
             "field row lost in reverse order")
    # Independent field variations by sharp address must not be cancelled.
    lo, hi = qs
    need(determinant([hi, one-lo]) < determinant([lo, one-lo])
         < determinant([lo, one-hi]), "opposite, nonzero independent rows")
    need(determinant([hi, one-hi]) > determinant([lo, one-lo]),
         "shared programme gives a genuine quadratic contrast")
    # The most common false shortcut, dropping unread futures, kills the effect.
    rows, full = tree([(C, B, F)], xs[0], qs[0], xs[1])
    need(not rows and full == 1, "terminal-only registration")
    print("all 24 paired settings: only the earlier reference passes its free row")
    print("field, shared and split rows, last letter, order, late read: verified")


if __name__ == "__main__":
    comparison()
