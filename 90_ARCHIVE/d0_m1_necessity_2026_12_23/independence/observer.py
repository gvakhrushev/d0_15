"""Exact full-memory control and finite joint measurements on a two-input sector."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
import json

from late import need


def law(length, adapt, extra):
    # Rank 0 is agreed, rank 1 ambiguous, s and m are fresh for each issue.
    # Store the entire observation, never just its prediction for the end.
    d = {((), 0): 1}
    out = []
    for k in range(1, length+1):
        e = defaultdict(int)
        for (history, old), count in d.items():
            for i, s, m in product(range(2), repeat=3):
                reply = m ^ (s & i) ^ (k & 1)
                # A common component of at least 1/4 on the ambiguous rank.
                tail = 1 + int(adapt)*(reply + sum(t[1] for t in history) % 2)
                # Even if the observer fails early, we show every early input.
                for late, freq in ((False, 4-tail), (True, tail)):
                    disclosed = (m, s) if extra or not late else ()
                    label = (i, reply, late, disclosed)
                    e[history + (label,), old ^ m] += count*freq
        d = e
        norm = (4*2**3)**k
        need(sum(d.values()) == norm, "include the whole branch")
        delta = defaultdict(int)
        for (history, end), count in d.items():
            delta[history] += (-1)**end * count
        best = Q(sum(map(abs, delta.values())), norm)
        bound = Q(7, 8)**k  # one half of the ranks, one quarter of the time
        need(best == 1 if extra else best <= bound, "joint decoder")
        if not adapt and not extra:
            need(best == bound, "the constant channel attains the factor")
        out.append((len(delta), str(best)))
    return out


def interference():
    # All relabellings and partial loss of visibility on a four-outcome
    # orthogonal pair. Rows may be completely revealed to the verifier.
    # u,v are independent columns of a real orthogonal matrix.
    tested = seen = 0
    for a, b in ((3, 4), (5, 12), (8, 15)):
        for c, e in ((0, 1), (1, 0), (4, 3), (3, 4), (12, 5), (5, 12)):
            u = (a*c, a*e, b*c, b*e)
            v = (b*e, -b*c, -a*e, a*c)
            den = (a*a+b*b)*(c*c+e*e)
            need(sum(x*y for x, y in zip(u, v)) == 0 and
                 sum(x*x for x in u) == sum(y*y for y in v) == den, "complete effects")
            for vis in (Q(0), Q(1, 3), Q(1, 2), Q(1)):
                P = [Q(x*x, den) for x in u]
                R = [Q(y*y, den) for y in v]
                C = [Q(x*y, den)*vis for x, y in zip(u, v)]
                # a,b of the coherent preparation here are 3/5 and 4/5.
                prob = [(9*x+16*y+24*z)/25 for x, y, z in zip(P, R, C)]
                need(min(prob) >= 0 and sum(prob) == 1, "coherent control")
                for t in range(1, 5):
                    for block in combinations(range(4), t):
                        jump = sum(25*prob[j]-9*P[j]-16*R[j] for j in block)/24
                        weight = sum(P[j]+R[j] for j in block)
                        same = sum(min(P[j], R[j]) for j in block)
                        need(jump**2 <= weight*same, "fringe lower bound")
                        if jump:
                            seen += 1
                            need(same > 0, "zero-error separation excluded")
                        tested += 1
    return dict(cases=tested, visible=seen)


if __name__ == "__main__":
    print(json.dumps({"adaptive": law(4, True, False), "extra": law(4, True, True),
                      "entire": law(4, False, False), "interference": interference()},
                     sort_keys=True))
