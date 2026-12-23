"""All common decisions, consequences of one old comparison, and alternatives."""
from itertools import permutations, product
import json


def need(ok, message):
    if not ok:
        raise ArithmeticError(message)


def components(seen):
    """The same observable must be reproducible at each whole setting."""
    todo = set(range(len(seen[0])))
    groups = []
    while todo:
        live = {min(todo)}
        while True:
            reach = {v for v in todo if any(sig[v] & sig[w] for sig in seen for w in live)}
            if reach == live:
                break
            live = reach
        todo -= live
        groups.append(live)
    return groups


def all_orders(g=3):
    # A and B are the two fixed settings, not a choice made per old row.
    rows = range(g)
    full = (1 << g) - 1
    orders = list(permutations(rows))
    bitcount = lambda i: bin(i).count("1")
    seen = []
    for hidden in range(full+1):
        # Enumerate the actual outputs for both versions at every rank.
        seen.append([{old ^ (s & hidden) for s in range(full+1)}
                     for old in range(full+1)])
    count = [0, 0]
    for pair in product(range(full+1), repeat=2):
        D = sum(map(bitcount, pair))
        minimal = g
        kept = [True]*(full+1)
        for perms in product(orders, repeat=2):
            masks = [sum(((hid >> j) & 1) << i for i, j in enumerate(perm))
                     for hid, perm in zip(pair, perms)]
            groups = components([seen[i] for i in masks])
            live = full ^ (masks[0] | masks[1])
            need(len(groups) == 1 << bitcount(live), "dimension of common answers")
            zero = next(z for z in groups if 0 in z)
            for j in range(full+1):
                need((j in zero) == (j & live == 0), "common decision on a pair")
                kept[j] &= j not in zero
                count[1] += 1
            minimal = min(minimal, bitcount(live))
            count[0] += 1
        need(minimal == max(0, g-D), "column covering")
        need(all(kept[j] == (D < bitcount(j)) for j in range(full+1)),
             "any pair of old preparations")
    # Two columns, opposite losses. Repetitions are always decoded, yet
    # 00, 01 and 11 connect in the graph of all submissions.
    signatures = [[{(w >> u) & 1} for w in range(4)] for u in range(2)]
    need(len(components(signatures)) == 1 and
         all(sig[0] != sig[3] and sig[0].isdisjoint(sig[3]) for sig in signatures),
         "restricting to repeated messages changes the answer")
    need(any(sig[1] == sig[0] for sig in signatures) and
         any(sig[1] != sig[0] for sig in signatures), "selective refusal")
    # Identical order on both settings leaves a position permanently visible.
    need(len(components([signatures[0], signatures[0]])) == 2 and
         len(components([signatures[0], signatures[1]])) == 1, "shared order control")
    return {"orders": count[0], "comparisons": count[1]}


def readers():
    # One lookup per rank, independent of the physical prices.
    g = 1024
    counts = [0]*11
    for r in range(g):
        j = max(t for t in range(g.bit_length()) if (r+1)*(1 << t) <= g)
        counts[j] += 1
    need(counts == [g >> j for j in range(1, 11)]+[1], "one-question reader")
    # Truth tables on four old bits. A fixed row has one Boolean output.
    # This control can also recover all words at once, for arbitrary orders.
    b = 4
    words = 1 << b
    total = 1 << words
    diff = [0]*words
    dependence = [0]*(b+1)
    for row in range(total):
        flips = 0
        for w in range(1, words):
            hit = ((row >> w) ^ row) & 1
            diff[w] += hit
            if w & (w-1) == 0:
                flips += hit
        dependence[flips] += 1
    need(all(2*i == total for i in diff[1:]), "half the rows for every old rival")
    need(sum(i*k for i, k in enumerate(dependence))*2 == b*total,
         "necessary input dependencies")
    for m in range(b+1):
        need(b*(min(diff[1:])-1) <= m*total + sum(dependence[m+1:])*b,
             "finite reading pressure")
    # A visibly adaptive tree. The reference does not read the other branch.
    def run(w):
        read = {0, 1} if not w & 1 else {0, 2}
        return (w >> (1 if not w & 1 else 2)) & 1, read
    for w in range(8):
        ans, used = run(w)
        for j in range(3):
            need(j in used or run(w ^ (1 << j)) == (ans, used), "adaptive reading")
    return {"query_groups": counts, "all_truth_tables": total, "dependencies": dependence}


if __name__ == "__main__":
    print(json.dumps(dict(all_orders(), **readers())))
