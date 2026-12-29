"""THIN, ALIAS and AXIS_SAMPLE. Full rational Hessians and exact Fourier weights."""

import sympy as s
from check_resonance import full

t, z = s.symbols("c z")
Q = s.Rational
axes = range(4)
normal = (1, 0, 0, 0)
other = (0, 0, 0, 1)
both = (1, 0, 0, 1)


def symbol(g, d, c, sine):
    assert c * c + sine * sine == 1
    scale = s.diag(*([1 / sine] * 16 + [1] * 24 + [1 / sine] + [1] * 4))
    return scale * full(g, [j * sine for j in d], [1 + (c - 1) * j for j in d]) * scale


def pencil(g, d):
    A = symbol(g, d, Q(0), Q(1))
    B = (symbol(g, d, Q(3, 5), Q(4, 5)) - A) * Q(5, 3)
    assert A - Q(3, 5) * B == symbol(g, d, Q(-3, 5), Q(4, 5))
    assert B[:41, :41].is_zero_matrix
    return A, B


def alias(g, d):
    A, B = pencil(g, d)
    H = A + B
    q = (s.Matrix(d).T * g.inv() * s.Matrix(d))[0]
    if not q:
        assert H.rank() < 35
        return s.Integer(0)
    assert (H.rank(), H[16:, 16:].rank()) == (35, 29)

    def determinants(x):
        K = A + x * B
        hplus = -(H.T * K).charpoly().all_coeffs()[35]
        hminus = K[16:, 16:].det(method="domain-ge")
        return hplus, hminus

    values = [determinants(j) for j in range(9)]
    polys = [s.interpolate([(j, r[k]) for j, r in enumerate(values)], t) for k in (0, 1)]
    for c in (Q(1, 7), Q(-3, 5)):
        assert tuple(p.subs(t, c) for p in polys) == determinants(c)
    p = s.expand(q * q * values[1][1] * polys[0] * polys[1])
    assert p.subs(t, 1) > 0 and s.degree(p, t) <= 16
    if d in (normal, other):
        axis = d.index(1)
        assert not s.degree(polys[0], t)
        qg = q * g[axis, axis]
        assert s.expand(polys[1] / values[1][1] - (1 + (1 - qg) * (1 - t) ** 2 / 3) ** 3) == 0
    return p


def test():
    g = s.diag(1, -1, -1, -2)
    rec = s.Matrix([[-7, 2, 0, 0], [2, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]])
    curved = s.Matrix([[1, 2, -1, 0], [0, 1, 2, -1], [0, 0, 1, 0], [1, 1, 1, 2]])
    assert curved.det() != 0
    curved = curved.T * g * curved
    light = s.diag(-1, -1, -1, -1)
    light[0, 0] = light[3, 3] = 0
    light[0, 3] = light[3, 0] = 1
    for chart, G in enumerate([g, rec, curved, light]):
        polys = [alias(G, b) for b in (normal, other, both)]
        norm = sum(p.subs(t, 1) for p in polys)
        assert norm > 0
        if chart == 0:
            assert polys[2].subs(t, Q(1, 7)) == 0
            A, B = pencil(G, both)
            assert (A + B / 7).rank() == 34
        if chart == 1:
            assert polys[0].subs(t, Q(-1, 2)) == 0
        if chart == 3:
            assert polys[:2] == [0, 0]
        weights = []
        for p in polys:
            w = s.expand(p.subs(t, (z + 1 / z) / 2) / norm)
            a = {j: w.coeff(z, j) for j in range(-16, 17)}
            assert all(a[j] == a[-j] for j in a)
            assert s.expand(sum(a[j] * z**j for j in a) - w) == 0
            weights.append(a)
        assert sum(sum(a.values()) for a in weights) == 1
        # A true odd period with collisions between the three directions.
        N = 39
        total = sites = 0

        def get(b, k):
            return weights[b].get((k + N // 2) % N - N // 2, 0)

        for u in range(N):
            for v in range(N):
                x = N * (get(0, u) + get(1, v) + get(2, u + v))
                total += x
                sites += int(bool(x))
        assert total == N * N
        print(
            "chart",
            chart,
            "degrees",
            *[s.degree(p, t) if p != 0 else "null" for p in polys],
            "mean 1, nonzero residues",
            sites,
            flush=True,
        )
    A, B = pencil(rec, normal)
    K = A - B / 2
    assert K.rank() == 35 and K[16:, 16:].rank() == 26
    ker = s.Matrix.hstack(*K[16:, 16:].nullspace())
    assert ker[-4, :].is_zero_matrix and ker[-3:, :].rank() == 3
    assert any(ker[k, b] for k in range(6, 18) for b in range(3))
    print("Order three: rank 35+26, three transverse origins. Removal in all three components.")
    # At z^3=1 != 1 the scalar polynomial has c=-1/2.
    w = s.expand((1 - Q(4, 9) * (1 - (z + 1 / z) / 2) ** 2))
    assert s.rem(s.expand(w * z**2), z**2 + z + 1, z) == 0 and w.subs(z, 1) == 1
    # If q>0, q*g00<=1. Check a non-orthogonal chart explicitly.
    time = s.Matrix([[1, 2, 0, 0], [2, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    A, B = pencil(time, normal)
    H = A + B
    for c in [Q(-1, 2), Q(1, 7), Q(3, 5)]:
        W = A + c * B
        assert (W.rank(), W[16:, 16:].rank()) == (35, 29)
        assert (
            W[16:, 16:].det(method="domain-ge")
            == H[16:, 16:].det(method="domain-ge") * (1 + Q(4, 15) * (1 - c) ** 2) ** 3
        )
        ker = s.Matrix.hstack(*W.nullspace())
        assert ker[22:34, :].is_zero_matrix and ker[-4:, :].is_zero_matrix
    print("Timelike, oblique: ranks 35+29 with both tangential edge blocks and all origins zero.")


if __name__ == "__main__":
    test()
