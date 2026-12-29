#!/usr/bin/env python3
"""R5 arithmetic for a specified graph, target and candidate dimensions.

Research draft. Only the equation w * 2**d = T is tested for uniqueness.
The calculation supplies no physical rule for admitting weights or carriers.

Adapted from the early vp_track10_r5_selection_audit.py (Git blob
338237288766d4fd715f4c1bb8af85953c56f64f) and the Track 10 check
vp_track10_r5_selection_boundary.py at c7ce3ebfc (Git blob
8570e260b1af5c61e5001e1bd3707e029995612d). Track 7B checks the exterior
grading. vp_delta_alpha_exact.py checks the signed difference in Q(phi).
"""

from fractions import Fraction
from itertools import combinations
from math import comb, prod

if not __debug__:
    raise SystemExit("The draft checks require assertions. Run without -O.")


def main() -> int:
    sizes = (9, 11, 13)
    vertices = sum(sizes)
    edges = sum(a * b for a, b in combinations(sizes, 2))
    assert (vertices, edges, prod(sizes)) == (33, 359, 1287)
    degrees = tuple(vertices - size for size in sizes)
    assert degrees == (24, 22, 20)

    # A mean over three zones differs from the mean over all 33 vertices.
    mean = Fraction(sum(degrees), len(sizes))
    assert mean == degrees[1] == 22
    assert sum(n * d for n, d in zip(sizes, degrees)) == 2 * edges
    assert Fraction(2 * edges, vertices) != mean
    lucas, successor = 2, 1
    for _ in range(5):
        lucas, successor = successor, lucas + successor
    middle = sizes[1]
    assert middle == lucas == 11 == 3 + 8 == 1 + 3 + 7 == vertices // 3

    # Use the unnormalized Laplacian formula in vp_scene_laplacian_spectrum_forced.py.
    # Each zone contributes its sum-zero subspace at the corresponding degree.
    # The three degrees are distinct and lie strictly between 0 and vertices.
    multiplicity = {d: n - 1 for n, d in zip(sizes, degrees)}
    assert multiplicity == {24: 8, 22: 10, 20: 12}
    d9, d11, d13 = degrees
    weight = Fraction(6, 5)
    assert Fraction(d9, d13) == Fraction(multiplicity[d13], multiplicity[d11]) == weight
    assert 1 + Fraction(1, 5) == Fraction(comb(4, 2), 5) == weight

    target = Fraction(12288, 5)
    assert weight * 2**middle == target
    # Fixed weight. The degree-22 Laplacian eigenspace has dimension 10,
    # while the degree matrix has 11 entries equal to 22.
    even = sum(comb(middle, k) for k in range(0, middle + 1, 2))
    spin = 2 ** (middle // 2)
    assert even == 2 ** multiplicity[d11] == 1024
    assert spin == 32
    assert all(weight * size != target for size in (2**sizes[0], 2**sizes[2], even, spin))

    # Fixed dimension. These six specified ratios all miss the target.
    alternatives = (
        Fraction(1), Fraction(d9, d11), Fraction(d11, d13),
        Fraction(multiplicity[d11], multiplicity[d9]),
        Fraction(sizes[2], middle), Fraction(middle, sizes[0]),
    )
    assert len(set(alternatives)) == 6
    assert all(w * 2**middle != target for w in alternatives)

    # Free weight. Lean's r5_selection_underdetermination covers arbitrary
    # rational targets and all natural d. Here we check the original finite range.
    weights = {d: target / 2**d for d in range(1, 16)}
    assert all(w > 0 and w * 2**d == target for d, w in weights.items())
    simple = {d: w for d, w in weights.items() if w.denominator <= 10}
    assert set(simple) == set(range(1, 14))
    assert [simple[d] for d in range(9, 14)] == [
        Fraction(24, 5), Fraction(12, 5), weight, Fraction(3, 5), Fraction(3, 10)
    ]

    print("K(9,11,13) | zone mean 22 | multiplicity of 22 in D = 11, in L = 10")
    print("Fixed weight 6/5 | 4 other dimensions miss | fixed d = 11 | 6 other weights miss")
    print("Free weight | d = 1..15 all match 12288/5 | denominator <= 10 exactly at d = 1..13")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
