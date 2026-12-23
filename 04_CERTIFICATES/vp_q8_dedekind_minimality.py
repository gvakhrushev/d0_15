#!/usr/bin/env python3
"""D0-Q8-DEDEKIND-MINIMALITY-001. Test two commands using the current record.

Book 01 §01.7.1A gives the general conditional proof using a common square.
For §01.25, supply the initial bit and every subsequent bit with --record.
The three possible lengths include the initial reading. A matching trace
alone leaves identifies unset until both capacity bounds have evidence.
"""
import argparse
import json
from itertools import combinations, permutations, product

from vp_omega8_center_collapse import ONE, Q8, check_center, qmul


def subgroups(elements, mul, identity, expected):
    group = frozenset(elements)
    if identity not in group or any(mul(a, b) not in group for a, b in product(group, repeat=2)):
        raise AssertionError("Closure or identity missing")
    if any(mul(identity, x) != x or mul(x, identity) != x for x in group):
        raise AssertionError("Invalid identity")
    if any(mul(mul(x, y), z) != mul(x, mul(y, z)) for x, y, z in product(group, repeat=3)):
        raise AssertionError("Associativity failed")
    inv = {x: y for x, y in product(group, repeat=2) if mul(x, y) == mul(y, x) == identity}
    if inv.keys() != group:
        raise AssertionError("Missing inverse")
    # Exhaust every subset containing the identity, with no generator bound.
    subs = []
    for size in range(len(group)):
        for rest in combinations(group - {identity}, size):
            h = frozenset(rest) | {identity}
            if all(inv[x] in h for x in h) and all(mul(x, y) in h for x, y in product(h, repeat=2)):
                subs.append(h)
    nonnormal = sum(any(mul(mul(g, x), inv[g]) not in h for x in h for g in group) for h in subs)
    records_order = any(mul(x, y) != mul(y, x) for x, y in product(group, repeat=2))
    observed = len(group), len(subs), nonnormal, records_order
    if observed != expected:
        raise AssertionError((observed, expected))
    return [h for h in subs if h != group]


def compose(p, q):
    return tuple(p[i] for i in q)


def sign_test(elements, mul, z):
    """Count all sign-sensitive Boolean readings and their complete rows."""
    group = list(elements)
    position = {x: n for n, x in enumerate(group)}
    sensitive = losses = 0
    for mask in range(1 << len(group)):
        def test(x):
            return mask >> position[x] & 1
        if all(test(mul(u, z)) == test(u) for u in group):
            continue
        sensitive += 1
        rows = {tuple(test(mul(u, x)) for u in group) for x in group}
        losses += len(rows) < len(group)
    return sensitive, losses


def orbit_sizes():
    """All 24 automorphisms versus conjugation by a signed unit."""
    from vp_omega8_center_collapse import qinv
    automorphisms = []
    for axes in permutations(Q8[2:]):
        image = dict(zip(Q8, Q8[:2] + list(axes)))
        if all(image[qmul(x, y)] == qmul(image[x], image[y]) for x in Q8 for y in Q8):
            automorphisms.append(image)
    aut = {frozenset(f[x] for f in automorphisms) for x in Q8}
    inner = {frozenset(qmul(qmul(g, x), qinv(g)) for g in Q8) for x in Q8}
    result = len(automorphisms), sorted(map(len, aut)), sorted(map(len, inner))
    if result != (24, [1, 1, 6], [1, 1, 2, 2, 2]):
        raise AssertionError(result)
    return result


# Book 01 §01.25. The first command a multiplies on the left by i, b by j.
STEPS = [[Q8.index(qmul(g, x)) for x in Q8] for g in (Q8[2], Q8[4])]


def trial(d):
    p = 'ab'
    r = p*d
    laps = p*4+r
    three = ('a'+r)*3
    return laps+'a'+laps+three+p+three


def path(moves, start, word):
    state = start
    yield state
    for c in word:
        state = moves[c == 'b'][state]
        yield state


def record(moves, test, start, word):
    return ''.join(str(test[s]) for s in path(moves, start, word))


def names(moves, test, d):
    return [record(moves, test, s, 'ab'*d) for s in range(len(test))]


def compare_record(bits):
    """A trace specifies the calibration but cannot supply the capacity bound."""
    d = {42: 1, 58: 2, 74: 3}.get(len(bits))
    if d is None or not set(bits) <= set('01'):
        raise ValueError("use 42, 58 or 74 bits including the initial reading")
    word = trial(d)
    calibration = dict(zip(path(STEPS, 0, word), bits[:8]))
    test = [int(calibration[s]) for s in range(8)]
    expected = record(STEPS, test, 0, word)
    error = next((k for k, (x, y) in enumerate(zip(bits, expected)) if x != y), None)
    n = len(set(names(STEPS, test, d)))
    return dict(commands=word, work=len(word)+word.count('b'), calibration=test,
                expected=expected, first_mismatch=error, distinct_names=n,
                pairs_after_a_b=None, identifies=None if error is None and n == 8 else False)


def test_device(moves, test, start=0, d=3):
    """Run the protocol on a complete finite device. Check both bounds over all states."""
    bits = record(moves, test, start, trial(d))
    report = compare_record(bits)
    tag = names(moves, test, d)
    pairs = [len({(tag[s], tag[succ]) for s, succ in enumerate(move)}) for move in moves]
    report.update(observed=bits, pairs_after_a_b=pairs,
                  identifies=(report['first_mismatch'] is None and
                              report['distinct_names'] == 8 and max(pairs) <= 8))
    if report['identifies']:
        # Check the inferred labels directly, also on any redundant states.
        ref = names(STEPS, report['calibration'], d)
        label = [ref.index(t) for t in tag]
        if label[start] or set(label) != set(range(8)) or any(
            test[s] != report['calibration'][x] or
            any(label[move[s]] != target[x] for move, target in zip(moves, STEPS))
            for s, x in enumerate(label)
        ):
            raise AssertionError("The inferred observable transition table is wrong")
        report['label'] = label
    return report


def terminal_checks():
    """All eight bilinear laws at fixed generators. Last bit is the sign."""
    # a,b act on the left. The free coefficients are a²,b² and the commutator.
    words = ('a', 'aaa', 'abb', 'bab')
    early = ('', 'aa', 'bb', 'ab', 'ba')
    def run(w, u, v, k):
        i = j = s = 0
        for c in w:
            if c == 'a':
                s ^= i*u
                i ^= 1
            else:
                s ^= j*v ^ i*k
                j ^= 1
        return (i, j), s

    laws = list(product((0, 1), repeat=3))
    for u, v, k in laws:
        rows = [run(w, u, v, k) for w in words]
        if len({x for x, _ in rows}) != 1:
            raise AssertionError("The four questions have different final roles")
        a, aaa, abb, bab = [s for _, s in rows]
        if (a ^ aaa, a ^ abb, abb ^ bab) != (u, v, k):
            raise AssertionError(rows)
        e, aa, bb, ab, ba = [run(w, u, v, k)[1] for w in early]
        if (e ^ aa, e ^ bb, ab ^ ba) != (u, v, k):
            raise AssertionError("Wrong short comparison")
    # With work at most four, even all replies of one role leave a rival.
    for role in product((0, 1), repeat=2):
        menu = [''.join(w) for n in range(5) for w in product('ab', repeat=n)
                if n+w.count('b') <= 4 and run(w, 0, 0, 0)[0] == role]
        def answers(law):
            return tuple(run(w, *law)[1] for w in menu)
        if not any(answers(law) == answers((1, 1, 1)) for law in laws[:-1]):
            raise AssertionError(menu)
    print("PASS four readings at work 5, five at work 4, eight control laws")


def check_records():
    for d, count in enumerate((16, 176, 240), 1):
        word = trial(d)
        if (len(word), len(word)+word.count('b')) != (25+16*d, 34+24*d):
            raise AssertionError("Work of the single run")
        identified = 0
        for test in product((0, 1), repeat=8):
            report = test_device(STEPS, test, d=d)
            if report['calibration'] != list(test) or report['first_mismatch'] is not None:
                raise AssertionError(report)
            if d == 3 and report['identifies'] != any(test[i] != test[i+1] for i in range(0, 8, 2)):
                raise AssertionError("Sign test")
            identified += report['identifies']
        if identified != count:
            raise AssertionError((d, identified))
    a, b = STEPS
    test = [int(x == 2) for x in range(9)]
    # One extra state, same 74 readings, all nine states visited. Each
    # device violates exactly one of the two short-question bounds.
    for start, moves, bound, witness in (
        (8, [a+[2], b+[2]], [8, 9], 'b'),
        (0, [a[:5]+[8]+a[6:]+[1], b+[3]], [9, 8], 'aabaaab'),
    ):
        r = test_device(moves, test, start)
        if (r['first_mismatch'] is not None or r['distinct_names'] != 8 or
                r['pairs_after_a_b'] != bound or r['identifies'] or
                len(set(path(moves, start, trial(3)))) != 9):
            raise AssertionError(r)
        def differs(w):
            return record(moves, test, start, w) != record(STEPS, test, 0, w)
        if not differs(witness) or any(differs(''.join(w)) for n in range(len(witness))
                                       for w in product('ab', repeat=n)):
            raise AssertionError("Expected a shortest distinguishing word")
    # The extra label itself is harmless when it has the complete row of state zero.
    if not test_device([a+[2], b+[4]], test, 8)['identifies']:
        raise AssertionError("Redundancy should be invisible")
    print("PASS single record 41/57/73 commands, 16/176/240 sensors, both nine-state controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', help='bits from one uninterrupted run, including the starting bit')
    args = parser.parse_args()
    if args.record is not None:
        try:
            print(json.dumps(compare_record(args.record)))
        except ValueError as error:
            parser.error(str(error))
        return
    terminal_checks()
    check_records()
    square = [tuple((a + b*i) % 4 for i in range(4)) for a in range(4) for b in (-1, 1)]
    subgroups(permutations(range(3)), compose, (0, 1, 2), (6, 6, 3, True))
    subgroups(square, compose, (0, 1, 2, 3), (8, 10, 4, True))
    subgroups(range(8), lambda x, y: (x+y) % 8, 0, (8, 4, 0, False))
    proper = subgroups(Q8, qmul, ONE, (8, 6, 0, True))
    maximal = [h for h in proper if not any(h < other for other in proper)]
    if sorted(map(len, maximal)) != [4, 4, 4] or frozenset.intersection(*maximal) != check_center():
        raise AssertionError("The intersection of the maximal subgroups must equal the centre")
    quaternion = sign_test(Q8, qmul, Q8[1])
    dihedral = sign_test(square, compose, (2, 3, 0, 1))
    cyclic = sign_test(range(8), lambda x, y: (x + y) % 8, 4)
    if quaternion != (240, 0) or cyclic != (240, 0) or dihedral != (240, 48):
        raise AssertionError((quaternion, cyclic, dihedral))
    print("Sign-sensitive tests and failures Q8, D4, C8", quaternion, dihedral, cyclic)
    print("Automorphisms, orbit sizes and conjugacy class sizes", orbit_sizes())
    print("Non-normal subgroups S3=3, D4=4, C8=0, Q8=0")
    print("PASS_Q8_DEDEKIND_MINIMALITY")


if __name__ == "__main__":
    main()
