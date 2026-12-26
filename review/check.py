"""Independent arithmetic checks of selected claims. Python with SymPy."""

from itertools import combinations, combinations_with_replacement, product
from sympy import Matrix, diag, lcm, zeros, Rational as Q, symbols, diff, simplify, log

V = (
    [Matrix([1, 0, 0, 0])]
    + [Matrix([2, x, y, x * y]) for x, y in product((1, -1), repeat=2)]
    + [Matrix([3, 2, 2, 0]), Matrix([3, 0, 2, 2])]
)
G = diag(1, -1, -1, -1)
assert all(v.dot(G * v) == 1 for v in V)
assert sum((w * v * v.T for w, v in zip([5] + [-Q(1, 4)] * 4, V)), zeros(4)) == G
pairs = list(combinations(range(7), 2))
basis = list(combinations_with_replacement(range(6), 2))
rows = []
for i, j in pairs:
    a, b = V[i], V[j]
    z = [a[k] * b[l] - a[l] * b[k] for k, l in combinations(range(4), 2)]
    rows.append([(1 if u == v else 2) * z[u] * z[v] for u, v in basis])
B = [{(0, 5): 1, (1, 4): -1, (2, 3): 1}.get(k, 0) for k in basis]
A = Matrix(rows[:-1] + [B])
assert abs(A.det()) == 2**54 * 3**5 * 11**3
M = Matrix(rows + [B])
(v,) = M.T.nullspace()
v = v * lcm([x.q for x in v])
print(
    "07.56 determinant",
    A.det(),
    "left relation",
    dict(zip(pairs, v)),
    "Bianchi coefficient",
    v[-1],
)
print(
    "max/min nonzero sensitivity",
    max(map(abs, v[:-1])) / min(abs(x) for x in v[:-1] if x),
)

print("Worst coefficient for 21st chord", sum(map(abs, v[:20])) / abs(v[20]))
t = symbols("t", positive=True)


def wave(x, H):
    return simplify(diff(x, t, 2) + 3 * H * diff(x, t))


def check(H, x, y):
    E00 = simplify(3 * H**2 - 3 * (diff(x, t) ** 2 + diff(y, t) ** 2) / 2)
    Eii = simplify(
        -2 * diff(H, t) - 3 * H**2 - 3 * (diff(x, t) ** 2 + diff(y, t) ** 2) / 2
    )
    print("08.52 E00, Eii/a², b0, b15", E00, Eii, wave(x, H), wave(y, H))
    return E00, Eii, wave(x, H), wave(y, H)


assert check(3 / (4 * t), -log(t) / 2, -log(t) / 2) == (
    15 / (16 * t * t),
    -15 / (16 * t * t),
    -5 / (8 * t * t),
    -5 / (8 * t * t),
)
from sympy import sqrt, cos, sin

c = sqrt(2) / 3
assert check(1 / (3 * t), c, c * log(t)) == (0, 0, 0, 0)
x, y = c * cos(log(t)), c * sin(log(t))
assert check(1 / (3 * t), x, y) == (0, 0, -x / t**2, -y / t**2)
# For each component of the curvature, the Bianchi RHS is exactly zero.
# Save the price of dropping one row and its effect on reconstruction.
L = A.inv()[:, 0:20].row_join(zeros(21, 1))
assert L * M[:21, :] == Matrix.eye(21) - A.inv()[:, 20] * Matrix([B])
d = Matrix(v[:21])
assert d.T * M[:21, :] == zeros(1, 21)
costs = []
for i, pair in enumerate(pairs):
    T = L - L[:, i] * d.T / d[i]
    assert T[:, i] == zeros(21, 1) and T * M[:21, :] == L * M[:21, :]
    vals = [sum(map(abs, row)) for row in T.tolist()]
    costs.append(vals)
    print(
        "omit",
        pair,
        "prediction",
        sum(map(abs, d)) / abs(d[i]) - 1,
        "tensor",
        max(vals),
        "as decimal",
        float(max(vals)),
    )
print("best common", min(zip(map(max, costs), pairs)))
print("best componentwise", max(map(min, zip(*costs))))
print("normalized residual worst-case", sum(map(abs, d)))
# Check if a systematic constant curvature offset is invisible to the relation
offset = Matrix([1 - V[i].dot(G * V[j]) ** 2 for i, j in pairs])
assert (d.T * offset)[0] == 0 and any(L * offset)
print("coherent bias undetected", list(L * offset))
# Componentwise optimum for arbitrary decoders. Matching adversarial input.
from sympy import sign

best, j = max((min(vals), j) for j, vals in enumerate(zip(*costs)))
i = min(range(21), key=lambda k: costs[k][j])
ell = L[j, :] - L[j, i] * d.T / d[i]
u = ell.T.applyfunc(sign)
zero = [k for k, b in enumerate(ell) if not b]
u0 = -d.dot(u) / sum(abs(d[k]) for k in zero)
for k in zero:
    u[k] = u0 * sign(d[k])
z = L * u
assert M * z == u.col_join(Matrix([0])) and max(map(abs, u)) == 1
assert best == z[j] == max(map(abs, z)) == Q(2546, 363)
print("minimax component", basis[j], "input u", list(u), "curvature z", list(z))
print("Bianchi rows with common 01", [(k, costs[0][k]) for k, e in enumerate(B) if e])
T = zeros(21, 21)
for k, b in enumerate(B):
    i = 0 if b else min(range(21), key=lambda m: costs[m][k])
    T[k, :] = L[k, :] - L[k, i] * d.T / d[i]
assert Matrix([B]) * T == zeros(1, 21) and T * M[:21, :] == L * M[:21, :]
assert max(sum(map(abs, row)) for row in T.tolist()) == best
print(
    "optimal operator, each row drops",
    [
        pairs[0 if b else min(range(21), key=lambda m: costs[m][k])]
        for k, b in enumerate(B)
    ],
)
