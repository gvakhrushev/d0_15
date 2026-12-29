"""Independent contractions in the static example, before thresholding."""

from functools import lru_cache
from itertools import permutations, product

import sympy as sp

from check_record import add, axes, generators, unit, zero
from check_static import P

eta = sp.diag(1, -1, -1, -1)
f, h, beta = sp.symbols("f h beta", positive=True)


def ricci(conserved):
    t, x, y, z = xs = sp.symbols("t x y z", real=True)
    w = 1 + beta * (x + y + z)
    g = sp.diag(w**-3, *([-(w**3)] * 3))
    inv = sp.diag(w**3, *([-(w**-3)] * 3))

    if conserved:
        w = 1 + beta * x
        g = sp.diag(w**-3, -w, -(w**3), -(w**3))
        inv = sp.diag(w**3, -(w**-1), -(w**-3), -(w**-3))
    volume = w ** (2 if conserved else 3)

    @lru_cache(None)
    def gamma(i, j, k):
        return inv[i, i] * (g[i, k].diff(xs[j]) + g[i, j].diff(xs[k]) - g[j, k].diff(xs[i])) / 2

    def curvature(u, v):
        value = 0
        for i in axes:
            value += gamma(i, u, v).diff(xs[i]) - gamma(i, u, i).diff(xs[v])
            for j in axes:
                value += gamma(i, u, v) * gamma(j, i, j) - gamma(i, v, j) * gamma(j, u, i)
        return sp.factor(value)

    ric = sp.Matrix(4, 4, curvature)
    r00 = ric[0, 0]
    phi = -sp.log(w) / 2
    wave = sum((volume * inv[i, i] * phi.diff(xs[i])).diff(xs[i]) for i in axes) / volume
    if conserved:
        assert sp.factor(r00) == 0 and sp.factor(wave) == 0
    else:
        assert sp.cancel(r00 - 9 * beta**2 / (2 * w**8)) == 0
        assert sp.cancel(wave + 3 * beta**2 / (2 * w**5)) == 0
    assert phi.diff(t) == 0
    d = sp.Matrix([phi.diff(xi) for xi in xs])
    trace_reversed = ric - 6 * d * d.T
    residual = (trace_reversed - g * sp.trace(inv * trace_reversed) / 2).applyfunc(sp.factor)
    if conserved:
        expected = sp.diag(-3 * w**-6, -3 * w**-2, 3, 3) * beta**2
    else:
        expected = sp.zeros(4)
        expected[1:, 1:] = (9 * sp.eye(3) - 6 * sp.ones(3)) * beta**2 / w**2
    assert (residual - expected).applyfunc(sp.factor) == sp.zeros(4)
    for j in axes:
        divergence = 0
        for i in axes:
            term = residual[i, j].diff(xs[i])
            for k in axes:
                term -= gamma(k, i, i) * residual[k, j] + gamma(k, i, j) * residual[i, k]
            divergence += inv[i, i] * term
        assert sp.factor(divergence + 6 * wave * d[j]) == 0
        if conserved:
            assert sp.factor(divergence) == 0
        else:
            assert sp.factor(divergence + int(j != 0) * sp.Rational(9, 2) * beta**3 / w**6) == 0
    if conserved:
        print(
            "all 16 metric equations: residual=diag(-3/f^6,-3/f^2,3,3) beta^2, divergence=wave(Phi)=0"
        )
    else:
        print(
            "all 16 metric equations: residual 0mu=0 and ij=(9 delta_ij-6) beta^2/f^2; divergence=-6 wave(Phi) dPhi"
        )
        print("from Levi-Civita connection: 2 f^8 Ric00=9 beta^2, 2 f^5 wave(Phi)=-3 beta^2")


def start_rotation(p, x, i, s):
    if i != 0:
        return unit
    return P[(p + sum(x) - (s < 0)) % 3]


def angular(p, conserved):
    # A freely variable left logarithmic increment on one positive edge.
    # Independent formal spatial and temporal pair weights, det(E)/(E_i E_j).
    for direction in axes:
        data = [sp.zeros(4) for _ in range(6)]
        for i, j in permutations(axes, 2):
            if direction not in (i, j):
                continue
            for s, t in product((-1, 1), repeat=2):
                # All four starts in both orders, including shifted starts.
                for side in (0, 1):
                    if direction == i:
                        x = add(add(zero, i, int(s < 0)), j, -side * t)
                    else:
                        x = add(add(zero, j, int(t < 0)), i, -side * s)
                    # Recompute from the exact four factors, without a grouping by signs.
                    chain = []
                    marker = []
                    loc = x
                    for a, u in ((i, s), (j, t), (i, -s), (j, -t)):
                        r = start_rotation(p, loc, a, u)
                        end = add(loc, a, u)
                        if a == direction and (loc if u > 0 else end) == zero:
                            marker.append((len(chain), u))
                        chain.append(r)
                        loc = end
                    assert loc == x and len(marker) == 1
                    m, sg = marker[0]
                    left = right = unit
                    for r in chain[:m]:
                        left = left * r
                    for r in chain[m + 1 :]:
                        right = right * r
                    turn = left * chain[m] * right
                    assert turn * eta == (turn * eta).T
                    factor = (f + beta * h * sum(x[1:])) ** 3 if 0 in (i, j) else 1
                    if conserved:
                        powers = (-3, 1, 3, 3)
                        exponent = (4 - powers[i] - powers[j]) // 2
                        factor = (f + beta * h * x[1]) ** exponent
                    for k, gen in enumerate(generators):
                        change = gen * chain[m] if sg > 0 else -chain[m] * gen
                        diff = left * change * right * eta
                        data[k][i, j] += factor * s * t * (diff[i, j] - diff[j, i])
        assert all(sp.cancel(sum(q)) == 0 for q in data)


def displacement(p, shear, conserved):
    mat = sp.eye(4)
    if shear:
        mat[(1, 2) if conserved else (2, 1)] = 1
    diag = sp.diag(f ** (-sp.Rational(3, 2)), *[f ** sp.Rational(3, 2)] * 3)
    if conserved:
        diag[1, 1] = sp.sqrt(f)
    inv = mat.inv() * diag.inv()
    coeff = sp.zeros(4, 1)
    for i, j in permutations(axes, 2):
        for s, t in product((-1, 1), repeat=2):
            x = zero
            rot = unit
            shift = sp.zeros(4, 1)
            for a, u in ((i, s), (j, t), (i, -s), (j, -t)):
                end = add(x, a, u)
                old = tuple(mat * sp.Matrix(x))
                new = tuple(mat * sp.Matrix(end))
                d0 = f + beta * h * sum(old[1:])
                d1 = f + beta * h * sum(new[1:])
                col0 = (d0**-2 if a == 0 else d0) * mat[:, a]
                col1 = (d1**-2 if a == 0 else d1) * mat[:, a]
                if conserved:

                    def col(t):
                        x = f + beta * h * t
                        return sp.diag(x**-2, 1, x, x) * mat[:, a]

                    col0, col1 = col(old[1]), col(new[1])
                r = start_rotation(p, old, a, u)
                shift += u * rot * (col0 + r * col1) / 2
                x, rot = end, rot * r
            assert x == zero
            w = inv * shift
            coeff += s * t * (w[i] * inv[j, :].T - w[j] * inv[i, :].T)
    result = diag.det() * sp.sqrt(f) * coeff / (32 * h)
    if shear:
        val = (6 if p == 2 else -3) * beta * f ** sp.Rational(7, 2) / 16
        if conserved:
            val = (2 if p == 0 else -1) * beta * f ** sp.Rational(5, 2) / 16
        assert sp.simplify(result[0] - val) == 0
    else:
        expected = beta * sp.sqrt(f) * ((1 - (beta * h / f) ** 2) ** -2 - 1) / 2
        assert sp.simplify(result[0]) == 0
        assert sp.simplify(result[1] - expected) == 0
        assert all(sp.simplify(x - (0 if conserved else expected)) == 0 for x in result[2:])


def branch_projection():
    rho = sp.symbols("rho")
    v = sp.Matrix(sp.symbols("v1:4"))
    forms = [
        sp.Matrix([[1, 1, 0], [0, 1, 1], [0, 0, 1]]),
        sp.Matrix([[1, 0, 0], [0, 1, 0], [1, 0, 1]]),
        sp.Matrix([[-1, -1, -1], [-1, -1, 0], [0, 1, -1]]),
    ]
    diff = sp.Matrix([[1, -1, 0], [0, 1, -1]])
    for idx, a in enumerate(forms):
        assert a.det() == 1
        w = a.multiply_elementwise(a.inv().T)
        col = [sum(a[:, j]) for j in range(3)]
        sig = [(r + 1) % 3 - 1 for r in col]
        assert 0 not in sig
        grad = sp.Matrix(3, 3, lambda i, k: rho if i == k else rho - v[k])
        ell = sp.Matrix(
            [sum(w[i, j] * sig[j] * (grad * a)[i, j] for j in range(3)) for i in range(3)]
        )
        for p in range(3):
            coeff = 0
            for i, j, s, t in product(range(3), range(3), (-1, 1), (-1, 1)):
                q = (p - (s < 0)) % 3
                q2 = (q + t * col[j]) % 3
                if i != q and i != q2:
                    coeff += w[i, j] * s * (1 + t * h * (grad * a)[i, j] / 2)
            target = sum((1 - 3 * int(i == (p + 1) % 3)) * ell[i] for i in range(3))
            assert sp.expand(2 * coeff - h * target) == 0
        if idx == 0:
            assert ell == sp.Matrix([rho, v[0] - 2 * rho, v[1] - 2 * rho])
        if idx == 1:
            assert ell == sp.Matrix([v[2] - 2 * rho, rho, rho])
        if idx == 2:
            mat = sp.Matrix([[0, 2, -2], [-3, 0, 1], [1, 1, 0]])
            assert sp.expand(ell - rho * sp.Matrix([1, -5, 1]) + mat * v) == sp.zeros(3, 1)
            assert (diff * mat).rank() == 2 and diff * mat * sp.Matrix([-1, 9, 5]) == sp.zeros(2, 1)
    print(
        "three unimodular changes: signed phase sums and direction derivatives coincide; last kernel (-1,9,5)"
    )


if __name__ == "__main__":
    branch_projection()
    ricci(False)
    ricci(True)
    for p, variant in product(range(3), (False, True)):
        angular(p, variant)
        for mode in (False, True):
            displacement(p, mode, variant)
    print(
        "two metrics x 3 phases: 24 angular zeros each; all 48 shifts; shear coefficients (-3,-3,6) and (2,-1,-1)"
    )
