"""Book 01 §01.22a. Two mask actions and the first return above a supplied bound.

Inputs are two binary lines, the atomic record capacity, the integer lift,
a separate halt address and the choice to use the first eligible return.
An invariant zero vector does not identify the physical halt by itself.
"""

from fractions import Fraction
from itertools import product

I = ((1, 0), (0, 1))
S = ((0, 1), (1, 0))
T = ((0, 1), (1, -1))
MASKS = tuple(product(range(2), repeat=2))


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def mat_vec(matrix, v):
    return tuple((a * v[0] + b * v[1]) % 2 for a, b in matrix)


def mat_mul(a, b):
    return tuple(tuple(x * u + y * v for u, v in zip(*b)) for x, y in a)


def signed_return(n):
    power = I
    for _ in range(n):
        power = mat_mul(power, T)
    (a, b), (c, d) = power
    return (a - 1) * (d - 1) - b * c


def fix_count_toral(n):
    return abs(signed_return(n))


def capacity(v):
    weight = sum(v)
    return 8 + 1 + (2 ** weight if weight else 0)


def main():
    e0, e2, e1, e3 = MASKS
    check([mat_vec(T, v) for v in (e0, e1, e2, e3)], [e0, e2, e3, e1])
    check(tuple((x + y) % 2 for x, y in zip(e1, e2)), e3)
    check([v for v in MASKS if mat_vec(S, v) == v == mat_vec(T, v)], [e0])
    # Compare the generated action to all permutations of the three nonzero masks.
    words = [mat_mul(a, b) for a in (I, S) for b in (I, T, mat_mul(T, T))]
    images = {tuple(mat_vec(m, v) for v in MASKS) for m in words}
    check(len(images), 6)
    for word in images:
        check(word[0], e0)
        check(set(word), set(MASKS))
    for v in MASKS:
        check(mat_vec(mat_mul(S, S), v), v)
        check(mat_vec(mat_mul(mat_mul(T, T), T), v), v)
        check(mat_vec(mat_mul(mat_mul(S, T), S), v), mat_vec(mat_mul(T, T), v))
        check(capacity(v), capacity(mat_vec(S, v)))
    orbits = {frozenset((v, mat_vec(S, v))) for v in MASKS}
    check(orbits, {frozenset((e0,)), frozenset((e1, e2)), frozenset((e3,))})
    scene = tuple(sorted(capacity(min(o)) for o in orbits))
    check(scene, (9, 11, 13))
    check((sum(scene), sum(map(capacity, MASKS))), (33, 44))
    # The toral action need not descend to this swap quotient.
    check(mat_vec(S, e1), e2)
    check((capacity(mat_vec(T, e1)), capacity(mat_vec(T, e2))), (11, 13))

    check([signed_return(n) for n in range(1, 6)], [1, -1, 4, -5, 11])
    counts = [fix_count_toral(n) for n in range(1, 9)]
    check(counts, [1, 1, 4, 5, 11, 16, 29, 45])

    def above(bound):
        return next((n, size) for n, size in enumerate(counts, 1) if size > bound)

    check(above(8), (5, 11))
    check(above(8), next((n, size) for n, size in enumerate(counts, 1) if size >= 9))
    check([b for b in range(16) if above(b) == (5, 11)], list(range(5, 11)))
    check((above(4), above(11)), ((4, 5), (6, 16)))
    _, m = above(8)
    check((m - 2, m, m + 2), scene)
    check(Fraction(sum(x * x for x in scene), sum(scene) ** 2), Fraction(371, 1089))
    print("PASS swap capacities 9,11,13 / inventory 44 / T separates one swap orbit")
    print("PASS first return above 8 is 11 at n=5 / controls above 4 and 11 give 5 and 16")


if __name__ == "__main__":
    main()
