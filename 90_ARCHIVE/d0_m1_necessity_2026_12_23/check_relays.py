"""Construct the two exchange layers directly, before either submission.

The finite control compares the result with an independent search over
all reachable images and both possible orientations of every early bit.
"""
from itertools import product
from functools import lru_cache
import json


def require(ok, where):
    if not ok:
        raise ValueError(where)


def one_layer(n, source, target):
    perm = list(range(n))
    require(len(source-target) == len(target-source), "mismatched exchange sets")
    for x, y in zip(sorted(source-target), sorted(target-source)):
        perm[x], perm[y] = y, x
    require(all(perm[perm[i]] == i for i in range(n)), "mutually disjoint exchanges")
    require({perm[i] for i in source} == target, "image")
    return tuple(perm)


def prepare(n, left, right, late):
    d = abs(len(left)-len(right))
    if len(late) < d:
        return None
    # Put all disagreement in the late positions, never deleting them.
    diff = set(sorted(late)[:d])
    common = set(sorted(set(range(n))-diff)[:min(len(left),len(right))])
    a, b = common | diff, common
    if len(left) < len(right):
        a, b = b, a
    return one_layer(n,left,a), one_layer(n,right,b), tuple(i not in a for i in range(n))


@lru_cache(None)
def succeeds(in_left, in_right, polarity):
    # Check the old owner's actual output, including the four possible
    # choices of the pre-existing map h on two letters.
    for submitted in (in_left, in_right):
        for m, a, c, h0, h1 in product((False,True), repeat=5):
            h = (h0,h1)
            outgoing = m ^ polarity
            b = outgoing if submitted else not outgoing
            first = (c,a) if h[m] else (a,c)
            second = first[::-1] if h[m] ^ (m != b) else first
            if second[0] != a:
                return False
    return True


def exhaustive(n):
    slots = set(range(n))
    subsets = [frozenset(i for i in slots if mask>>i & 1) for mask in range(1<<n)]
    # The unrestricted control uses all possible images. No count-difference
    # threshold or target from prepare is used to choose feasible triples.
    by_size = [[u for u in subsets if len(u)==d] for d in range(n+1)]

    @lru_cache(None)
    def possible(l,r,z):
        return any(all(any(succeeds(i in a,i in b,sg) for sg in (False,True))
                       for i in slots-z) for a in by_size[l] for b in by_size[r])

    yes, no = 0, 0
    for left,right,z in product(subsets, repeat=3):
        plan = prepare(n,left,right,z)
        require((plan is not None) == possible(len(left),len(right),z), "independent feasibility")
        if plan is None:
            no += 1
            continue
        p,q,w = plan
        a,b = {p[i] for i in left}, {q[i] for i in right}
        require(all(succeeds(i in a,i in b,w[i]) for i in slots-z), "second output")
        yes += 1
    require(yes+no == 8**n, "all tables")
    return {"size":n, "possible":yes, "impossible":no}


def missing_wire():
    # A single occupied position must reach the late slot, on either side.
    n=2
    target = frozenset({1})
    fixed = frozenset({0})
    for k in (0,1):
        x,y = (fixed,frozenset()) if not k else (frozenset(),fixed)
        require(prepare(n,x,y,target) is not None, "with exchanges")
        require(not any(succeeds(0 in x,0 in y,s) for s in (False,True)), "fixed connector")
    return {"missing_left":True, "missing_right":True}


if __name__=="__main__":
    print(json.dumps({"cases":[exhaustive(n) for n in range(6)],"control":missing_wire()},
                     sort_keys=True,indent=2))
