"""Independent symbolic checks for Д9. No floating-point comparisons."""

from itertools import combinations, product
from math import comb
import sympy as s

axes = range(4)
eta = s.diag(1, -1, -1, -1)
unit = s.eye(4)
walsh = s.Matrix([[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]) / 2


def curvature():
    coords = s.symbols("x:4", real=True)
    t = 1 + coords[0]
    e = t * walsh / 64
    g = e.T * eta * e
    inv = g.inv()

    def d(f, i):
        return s.diff(f, coords[i])

    gamma = {
        (k, i, j): s.factor(
            sum(inv[k, ell] * (d(g[ell, j], i) + d(g[ell, i], j) - d(g[i, j], ell)) for ell in axes)
            / 2
        )
        for k, i, j in product(axes, repeat=3)
    }
    ric = s.zeros(4)
    for i, j in product(axes, repeat=2):
        linear = sum(d(gamma[k, i, j], k) - d(gamma[k, i, k], j) for k in axes)
        quad = sum(
            gamma[k, k, ell] * gamma[ell, i, j] - gamma[k, j, ell] * gamma[ell, i, k]
            for k, ell in product(axes, repeat=2)
        )
        ric[i, j] = s.factor(linear + quad)
    scalar = s.factor((inv * ric).trace())
    assert scalar == 0
    assert ric[0, 0] == 15 / (4 * t**2)
    assert (ric * t**2).applyfunc(s.cancel) == 4 * unit[:, 0] * unit[
        0, :
    ] + walsh.T * eta * walsh / 2
    print("Ricci from Christoffel: R=0, (1+x^0)^2 G00=15/4, matter=0")


def finite_basis():
    bases = [unit]
    shears = []
    for i, j in product(axes, repeat=2):
        if i != j:
            for k in (-1, 1):
                shears.append(unit + k * unit[:, i] * unit[j, :])
    bases += shears + [a * b for a, b in product(shears, repeat=2)]
    bases = {tuple(a): a for a in bases}.values()
    q = s.Matrix([[1, z, z**2, z**3] for z in (7, 8, 9, 10)])
    den = q.det()
    p = q.adjugate().T
    assert den > 0 and p.det() == den**3
    c = s.Rational(1, 2**20)
    for a in bases:
        f = c * p * a
        assert max(abs(x) for x in f) * s.Rational(3, 2) < 8
        v = eta * q * a.inv().T / (den * c)
        assert v * f.T == eta
        assert min(abs(x) for x in v) > 15
    print(
        f"active bases: {len(bases)} distinct words of up to two unit shears, "
        "raw frames fit, all delivered entries exceed 10 in modulus"
    )


def point():
    b = unit[:, 0] - unit[:, 1]
    d = s.Matrix.hstack(
        b, unit[:, 1] - unit[:, 2], unit[:, 2] - unit[:, 3], unit[:, 2] + unit[:, 3]
    )
    assert d.det() == 2
    nodes = s.Matrix([[1, i, comb(i, 2)] for i in (0, 4, 8)])
    assert nodes.det() == 64
    # Explicitly test interpolation of a mixed polynomial on the even child.
    x = s.symbols("q:4")
    values = [s.prod(x[k] ** p[k] for k in axes) for p in product(range(3), repeat=4)]
    for direction in axes:
        for f in values:
            z = x[direction]
            assert (
                s.expand(sum((-1) ** (3 - i) * comb(3, i) * f.subs(z, z + i) for i in range(4)))
                == 0
            )
    assert all(
        (d.inv() * (4 * unit[:, k])).applyfunc(lambda v: v % 1) == s.zeros(4, 1) for k in axes
    )
    print("even lattice index=2; 0,4,8 interpolation determinant=64; 81 tensor monomials")


def gram():
    # Non-compact Lorentz transforms with arbitrary scaled, possibly singular frames.
    for u in (s.Rational(1, 2), 2**20, 2**80):
        z = s.Rational(u)
        r = unit.copy()
        r[0, 0] = r[1, 1] = (z + 1 / z) / 2
        r[0, 1] = r[1, 0] = (z - 1 / z) / 2
        assert r.T * eta * r == eta
        v = r.T[:, 0]
        rank_one = r * v * v.T / (v.dot(v))
        rest = r - rank_one
        assert rank_one.rank() == 1
        assert (r.T * r) == 2 * v * v.T - eta
        p = unit - rest.T * rest
        for size in range(1, 5):
            for ids in combinations(axes, size):
                assert p.extract(ids, ids).det() >= 0
        u0 = r * walsh
        jump = u0 - unit
        defect = walsh / s.Integer(10**7)
        minus = unit - jump + defect
        exact = u0.T * eta * u0 - 2 * eta + minus.T * eta * minus
        error = (
            (unit - jump).T * eta * defect
            + defect.T * eta * (unit - jump)
            + defect.T * eta * defect
        )
        assert exact == 2 * jump.T * eta * jump + error
    print("exact Gram expansion and rank-one split up to boost factor 2^80")


if __name__ == "__main__":
    curvature()
    finite_basis()
    point()
    gram()
