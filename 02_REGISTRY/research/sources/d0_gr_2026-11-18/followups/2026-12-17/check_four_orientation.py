"""Exact four-report checks. Fresh independent reports, one name per slot.

Integers count equiprobable atoms. The two orientation mixtures average the
full word laws over signed orders, before any decoder or comparison.
"""
from itertools import combinations, permutations, product
from math import prod


def check(test, message):
    if not test:
        raise ValueError(message)


def sign(x):
    return -1 if x < 0 else 1


def parity(w):
    return (-1)**sum(abs(a) > abs(b) for i, a in enumerate(w) for b in w[i+1:])


def orientation(w):
    return parity(w)*prod(map(sign, w))


IDENTITY = (1, 2, 3, 4)
ORDERS = tuple((p, parity(p)) for p in permutations(range(4)))
GROUP = tuple(tuple(a*s for a, s in zip(p, signs))
              for p in permutations(IDENTITY) for signs in product((1, -1), repeat=4))


def det(rows):
    return sum(s*prod(rows[i][j] for i, j in enumerate(p)) for p, s in ORDERS)


def mixtures(laws):
    """Enumerate each signed order directly, retaining even the failed slots."""
    size = len(laws[1])**4
    counts = {1: [0]*size, -1: [0]*size}
    for g in GROUP:
        target = counts[orientation(g)]
        x, y, z, t = (laws[i] for i in g)
        k = 0
        for a in x:
            for b in y:
                for c in z:
                    abc = a*b*c
                    for d in t:
                        target[k] += abc*d
                        k += 1
    return counts[1], counts[-1]


def experiment(rows, full):
    """Mean A = rows / scale on the four basis inputs, arbitrary even noise."""
    names = range(1, len(rows)+1)
    alphabet = (0, *names, *(-i for i in names))
    scale = 1 + max(sum(map(abs, col)) for col in zip(*rows)) + 4*len(rows)
    laws = {}
    for j in IDENTITY:
        col = [row[j-1] for row in rows]
        base = [abs(x)+1+(i*j % 4) for i, x in enumerate(col)]
        for s in (1, -1):
            probs = [2*(scale-sum(base))]
            probs.extend(r+t*s*x for t in (1, -1) for r, x in zip(base, col))
            check(min(probs) > 0 and sum(probs) == 2*scale, "full report law")
            laws[s*j] = probs

    plus, minus = mixtures(laws)
    check(sum(plus) == sum(minus) == 192*(2*scale)**4, "mixture mass")
    minors = {key: det([rows[i-1] for i in key]) for key in combinations(names, 4)}
    scores = dict.fromkeys(minors, 0)
    for k, w in enumerate(product(alphabet, repeat=4)):
        key = tuple(sorted(map(abs, w)))
        expected = 0
        if key in minors:
            expected = 2**4*orientation(w)*minors[key]
            scores[key] += orientation(w)*prod(laws[i][alphabet.index(x)]
                                               for i, x in zip(IDENTITY, w))
        check(plus[k]-minus[k] == expected, "complete signed word")
    gram = det([[sum(x*y for x, y in zip(a, b)) for b in zip(*rows)]
                for a in zip(*rows)])
    check((plus != minus) == (gram > 0) == full, "rank and distinguishability")
    check(sum(abs(x-y) for x, y in zip(plus, minus)) ==
          384*2**4*sum(map(abs, minors.values())), "total variation")
    # Matching two independent lists multiplies the signed counts for each set.
    check(sum(x*x for x in scores.values()) == 2**8*gram, "independent reference")
    print("rank four", full, "word count", len(plus), "Gram numerator", gram)


def extra_sign():
    # A fair sign on the axis label, with or without a copy of the input sign.
    # The reported signed mean on the original four labels is zero in both.
    bare = {s*i: [int(j == i) for j in IDENTITY for _ in (1, -1)]
            for i in IDENTITY for s in (1, -1)}
    extended = {i: [v*int(h == sign(i)) for v in row for h in (1, -1)]
                for i, row in bare.items()}
    a, b = mixtures(bare)
    c, d = mixtures(extended)
    check(a == b and sum(a) == 192*16, "order alone may survive at rank zero")
    check(sum(c) == sum(d) == sum(a) and not any(map(min, c, d)),
          "the extra sign identifies orientation")


def compose(g, h):
    return tuple(sign(i)*g[abs(i)-1] for i in h)


def characters():
    # Extend every possible binary action of three swaps and one sign flip.
    gens = ((2, 1, 3, 4), (1, 3, 2, 4), (1, 2, 4, 3), (-1, 2, 3, 4))
    quarter = (2, -1, 3, 4)  # c1^+ -> c2^+, c2^+ -> -c1^+
    found = survivors = 0
    for values in product((1, -1), repeat=4):
        table = {IDENTITY: 1}
        todo = [IDENTITY]
        while todo:
            h = todo.pop()
            for g, s in zip(gens, values):
                x = compose(g, h)
                if x not in table:
                    table[x] = s*table[h]
                    todo.append(x)
        check(len(table) == 384, "signed group generated")
        if any(table[compose(g, h)] != s*table[h]
               for g, s in zip(gens, values) for h in GROUP):
            continue
        found += 1
        if table[quarter] == 1 and table[gens[0]] == -1:
            survivors += 1
            check(all(table[g] == orientation(g) for g in GROUP), "CAR orientation")
    check((found, survivors) == (4, 1), "four characters and one survivor")
    print("binary characters", found, "after order and quarter-turn", survivors)


def names_control():
    # Given bi-alternation, a nonzero side can be renamed to (1,2,3,4).
    # Exhibit a symmetry reversing the score for every other type of word.
    alphabet = range(-5, 6)
    for w in product(alphabet, repeat=4):
        slots = list(IDENTITY)
        target = w
        if 0 in w:
            j = w.index(0)
            slots[j] *= -1
        elif len(set(map(abs, w))) < 4:
            i, j = next((i, j) for i, j in combinations(range(4), 2)
                        if abs(w[i]) == abs(w[j]))
            s = sign(w[i]*w[j])
            slots[i], slots[j] = s*slots[j], s*slots[i]
        elif 5 in map(abs, w):
            j = next(i for i, x in enumerate(w) if abs(x) == 5)
            slots[j] *= -1
            # The simultaneous renaming 5 <-> -5 fixes the reference list.
            target = tuple(-x if abs(x) == 5 else x for x in w)
        else:
            check(w in GROUP, "matched signed permutation")
            continue
        check(compose(w, slots) == target and orientation(slots) == -1,
              "score forced to zero")

    # Unsigned relabelling alone permits a bi-alternating comparison with
    # kernel I + 11^T. One sign flip on a missing name changes the answer.
    def score(x, y):
        return det([[sign(i*j)*(1 + (abs(i) == abs(j))) for j in y] for i in x])

    x, y = IDENTITY, (1, 2, 3, 5)
    check(score(x, x) == 5 and score(x, y) == 1, "unmatched labels survive")
    check(score(x, (1, 2, 3, -5)) == -1, "missing sign symmetry")


if __name__ == "__main__":
    first = [(1, 0, -2, 0), (2, 2, 3, 1), (3, 0, 0, 2), (1, 1, 1, 1), (0, -3, 2, 1)]
    experiment(first, True)
    experiment([(a, b, c, a-2*b+c) for a, b, c, _ in first], False)
    extra_sign()
    characters()
    names_control()
