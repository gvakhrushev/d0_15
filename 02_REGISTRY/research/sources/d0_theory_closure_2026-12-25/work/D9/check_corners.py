"""Exact checks on two deliveries and all four matrix columns."""

from itertools import permutations, product
import sympy as s

axes = range(4)
eye = s.eye(4)
eta = s.diag(1, -1, -1, -1)
half = s.Rational(1, 2)
h = s.Rational(1, 64)


def boost(i, a):
    v = eye.copy()
    a = s.Rational(a)
    v[0, 0] = v[i, i] = half * (a + 1 / a)
    v[0, i] = v[i, 0] = half * (a - 1 / a)
    assert v.T * eta * v == eta
    return v


def affine(rot, delta):
    return rot.row_join(delta).col_join(s.Matrix([[0, 0, 0, 0, 1]]))


def frame(tag):
    return eye + tag * s.Matrix([[0, 1, 1, 2], [1, 0, -1, 2], [-1, 2, 0, -1], [1, 2, 0, 0]]) / 64


def step(r, e, f, ratio, direction):
    b = ratio * r
    return affine(b, half * h * (e + b * f) * direction)


def read(e, y, loop):
    return (loop * eta.col_join(y.T) * e.inv().T)[:4, :]


def paths(i, j, strength, time_sign):
    r = boost(1, strength)
    z = boost(2, 3)
    v = boost(3, 5)
    c = s.diag(time_sign, time_sign, 1, 1)
    r = c * r
    # A uniform choice of paths. The first realization of w is j then i.
    a = eye.copy()
    a[:, i] = u = eye[:, i] + eye[:, j]
    a[:, j] = t = -eye[:, i]
    assert a.det() == 1
    e, f, g, m = tuple(frame(k) for k in (1, 2, 3, 4))
    y = s.Matrix([2, 1, -4, 3]) / 7
    f1 = step(r * z, e, f, s.Rational(3, 2), u)
    f2 = step(z.inv(), f, m, s.Rational(5, 3), t)
    g1 = step(v.inv(), e, g, s.Rational(7, 2), t)
    g2 = step(v * r, g, m, s.Rational(5, 7), u)
    loop = f1 * f2 * (g1 * g2).inv()
    assert loop[:4, :4] == eye
    assert loop[:4, 4] != s.zeros(4, 1)
    left = read(e * a, y, loop)
    right = read(e * a, y, loop.inv())
    assert left != right and half * eta * (left + right) * a.T == e.inv().T

    # No cancellation at a generic non-flat corner. Test the rank-one identity.
    loop = f1 * f2 * (g1 * step(v * z * r, g, m, s.Rational(5, 7), u)).inv()
    first = read(e, y, loop)
    second = read(e, y, loop.inv())
    residual = eta * e.inv().T - first * e.T * eta * second
    assert residual == loop[:4, 4] * (e.inv() * y).T * (eye - e.T * eta * second)
    assert residual.rank() <= 1
    rot = loop[:4, :4]
    shift = loop[:4, 4]
    origin = e.inv() * y
    # The two orders and the cancellation used in Theorem 4, sections 3-4.
    d = second * e.T * eta
    assert eye + rot == (first + rot * second) * e.T * eta
    aux = eta * (shift - y * (shift.dot(eta * shift) / 2))
    diff = aux * (eta * y).T
    assert eta - d.T * eta * d == diff + diff.T
    cross = e.inv() * (rot.inv() * shift + shift) * origin.T
    assert first.T * eta * first - second.T * eta * second == cross + cross.T

    # Use original axes for an actual closed plaquette. Check the entire
    # affine translation, including the first and last endpoint separately.
    b1, b2 = eye[:, i], eye[:, j]
    edges = (b1, b2, -b1, -b2)
    frames = (e, f, m, g, e)
    rulers = (s.Integer(3), s.Integer(7), s.Integer(11), s.Integer(5), s.Integer(3))
    rots = (r * z, z.inv(), (v * z * r).inv(), v)
    complete = s.eye(5)
    angle = eye
    parity = [s.zeros(4, 1), s.zeros(4, 1)]
    sides = (s.zeros(4, 1), *edges, s.zeros(4, 1))
    for idx in range(5):
        parity[idx % 2] += (
            h * rulers[idx] / (2 * rulers[0]) * angle * frames[idx] * (sides[idx] + sides[idx + 1])
        )
        if idx < 4:
            complete = complete * step(
                rots[idx], frames[idx], frames[idx + 1], rulers[idx + 1] / rulers[idx], edges[idx]
            )
            angle = angle * rots[idx]
    assert complete[:4, 4] == parity[0] + parity[1]
    assert complete[:4, :4] == angle and angle.T * eta * angle == eta


def roots():
    for i, j in permutations(axes, 2):
        a, b = eye[:, i], eye[:, j]
        c, d = [eye[:, k] for k in axes if k not in (i, j)]
        for t in (c, d, a + c, b + c):
            for shift in (s.zeros(4, 1), *map(lambda k: eye[:, k], axes)):
                w = a + b + shift + t
                assert any(
                    abs(w[r] * t[ell] - w[ell] * t[r]) == 1 for r, ell in permutations(axes, 2)
                )
    x = s.symbols("B", nonzero=True)
    v = s.Matrix([[1, n, x**n, n * x**n, x ** (-n), n * x ** (-n)] for n in range(-3, 3)])
    q = s.factor(v.det() / ((x - 1) ** 12 * (x + 1) ** 4))
    assert q.as_coeff_exponent(x)[0] in (1, -1)
    # Polynomial coefficients after the two central differences.
    assert (
        s.cancel(
            (x**2 - 1) ** 14 / ((x - 1) ** 12 * (x + 1) ** 4 * (x - x ** (-1)) ** 2)
            - x**2 * (x + 1) ** 8
        )
        == 0
    )
    print(f"active tests: 240 primitive pairs; confluent determinant unit={q}; order=14")


def charge_poles():
    # Vary only one independent angular coordinate: every relevant denominator
    # clears the exact price polynomial of degree two.
    fixture = frame(3)
    y = s.Matrix([1, -2, 3, -1])
    k = s.symbols("k", real=True)
    initial = (boost(1, 5) - eye) * (boost(1, 5) + eye).inv() * 2
    denominator = 0
    for i, j in permutations(axes, 2):
        if i >= j:
            continue
        skew = (eye[:, i] * eye[j, :] - eye[:, j] * eye[i, :]) * eta
        cur = initial + k * skew
        d = s.factor((eye - cur / 2).det())
        r = (eye - cur / 2).inv() * (eye + cur / 2)
        w = step(r, fixture, frame(4), s.Rational(11, 7), eye[:, 0])
        for path in (w, w.inv()):
            f = read(fixture, y, path)
            for val in f:
                assert s.degree(s.cancel(val * d), k) <= 2
            pts = sum(f)
            for eps in (s.Rational(1, 64**6), s.Rational(1, 256**6)):
                diff = (
                    d.subs(k, eps) * (pts.subs(k, eps) - pts.subs(k, 0))
                    - d.subs(k, -eps) * (pts.subs(k, -eps) - pts.subs(k, 0))
                ) / (2 * eps * d.subs(k, 0))
                assert diff == pts.diff(k).subs(k, 0)
                denominator += 1
    print(f"{denominator} exact angular secant pairs on both orientations")


if __name__ == "__main__":
    for (i, j), strength, sign in product(permutations(axes, 2), (2, 2**36), (-1, 1)):
        paths(i, j, strength, sign)
    print("48 affine corners: shift nonzero, inverse frame and rank-one identity exact")
    print("48 ordered loops: Gram cancellation, reversal and even/odd translation exact")
    roots()
    charge_poles()
