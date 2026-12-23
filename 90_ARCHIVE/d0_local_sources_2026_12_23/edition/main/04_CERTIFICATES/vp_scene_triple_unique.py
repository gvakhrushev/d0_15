#!/usr/bin/env python3
"""D0-SCENE-TRIPLE-UNIQUE-001. Check the Lucas hypotheses and messages for later questions."""
import argparse
from fractions import Fraction
import json

from window_forcing_check import admissible_levels, check, lucas


def sign(q, x):
    return 1 if q & (1 << x) else -1


def reduced(questions):
    # A decision and its negation give the same cut. Orient with state 3 outside.
    return sorted({min(q, 15-q) for q in questions} - {0})


def private_plan(questions):
    """Uniformly draw an incident edge. A signed score t means yes with (1+t)/2."""
    cuts = reduced(questions)
    rows = {tuple(sign(q, i) for q in cuts) for i in range(4)}
    missing = next((q for q in range(1, 8) if q not in cuts), None)
    out = {"distinct_rows": len(rows), "missing_cut": missing}
    if not missing:
        return {**out, "required_messages": 4}
    # A bipartite tree for one absent cut. All other cuts are readable.
    left = [i for i in range(4) if sign(missing, i) > 0]
    right = [i for i in range(4) if i not in left]
    a, b = left[0], right[0]
    edges = [(a, j) for j in right] + [(i, b) for i in left[1:]]
    scores = {}
    worst = Fraction(1)
    for q in sorted(set(questions)):
        rel = [sign(q, i)*sign(missing, i) for i in range(4)]
        target = [sign(q, i)*rel.count(-rel[i]) for i in range(4)]
        check(sum(target[i] for i in left) == sum(target[i] for i in right), "cut sum")
        nums = [target[a] - sum(target[j] for j in right[1:])]
        nums += [target[j] for j in right[1:]] + [target[i] for i in left[1:]]
        scores[q] = [Fraction(n, max(map(abs, nums))) for n in nums]
        for x in range(4):
            received = [t for edge, t in zip(edges, scores[q]) if x in edge]
            bias = sign(q, x)*sum(received)/len(received)
            check(0 < bias <= 1, (missing, q, x, bias))
            worst = min(worst, (1+bias)/2)
    return {**out, "edges": edges, "scores": scores, "guaranteed_success": worst}


def shared_margin(frequencies):
    """Four inputs. Use two pairs or three balanced questions, respectively."""
    low = min(frequencies)
    check(low > 0 and sum(frequencies) == 1 and len(frequencies) in (2, 3), frequencies)
    if len(frequencies) == 2:
        codes = [[x % 2 if x//2 == s else 2 for x in range(4)] for s in range(2)]
    else:
        codes = [[sign(q, x) for x in range(4)] for q in (3, 5, 6)]
    worst = Fraction(1)
    for q in range(16):
        scores = [sign(q, x) for x in range(4)]
        answers = [Fraction(0)]*4
        for code, weight in zip(codes, frequencies):
            for message in set(code):
                group = [x for x in range(4) if code[x] == message]
                values = {scores[x] for x in group}
                if len(values) == 1:
                    vote = next(iter(values))
                elif len(codes) == 3 and abs(sum(scores)) == 2:
                    vote = -sum(scores)//2  # choose the singleton in its pair
                else:
                    vote = 0
                for x in group:
                    answers[x] += weight * (low/weight) * vote
        worst = min(worst, *(y*t for y, t in zip(answers, scores)))
    check(worst == low, (frequencies, worst))
    return worst


def check_questions():
    from collections import Counter

    # Even two questions can distinguish all four rows. One conditional
    # question instead of value merges exactly one pair.
    check(private_plan([3, 5])["distinct_rows"] == 4, "both bits")
    check(private_plan([3, 1])["distinct_rows"] == 3, "conditional value")
    check(private_plan([3])["distinct_rows"] == 2, "one bit")
    census = Counter()
    for mask in range(128):
        family = [q for q in range(1, 8) if mask & (1 << (q-1))]
        plan = private_plan(family + [15-q for q in family] + [0, 15])
        census[plan["distinct_rows"]] += 1
        check(("edges" in plan) == (mask != 127), (mask, plan))
    check(census == {1: 1, 2: 7, 3: 24, 4: 96}, census)
    for w in ((1, 1), (2, 3), (1, 1, 1), (1, 2, 3)):
        shared_margin([Fraction(v, sum(w)) for v in w])
    print("Late questions: 128 menus, 127 exact three-message witnesses for a strict advantage.")
    print("All 16 tables: private rank bound 4 in Lean, shared success 3/4 or 2/3.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions", type=int, nargs="+", choices=range(16), metavar="MASK",
                        help="four-bit truth tables, bit x is the answer on state x")
    args = parser.parse_args()
    if args.questions is not None:
        print(json.dumps(private_plan(args.questions), default=str))
        return
    check_questions()
    check([lucas(i) for i in range(7)] == [2, 1, 3, 4, 7, 11, 18], "Lucas indexing")
    levels = list(admissible_levels(9, 13))
    check(levels == [5], levels)
    centre = lucas(levels[0])
    check((centre - 2, centre, centre + 2) == (9, 11, 13), "step-two ladder")
    check(not list(admissible_levels(10, 10)), "non-Lucas centre 10")
    check(list(admissible_levels(9, 29)) == [5, 6, 7], "wide window")
    steps = {d for d in range(1, 12) if (9 + d) % 2 == 9 % 2}
    check(4 in steps and 1 not in steps, "parity alone")
    check({d for d in steps if not 9 < centre < 9 + d} == {2}, "no skipping")
    print("PASS_SCENE_TRIPLE_UNIQUE for a step-two ladder with a Lucas centre in [9,13]")


if __name__ == "__main__":
    main()
