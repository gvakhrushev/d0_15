#!/usr/bin/env python3
"""D0-GAP-E-PORT-EXHAUSTION-001. Test the binary ladder and the future questions separately."""
import argparse
from collections import Counter
from itertools import combinations, product
import json

from window_forcing_check import check, primitive_profiles


def alphabet_sizes(cap):
    return [len(set(product((0, 1), repeat=k))) for k in range(1, cap + 1)]


def classes(rows):
    table = {}
    return tuple(table.setdefault(row, len(table)) for row in rows)


def profiles(moves, tests, n):
    """Successive partitions by all questions of length at most d."""
    row = classes(tuple(t[x] for t in tests) for x in range(n))
    trace = [row]
    while True:
        new = classes((row[x], *(row[m[x]] for m in moves)) for x in range(n))
        if new == row:
            return trace
        trace.append(new)
        row = new


def stable_pairs(view, moves):
    """Include distinct hidden preparations of a single visible label."""
    for x, y in combinations(sorted(set(view)), 2):
        part = tuple(x if z == y else z for z in view)
        for move in moves:
            next_class = {}
            if any(next_class.setdefault(c, part[u]) != part[u] for c, u in zip(part, move)):
                break
        else:
            yield x, y


def conflict(view, row):
    first = {}
    for i, label in enumerate(view):
        j = first.setdefault(label, i)
        if row[i] != row[j]:
            return [j, i]
    return None


def replay(history, moves, tests, depth, pair):
    """Backtrack a first disagreement to an actual word and question."""
    x, y = pair
    word = []
    for row in reversed(history[:depth]):
        i = next(i for i, move in enumerate(moves) if row[move[x]] != row[move[y]])
        word.append(i)
        x, y = moves[i][x], moves[i][y]
    q = next(i for i, test in enumerate(tests) if test[x] != test[y])
    return {"states": pair, "word": word, "question": q, "answers": [tests[q][x], tests[q][y]]}


def analyze(spec):
    """Movements are total maps of finite hidden states. Tests are Boolean columns."""
    if not isinstance(spec, dict) or set(spec) != {"view", "moves", "tests"}:
        raise ValueError("supply exactly view, moves and tests")
    view, moves, tests = (spec[k] for k in ("view", "moves", "tests"))
    if not isinstance(view, list) or not view or not all(type(v) is int for v in view):
        raise ValueError("view must be a nonempty list of integer labels")
    n = len(view)
    for rows, bound in ((moves, n), (tests, 2)):
        if not isinstance(rows, list) or any(
            not isinstance(r, list) or len(r) != n or
            any(type(v) is not int or not 0 <= v < bound for v in r) for r in rows
        ):
            raise ValueError(f"each row must have {n} integer entries in [0,{bound})")
    history = profiles(moves, tests, n)
    by_depth = [len(set(row)) for row in history]
    leak = next(((i, pair) for i, row in enumerate(history)
                 if (pair := conflict(view, row))), None)
    nlabels = len(set(view))
    if nlabels >= 2:
        check(leak is None or leak[0] <= nlabels - 1, "leakage bound")
        check(leak is not None or len(history) - 1 <= nlabels - 2, "recovery bound")
    return {"counts_by_depth": by_depth, "class_of_each_state": history[-1],
            "first_hidden_difference": None if leak is None else replay(history, moves, tests, *leak),
            "late_messages": by_depth[-1],
            "stable_merges_for_some_menu": list(stable_pairs(view, moves))}


def verify_menus():
    """Compare the one-step test to all 128 menus up to complement and constants."""
    cuts = [tuple(mask >> i & 1 for i in range(4)) for mask in range(1, 8)]
    menus = [[t for i, t in enumerate(cuts) if subset >> i & 1] for subset in range(128)]
    move_sets = [(f,) for f in product(range(4), repeat=4)]
    move_sets.append(((1, 0, 3, 2), (2, 3, 0, 1)))
    for moves in move_sets:
        realized = set()
        for tests in menus:
            trace = profiles(moves, tests, 4)
            check(len(trace) <= 3, "two moves suffice on four visible states")
            last = trace[-1]
            if len(set(last)) == 3:
                realized.update((x, y) for x, y in combinations(range(4), 2) if last[x] == last[y])
        check(realized == set(stable_pairs(range(4), moves)), (moves, realized))
    delay = {"view": [0, 1, 2, 3, 3], "moves": [[0, 0, 1, 2, 3]], "tests": [[1, 0, 0, 0, 0]]}
    check(analyze(delay)["first_hidden_difference"] == {"states": [3, 4], "word": [0, 0, 0],
                                                       "question": 0, "answers": [1, 0]}, "delayed leak")
    print(f"PASS one-pair criterion, {len(move_sets) * len(menus)} comparisons, delayed leakage")


def verify_signed():
    from vp_omega8_center_collapse import Q8, qmul

    # Typed axes D,C,B correspond to i,j,k. Consecutive entries differ only in sign.
    view = [i // 2 for i in range(8)]
    moves = [[Q8.index(qmul(g, x)) for x in Q8] for g in (Q8[2], Q8[4])]
    totals = Counter()
    for mask in range(256):
        test = [mask >> i & 1 for i in range(8)]
        rows = profiles(moves, [test], len(view))
        count = len(set(rows[-1]))
        check((count == 8) == (conflict(view, test) is not None), "sign criterion")
        totals[count] += 1
    check(totals == {1: 2, 2: 6, 4: 8, 8: 240}, totals)
    both = [int(x == 3) for x in view]
    for selected, expected in (([], 2), (moves[:1], 3), (moves[1:], 3), (moves, 4)):
        data = analyze({"view": view, "moves": selected, "tests": [both]})
        check(data["late_messages"] == expected, data)
    # Extra physical labels that receive identical answers contribute no new row.
    check(len({tuple(both[m[x]] for m in [list(range(8))] + moves) for x in range(8)}) == 4,
          "redundant sign")
    print("PASS typed Q8. Number of Boolean tests by exact message count", dict(sorted(totals.items())))


def verify_words():
    from golden_arithmetic import add, mul, powphi, scale

    def responses(words):
        addressed = {(w.count("a") % 2, w.count("b") % 2) for w in words}
        rows = {tuple((x ^ u, y ^ v) == (1, 1) for u, v in addressed)
                for x, y in product(range(2), repeat=2)}
        check(len(rows) == min(4, len(addressed) + 1), "singleton menu")
        return len(rows)

    for a, b in product(range(1, 8), repeat=2):
        for t in range(31):
            words = ["a"*i + "b"*((t-i*a)//b) for i in range(t//a + 1) if (t-i*a) % b == 0]
            check(responses(words) == min(3, len(words) + 1), (a, b, t))
    p, p2 = powphi(-1), powphi(-2)
    mu = add(p, scale(2, p2))
    for words, expected in ((["aa", "ab", "b"], (-1, 2)), (["a", "ba", "bb"], scale(5, p2))):
        cost = (0, 0)
        for w in words:
            work = w.count("a") + 2*w.count("b")
            cost = add(cost, scale(work, powphi(-work)))
        check(responses(words) == 4 and cost == expected, (words, cost))
    check(mul(mu, mu) == scale(5, p2), "least mean work")
    print("PASS 1519 exact work menus and both optimal prefix trees")


def future_checks():
    verify_menus()
    verify_signed()
    verify_words()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    controls = parser.add_mutually_exclusive_group()
    controls.add_argument("--future", action="store_true", help="replay the finite future-question tests")
    controls.add_argument("--machine", type=argparse.FileType(), help="JSON transitions and tests, - for stdin")
    controls.add_argument("--grant-port-cap", action="store_true",
                        help="evaluate the theorem conditional on the two-profile cap")
    for flag in ("mut-portpower-includes-6", "mut-pmax-3", "mut-grant-cap-without-ladder"):
        controls.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()

    if args.machine is not None:
        try:
            spec = json.load(args.machine)
            result = analyze(spec)
            if len(spec["moves"]) == 2 and len(spec["tests"]) == 1:
                from vp_q8_dedekind_minimality import test_device
                result["single_record"] = test_device(spec["moves"], spec["tests"][0])
            print(json.dumps(result))
        except ValueError as error:
            parser.error(str(error))
        return 0
    future_checks()
    if args.future:
        return 0
    counts = primitive_profiles()
    profiles = {v for v in counts if len(v) == 1}
    if profiles != {(0,), (1,)}:
        print("FAIL current-data detector", profiles)
        return 1
    if args.mut_pmax_3:
        profiles.add((2,))  # history
    sizes = alphabet_sizes(len(profiles))
    if args.mut_portpower_includes_6:
        sizes.append(6)
    if args.mut_grant_cap_without_ladder:
        sizes.remove(2)
    print(f"profiles={sorted(profiles)} sizes={sizes} zones={[9 + x for x in sizes]}")
    if sizes != [2**k for k in range(1, len(profiles) + 1)] or 6 in sizes:
        print("FAIL claimed alphabets are not the full binary ladder")
        return 1
    if args.mut_pmax_3:
        print("CONTROL third profile admits size eight and zone seventeen")
        return 3 if sizes == [2, 4, 8] else 1
    if sizes != [2, 4] or alphabet_sizes(3) != [2, 4, 8]:
        print("FAIL two-profile bound or three-profile control")
        return 1
    if args.grant_port_cap:
        print("PASS conditional on the binary ladder and two-profile cap")
        return 0
    print("RESULT: HONEST-OPEN rc=2 The physical moves, permitted questions and carrier still require evidence.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
