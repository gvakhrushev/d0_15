"""Exact pair-action checks for all null-row patterns in nullbox."""

import sympy as s
from itertools import combinations, product

eye4 = s.eye(4)
E = [eye4[:, a] * eye4[b, :] - eye4[:, b] * eye4[a, :] for a, b in combinations(range(4), 2)]


def trial(H, axis):
    ids = [i for i in range(4) if i != axis]
    root = [j for j in ids if H[axis, j]]
    assert H[axis, axis] == 0
    pairs = list(combinations(ids, 2))
    row = []
    for i, j in pairs:
        for a, b in product(range(6), repeat=2):
            u = [0] * (3 * 36)
            for c in range(6):
                u[36 * ids.index(i) + 6 * a + c] = (E[c] * H * E[b] - E[b] * H * E[c])[i, j]
                u[36 * ids.index(j) + 6 * b + c] = (E[a] * H * E[c] - E[c] * H * E[a])[i, j]
            for k, t in product(range(4), ids):
                J = eye4[:, k] * eye4[t, :]
                D = J.T * H + H * J - J.trace() * H
                u.append((E[a] * D * E[b] - E[b] * D * E[a])[i, j])
            row.append(u)
    M = s.Matrix(row)
    A = M[:, :108]
    N = s.Matrix.hstack(*A.T.nullspace())
    bad = []
    for t, (k, a) in enumerate(product(range(4), ids)):
        if N.T * M[:, 108 + t] != s.zeros(N.cols, 1):
            bad.append((k, a))
    expected = [] if len(root) > 1 else [(root[0], a) for a in ids if a != root[0]]
    assert sorted(bad) == sorted(expected), (H, bad)
    print("null row", axis, "support", root, "rank", 108 - N.cols, "failed single columns", bad)


def main():
    H0 = s.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    trial(H0, 0)
    for b, c in [(0, 0), (1, 0), (1, 1)]:
        A = s.Matrix([[1, 2, 3, 5], [0, 1, b, c], [0, 0, 1, 3], [0, 0, 0, 1]])
        trial(A.T * H0 * A, 0)


if __name__ == "__main__":
    main()
