"""Exact controls for the substitution in Application.direct22 and the two losses."""
from fractions import Fraction as F
from itertools import combinations, product

from check_advice import eight
from check_gauge import packet, take
from check_palette import fifth, plan, tag
from check_port import raw, residue, stage
from check_reader import coord, counts, cut, distance, nearest, quad, r, require, show
from check_receiver import receive


def answers(h, s, t):
    return cut(h, s), cut(h - 1, t)


def direct():
    h = 22
    v = 709713147877409659981
    s, t = take(25, v)
    point = coord((s, "A"), (t, "A"))
    expected = answers(h, s, t)
    _, _, label, n, i, j = packet(h, v)
    require((label, n, i, j) == (1, 1036820, 750251, 817901))
    require(tag(plan(h, 1), *take(h, v)) == label)
    y = F(i, n), F(j, n)
    require(2 * distance(point, y) < r**24)
    require(receive(h, 1, label, y)[2] == expected)

    # Rounded, rational perturbations close to all four sides and corners.
    # The universal statement for every admissible reading is proved in Lean.
    delta = F(4822437, 10**12)
    require(quad(2 * delta) < r**24)
    tested = set()
    for a, b in product((-1, 0, 1), repeat=2):
        z = nearest((point[0] + a * delta, point[1] + b * delta), 10**14)
        require(2 * distance(point, z) < r**24)
        require(receive(h, 1, label, z)[2] == expected)
        tested.add(z)
    require(len(tested) == 9)
    # Exactly at the bound, one reading fits five incompatible answer classes.
    fifth(h, 1)
    size = counts(h) * counts(h - 1)
    require(size == 1328767776 and (size - 1).bit_length() == 31)
    print("h=22", expected, "states", size, "rational readings", len(tested),
          "common reading at equality for five profiles")


def same_low():
    a = "A" * 22
    require(take(22, 43) == (a, a))
    near = (a, "A"), (a, "A")
    far = (a, "B"), (a + "A", "B")
    # No B in either low prefix. Both lifts retain every digit of the same 43.
    for pair in (near, far):
        s, t = (show(p, 22) for p in pair)
        require((s, t) == (a, a))
        require(answers(22, s, t) == (a, a[:-1]))
    origin = coord(*near)
    require(origin == (quad(0), quad(0)))
    y = F(0), F(0)
    require(receive(22, 1, tag(plan(22, 1), a, a), y)[2] == (a, a[:-1]))
    require(2 * distance(coord(*far), y) > r**24)
    print("stage 22, integer 43, same replies, the origin fails the second measurement")


def seven():
    # A seven-valued function must identify a pair. Rule out every possible pair
    # using actual lifts on one low integer, including all hidden lower fields.
    points = {}
    for u, w in product(("AAAAAAAA", "AABBAAAA", "BAAAABBA", "BBBBBBBB"),
                        ("ABBBBBBB", "BBBBBBBB")):
        s, t = "AAAA" + u, "AAAA" + w
        value = raw(43, s, t)
        require(residue(stage(4), value) == 43 and take(12, value) == (s, t))
        message, name, *_ = eight(4, value)
        require(name == 0 and message not in points)
        points[message] = coord((s, "A"), (t, "A"))
    require(set(points) == set(range(8)))
    collisions = list(combinations(points, 2))
    require(len(collisions) == 28)
    for i, j in collisions:
        require(distance(points[i], points[j]) >= r**6, i, j)
    print("stage 4, integer 43, all 28 possible pair identifications fail")


if __name__ == "__main__":
    direct()
    same_low()
    seven()
