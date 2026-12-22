#!/usr/bin/env python3
"""Anonymous compressed spectra for the fixed 216-state signed shift of Book 04.

With orbit indicators M and D = M.T M, the orthonormal basis is B = M D^(-1/2).
The rational matrix C = D^(-1) M.T U M is similar to B.T U B. The finite
poles of (I-z C)^(-1) are the roots of det(I-z C), including no root from
a zero eigenvalue. There is no assignment to experimental particle names.
"""
import itertools

import numpy as np
import sympy as sp

from vp_cvft_baryon_spin_flavour_40_56 import (
    permutation_matrix_three, permutations_s3, symmetrizer,
)


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def orbit_basis(rank):
    """Number the 27 flavour triples first, with the 8 spin triples varying fastest."""
    labels = []
    for f in itertools.product(range(3), repeat=3):
        for s in itertools.product(range(2), repeat=3):
            if rank == 40:
                labels.append((tuple(sorted(f)), tuple(sorted(s))))
            else:
                labels.append(tuple(sorted(zip(f, s))))
    keys = {label: k for k, label in enumerate(sorted(set(labels)))}
    check(len(keys) == rank, "wrong orbit count")
    return np.eye(rank, dtype=np.int64)[[keys[label] for label in labels]]


def image_basis_ok(projector, basis):
    rank = basis.shape[1]
    return (np.allclose(np.dot(basis.T, basis), np.eye(rank), atol=1e-9, rtol=0)
            and np.allclose(np.dot(basis, basis.T), projector, atol=1e-9, rtol=0))


def pole_polynomial(projector, rank, shift):
    M = orbit_basis(rank)
    d = M.sum(axis=0)
    check(np.array_equal(M.T @ M, np.diag(d)), "nonorthogonal orbit indicators")
    B = M / np.sqrt(d)
    check(image_basis_ok(projector, B), "basis does not give the S3 projector")
    # A wrong count and a skewed basis both have to fail.
    skew = B.copy()
    skew[:, 0] += B[:, 1]
    extra = np.eye(len(B)) - projector
    outside = extra[:, np.argmax(np.diag(extra))]
    wrong = np.column_stack((B, outside / np.linalg.norm(outside)))
    check(not image_basis_ok(projector, skew), "accepted nonorthogonal columns")
    check(not image_basis_ok(projector, wrong), "accepted an extra direction")

    # The old eigvalsh call would discard one triangle of this non-symmetric matrix.
    K = M.T @ shift @ M
    check(not np.array_equal(K, K.T), "lost the asymmetric example")
    C = sp.Matrix([[sp.Rational(int(x), int(size)) for x in row] for size, row in zip(d, K)])
    A = np.dot(B.T, np.dot(shift, B))
    similar = np.sqrt(d)[:, None] * np.array(C, dtype=float) / np.sqrt(d)
    check(np.allclose(A, similar, atol=1e-12, rtol=0), "incorrect image compression")
    z = sp.Symbol("z")
    # Reversing the characteristic polynomial computes det(I-z C) exactly.
    q = sp.Poly.from_list(C.charpoly().all_coeffs()[::-1], z)
    check(q.TC() == 1, "wrong determinant convention")
    check(q.eval(2) == (sp.eye(rank) - 2*C).det(method="domain-ge"), "reciprocal check")
    check(q.degree() == rank-12, "wrong algebraic multiplicity at zero")
    check((C*C).trace() == (sp.Rational(20, 27) if rank == 40 else 0), "second moment")
    return q


def main():
    projectors = {
        40: np.kron(symmetrizer(3), symmetrizer(2)),
        56: sum(np.kron(permutation_matrix_three(3, s), permutation_matrix_three(2, s))
                for s in permutations_s3()) / 6,
    }
    # Same signed shift and P=I as the original calculation. No fallback operator.
    i = np.arange(216)
    shift = np.zeros((216, 216), dtype=np.int64)
    shift[i, (i+1) % 216] = np.where(i % 3 == 0, -1, 1)
    check(np.array_equal(shift @ shift.T, np.eye(216)), "signed shift must be orthogonal")
    for rank, projector in projectors.items():
        q = pole_polynomial(projector, rank, shift)
        distinct = q.sqf_part().degree()
        check(distinct == {40: 24, 56: 38}[rank], "distinct pole count")
        print(f"PASS_BARYON_ANONYMOUS_POLE_SET_{rank} degree={q.degree()} distinct={distinct}")
        print(f"det(I-z C_{rank}) = {q.as_expr()}")


if __name__ == "__main__":
    main()
