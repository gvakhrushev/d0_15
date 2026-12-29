"""Fourfold refinement of a period-three transverse null wave.
The actual tests at the end use the integer issued_differences, independent of the Hessian.
"""

from fractions import Fraction as Q
from itertools import combinations, permutations, product
from functools import lru_cache
from check_record import original, issued, identity, generators
import numpy as np

axes = range(4)
pairs = list(combinations(axes, 2))
shape = (12, 4, 4, 4)
zeta = np.diag([0, 0, -1, -1])
zeta[0, 1] = zeta[1, 0] = 1
unit = np.eye(4, dtype="i8")
basis = np.array(
    [(np.outer(unit[i], unit[j]) - np.outer(unit[j], unit[i])) @ zeta for i, j in pairs]
)
R0 = 10 * unit
R0[1, 0] = -1  # 10 times E_0.
R1 = np.diag([2, 0, 1, 1])  # dE_0/du.
N = np.zeros((4, 4, 4), dtype="i8")
for i in (2, 3):
    N[i, i, 0] = N[i, 1, i] = 1
epsilon = np.zeros((4, 4, 4, 4), dtype="i8")
for p in permutations(axes):
    epsilon[p] = (-1) ** sum(p[i] > p[j] for i, j in pairs)


def transpose(A):
    return A.swapaxes(-1, -2)


def polar(a, b, i, j):
    """Half of the symmetric polarization is not taken here: B(a,a) itself."""
    k, right = tuple(r for r in axes if r != i and r != j)
    return epsilon[i, j, k, right] * (
        zeta @ transpose(np.einsum("abcd,...c,...d->...ab", epsilon, a[..., k], b[..., right]))
    )


def evalrow(a, i, j):
    """[trace((dC_ij(a)[E_l])Q)]_l, stored before contraction with Q."""
    D = np.eye(16, dtype="i8").reshape(16, 4, 4)
    return polar(D, a[..., None, :, :], i, j) + polar(a[..., None, :, :], D, i, j)


def words():
    for i, j in permutations(axes, 2):
        for x, y in product((-1, 1), repeat=2):
            b = np.zeros(4, dtype=int)
            edges = []
            for k, t in ((i, x), (j, y), (i, -x), (j, -y)):
                p = b if t > 0 else b - unit[k]
                edges.append((k, t, tuple(p)))
                b = b + t * unit[k]
            yield i, j, x * y, edges


def shift(a, b):
    return np.roll(a, tuple(-x for x in b), axis=(0, 1, 2, 3))


def fields(j):
    """Real integer-valued fields for the first injection."""
    t, v, x, y = np.indices(shape)
    w = np.array((0, 2, -2))[t % 3]
    dw = np.array((2, -1, -1))[t % 3]

    def C(t):
        return np.array((1, 0, -1, 0))[t % 4]

    def S(t):
        return np.array((0, 1, 0, -1))[t % 4]

    a = np.zeros(shape + (4, 4), dtype="i8")
    b = np.zeros_like(a)
    angles = np.zeros(shape + (4, 4, 4), dtype="i8")
    for r in [2, 3]:
        src = y if r == 2 else x
        f = 3 * S(src) * ((w * C(t) + 2 * dw * S(t)) * C(v) if j % 2 == r % 2 else w)
        for u in axes:
            q = np.roll(f, -1, u) - np.roll(f, 1, u)
            assert not np.any(q % 2)
            a[..., r, u] = q // 2
        b[..., r, 5 - r] = w
        angles[..., r, :, :] = N[r] + dw[..., None, None] * N[5 - r]
    assert np.array_equal(a[::4, ::4, ::4, ::4], 3 * b[::4, ::4, ::4, ::4])
    return a, b, angles


def calc(j):
    """100 times the flat angular Hessian and the residual at order h^2."""
    a, b, angles = fields(j)
    rhs = np.zeros(shape + (40,), dtype="i8")
    h = {}

    def add(d, i, j, A):
        H = h.setdefault(tuple(d), np.zeros((40, 40), dtype="i8"))
        H[i, j] += A

    G = slice(0, 16)

    def U(r):
        return slice(16 + 6 * r, 22 + 6 * r)

    for i, j, sgn, edges in words():
        C0 = polar(R0, R0, i, j)
        dC0 = 10 * evalrow(R0, i, j)
        C1 = 10 * (polar(R0, a, i, j) + polar(a, R0, i, j))
        C2 = 100 * (polar(a, b, i, j) + polar(b, a, i, j) + polar(a, a, i, j))
        slow = 100 * (polar(R1, a, i, j) + polar(a, R1, i, j))
        LX = [t * shift(angles[..., r, :, :], p) for r, t, p in edges]
        rhs[..., G] += 100 * sgn * np.einsum("...iab,...ba->...i", evalrow(a, i, j), sum(LX))
        for k, (r, t, p) in enumerate(edges):
            cut = k + int(t < 0)
            cy = C2 - p[0] * slow
            if cut < 4:
                cy = cy + sum(LX[cut:]) @ C1
            if cut > 0:
                cy = cy + C1 @ sum(LX[:cut])
            rhs[..., U(r)] += sgn * t * shift(np.einsum("...ab,kba->...k", cy, basis), -np.array(p))
            T = sgn * t * np.einsum("iab,kba->ik", dC0, basis)
            add(p, G, U(r), T)
            add(-np.array(p), U(r), G, T.T)
            for v, (q, o, y) in enumerate(edges):
                dc = basis @ C0 if v >= cut else C0 @ basis
                Z = sgn * t * o * np.einsum("iab,jba->ij", basis, dc)
                add(np.array(y) - np.array(p), U(r), U(q), Z)
    for d, H in h.items():
        assert np.array_equal(H, h[tuple(-x for x in d)].T)
    return h, rhs


def fourier_system(h, rhs, freq):
    k = np.array(freq) * (12 // np.array(shape))
    r = (np.indices(shape).reshape(4, -1).T @ k) % 12
    powers = np.eye(4, dtype="i8").tolist()
    for i in range(4, 12):
        powers.append([u - v for u, v in zip(powers[i - 2], powers[i - 4])])
    roots = np.array(powers, dtype="i8")
    F = -rhs.reshape(-1, 40).T @ roots[-r]
    if not np.any(F):
        return None
    assert freq[2:] != (0, 0) and not np.any(k == 6)
    A = np.zeros((160, 160), dtype="i8")
    for d, m in h.items():
        C = roots[(k @ d + np.arange(4)) % 12].T
        A += np.kron(m, C)
    return A, F.ravel(), r


def solve(j):
    from sympy import Matrix
    from sympy.polys.matrices import DomainMatrix
    from math import lcm

    h, rhs = calc(j)
    covered = set()
    solutions = []
    counts = 0
    traces = np.array((4, 0, 2, 0, -2, 0, -4, 0, -2, 0, 2, 0))
    mod = np.array(shape)
    for v in np.ndindex(shape):
        if v in covered:
            continue
        orbit = {tuple(t * np.array(v) % mod) for t in (1, 5, 7, 11)}
        covered.update(orbit)
        system = fourier_system(h, rhs, v)
        if system is None:
            continue
        A, F, r = system
        M = DomainMatrix.from_Matrix(Matrix(np.column_stack([A, F]).tolist()))
        Y, den, pivots = M.rref_den(method="FF")
        B = Y.to_Matrix()
        assert len(pivots) == 120 and pivots[-1] < 160
        x = np.zeros((160,), dtype=object)
        x[list(pivots)] = [int(y) for y in B[: len(pivots), -1]]
        den = int(den)
        assert np.array_equal(A.astype(object) @ x, F.astype(object) * den)
        counts += len(orbit)
        # Sum conjugates, dividing by stabilizer order. This also covers frequencies of order 4.
        T = traces[(r[:, None] + np.arange(4)[None, :]) % 12]
        solutions.append((T.astype(object) @ x.reshape(40, 4).T, den * (4 // len(orbit))))
    assert len(covered) == np.prod(shape)
    den = lcm(*(z for _, z in solutions))
    B = sum(V * (den // d) for V, d in solutions)
    den *= int(np.prod(shape))
    from math import gcd

    common = gcd(den, *B.ravel())
    B = (B // common).reshape(shape + (40,))
    den //= common
    V = rhs.astype(object) * den
    for d, C in h.items():
        V += shift(B, d) @ C.astype(object).T
    assert not np.any(V)
    assert counts == 78 and len(solutions) == 26 and den == 31920
    print(
        "phase",
        j % 2,
        "frequencies",
        counts,
        "orbits",
        len(solutions),
        "rational rank 120",
        "denominator",
        den,
        "rows",
        V.size,
        "exact residual zero",
    )
    return B, den


def reader(j, solution, center, bad=False):
    n = 4**j
    m = n**6
    h = Q(1, n)
    a, b, angles = fields(j)
    F, den = solution
    S = unit.astype(object)
    S[:2, :2] = [[1, Q(1, 2)], [-1, Q(1, 2)]]
    T = unit.astype(object)
    T[:2, :2] = [[Q(1, 2), -Q(1, 2)], [1, 1]]
    assert np.array_equal(S @ T, unit)

    @lru_cache(None)
    def read(offset):
        x = tuple(u + v // 2 for u, v in zip(center, offset))
        p = tuple(t % d for t, d in zip(x, shape))
        t = x[0]
        w = (0, 2, -2)[t % 3]
        dw = (2, -1, -1)[t % 3]
        R = 1 + h * t
        ds = [Q(int(u), den) if not bad else 0 for u in F[p]]
        E = np.diag([R * R, 1 + 2 * h * h * dw / (R * R)] + [R - 10 * h * h * dw / (3 * R)] * 2)
        E[1, 0] = Q(-1, 10)
        for u, v in product(axes, repeat=2):
            E[u, v] += h * int((a[p] + b[p])[u, v]) + h * h * ds[4 * u + v]
        E = S @ E
        vals = identity(m)
        vals[:16] = [round(m * V) for V in E.flat]
        for i in axes:
            K = np.zeros((4, 4), dtype=object)
            if i >= 2:
                K = h / (R * R) * ((1 + h * w / R) * N[i] + dw * N[5 - i])
            K = K + h * h * sum(c * X for c, X in zip(ds[16 + 6 * i : 22 + 6 * i], basis))
            K = S @ K @ T
            z = [K[r, u] * int(G[r, u]) for (r, u), G in zip(pairs, generators)]
            assert np.array_equal(
                K, sum(c * np.array(X.tolist(), dtype=int) for c, X in zip(z, generators))
            )
            for k, x0 in enumerate(z):
                vals[16 + 6 * i + k] = vals[40 + 6 * i + k] = int(round(m * x0))
        assert max(map(abs, vals)) < 2 * m
        return tuple(vals)

    return read


def check():
    table = original.late_marker_table()
    for j in (16, 17):
        solution = solve(j)
        peak = 0
        for center in [(0, 0, 0, 0), (1, 0, 0, 1), (2, 1, 1, 1), (1, 2, 1, 0), (5, 2, 2, 3)]:
            read = reader(j, solution, center)
            rows, slots, gain, miss = issued(4**j, table, read)
            if miss != [[], []]:
                print("missed", center, miss)
                print(
                    "peaks",
                    [(k, round(r[0] / gain, 7)) for k, r in enumerate(rows) if k in miss[0]],
                )
            assert miss == [[], []]
            peak = max(peak, Q(max(abs(v) for pair in rows for v in pair), slots))
        assert peak < Q(1, 40)
        print("j", j, "five full issued stars, peak/slots < 1/40")
        rows, slots, gain, miss = issued(4**j, table, reader(j, solution, (2, 1, 1, 1), True))
        print("no correction", miss)
        assert len(miss[0]) == 24 and miss[0] == miss[1]


if __name__ == "__main__":
    check()
