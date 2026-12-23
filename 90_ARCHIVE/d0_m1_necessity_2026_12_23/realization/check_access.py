"""The settings are chosen jointly on one paid submission.
Check connectivity by explicit local functions and the four-copy test on
delivered markers. No read-only test is used as an intervention.
"""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "04_CERTIFICATES"))
from vp_preparation_factorization_and_finite_cost import ingredients  # noqa: E402


def require(b, label):
    if not b:
        raise AssertionError(label)


def reachable(pairs, start):
    """Traverse adjacent trials. Matching either local input is enough."""
    seen = {start}
    front = {start}
    while front:
        front = {e for e in pairs if any(e[0] == a or e[1] == b for a, b in front)} - seen
        seen |= front
    return seen


def first(x, y, a, c, m, u, v):
    """Apply W, local writes, then W, without using any comparison theorem."""
    if (x ^ y) & (1 << m):
        a, c = c, a
    x ^= 1 << (1-u)
    y ^= 1 << (1-v)
    if (x ^ y) & (1 << m):
        a, c = c, a
    return a


def graph_test():
    old = {(u, v): all(first(x, y, a, c, m, u, v) == a for x, y, a, c, m in
                      product(range(4), range(4), range(2), range(2), range(2)))
           for u, v in product(range(2), repeat=2)}
    vertices = list(product(range(3), repeat=2))
    functions = list(product(range(2), repeat=3))
    cases = indirect = cuts = 0
    for code in range(1, 1 << len(vertices)):
        support = {e for j, e in enumerate(vertices) if (code >> j) & 1}
        # Enumerate all response pairs BEFORE constructing a component.
        ok = [(l, r) for l, r in product(functions, repeat=2)
              if all(old[l[i], r[j]] for i, j in support)]
        for x in support:
            component = reachable(support, x)
            for y in support:
                actual = {(l[x[0]], l[y[0]]) for l, _ in ok}
                same = y in component
                expected = {(b, b) for b in range(2)} if same else set(product(range(2), repeat=2))
                require(actual == expected, "reachable if and only if every correct control agrees")
                indirect += (same and (x[0], y[1]) not in support and (y[0], x[1]) not in support)
                cases += 1
                cuts += not same
    require(indirect > 0 and cuts > 0, "need both genuine linkage and separation")
    require((2, 2) in reachable({(0, 0), (0, 1), (2, 1), (2, 2)}, (0, 0)), "no direct mix")
    print(f"before return: 511 supports, {cases} endpoint pairs, {cuts} separated, "
          f"{indirect} linked without either direct cross")


def panel_test():
    # All words, by closure. The second register gets the SAME actual signal.
    # The mixed countercheck adds precisely one independently controlled input.
    for x, y in product(range(4), repeat=2):
        seen = {(x, y)}
        front = list(seen)
        while front:
            a, b = front.pop()
            for h in (1, 2):
                pair = a ^ h, b ^ h
                if pair not in seen:
                    seen.add(pair)
                    front.append(pair)
        require(seen == {(x ^ h, y ^ h) for h in range(4)}, "entire orbit")
        for h, j in product((1, 2), repeat=2):
            require(((x ^ h, y ^ j) in seen) == (h == j), "independent update")
        for a, b in seen:
            for l, r in product(range(4), repeat=2):
                u, v = a ^ l, b ^ r
                require(u ^ l ^ x == v ^ r ^ y == x ^ a, "two free local probes")
    print("panel: 16 starts, 4 reachable records each, all 16 probe pairs on each record")


def joint(u, v):
    counts = np.bincount(u.astype(int)*2+v.astype(int), minlength=4)
    return [[Q(int(counts[2*i+j]), len(u)) for j in range(2)] for i in range(2)]


def marker_test(samples):
    """At the small clock, fix the earlier polarity. The two orders
    receive equal experimental weights, never used for the price."""
    for m in (0, 1):
        out = []
        for ver in (0, 1):
            left, right, x, y = samples[m, ver]
            require(len(x) == len(y) == 4096, "all proper preparations")
            now = joint(x, y)
            shift = joint(x ^ left, y ^ right)
            require(now == [[Q(1, 4)]*2]*2, "independent final orientations")
            require(shift[ver][ver] == 1, "agreement at fixed preparation version")
            require(ingredients(now)[-1] == ingredients(shift)[-1] == 0,
                    "independence conditioned on actual order")
            out.append(shift)
        pooled = [[(a+b)/2 for a, b in zip(row, other)] for row, other in zip(*out)]
        require(ingredients(pooled)[-1] == Q(1, 4), "observed joint change")
    print("small paid clock: raw defect 0, change at fixed order 0, joint changes across orders 1/4")


def sharp_test(works):
    """All sizes of the two tables on four ranks. Permutations depend only
    on the sizes. Mark each rank direct, paired, linked or terminal.
    Control at the terminal is disabled, not just unobserved."""
    placements = {n: [z for z in product(range(2), repeat=4) if sum(z) == n] for n in range(5)}
    defect = {}
    for x, y in product(range(2), repeat=2):
        p = Q(x+y, 2)
        defect[x, y] = 4*ingredients([[1-p, Q(0)], [Q(0), p]])[-1]
    total = ok = 0
    for modes in product(range(4), repeat=4):
        for a, b in product(range(5), repeat=2):
            possible = [sum(defect[h, t] for z, h, t in zip(modes, x, y) if z != 3)
                        for x, y in product(placements[a], placements[b])
                        if all(z == 3 or works[z, h, t] for z, h, t in zip(modes, x, y))]
            excess = max(0, abs(a-b)-modes.count(3))
            require(bool(possible) == (excess <= modes.count(1)), "exact additional capacity")
            if possible:
                require(min(possible) == excess, "sharp observed cost; no assumption of attainment")
                ok += 1
            total += 1
    print(f"four ranks: {total} capacity tests, {ok} realizable and attaining the lower bound")
