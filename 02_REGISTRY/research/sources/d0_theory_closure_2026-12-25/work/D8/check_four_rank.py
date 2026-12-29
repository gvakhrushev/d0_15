"""FOUR_RANK_RU, section 4. Exact rational reduction of the two-axis tests.
Run with python3 -B check_four_rank.py. Requires SymPy. Optional python-flint speeds up rational elimination.
Over Q(sqrt(5)), the two rational rows represent a polynomial
and its product by sqrt(5). They do not split its unknown coefficients.
"""

from sympy.polys.matrices.sdm import SDM
from sympy.polys.rings import ring
from sympy.polys.domains import QQ
import sympy as S
from itertools import product, permutations
from functools import reduce
from operator import mul

pair_axes = (0, 1)
I4 = range(4)


def det(M):
    return sum(
        (-1) ** sum(a > b for i, a in enumerate(p) for b in p[i + 1 :])
        * reduce(mul, (M[i][p[i]] for i in range(len(M))), 1)
        for p in permutations(range(len(M)))
    )


def adj(M):
    n = len(M)
    return [
        [
            (-1) ** (i + j)
            * det([[M[ell][k] for k in range(n) if k != i] for ell in range(n) if ell != j])
            for j in range(n)
        ]
        for i in range(n)
    ]


def mulm(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def quad(G, H, P, E, X):
    # P=I-D, E_lm=a_l s_m
    z = X[:2]
    w = X[2:4]
    zGz = X[4]
    c = [-2 * P[i] * z[i] for i in pair_axes]
    uc = [z[i] + c[i] for i in pair_axes]
    wc = [w[i] + sum(G[i][j] * c[j] for j in pair_axes) for i in pair_axes]
    q = 3 * (zGz + sum(c[i] * (w[i] + wc[i]) for i in pair_axes))
    # vector u into q_{lm} = u x e^l ^ G_m
    Q = []
    for ell, m in product(pair_axes, pair_axes):
        b = 2 * P[m] if ell == m else 0
        T = E[m][ell] * z[m] if ell != m else -E[m][1 - m] * z[1 - m]
        x = [b * z[i] + T * int(i == m) for i in pair_axes]
        y = [b * w[i] + T * G[i][m] for i in pair_axes]
        Q.append((ell, m, b, T, x, y))
        q -= 2 * (y[m] * uc[ell] - x[ell] * wc[m])
    for ell, m, b, T, x, y in Q:
        for r, j, B, t, X1, Y1 in Q:

            def inner(x, y, X, Y):
                return (
                    y[m] * Y[j] * H[ell][r]
                    - y[m] * X[r] * int(ell == j)
                    - x[ell] * Y[j] * int(r == m)
                    + x[ell] * X[r] * G[m][j]
                )

            q += inner(x, y, X1, Y1) - inner(X1, Y1, x, y)
            q -= (b * B * zGz + b * t * w[j] + T * B * w[m] + T * t * G[m][j]) * (
                H[ell][r] * G[m][j] - (ell == j) * int(r == m)
            )
    return q


def Qm(G, H, P, E, half):
    # 4Q(z)=kap*G(z,z)+K(z_active,(Gz)_active)
    def g(x):
        return quad(G, H, P, E, x)

    kap = g([0, 0, 0, 0, 1])
    q = [g([int(i == k) for i in range(5)]) for k in I4]
    K = [
        [
            q[i] if i == j else half * (g([int(k == i or k == j) for k in range(5)]) - q[i] - q[j])
            for j in I4
        ]
        for i in I4
    ]
    return kap, K


def critical(G, H, P, E, u, half):
    kap, K = Qm(G, H, P, E, half)
    B = [
        [
            H[i][j]
            if i < 2 and j < 2
            else G[i - 2][j - 2]
            if i > 1 and j > 1
            else int(abs(i - j) == 2)
            for j in I4
        ]
        for i in I4
    ]
    M = mulm(K, B)
    for i in I4:
        M[i][i] += kap
    C = mulm(B, adj(M))
    return sum(C[i][j] * u[i] * u[j] for i in pair_axes for j in pair_axes)


def sample(order, fixed):
    field = QQ if order == 3 else QQ.algebraic_field(S.sqrt(5))
    one = field.one
    ring4, g, u, v, w = ring("g u v w", field)
    x = field(3) if order == 3 else field.from_sympy(5 + 2 * S.sqrt(5))
    rho = one + 3 * (one + x) ** 2 / (4 * x * x)
    G = [[ring4.one, u], [u, g]]
    H = [[ring4(rho), v], [v, w if fixed else w * rho]]
    values = [j * sn for j in range(1, 9) for sn in [1, -1]] if fixed else range(2, 22)
    for j in values:
        t = field(j)
        ratios = [one, t] if fixed else [t, (one - t) / (one + x * t)]
        d = [one / (one + x * rat * rat) for rat in ratios]
        sine = [2 * ratios[k] * d[k] for k in pair_axes]
        E = [[x * ratios[k] * sine[ell] / 2 for ell in pair_axes] for k in pair_axes]
        P = [one - di for di in d]
        normal = [sine[k] * (2 + d[1 - k]) for k in pair_axes]
        poly = critical(
            G,
            H,
            list(map(ring4, P)),
            [list(map(ring4, row)) for row in E],
            list(map(ring4, normal)),
            ring4(one / 2),
        )
        if fixed:
            out = dict(poly)
        else:
            out = {}
            # Substitute w=1/g.
            for (a, b, c, ell), coef in poly.items():
                key = (a - ell, b, c)
                out[key] = out.get(key, field.zero) + coef
            out = {key: z for key, z in out.items() if z}
        if not out:
            continue
        if order == 3:
            yield out
            continue
        row, scaled = {}, {}
        for key, z in out.items():
            pair = z.to_list()
            b, a = ([QQ.zero] * (2 - len(pair))) + list(pair)
            if a:
                row[key + (0,)] = a
                scaled[key + (1,)] = a
            if b:
                row[key + (1,)] = b
                scaled[key + (0,)] = 5 * b
        yield row
        yield scaled


def multiply(row, idx):
    return {v[:idx] + (v[idx] + 1,) + v[idx + 1 :]: c for v, c in row.items()}


def cancel(row, indices):
    powers = [min(v[j] for v in row) if j in indices else 0 for j in range(len(next(iter(row))))]
    return {tuple(a - b for a, b in zip(v, powers)): c for v, c in row.items()}


def eliminate(rows, key):
    cols = sorted(set().union(*rows), key=key, reverse=True)
    n = len(cols)
    lookup = {c: j for j, c in enumerate(cols)}
    data = {i: {lookup[c]: value for c, value in row.items()} for i, row in enumerate(rows)}
    reduced, pivots = SDM(data, (len(rows), n), QQ).rref()
    return [{cols[j]: value for j, value in reduced[i].items()} for i in range(len(pivots))]


def reduce_fixed(rows, key, initial=False):
    if initial:
        return eliminate(rows, key)
    # Reflection of the second active axis acts on just u and v.
    groups = [[], []]
    for row in rows:
        parity = {(v[1] + v[2]) % 2 for v in row}
        assert len(parity) == 1
        groups[parity.pop()].append(row)
    return [out for group in groups if group for out in eliminate(group, key)]


def check(order, fixed):
    rows = list(sample(order, fixed))
    dims = 4 if fixed else 3

    def degree(v):
        return sum(v[:dims])

    def key(v):
        return degree(v), v

    def weight(row):
        return max(degree(v) for v in row)

    ranks = []
    for step in range(10):
        if fixed:
            for idx in (1, 2):
                rows = reduce_fixed(rows, lambda v: (-v[idx], *key(v)), step == 0 and idx == 1)
                rows.extend([cancel(row, (1, 2)) for row in rows if all(v[idx] > 0 for v in row)])
            rows = reduce_fixed(rows, key)
        else:
            rows = eliminate([cancel(row, (0,)) for row in rows], key)
        ranks.append(len(rows))
        for row in rows:
            if fixed:
                ok = weight(row) == 0
            else:
                ok = len(row) == 1 and next(iter(row))[1:3] == (0, 0)
            if ok:
                print(
                    "fixed" if fixed else "coupled",
                    order,
                    "ranks",
                    ranks,
                    "nonzero",
                    {k: str(c) for k, c in row.items()},
                    flush=True,
                )
                return
        rows.extend(
            [
                multiply(row, j)
                for row in rows
                if weight(row) <= (6 if fixed else 10)
                for j in range(dims)
            ]
        )
    raise AssertionError((order, fixed, ranks))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    for fixed in (False, True):
        for order in (3, 5):
            check(order, fixed)
