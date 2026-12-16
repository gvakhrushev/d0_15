"""Exact finite rank witnesses at d=8, k=2. No assumption of physical reachability."""
from fractions import Fraction as F
from itertools import combinations
from math import prod


def need(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


D = 8
pairs = list(combinations(range(D), 2))
axes = [tuple((int(j == i), 0) for j in range(D)) for i in range(D)]


def pair(i, j, imaginary, sign):
    z = (0, sign) if imaginary else (sign, 0)
    return tuple(z if r == j else axes[i][r] for r in range(D))


def overlap(u, v):
    # Gaussian integer representatives. Normalize only the squared overlap.
    a = b = m = n = 0
    for (x, y), (s, t) in zip(u, v):
        a += x*s + y*t
        b += x*t - y*s
        m += x*x + y*y
        n += s*s + t*t
    return F(a*a + b*b, m*n)


def records(basis, x):
    # Orthogonal blocks of dimensions 4, 2, 2, ordered as 0, 10, 11.
    p = [overlap(u, x) for u in basis]
    need(sum(p) == 1, "incomplete measurement")
    return sum(p[4:]), sum(p[2:4]), sum(p[:2])


def joint(p, h):
    # Reweight 11 while preserving the conditional 0/10 split.
    a, b, t = p
    w = h(t)
    scale = (1-w)/(1-t) if t != 1 else 0
    q = a*scale, b*scale, w
    need(sum(q) == 1 and all(x >= 0 and (x == 0) == (y == 0)
                             for x, y in zip(q, p)), "normalization or support")
    return q


def main():
    settings = []
    for i, j in pairs:
        rest = [axes[r] for r in range(D) if r not in (i, j)]
        settings.append([axes[i], axes[j]] + rest)
    rays = axes.copy()
    for idx, (i, j) in enumerate(pairs):
        for imaginary in (False, True):
            u, v = (pair(i, j, imaginary, s) for s in (1, -1))
            rays.extend((u, v))
            # Same extra coordinate in both rank-two projectors.
            r, *tail = settings[idx][2:]
            settings.extend(([u, r, v] + tail, [v, r, u] + tail))
    need(len(rays)-D == len(settings)-len(pairs) == 2*(D*D-D), "block size")
    rays.append(tuple((int(i in (0, 1, 4)), 0) for i in range(D)))
    data = [[records(b, x) for x in rays] for b in settings]
    table = [[p[2] for p in row] for row in data]

    # The coordinate incidence Gram is 6I+J. All entries use endpoints only.
    n = len(pairs)
    for row, ij in zip(table, pairs):
        need(row[:D] == [int(i in ij) for i in range(D)], "incidence")
    for i in range(D):
        for j in range(D):
            need(sum(row[i]*row[j] for row in table[:n]) ==
                 (D-2)*(i == j)+1, "axis Gram")

    # Subtract paired rows AND columns. The bottom block is [0 | 2I]
    # after any h fixing the endpoints. Test the arguments before applying h.
    for i, (a, b) in enumerate(zip(table[n::2], table[n+1::2])):
        for j, (s, t) in enumerate(zip(a[:-1], b[:-1])):
            if j == D+2*i:
                need((s, t) == (1, 0), "positive ray")
            elif j == D+2*i+1:
                need((s, t) == (0, 1), "negative ray")
            else:
                need(s == t, "off diagonal")

    # Q01+Q23-Q02-Q13 vanishes on axes and signed pair columns for every h.
    rows = [data[pairs.index(ij)] for ij in ((0, 1), (2, 3), (0, 2), (1, 3))]
    for col in list(zip(*rows))[:D]:
        need(sorted(p[2] for p in col[:2]) == sorted(p[2] for p in col[2:]),
             "axis relation")
    for row in table[:n]:
        need(row[D:-1:2] == row[D+1:-1:2], "signed pair columns")

    # This control respects complements. Its correction is bounded by t(1-t).
    # Every original overlap is a multiple of 1/4.
    def hidden(t):
        return t + prod(t-F(i, 4) for i in range(5))

    for name, h, expected in (("linear", lambda t: t, 0),
                              ("square", lambda t: t*t, F(2, 9)),
                              ("hidden", hidden, F(5, 1296))):
        for row in data:
            for j, p in enumerate(row):
                q = joint(p, h)
                if name == "hidden" and j < len(rays)-1:
                    need(q == p, "control exposed on original rays")
        a, b, c, d = ([h(p[2]) for p in row] for row in rows)
        rel = [s+t-u-v for s, t, u, v in zip(a, b, c, d)]
        need(rel[-1] == expected, "three-coordinate witness")
        need(not any(rel[:D]) and rel[D:-1:2] == rel[D+1:-1:2],
             "relation on independent columns")
        need(any(rel[:-1]) == (name == "square"), "unsigned pair control")
        print(name, "rank >=", D*D + int(expected != 0), "defect =", rel[-1])


if __name__ == "__main__":
    main()
