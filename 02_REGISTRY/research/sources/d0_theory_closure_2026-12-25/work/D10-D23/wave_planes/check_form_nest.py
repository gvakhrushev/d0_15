"""Exact finite check of the new cancellations in FORM_NEST_RU."""
from itertools import combinations, product

from check_form_gauge import (
    AXES, I, Q, ZERO, add, cayley, edge, mul, scale, skew, square,
    step, sub, transpose,
)


def skew_part(a):
    return scale(Q(1, 2), sub(a, transpose(a)))


def dot(a, b):
    return sum(a[i][j]*b[i][j] for i, j in product(AXES, repeat=2))


def run():
    n, h = 3, Q(1, 4)
    verts = list(product(range(n), repeat=3))
    edges = [(x, i) for x in verts for i in AXES if edge(x, i, n)]
    faces = [(x, i, j) for x in verts for i, j in combinations(AXES, 2)
             if square(x, i, j, n)]
    o = {x: cayley(scale(Q(1, 5), skew(x))) for x in verts}
    mean = ZERO
    for a in o.values():
        mean = add(mean, scale(Q(1, len(verts)), a))
    b = {e: ZERO for e in edges}
    # The boundary of a sum of squares has zero divergence on all vertices.
    for k, (x, i, j) in enumerate(faces):
        a = scale(Q(1, 100), skew((i+1, j+1, k+1)))
        for e in ((x, i), (step(x, i), j)):
            b[e] = add(b[e], a)
        for e in ((x, j), (step(x, j), i)):
            b[e] = sub(b[e], a)
    for x in verts:
        d = ZERO
        for i in AXES:
            d = add(d, sub(b.get((step(x, i, -1), i), ZERO), b.get((x, i), ZERO)))
        assert d == ZERO
    g, s = {}, {}
    lhs = main = change = 0
    for e in edges:
        x, i = e
        y = step(x, i)
        g[e] = scale(1/h, sub(mul(o[x], transpose(o[y])), I))
        # General spatial matrices along the linear homotopy.
        B = add(b[e], scale(Q(i+1, 50), I))
        T = scale(1/h, sub(mul(mul(transpose(o[x]), add(I, scale(h, B))), o[y]), I))
        V = mul(mul(o[x], T), transpose(o[y]))
        s[e] = skew_part(V)
        assert dot(V, V) == dot(T, T) and add(g[e], V) == B
        lhs += dot(b[e], b[e])
        main += dot(b[e], V)
        change += dot(b[e], mul(scale(1/h, sub(o[y], o[x])), transpose(sub(o[y], mean))))
    assert lhs == main - change and change != 0

    def curl(a, x, i, j):
        return scale(1/h, sub(sub(a[step(x, i), j], a[x, j]),
                              sub(a[step(x, j), i], a[x, i])))
    nonzero = 0
    for x, i, j in faces:
        correction = skew_part(sub(mul(g[x, j], g[step(x, j), i]),
                                   mul(g[x, i], g[step(x, i), j])))
        assert curl(b, x, i, j) == add(curl(s, x, i, j), correction)
        nonzero += int(correction != ZERO)
    assert nonzero > 0
    print("vertices", len(verts), "edges", len(edges), "faces", len(faces))
    print("nonzero curl corrections", nonzero, "nonzero mean correction", change != 0)


if __name__ == "__main__":
    run()
