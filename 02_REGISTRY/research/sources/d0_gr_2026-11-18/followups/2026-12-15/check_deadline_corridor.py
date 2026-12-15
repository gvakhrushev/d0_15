"""Exact finite deadline tests. Every address has two internal coordinates."""
from fractions import Fraction as F


def need(test, label):
    if not test:
        raise ArithmeticError(label)


def dot(x, y):
    return sum(v*y.get(key, 0) for key, v in x.items())


def cut(x, address):
    return {key: v for key, v in x.items() if key[0] == address}


def run(T, x, ticks):
    for _ in range(ticks):
        y = {}
        for src, v in x.items():
            for dst, a in T[src].items():
                y[dst] = y.get(dst, 0)+a*v
        x = {key: v for key, v in y.items() if v}
    return x


def clock(delayed, twist=False):
    # Start with disjoint cycles. Mix pairs of output addresses by real
    # rotations; all complementary columns and all return wires are kept.
    cycles = ["ABCDE", "fghi", "klmnop"] if delayed else ["ABCDE", "uvwxy"]
    edges = {a: {b: 1} for cycle in cycles for a, b in zip(cycle, cycle[1:]+cycle[:1])}

    def mix(a, b, c, s):
        left, = edges[a]
        right, = edges[b]
        edges[a], edges[b] = {left: c, right: s}, {left: -s, right: c}

    if delayed:
        mix("A", "i", F(3, 5), F(4, 5))
        mix("C", "p", F(5, 13), F(12, 13))
    else:
        mix("A", "u", F(7, 25), F(24, 25))
        mix("D", "x", F(7, 25), -F(24, 25))

    T = {}
    for a, row in edges.items():
        for i in (0, 1):
            # Internal J sends (x,y) to (-y,x). Omit it once on the side
            # rail in the last test so a selected report kills that ray.
            j, sign = (i, 1) if twist and a == "w" else (1-i, (-1)**i)
            T[a, i] = {(b, j): sign*v for b, v in row.items()}
    need(set(T) == set().union(*T.values()), "complete square operator")
    for a, col in T.items():
        for b, other in T.items():
            need(dot(col, other) == int(a == b), "full unitarity")
    return T


def layers(T, route):
    # Read the support from T, without treating an amplitude cancellation
    # as a missing edge. Intersect exact forward and backward distances.
    links = {(a, b) for (a, _), col in T.items() for (b, _), v in col.items() if v}
    left, right = [{route[0]}], [{route[-1]}]
    for _ in route[1:]:
        left.append({b for a, b in links if a in left[-1]})
        right.append({a for a, b in links if b in right[-1]})
    return [x & y for x, y in zip(left, reversed(right))]


def check(delayed, twist=False):
    T, route = clock(delayed, twist), "ABCDE"
    N = len(route)-1
    actual = layers(T, route)
    expected = [set(a) for a in (route if delayed else ("A", "Bv", "Cw", "Dx", "E"))]
    need(actual == expected, "all deadline paths from nonzero blocks")
    x = {("A", 0): F(3, 5), ("A", 1): F(4, 5)}
    axis = {("E", i): v for (_, i), v in x.items()}

    def report(y):
        if twist:
            return {k: dot(axis, y)*v for k, v in axis.items()}
        return cut(y, "E")

    target = report(run(T, x, N))
    p = dot(target, target)
    product, pinned = 1, x
    for j, (a, b) in enumerate(zip(route, route[1:]), 1):
        u, v = (cut(T[a, i], b) for i in (0, 1))
        scale = dot(u, u)
        need(scale == dot(v, v) > 0 and dot(u, v) == 0, "s_j U_j")
        product *= scale
        pinned = cut(run(T, pinned, 1), b)
        need(dot(pinned, pinned) == product, "projected path product")
        # A single cut only needs zero bypass amplitude on this input.
        through = cut(run(T, x, j), b)
        partial = report(run(T, through, N-j))
        if delayed or twist:
            need(partial == target and dot(through, through) >= p, "single cut bound")
        elif j < N:
            need(partial != target and dot(through, through) < p, "coherent bypass")
    if delayed:
        need(p == product == F(9, 169), "positive tight deadline bound")
        need(0 < target["E", 0]**2 < product, "strict bound for a smaller report")
        for step, rail, delay in ((1, "f", 4), (3, "k", 6)):
            leaked = cut(run(T, x, step), rail)
            need(leaked and report(run(T, leaked, N+delay-step)),
                 "delayed returns retained")
    elif twist:
        need(report(pinned) == target and p == product > 0, "dark alternative")
        need(cut(run(T, x, N), "E") != pinned, "alternate amplitude before projection")
    else:
        need(p == 1 and product == F(7, 25)**4 < F(1, 100), "same-length return")
    print(f"delayed={delayed} twist={twist} dim={len(T)} p={p} product={product}")


if __name__ == "__main__":
    check(True)
    check(False)
    check(False, twist=True)
