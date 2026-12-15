"""Exact nonredundant binary tables for paired coordinates of a single RC1.

At each internal vertex and for each coordinate input, the two suffix
sums span two rays. All children enter the coherent sum. No registration
of the branch, realization of its price or choice of the metric follows.
"""
from itertools import product

from check_single_sign_clock_gauge import (add, mul, neg, need, one, p, power,
                                           zero)


# I, Z, -Z, -I, X, -J, J, -X. Matrices are row-major, J=XZ.
letters = tuple((u, 0, 0, v) for u, v in product((1, -1), repeat=2)) + tuple(
    (0, u, v, 0) for u, v in product((1, -1), repeat=2))
G = (6, 0, 2, 7, 0, 4, 5, 3)
same = (7, 0, 4, 0, 4, 1, 2, 7)
other = (7, 1, 2, 4, 0, 4, 3, 4)
both = (0, 7, 1, 6, 4, 3, 5, 2)
p2, p3, p4, p5, p6 = (power(p, j) for j in range(2, 7))


def pair(first, second):
    left, l = first
    right, r = second
    independent = all(mul(left[i], right[i+2]) != mul(left[i+2], right[i]) for i in (0, 1))
    return tuple(add(mul(p, u), mul(p2, v)) for u, v in zip(left, right)), l and r and independent


def table(word):
    """Balanced trees. Return the operator and whether every split is live."""
    if len(word) == 1:
        return tuple((i, 0, 0, 0) for i in letters[word[0]]), True
    n = len(word)//2
    return pair(table(word[:n]), table(word[n:]))


def tree(node):
    if isinstance(node, int):
        return table((node,))
    return pair(tree(node[0]), tree(node[1]))


def check():
    for entry in letters:
        need(all(sum(abs(x) for x in row) == 1 for row in (entry[:2], entry[2:],
                 entry[::2], entry[1::2])), "signed permutation")
    for word, diagonal in ((same, (p3, p3)), (other, (p6, p6)), (both, (p3, p6))):
        need(table(word) == ((diagonal[0], zero, zero, diagonal[1]), True),
             "common factor or scaled boundary metric")
    for grade, inverse in product(range(2), repeat=2):
        def orient(index):
            a, b, c, d = letters[index]
            if grade:
                a, d = d, a
            if inverse:
                b, c = -b, -c
            return letters.index((a, b, c, d))

        small, large = (p2, p5) if grade else (p5, p2)
        lower = neg(p4) if inverse else p4
        need(table(tuple(map(orient, G))) == ((small, neg(lower), lower, large), True),
             "both grades and orientations of p^3 S_out G S_in^-1")


def lower_bound():
    # For a depth-two complete tree with noncollinear last splits,
    # each sibling pair uses one diagonal and one off-diagonal term.
    # To get unequal diagonal magnitudes p^3:1, the diagonal weights
    # must differ and the smaller diagonal must be a difference.
    # For diagonal weights p^2,p^3 the required off-axis p^3 cannot
    # come from p^3,p^4. For p^3,p^4 the off-axis p^4 must equal
    # p^2-p^3, so in the smaller diagonal column one child is -p
    # times the other (including the first-edge weights). Check even
    # unequal-depth binary trees of height <=2 and every global scale.
    blocks = [table((j,)) for j in range(8)]
    blocks += [table(w) for w in product(range(8), repeat=2)]
    seen_g, live_g, live_6 = False, False, False
    for first, second in product(blocks, repeat=2):
        (u, v, w, z), live = pair(first, second)
        # Eliminate an arbitrary nonzero overall scale. Signed row/column
        # relabelings preserve the alphabet, so one grade suffices.
        if z != zero and u == mul(p3, z) and w == mul(p2, z) and v == neg(w):
            seen_g = True
            live_g |= live
        live_6 |= live and (u, v, w, z) == (p6, zero, zero, p6)
    need(seen_g and not live_g, "depth two can match a scaled G only with a redundant split")
    need(not live_6, "no live depth-two p^6 I")
    need(table((0, 4, 7, 3)) == ((p3, zero, zero, p3), True),
         "p^3 I alone takes only two levels")

    # Minimum leaf numbers are a separate question when different
    # path lengths are allowed. A parent depends only on the two live
    # child sums, so equal intermediate matrices may be merged here.
    live = [set(), set(blocks[:8])]
    for n in range(2, 5):
        live.append({out for i in range(1, n)
                     for x, y in product(live[i], live[n-i]) if (out := pair(x, y))[1]})
    for word, witness, n in ((same, ((4, 0), 7), 3), (G, (((0, 6), 1), 2), 4),
                             (other, ((0, (4, 3)), (3, 7)), 5),
                             (both, ((0, (4, 1)), (3, 7)), 5)):
        need(tree(witness) == table(word) and all(table(word) not in s for s in live[:n]),
             "minimum leaves at fixed scale")


if __name__ == "__main__":
    check()
    lower_bound()
    print("Paired signed permutations. All seven splits live on each input. "
          "Minimum worst-case depth 3 for scaled G.")
