"""Exact identities for the directed sum, area observations and the reduced symbol."""

from itertools import product

import sympy as s

from check_hodge import axes, pairs, unit, wedge2

eta = s.diag(1, -1, -1, -1)
twoforms = [(0, 1), (0, 2), (0, 3), (2, 3), (3, 1), (1, 2)]
basis = s.zeros(6, 6)
for i, ij in enumerate(twoforms):
    basis[i, pairs.index(tuple(sorted(ij)))] = 1 if ij[0] < ij[1] else -1


def images(lorentz):
    assert lorentz.T * eta * lorentz == eta and lorentz.det() == 1
    assert sum(t * t for t in lorentz) == 4 * lorentz[0, 0] ** 2
    image = basis * wedge2(lorentz) * basis.T
    block = image[:3, :3]
    imag = image[3:, :3]
    assert block == image[3:, 3:] and imag == -image[:3, 3:]
    c = block + s.I * imag
    assert (c.T * c - s.eye(3)).applyfunc(s.expand).is_zero_matrix
    return c


def boosts():
    rot = s.eye(4)
    rot[1:3, 1:3] = s.Matrix([[3, -4], [4, 3]]) / 5
    turn = s.eye(4)
    turn[2:4, 2:4] = s.Matrix([[5, -12], [12, 5]]) / 13
    operators = []
    for scale in [1, 2, 7, 31]:
        h = s.Rational(scale)
        c = (h + 1 / h) / 2
        b = (h - 1 / h) / 2
        B = s.eye(4)
        B[:2, :2] = s.Matrix([[c, b], [b, c]])
        for p in (B, -B * rot, rot * B * turn, turn * rot * B * turn * rot):
            operators.append((p, images(p)))
    for (p, a), (q, b) in product(operators, repeat=2):
        rel = p.inv() * q
        block = (a.T * b).applyfunc(lambda x: s.im(s.expand(x)))
        assert sum(x**2 for x in block) == 2 * (rel[0, 0] ** 2 - 1)
    # Each undirected edge receives the contribution of two independent scales.
    x, y = s.symbols("x y", real=True)
    u, v, g, t = s.symbols("u v g t", positive=True)
    lhs = g * (u**2 * x**2 + y**2 / u**2) + t * (v**2 * x**2 + y**2 / v**2)
    rhs = 2 * (g + t) * x * y + g * (u * x - y / u) ** 2 + t * (v * x - y / v) ** 2
    assert s.expand(lhs - rhs) == 0
    print("256 relative Lorentz maps: boost norm on areas and two-ruler edge identity exact")


def half_symbol():
    v = s.Matrix(s.symbols("s:4"))
    r = s.Matrix(s.symbols("r:4"))
    A = v * r.T - r * v.T
    out = s.Matrix([A[0, 1] + A[2, 3], A[0, 2] + A[3, 1], A[0, 3] + A[1, 2]])
    C = out.jacobian(r)
    assert (C.T * C - v.dot(v) * unit + v * v.T).applyfunc(s.expand).is_zero_matrix
    assert C * v == s.zeros(3, 1)
    print("Three self-dual sums give |s|^2 I - s s^t, all polynomial coefficients exact")


def rank_test(G, angles, drop=None):
    zs = [(1 + s.I * t) / (1 - s.I * t) if t is not None else s.Integer(-1) for t in angles]
    c = s.Matrix([s.im(z) for z in zs])
    d = s.diag(*[(1 + s.re(z)) / 2 for z in zs])
    w = s.Matrix([(z - 1) * v for z, v in zip(zs, c)])
    if None not in angles:
        assert s.re(c.dot(w)) < 0
    variables = s.symbols("v:38")
    H, K = (s.Matrix(4, 4, variables[k : k + 16]) for k in (0, 16))
    a, b = variables[32:34]
    Z = s.Matrix(variables[34:])
    dg = G * H + H.T * G
    equations = list(dg - G * K - K.T * G)
    equations.extend((c * Z.T - c.dot(Z) * unit) * d)
    # Once e implies Z=0 the angular sum has vanishing discrete exterior derivative.
    R = H + K
    for i, j in pairs:
        alpha = R.T[:, i] * unit[:, j].T - unit[:, j] * R.T[:, i].T
        alpha += unit[:, i] * R.T[:, j].T - R.T[:, j] * unit[:, i].T
        for k in axes:
            r, t, u = [m for m in axes if m != k]
            equations.append(
                (1 + zs[k]) * (c[r] * alpha[t, u] + c[t] * alpha[u, r] + c[u] * alpha[r, t])
            )
    if drop != "metric":
        equations.extend(dg * w)
    if drop != "angle":
        equations.extend(G * H - H.T * G)
    for D in (H + a * unit, K + b * unit):
        equations.extend(d * D.T * c - s.trace(d * D) * c)
    matrix = s.Matrix(equations).jacobian(variables).applyfunc(s.expand)
    return matrix.to_DM().rank()


def reduced():
    null = s.ones(4, 4) - unit
    assert null.det() == -3 and null.eigenvals() == {3: 1, -1: 3}
    two = s.diag(0, 0, -1, -2)
    two[0, 1] = two[1, 0] = 1
    frames = [eta, two, null]
    frequencies = [(1, 0, 0, 0), (1, 1, 0, 0), (-2, 1, 0, -1), (1, -1, 2, 3)]
    for g, k in product(frames, frequencies):
        assert rank_test(g, k) == 38
    failures = [rank_test(null, (1, 0, 0, 0), drop) for drop in ("metric", "angle")]
    failures.append(rank_test(null, (None, 0, 0, 0)))
    assert max(failures) < 38
    print("Reduced rank 38 at 12 substitutions, including four null axes; deletion ranks", failures)


if __name__ == "__main__":
    boosts()
    half_symbol()
    reduced()
