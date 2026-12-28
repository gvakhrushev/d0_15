"""Exact finite controls for TRAP_RU.md. Sympy only."""

from itertools import combinations, permutations
from sympy import Matrix, Rational as Q, symbols, expand, diag, eye, zeros, I

x = symbols("x")


def s(x):
    return (x - 1 / x) / (2 * I)


def d(x):
    return (2 + x + 1 / x) / 4


for m in (4, 16, 36, 64, 100, 256):
    p = sum((m - 1 - 2 * a) * x**a for a in range(m))
    S = sum(x**a for a in range(m))
    t = x**m
    assert expand((x - 1) * p - 2 * S + (m + 1) + (m - 1) * t) == 0
    assert expand((x - 1) * p * s(x) - 2 * (t - 1) / I * d(x) + m * (1 + t) * s(x)) == 0
    assert expand((1 + t) * s(t) - 2 * (t - 1) / I * d(t)) == 0
print("Transfer of both moments, including m=4,16,36,64,100,256: exact")

J = range(4)
der = [v for v in permutations(J) if all(a != b for a, b in enumerate(v))]
assert len(der) == 9
for pi in der:
    mat = zeros(4)
    for j in J:
        t = [I if k == j else Q(1) for k in J]
        D = diag(*(d(x) for x in t))
        u = (D.trace() * eye(4) - D) * Matrix([s(x) for x in t])
        for i in J:
            mat[j, i] = u[pi[i]] * D.det() / D[i, i]
        assert u[pi[pi.index(j)]] != 0
    assert mat.rank() == 4
    # On the hyperplane perpendicular to pi[3], the three visible columns separate.
    visible = mat.extract([i for i in J if i != pi[3]], range(3))
    assert visible.rank() == 3
    for inactive in J:
        # Projector for the line mean in (9). Ignore the inactive component.
        Z = Matrix(3, 4, lambda i, j: int(i == j) + int(j == 3 and i == inactive))
        assert Z.extract(range(3), [i for i in J if i != inactive]).rank() == 3
        # First three checks and the last scalar row.
        u = Matrix([1 - int(i == inactive) for i in J])
        assert Matrix.vstack(*[eye(4)[pi[i], :] for i in J if i != inactive], u.T).rank() == 4
print(
    "Four martingales, three signed sums and three-active-axis reduction for all nine derangements: exact"
)

pairs = list(combinations(J, 2))
basis = []
P = zeros(4, 24)
for j in J:
    for a, b in pairs:
        A = zeros(4)
        A[a, b] = 1
        A[b, a] = -1
        P[:, len(basis)] = A[:, j]
        basis.append((j, A))

eta = diag(1, -1, -1, -1)
maps = [
    eye(4),
    Matrix([[1, 0, 1, 2], [1, 1, 0, -1], [0, 1, 1, 0], [1, -1, 1, 1]]),
    Matrix([[1, 1, 1, 1], [1, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]),
]
for F in maps:
    G = F.T * eta * F
    assert G.det() != 0
    H = zeros(24)
    for i, (a, R) in enumerate(basis):
        for j, (b, S) in enumerate(basis):
            K = R * G * S - S * G * R
            H[i, j] = K[a, b] - K[b, a]
    assert H == H.T and H.rank() == 24
    # Recompute all components of J_2 at the origin independently.
    J0 = Matrix(
        24,
        4,
        lambda i, k: (basis[i][1] * G)[basis[i][0], k]
        - (basis[i][1] * G).trace() * int(k == basis[i][0]),
    )
    assert J0 == -P.T * G
    B = H.row_join(J0).col_join(J0.T.row_join(zeros(4)))
    assert B.rank() == 28
    assert -J0.T * H.inv() * J0 == Q(3, 4) * G
    # V_j,Z_j columns, then 10 Lambda components. Construct 128 x 122 exactly.
    E = zeros(128, 122)
    cols = [(i, j) for i in J for j in range(i, 4)]
    for j in J:
        E[28 * j : 28 * j + 28, 28 * j : 28 * j + 28] = B
        for c, (a, b) in enumerate(cols):
            if j in (a, b):
                E[28 * j : 28 * j + 24, 112 + c] = 4 * P.T[:, a + b - j]
    for a in J:
        for b in J:
            row = 112 + 4 * a + b
            E[row, 28 * a + 24 + b] -= 1
            if a == b:
                for i in J:
                    E[row, 28 * i + 24 + i] += 1
            for j, (k, A) in enumerate(basis):
                V = eye(4)[:, a] * eye(4)[b, :]
                X = V.trace() * A - V * A - A * V.T
                for index in J:
                    E[row, 28 * index + j] += 2 * X[index, k]
    assert E.rank() == 122
    assert E[:112, :].rank() == 112
print(
    "Hessian, J_2, Schur complement and ranks 28/122 for diagonal, mixed and null-coordinate frames: exact"
)
