"""Second implementation. Build curvature from pairwise areas, eliminate Bianchi, solve 42 LPs."""

import numpy as np
from scipy.optimize import linprog
from itertools import combinations

V = np.array(
    [
        [1, 0, 0, 0],
        [2, 1, 1, 1],
        [2, 1, -1, -1],
        [2, -1, 1, -1],
        [2, -1, -1, 1],
        [3, 2, 2, 0],
        [3, 0, 2, 2],
    ]
)
planes = list(combinations(range(4), 2))
i, j = np.triu_indices(6)
tuples = list(zip(i, j))
H = np.delete(np.eye(21), tuples.index((0, 5)), axis=1)
H[tuples.index((0, 5))] = H[tuples.index((1, 4))] - H[tuples.index((2, 3))]


def measured(vec):
    R = np.zeros((6, 6))
    R[i, j] = R[j, i] = vec
    val = []
    for a, b in combinations(V, 2):
        w = np.outer(a, b) - np.outer(b, a)
        z = w[np.triu_indices(4, 1)]
        val.append(z @ R @ z)
    return val


D = np.array([measured(x) for x in H.T]).T
assert np.linalg.matrix_rank(D) == 20
bounds = []
for c in H:
    for s in (1, -1):
        result = linprog(
            s * c,
            A_ub=np.vstack([D, -D]),
            b_ub=np.ones(42),
            bounds=(None, None),
            method="highs",
        )
        assert result.success and np.max(np.abs(D @ result.x)) < 1 + 1e-8
        bounds.append(-result.fun)
print(
    "peak components",
    [
        tuple(map(int, tuples[k]))
        for k in range(21)
        if abs(bounds[2 * k] - max(bounds)) < 1e-8
    ],
    "max",
    max(bounds),
)
assert abs(max(bounds) - 2546 / 363) < 1e-8
for k in (0, 20):
    inv = np.einsum("ij,jk->ik", H, np.linalg.inv(np.delete(D, k, axis=0)))
    assert np.isfinite(inv).all()
    print("omit", k, "worst", np.linalg.norm(inv, np.inf))
    assert (
        abs(np.linalg.norm(inv, np.inf) - (3701 / 484 if k == 0 else 509 / 33)) < 1e-8
    )
