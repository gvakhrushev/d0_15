"""Read all 74 consistency conditions on one stored §7 record, over rationals.

No variation of the record, price, numerical derivative of the field action
or field equation is used to form the comparisons. The inputs to replay()
come from the existing examples. They are not an argument for their necessity.
Run from the repository root with python3 -B.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

import sympy as sp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "sources" /
                       "d0_gr_2026-11-18" / "followups" / "2026-12-18"))
import check_gr_execution as execution

axes = range(4)
measures = range(2)
signs = (-1, 1)
zero = (0, 0, 0, 0)
eta = sp.diag(1, -1, -1, -1)
identity = sp.eye(4)
basis = [sp.Matrix(t).applyfunc(int) for t in execution.scene.old.bases]


def require(test, message):
    if not test:
        raise AssertionError(message)


def move(x, r, s):
    return tuple(a + s * (j == r) for j, a in enumerate(x))


def cayley(k):
    return (identity - k / 2).inv() * (identity + k / 2)


def relative(e, v):
    """C_i when e is the i-th column and v is already a frame vector."""
    return (e * v.T - v * e.T) * eta


def compare(n, read, widths=None):
    """Extract four arrays from one common record. Nodes have even addresses.
    Read only the six coefficients belonging to each actual midpoint.
    """
    h = sp.Rational(1, n)
    m = n**6 if widths is None else widths

    @lru_cache(None)
    def integers(x):
        word = tuple(read(x))
        require(len(word) == 74 and all(int(j) == j for j in word), "old integers")
        return tuple(map(int, word))

    @lru_cache(None)
    def node(x):
        w = integers(x)
        e = sp.Matrix(4, 4, w[:16]) / m
        ell = tuple(sp.Rational(k, m) for k in w[64:66])
        y = tuple(sp.Matrix(w[66+4*a:70+4*a]) / m for a in measures)
        require(e.det() > 0 and min(ell) > 0, "common chart")
        return e, ell, y

    @lru_cache(None)
    def link(x, i, s):
        y = move(x, i, 2*s)
        e, l, v = node(x)
        f, p, u = node(y)
        row = integers(move(x, i, s))
        affine = []
        angle = sp.zeros(4)
        for a in measures:
            j = 16 + 24*a + 6*i
            k = s * sum((r*b for r, b in zip(row[j:j+6], basis)), sp.zeros(4)) / m
            require(k.T * eta + eta * k == sp.zeros(4), "Lorentz generators")
            shift = relative((e[:, i] + f[:, i]) / 2, (v[a] + u[a]) / 8)
            angle += (k - s * h * shift) / 2
            b = (p[a] / l[a]) * cayley(k)
            delta = s * h * (e[:, i] + b * f[:, i]) / 2
            g = sp.eye(5)
            g[:4, :4] = b
            g[:4, 4] = delta
            affine.append(g)
        return y, (*affine, cayley(angle))

    z = zero
    e, ell, v = node(z)
    volume, dual = e.det(), eta * e.inv().T
    w = sp.zeros(4, 2)
    currents, unit = [], []
    for a in measures:
        total = 0
        for i in axes:
            for s in signs:
                f, p, u = node(move(z, i, 2*s))
                w[i, a] += s * (p[a] - ell[a]) / ((p[a] + ell[a]) * h)
                total += s * f.det() * (f.inv() * u[a])[i] / (8*h*volume)
        currents.append(total)
        unit.extend(e.T * eta * v[a] / 4 - w[:, a])

    origin = []
    angular = sp.zeros(4)
    curvature = {}
    for i, j in combinations(axes, 2):
        flux = [sp.zeros(5), sp.zeros(5), sp.zeros(4)]
        for s, t in product(signs, repeat=2):
            x = z
            loops = [sp.eye(5), sp.eye(5), sp.eye(4)]
            for r, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                x, edges = link(x, r, sign)
                loops = [a*b for a, b in zip(loops, edges)]
            require(x == z, "closed sequence of receipts")
            for c, r in enumerate(loops):
                flux[c] += (s*t) * (r - r.inv()) / (8*h*h)
        for a in measures:
            origin.extend(flux[a][:4, 4])
        require(flux[2].T * eta + eta * flux[2] == sp.zeros(4), "skew flux")
        curvature[i, j], curvature[j, i] = flux[2], -flux[2]
        angular[:, j] += flux[2] * dual[:, i]
        angular[:, i] -= flux[2] * dual[:, j]

    require(any(any(b) for b in curvature.values()), "nonzero curvature in replay")
    correction, by_origin = sp.zeros(4), sp.zeros(4)
    for a in measures:
        field = dual * w[:, a]
        c = [relative(e[:, i], field) for i in axes]
        change = sum((c[i] * dual[:, i] for i in axes), sp.zeros(4, 1))
        require(change == -3*field, "relative change from four old issues")
        correction += change * w[:, a].T
        by_origin -= 3*v[a]*w[:, a].T/4
        length = (field.T * eta * field)[0]
        for i, j in curvature:
            curvature[i, j] -= (3*(w[j, a]*c[i] - w[i, a]*c[j])
                                  - length * bivector(e[:, i], e[:, j])) / 2
    tensor = cyclic_response(e, curvature)
    p = e.inv() * (angular - correction)
    require(tensor == p - sp.trace(p)*identity/2, "same 16 answers on this record")
    difference = list(angular - correction)
    blocks = [origin, unit, currents, difference]
    require(list(map(len, blocks)) == [48, 8, 2, 16], "all rows")
    require(all(val.is_Rational for row in blocks for val in row), "exact arithmetic")
    return blocks, angular, correction, tensor, angular-by_origin


def volume(z, x, y, t):
    return sp.Matrix.hstack(z, x, y, t).det(method="domain-ge")


def bivector(u, v):
    return (u*v.T - v*u.T) * eta


def cyclic_response(e, curvature):
    """Sum of the three signed two-order differences on each omitted face.
    Use the order z, F_ij e^r, e_r, e_k in the old four-list determinant.
    """
    dual = eta * e.inv().T
    def pair(i, j, k, z):
        return sum(volume(z, curvature[i, j] * dual[:, r], e[:, r], e[:, k])
                   for r in axes) / 2

    result = sp.zeros(4)
    for m in axes:
        i, j, k = (r for r in axes if r != m)
        for l in axes:
            z = e[:, l]
            result[m, l] = (-1)**m * (pair(i, j, k, z) + pair(j, k, i, z)
                                       + pair(k, i, j, z)) / e.det()
    return result



def from_issues():
    """The two independent computations use (В3) at the signed name and
    the angular moment in (В9). Keep every old polarity before summing."""
    def left(a):
        r, i, j, k = a
        return sp.Matrix([[r, -i, -j, -k], [i, r, -k, j],
                          [j, k, r, -i], [k, -j, i, r]])

    def skew(letter):
        return sum((c*b for c, b in zip(sp.symbols(letter + ":6"), basis)), sp.zeros(4))

    # The observation is made at a general frame vector and arbitrary test.
    f, omega = skew("f"), skew("g")
    u = sp.Matrix(sp.symbols("u:4"))
    z = sp.Matrix(sp.symbols("z:4"))
    total, direct = 0, 0
    for i in axes:
        b = identity[:, i]
        direct += eta[i, i] * volume(z, f*b, b, u) / 2
        for s in signs:
            a = s*b
            x, y = u + omega*a, f*a
            first = left(y)*left(eta*a)*x
            last = left(x)*left(eta*a)*y
            require((z.dot(first-last) - 2*volume(a, y, x, z)).expand() == 0, "two orders")
            total += eta[i, i] * z.dot(first-last) / 8
    require((total - direct).expand() == 0, "eight actual starts and both signs")
    print("old question identity checked on the full pair and single-step coefficients")

def all_components():
    """Check the cyclic sign identity on all 36 independent skew coefficients.
    No torsion symmetry, field equation or on-shell sample is used.
    """
    e = identity
    require(len(basis) == 6 and sp.Matrix.hstack(
        *(b.reshape(16, 1) for b in basis)).rank() == 6, "six independent angle tests")
    require(all(b.T*eta + eta*b == sp.zeros(4) for b in basis), "all six skew")
    coeff = sp.symbols("r:36")
    f = {}
    for c, (i, j) in enumerate(combinations(axes, 2)):
        f[i, j] = sum((val*b for val, b in zip(coeff[6*c:6*c+6], basis)), sp.zeros(4))
        f[j, i] = -f[i, j]
    ric = sp.Matrix(4, 4, lambda a, j: sum(f[i, j][i, a] for i in axes if i != j))
    r = eta * ric
    expected = -r + sp.trace(r)*e/2
    require((cyclic_response(e, f)-expected).expand() == sp.zeros(4), "all curvature terms")
    w = sp.Matrix(sp.symbols("w:4"))
    v = eta*w
    q = w.dot(v)
    c = [relative(e[:, i], v) for i in axes]
    matter = {(i, j): (3*(w[j]*c[i]-w[i]*c[j]) - q*bivector(e[:, i], e[:, j])) / 2
              for i in axes for j in axes if i != j}
    expected = -3*v*w.T + 3*q*e/2
    require((cyclic_response(e, matter)-expected).expand() == sp.zeros(4), "all unit terms")
    print("cyclic identity checked in all 16 entries")



def replay():
    from_issues()
    all_components()
    for n in (16, 32, 64, 128):
        point = (n//16+1, n//16-1, -n//16)
        read = execution.material_wave(n, [Q(1, 5), -Q(1, 7)], point, False)
        blocks, angle, corr, tensor, previous = compare(n, read)
        maxima = tuple(max(map(abs, vec)) for vec in blocks)
        require(max(maxima)*n*n < 1 and max(maxima) > 0, "finite resolution on the two fields")
        require(max(map(abs, angle)) > Q(1, 6) and max(map(abs, corr)) > Q(1, 6),
                "two separately nonzero contributions")
        require(max(map(abs, tensor))*n*n < 1, "cyclic response")
        require(max(map(abs, previous))*n*n < 1, "same limit from the old origin")
        print(n, "matter", *(float(x) for x in maxima), "angles and units",
              float(max(map(abs, angle))), float(max(map(abs, corr))),
              "cyclic", float(max(map(abs, tensor))), "using old origin", float(max(map(abs, previous))))
    vac = execution.mixed_wave(16384, 21, -125, 0, centres=True)
    blocks, angle, corr, tensor, previous = compare(16384, vac)
    require(not any(x for block in blocks for x in block) and not any(tensor) and not any(previous), "curved vacuum")
    print("curved vacuum", [max(map(abs, vec)) for vec in blocks])


if __name__ == "__main__":
    replay()
