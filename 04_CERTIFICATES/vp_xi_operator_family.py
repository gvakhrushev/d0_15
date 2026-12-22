#!/usr/bin/env python3
"""Endpoint map for the Bartholdi pencil on K(9,11,13), Book 02 §02.18.4.

On ker Φ the determinant includes one extra 1−(1−t)u. The identical
cokernel factor in the vertex determinant cancels it. The two coefficient
identities are proved for arbitrary finite paired edges in V15.Feshbach.
"""
import numpy as np
from sympy import Matrix

from scene_history import A, degree, edges, endpoints, backtrack_R, hashimoto, check


def main():
    n = len(A)
    S, T = endpoints(edges, n)
    B, J = hashimoto(edges), backtrack_R(edges)
    D, I, Z = np.diag(degree), np.eye(n, dtype=np.int64), np.zeros((n, n), dtype=np.int64)
    check(np.array_equal(S @ T.T, A), "adjacency")
    check(np.array_equal(S @ S.T, D) and np.array_equal(T @ T.T, D), "degrees")
    check(np.array_equal(S @ J, T) and np.array_equal(T @ J, S), "reversal")
    check(np.array_equal(B + J, T.T @ S), "full transfer via endpoints")

    phi = np.vstack([S, T])
    M = np.block([[np.asarray(A), -I], [D - I, Z]])
    swap = np.block([[Z, I], [I, Z]])
    check(np.array_equal(phi @ B, M @ phi), "constant coefficient")
    check(np.array_equal(phi @ J, swap @ phi), "linear coefficient")
    for t in (2, -3):
        check(np.array_equal(phi @ (B + t*J), (M + t*swap) @ phi), f"weight {t}")

    # Taking one orientation per edge, the two restrictions of Φ have
    # the ranks of the unoriented and signed incidence matrices.
    left = [i for i, (v, w) in enumerate(edges) if v < w]
    m = len(left)
    check((n, m, len(edges)) == (33, 359, 718), "counts")
    null = [m - Matrix((S + sign*T)[:, left]).rank() for sign in (1, -1)]
    rank = Matrix(phi).rank()
    check(null == [326, 327] and rank == 65 and sum(null) == 2*m - rank, "flip splitting")
    c = np.repeat(np.array([1, -1], dtype=np.int64), n)
    check(not (c @ phi).any() and np.array_equal(c @ M, c) and
          np.array_equal(c @ swap, -c), "the missing line has eigenvalue 1-t")
    gram = phi @ phi.T
    check(not (gram @ c).any() and (gram @ M != M @ gram).any(),
          "the endpoint Gram matrix is singular and does not commute with M")

    corrupt = J.copy()
    i = int(J[0].argmax())
    corrupt[0, i], corrupt[0, (i+1) % len(edges)] = 0, 1
    check(not np.array_equal(B + corrupt, T.T @ S), "accepted a wrong flip")
    print(f"PASS rank Φ = {rank}, kernel = {sum(null)}, J(+/−) = {null}, cokernel = 1−t")


if __name__ == "__main__":
    main()
