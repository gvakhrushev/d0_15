"""Д8. Продольная проба и угловая разность по двум действительным порядкам."""

from itertools import product
from math import prod
import sympy as s
from sympy.polys.matrices import DomainMatrix
from check_cone import block
from check_static import P
from check_symbol import axes, eye, formula, paths, skew

ii = s.I
eta = s.diag(1, -1, -1, -1)


def trigonometry(q):
    """q=exp(-ik/2)."""
    return (
        s.Matrix([s.expand((x**-2 - x**2) / (2 * ii)) for x in q]),
        [s.expand((x**-2 + x**2) / 2) for x in q],
        [s.expand((1 / x + x) / 2) for x in q],
        [s.expand((1 / x - x) / (2 * ii)) for x in q],
    )


def mixed(q, D, phi):
    """Mixed derivatives from 48 actual paths before using (2),(3)."""
    A = D - phi * eye
    t = s.Symbol("t")
    et = eye + t * A
    # Derivative of the determinant times two inverse frames, A generic.
    det1 = et.det(method="berkowitz").diff(t).subs(t, 0)
    assert s.expand(det1 - s.trace(A)) == 0
    basis = [det1 * x - A * x - x * A.T for x in skew]
    out = s.zeros(24, 1)
    probe = s.zeros(4, 1)
    for i, j, a, b in paths():
        p = s.zeros(4, 1)
        weight = s.Rational(a * b, 8)
        for r, sign in [(i, a), (j, b), (i, -a), (j, -b)]:
            end = p + sign * eye[:, r]
            angle = prod(q[column] ** int(p[column] + end[column]) for column in axes)
            for n, x in enumerate(basis):
                out[6 * r + n] += 2 * weight * sign * angle * x[i, j]
            plus = prod(q[column] ** int(-2 * p[column]) for column in axes)
            other = prod(q[column] ** int(-2 * end[column]) for column in axes)
            v = weight * sign * (plus + other) / 2
            probe[j] += v * D[i, r]
            probe[i] -= v * D[j, r]
            p = end
    return out, probe


def compact(angles, D, phi):
    sn, C, ch, _ = angles
    d = s.diag(*[(1 + val) / 2 for val in C])
    ang = s.zeros(24, 1)
    for j, (n, x) in product(axes, enumerate(skew)):
        y = (s.trace(D) - 2 * phi) * x - D * x - x * D.T
        ang[6 * j + n] = -2 * ii * ch[j] * (sn.T * y)[j]
    return ang, ii * (d * D.T * sn - s.trace(d * D) * sn)


def laurent():
    D = s.Matrix(4, 4, s.symbols("x:16"))
    phi = s.Symbol("phi")
    q = s.symbols("q:4", nonzero=True)
    direct = mixed(q, D, phi)
    short = compact(trigonometry(q), D, phi)
    for a, b in zip(direct, short):
        assert (a - b).applyfunc(s.expand).is_zero_matrix
    print("48 loops: mixed derivatives K, y versus 16 D and phi, exact Laurent identity")


def system(g, q, straight=True):
    angles = trigonometry(q)
    delta = s.diag(*[s.expand(2 * c - 2) for c in angles[1]])
    mat = formula(g, *angles)[:, 1:]
    X = s.symbols("u:42")
    rows = [s.zeros(16, 1), s.zeros(4)]
    for sector in (0, 1):
        start = 21 * sector
        D = s.Matrix(4, 4, X[start : start + 16])
        phi = X[start + 16]
        z = s.Matrix(X[start + 17 : start + 21])
        angular, yrows = compact(angles, D, phi)
        zrows = mat * z
        rows[0] += zrows[:16, :]
        rows[1] += (-1) ** sector * (D.T * g + g * D - 2 * phi * g)
        rows.extend([zrows[16:, :] + s.Matrix.vstack(s.zeros(1, 1), angular), yrows])
        if straight:
            rows.append(D * delta)
    flat = s.Matrix([value for row in rows for value in row])
    return flat.jacobian(X).applyfunc(s.expand)


def rank(a):
    return DomainMatrix.from_Matrix(a).rank()


def controls():
    E = s.Matrix([[1, 1, 1, 2], [1, 0, 0, 0], [0, 1, 0, 1], [0, 0, 1, 0]])
    assert E.det()
    metrics = [
        eta,
        E.T * eta * E,
        s.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]),
    ]
    for g in metrics:
        for size in range(1, 5):
            t = [s.Rational(3, 5), s.Rational(-3, 5), s.Rational(1, 7), s.Rational(1, 2)]
            q = [((1 - ii * x) / (1 + ii * x)).expand() for x in t[:size]] + [s.S.One] * (4 - size)
            assert rank(system(g, q)) == 42
    q = [(3 - 4 * ii) / 5] + [s.S.One] * 3
    no_straight = rank(system(eta, q, False))
    assert no_straight == 38, no_straight
    mat = system(eta, [-ii] * 4)
    alt = rank(mat)
    # All eight independent beginnings and one common scale survive.
    E42 = s.eye(42)
    kernel = s.Matrix.hstack(E42[:, 16] + E42[:, 37], E42[:, 17:21], E42[:, 38:42])
    assert kernel.rank() == 9 and (mat * kernel).is_zero_matrix and alt == 42 - 9
    print(
        f"two rulers: 3 metrics x 4 supports, ranks 42/42; omit straight {no_straight}; all pi {alt}"
    )


def geometry():
    m = s.Matrix(4, 4, s.symbols("m:16"))
    n = s.Matrix(4, 4, s.symbols("n:16"))
    two = (eye + m) + m * (eye + n) - 2 * (eye + m * n)
    assert (two + m * n + eye - 2 * m).applyfunc(s.expand).is_zero_matrix
    for p in range(3):
        assert (P[p] + P[(p - 1) % 3] - 2 * eye)[:, 0].is_zero_matrix
        assert max(map(abs, P[p] * P[(p + 1) % 3].T - eye)) == 2
    bounds = []
    for scale in [16, 64, 256, 1024]:
        j = 2 * scale // 5
        f0 = s.Matrix(block(1, j, scale)).T
        side = s.Matrix(block(0, j, scale)).T + s.Matrix(block(2, j, scale)).T
        val = (f0.inv() * side - 2 * s.eye(2))[:, 0]
        bounds.append(max(map(abs, val)))
    assert min(bounds) > 0
    print("endpoint identity exact; static angular gap 2; cone longitudinal gaps", *bounds)


if __name__ == "__main__":
    geometry()
    laurent()
    controls()
