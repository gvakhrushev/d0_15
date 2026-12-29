"""Exact finite linear-variation identity for flux_tensor §§2–3, arbitrary data with D_j V_i=0."""

from itertools import product
from fractions import Fraction as Q
from random import Random

rng = Random(9115)
zero = (0, 0)


def add(x, i, a):
    return tuple(t + a * (other == i) for other, t in enumerate(x))


def exact(q, y, sig):
    # two paths, all positive i incidences through a fixed edge incl. negative signs,
    # no use of inversion identity. Xr_j=r_i, Xr_i=-sig*r_j.
    coefficient = [0, 0]
    for a, c, order in product((-1, 1), repeat=3):
        path = [(0, a), (1, c), (0, -a), (1, -c)]
        if order < 0:
            path = [(other, -t) for other, t in path[::-1]]
        pos = zero
        for edge, (other, s) in enumerate(path):
            nxt = add(pos, other, s)
            if other == 0:
                src = tuple(-p for p in (pos if s > 0 else nxt))
                v = src
                for m, (d, t) in enumerate(path):
                    z = add(v, d, t)
                    scale = Q(s * a * c * order * t * (sig if d == 0 else 1), 2) * y[src][d]
                    coefficient[d] += scale * (q[v] * (m > edge) + q[z] * (m + 1 > edge))
                    v = z
            pos = nxt
    return coefficient


def compressed(q, y, sig):
    def D(q, x):
        return (q[add(x, 1, 1)] - q[add(x, 1, -1)]) / 2

    def C(q, x):
        return (q[add(x, 1, 1)] + q[add(x, 1, -1)]) / 2

    def A(q, x):
        return (q[x] + C(q, x)) / 2

    u = {x: b[0] for x, b in y.items()}
    v = {x: b[1] for x, b in y.items()}
    cij = cji = 0
    for a in (-1, 1):
        x = add(zero, 0, (1 - a) // 2)
        z = add(x, 0, a)
        assert D(u, x) == 0
        cij -= sig * a * (D(q, z) + D(q, x)) * (u[x] + C(u, x))
        cji += (
            2 * (A(q, z) - A(q, x)) * v[x]
            + 2 * (A(q, z) + A(q, x)) * C(v, x)
            + (D(q, z) + D(q, x)) * D(v, x)
        )
    return [cij, cji]


for k in range(2000):
    q = {x: Q(rng.randrange(2, 91)) for x in product((0, 1), (-1, 0, 1))}
    y = {x: [Q(rng.randrange(-90, 91)), Q(rng.randrange(-90, 91))] for x in q}
    for a in (0, 1):
        y[(a, 1)][0] = y[(a, -1)][0]
    for sig in (-1, 1):
        a = exact(q, y, sig)
        b = compressed(q, y, sig)
        assert a == b, (a, b, q, y)
print(
    "4000 two-path cases with arbitrary nonsymmetric q, V checked separately for both raw components"
)
